#!/usr/bin/env python3
"""Instantanee, diferențe și import controlat pentru SQLite și fișierele JSON."""

import argparse
from contextlib import ExitStack, closing, contextmanager, nullcontext
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
from tempfile import TemporaryDirectory
import time

import registru

# Chei logice, inclusiv pentru tabelele fără cheie SQL. ID-ul de audit îl alocă baza destinație.
CHEI = {
    "surse": ("id",), "sectiuni": ("id",), "cerinte": ("id",), "itemi": ("id",),
    "item_cerinte": ("item", "cerinta"), "variante": ("item", "litera"),
    "profiluri": ("id",), "profil_continut": ("profil", "ordine"),
    "item_revizii": ("item", "revizie"), "explicatii": ("item",),
    "texte": ("sursa", "pagina"), "modificari": ("nr",),
    "meta": ("cheie",), "incercari": ("id",), "stari": ("item",),
    "runde": ("tip",), "citiri": ("cerinta",),
}
PROTEJATE = {"meta", "incercari", "stari", "runde", "citiri"}
INLOCUIBILE = {"item_cerinte", "variante", "profil_continut", "explicatii", "texte"}
UMBRA_FTS = {"texte_" + nume for nume in ("data", "idx", "content", "docsize", "config")}
ID_IMPORT = re.compile(r"[0-9a-f]{32}")
# Coduri SQLite pe care Python 3.9 nu le exportă.
SQLITE_BUSY, SQLITE_LOCKED, SQLITE_CANTOPEN = 5, 6, 14


@contextmanager
def sursa_backup(cale):
    cale = cale.resolve()
    uri = cale.as_uri()
    interogare = "SELECT 1 FROM sqlite_master LIMIT 1"
    with closing(sqlite3.connect(uri + "?mode=ro", uri=True)) as con:
        con.execute("BEGIN")
        try:
            con.execute(interogare).fetchone()
        except sqlite3.OperationalError as e:
            # Python 3.9 nu expune codul erorii pe excepție.
            cod = getattr(e, "sqlite_errorcode", None)
            nu_deschide = ((cod & 255) == SQLITE_CANTOPEN if cod is not None
                           else str(e) == "unable to open database file")
            wal = cale.with_name(cale.name + "-wal")
            shm = cale.with_name(cale.name + "-shm")
            if not nu_deschide or os.path.lexists(wal) or shm.is_symlink():
                raise
            # Pe SQLite-ul de sistem, mode=ro nu inițializează WAL-ul lipsă,
            # inclusiv când a rămas doar fișierul SHM.
            # Cititorul își ia tranzacția înainte de închiderea rezervei, ca
            # rezerva să nu facă un checkpoint la închidere.
            with closing(sqlite3.connect(uri + "?mode=rw", uri=True)) as rezerva:
                rezerva.execute("PRAGMA query_only = ON")
                rezerva.execute(interogare).fetchone()
                con.execute(interogare).fetchone()
        yield con


def copiaza(sursa, tinta):
    """Backup online; publică numai imaginea completă și independentă de WAL-ul sursei."""
    with sursa_backup(sursa) as src:
        publica_backup(src, sursa, tinta)


def publica_backup(src, sursa, tinta):
    if tinta.exists():
        raise registru.Eroare(f"Instantaneul există deja: {tinta}")
    termen = time.monotonic() + 30

    def progres(status, _ramas, _total):
        if status in (SQLITE_BUSY, SQLITE_LOCKED) and time.monotonic() >= termen:
            raise registru.Eroare(f"Backupul SQLite este încă ocupat: {sursa}")

    with TemporaryDirectory(prefix=".backup-", dir=tinta.parent) as dosar_temporar:
        temporar = Path(dosar_temporar) / tinta.name
        with closing(sqlite3.connect(str(temporar))) as dst:
            src.backup(dst, pages=128, progress=progres, sleep=0.05)
            if dst.execute("PRAGMA journal_mode=DELETE").fetchone()[0] != "delete":
                raise registru.Eroare(f"Instantaneul mai depinde de fișierele WAL: {tinta}")
        os.replace(temporar, tinta)


def identificator(nume):
    return '"' + nume.replace('"', '""') + '"'


def schema(con):
    obiecte = list(map(tuple, con.execute(
        "SELECT type, name, tbl_name, sql FROM sqlite_master ORDER BY type, name"
    )))
    tabele = {nume for tip, nume, _, _ in obiecte if tip == "table" and not nume.startswith("sqlite_")}
    if tabele != CHEI.keys() | UMBRA_FTS or any(tip == "trigger" for tip, *_ in obiecte):
        raise registru.Eroare("Schema SQLite are tabele sau declanșatoare necunoscute importului.")
    relevante = [obj for obj in obiecte if not obj[1].startswith("sqlite_stat")]
    versiuni = [con.execute(f"PRAGMA {p}").fetchone()[0] for p in ("user_version", "application_id")]
    brut = json.dumps([relevante, versiuni], ensure_ascii=False).encode()
    return hashlib.sha256(brut).hexdigest()


def coloane(con, tabel):
    return tuple(r[1] for r in con.execute(f"PRAGMA table_info({identificator(tabel)})"))


def cheie(tabel, rand):
    return tuple(rand[c] for c in CHEI[tabel])


def eticheta(tabel, valori):
    return f"{tabel}[{', '.join(map(str, valori))}]"


def randuri(con, tabel):
    rezultat = {}
    for rand in con.execute(f"SELECT * FROM {identificator(tabel)}"):
        rand = dict(rand)
        k = cheie(tabel, rand)
        if None in k or k in rezultat:
            raise registru.Eroare(f"Cheie logică ambiguă: {eticheta(tabel, k)}")
        rezultat[k] = rand
    return rezultat


def rand_in_baza(con, tabel, valori):
    conditie = " AND ".join(f"{identificator(c)} IS ?" for c in CHEI[tabel])
    randuri = con.execute(f"SELECT * FROM {identificator(tabel)} WHERE {conditie}", valori).fetchmany(2)
    if len(randuri) > 1:
        raise registru.Eroare(f"Cheie logică ambiguă: {eticheta(tabel, valori)}")
    return dict(randuri[0]) if randuri else None


def regula_schimbarii(tabel, inainte, dupa):
    if tabel in PROTEJATE or (dupa is None and tabel not in INLOCUIBILE):
        raise registru.Eroare(f"Rând protejat: {eticheta(tabel, cheie(tabel, inainte or dupa))}")
    if tabel == "modificari" and inainte is not None:
        raise registru.Eroare(f"Istoric protejat: {eticheta(tabel, cheie(tabel, inainte))}")


def diferente(baza, lucru, id_import):
    with closing(registru.conecteaza(baza, doar_citire=True)) as a, \
         closing(registru.conecteaza(lucru, doar_citire=True)) as b:
        a.execute("BEGIN")
        b.execute("BEGIN")
        amprenta = schema(a)
        if schema(b) != amprenta or registru.versiune_baza(a) != registru.VERSIUNE:
            raise registru.Eroare("Schema copiei diferă de schema de la pornire sau cere migrare.")
        schimbari, conditii, revizii = {}, {}, {}
        for tabel in CHEI:
            vechi, noi = randuri(a, tabel), randuri(b, tabel)
            for k in sorted(vechi.keys() | noi.keys()):
                inainte, dupa = vechi.get(k), noi.get(k)
                if inainte == dupa:
                    continue
                regula_schimbarii(tabel, inainte, dupa)
                schimbari.setdefault(tabel, []).append([inainte, dupa])
                if tabel == "explicatii" and dupa is not None:
                    item = rand_in_baza(a, "itemi", k)
                    revizii[k[0]] = item["revizie"] if item else None
                # Un item corectat sau înlocuit poate schimba eligibilitatea progresului.
                if tabel == "itemi" and inainte and any(
                    inainte[c] != dupa[c] for c in ("revizie", "stare", "inlocuit_de", "rang", "familie")
                ):
                    item = k[0]
                    conditii[item] = progres_item(a, item)
        return {"format": 1, "id": id_import, "schema": amprenta, "tabele": schimbari,
                "progres": conditii, "revizii_explicatii": revizii}


def amprenta_rand(rand):
    brut = json.dumps(rand, sort_keys=True, ensure_ascii=False).encode()
    return hashlib.sha256(brut).hexdigest()


def progres_item(con, item):
    incercari = {r["id"]: amprenta_rand(dict(r)) for r in con.execute(
        "SELECT * FROM incercari WHERE item = ? ORDER BY id", (item,))}
    return {"incercari": incercari, "stare": amprenta_rand(rand_in_baza(con, "stari", (item,)))}


def verifica_sau_opreste(con):
    # Același validator pe care îl rulează comanda registru.py verifica, pe datele încă necomise.
    erori = registru.verifica_tot(con)
    if erori:
        raise registru.Eroare("Verificarea registrului a refuzat importul:\n  " + "\n  ".join(erori))


def aplica_rand(con, tabel, inainte, dupa):
    tinta = identificator(tabel)
    conditie = " AND ".join(f"{identificator(c)} IS ?" for c in CHEI[tabel])
    if dupa is None:
        con.execute(f"DELETE FROM {tinta} WHERE {conditie}", cheie(tabel, inainte))
    elif inainte is None:
        campuri = [c for c in dupa if tabel != "modificari" or c != "nr"]
        nume = ", ".join(map(identificator, campuri))
        locuri = ", ".join("?" for _ in campuri)
        con.execute(f"INSERT INTO {tinta} ({nume}) VALUES ({locuri})", [dupa[c] for c in campuri])
    else:
        campuri = [c for c in dupa if dupa[c] != inainte[c]]
        nume = ", ".join(f"{identificator(c)} = ?" for c in campuri)
        con.execute(f"UPDATE {tinta} SET {nume} WHERE {conditie}",
                    [dupa[c] for c in campuri] + list(cheie(tabel, inainte)))


def aplica_sqlite(con, doc):
    if schema(con) != doc["schema"]:
        raise registru.Eroare("Conflict: schema bazei s-a schimbat după instantaneu.")
    conflicte = []
    randuri_de_scris = []
    for tabel, schimbari in doc["tabele"].items():
        campuri = set(coloane(con, tabel))
        vazute = set()
        for inainte, dupa in schimbari:
            if inainte == dupa or any(set(r) != campuri for r in (inainte, dupa) if r is not None):
                raise registru.Eroare(f"Diferență nevalidă în {tabel}.")
            regula_schimbarii(tabel, inainte, dupa)
            k = cheie(tabel, inainte or dupa)
            if k in vazute or None in k or (dupa is not None and cheie(tabel, dupa) != k):
                raise registru.Eroare(f"Diferență cu cheie nevalidă: {eticheta(tabel, k)}")
            vazute.add(k)
            if tabel != "modificari" and rand_in_baza(con, tabel, k) != inainte:
                conflicte.append(eticheta(tabel, k))
            if tabel == "itemi" and dupa is not None:
                numar = (dupa["familie"], dupa["nr_familie"])
                ocupat = con.execute("SELECT id FROM itemi WHERE familie = ? AND nr_familie = ?", numar).fetchone()
                if ocupat and ocupat[0] != k[0]:
                    conflicte.extend((eticheta(tabel, k), eticheta(tabel, ocupat)))
            randuri_de_scris.append((tabel, inainte, dupa))
    for item, revizie in doc["revizii_explicatii"].items():
        rand = rand_in_baza(con, "itemi", (item,))
        if (rand["revizie"] if rand else None) != revizie:
            conflicte.append(eticheta("itemi", (item,)))
    for item, progres in doc["progres"].items():
        acum = progres_item(con, item)
        anterior = progres["incercari"]
        curent = acum["incercari"]
        conflicte += [eticheta("incercari", (i,)) for i in sorted(anterior.keys() | curent.keys())
                      if anterior.get(i) != curent.get(i)]
        if acum["stare"] != progres["stare"]:
            conflicte.append(eticheta("stari", (item,)))
    if conflicte:
        raise registru.Eroare("Conflict cu baza Cognito: " + ", ".join(dict.fromkeys(conflicte)))
    con.execute("PRAGMA defer_foreign_keys=ON")
    for tabel, inainte, dupa in randuri_de_scris:
        if dupa is None:
            aplica_rand(con, tabel, inainte, dupa)
    for tabel, inainte, dupa in randuri_de_scris:
        if dupa is not None:
            aplica_rand(con, tabel, inainte, dupa)
    verifica_sau_opreste(con)


def confirma(con, bon, amprenta):
    con.execute("INSERT INTO meta (cheie, valoare) VALUES (?, ?)", (bon, amprenta))
    con.execute("COMMIT")


def verifica_bon(con, bon, amprenta):
    deja = rand_in_baza(con, "meta", (bon,))
    if deja is not None and deja["valoare"] != amprenta:
        raise registru.Eroare(f"Altă diferență a fost deja importată cu identificatorul {bon.split(':')[1]}.")
    return deja is not None


def importa(dosar, cale):
    brut = cale.read_bytes()
    doc = json.loads(brut)
    if doc["format"] not in (1, 2) or not ID_IMPORT.fullmatch(doc["id"]):
        raise registru.Eroare("Formatul sau identificatorul diferenței nu este valid.")
    bon = "import_copie:" + doc["id"]
    amprenta = hashlib.sha256(brut).hexdigest()
    if doc["format"] == 2:
        return importa_fisiere(dosar.resolve(), doc, bon, amprenta)
    with closing(registru.deschide(dosar)) as con:
        con.execute("BEGIN IMMEDIATE")
        if any((dosar / "Sistem" / ".copii").glob("import-copie-*/in_curs")):
            raise registru.Eroare("Există un import întrerupt. Rulează întâi importa.py --recupereaza.")
        if verifica_bon(con, bon, amprenta):
            return False
        aplica_sqlite(con, doc)
        confirma(con, bon, amprenta)
        return True


def selecteaza(nume):
    import import_json_copie as fisiere

    if not nume or len(nume) != len(set(nume)) or set(nume) - {*fisiere.NUME, registru.NUME_BAZA}:
        raise registru.Eroare("Declară o singură dată fiecare fișier din Sistem/ care intră în copie.")
    return nume


def opreste_daca_pendinte(sistem):
    import importa as productie

    if productie.pendinte(sistem):
        raise registru.Eroare("Există un import întrerupt. Rulează întâi importa.py --recupereaza.")


def instantaneu(dosar, baza, lucru, nume):
    import import_json_copie as fisiere
    import importa as productie

    nume = selecteaza(nume)
    sistem = dosar / "Sistem"
    baza.mkdir(mode=0o700)
    # Aceeași ordine ca la import: Sistem/, SQLite, lexicul Tyto.
    with productie.lacat(sistem), ExitStack() as cititor:
        cale_db = fisiere.regulat(sistem / registru.NUME_BAZA)
        shm = cale_db.with_name(cale_db.name + "-shm")
        if shm.exists() and not os.access(shm, os.W_OK):
            raise PermissionError(f"Lipsește dreptul de scriere pentru lacătul SQLite: {shm}")
        with closing(registru.deschide(dosar)) as con:
            con.execute("BEGIN IMMEDIATE")
            opreste_daca_pendinte(sistem)
            # Cititorul rămâne deschis cât se închide conexiunea de lacăt,
            # ca aceasta să nu facă un checkpoint.
            src = cititor.enter_context(sursa_backup(cale_db))
            lacat = fisiere.tyto.lacat_lexic(dosar, reinnoieste=True) if fisiere.LEXIC in nume else nullcontext()
            with lacat:
                for n in nume:
                    sursa = fisiere.regulat(sistem / n)
                    if n == registru.NUME_BAZA:
                        publica_backup(src, sursa, baza / n)
                    else:
                        productie.scrie_atomic(baza / n, sursa.read_bytes())
            con.execute("ROLLBACK")
    for n in nume:
        if n == registru.NUME_BAZA:
            copiaza(baza / n, lucru / n)
        else:
            productie.scrie_atomic(lucru / n, (baza / n).read_bytes())


def diferente_fisiere(baza, lucru, id_import, nume):
    import import_json_copie as fisiere

    nume = selecteaza(nume)
    db = registru.NUME_BAZA
    nedeclarate = [n for n in (db, *fisiere.NUME) if n not in nume and (lucru / n).exists()]
    if nedeclarate:
        raise registru.Eroare("Au apărut fișiere de date nedeclarate: " + ", ".join(nedeclarate))
    sqlite = None
    if db in nume:
        for sufix in ("-wal", "-shm"):
            if (lucru / (db + sufix)).is_symlink():
                raise registru.Eroare(f"Fișierul SQLite {db + sufix} a fost înlocuit cu o legătură.")
        sqlite = diferente(baza / db, fisiere.regulat(lucru / db), id_import)
    delta = {}
    for n in nume:
        if n != db:
            schimbari = fisiere.diferente(n, fisiere.citeste(baza / n), fisiere.citeste(lucru / n))
            if schimbari:
                delta[n] = schimbari
    return {"format": 2, "id": id_import, "sqlite": sqlite, "fisiere": delta}


def importa_fisiere(dosar, doc, bon, amprenta):
    import import_json_copie as fisiere
    import importa as productie

    schimbari = doc["fisiere"]
    if not isinstance(schimbari, dict) or schimbari.keys() - set(fisiere.NUME):
        raise registru.Eroare("Diferența numește fișiere neacceptate.")
    sistem = dosar / "Sistem"
    with productie.lacat(sistem), closing(registru.deschide(dosar)) as con:
        con.execute("PRAGMA synchronous=FULL")
        con.execute("BEGIN IMMEDIATE")
        arhiva = sistem / ".copii"
        copie = arhiva / f"import-copie-{doc['id']}"
        jurnal = copie / productie.PENDINTA
        for pending in productie.pendinte(sistem):
            if pending != jurnal:
                opreste_daca_pendinte(sistem)
            if productie.citeste(pending)["amprenta"] != amprenta:
                raise registru.Eroare("Altă diferență a fost deja pregătită cu același identificator.")
            productie.rezolva(con, sistem, pending)
        if verifica_bon(con, bon, amprenta):
            return False

        propuse, anterioare, conflicte = {}, {}, []

        def pregateste(n):
            cale = fisiere.regulat(sistem / n)
            anterioare[n] = cale.read_bytes()
            propuse[n], gasite = fisiere.imbina(n, productie.citeste(cale), schimbari[n])
            conflicte.extend(gasite)

        for n in fisiere.NUME:
            if n in schimbari and n != fisiere.LEXIC:
                pregateste(n)
        if conflicte:
            raise registru.Eroare("Conflict cu datele Cognito: " + ", ".join(sorted(conflicte)))
        if doc["sqlite"] is not None:
            aplica_sqlite(con, doc["sqlite"])
        fisiere.verifica(dosar, con, propuse)
        if not schimbari:
            confirma(con, bon, amprenta)
            return True

        lacat = fisiere.tyto.lacat_lexic(dosar, reinnoieste=True) if fisiere.LEXIC in schimbari else nullcontext()
        with lacat:
            if fisiere.LEXIC in schimbari:
                pregateste(fisiere.LEXIC)
            if conflicte:
                raise registru.Eroare("Conflict cu datele Cognito: " + ", ".join(conflicte))
            # Verificările au trecut. Păstrăm imaginile pentru revenire și scriere repetabilă.
            arhiva.mkdir(mode=0o700, exist_ok=True)
            productie.sincronizeaza(sistem)
            copie.mkdir(mode=0o700, exist_ok=True)
            propuse_brut = {n: productie.codifica(v) for n, v in propuse.items()}
            for n, initial in anterioare.items():
                productie.scrie_atomic(copie / n, initial)
                productie.scrie_atomic(copie / f"{n}.nou", propuse_brut[n])
            productie.sincronizeaza(arhiva)
            # Intrările noi devin vizibile după confirmare. Dacă Tyto este pornit după
            # o cădere, nu poate răspunde la un termen care ar dispărea la recuperare.
            intrari_noi = any(
                inainte == (fisiere.amprenta(None) if n == fisiere.LEXIC else None)
                for n, delta in schimbari.items() for _, inainte, _ in delta
            )
            try:
                productie.scrie_atomic(jurnal, productie.codifica({"amprenta": amprenta, "fisiere": list(propuse)}))
                if not intrari_noi:
                    for n, brut in propuse_brut.items():
                        productie.scrie_atomic(sistem / n, brut)
                confirma(con, bon, amprenta)
            finally:
                if con.in_transaction:
                    con.execute("ROLLBACK")
                if jurnal.exists():
                    rezolva_fisiere(con, sistem, jurnal, lexic_blocat=True)
    return True


def rezolva_fisiere(con, sistem, jurnal, lexic_blocat=False):
    import import_json_copie as fisiere
    import importa as productie

    copie = jurnal.parent
    doc = productie.citeste(jurnal)
    nume = selecteaza(doc["fisiere"])
    id_import = copie.name.removeprefix("import-copie-")
    if not ID_IMPORT.fullmatch(id_import) or set(nume) - set(fisiere.NUME):
        raise registru.Eroare(f"Jurnal de import nevalid: {jurnal}.")
    confirmat = verifica_bon(con, "import_copie:" + id_import, doc["amprenta"])
    lacat = nullcontext()
    if fisiere.LEXIC in nume and not lexic_blocat:
        lacat = fisiere.tyto.lacat_lexic(sistem.parent, reinnoieste=True)
    with lacat:
        inlocuiri = {}
        for n in nume:
            tinta = sistem / n
            vechi = (copie / n).read_bytes()
            nou = (copie / f"{n}.nou").read_bytes()
            curent = tinta.read_bytes()
            dorit = nou if confirmat else vechi
            if curent not in (vechi, nou):
                if n != fisiere.LEXIC:
                    raise registru.Eroare(f"{n} a fost schimbat după întrerupere. Verifică jurnalul {copie}.")
                a = fisiere.intrari(n, json.loads(nou if confirmat else vechi))
                b = fisiere.intrari(n, json.loads(vechi if confirmat else nou))
                lex = json.loads(curent)
                acum = fisiere.intrari(n, lex)
                modificat = False
                for k in a.keys() | b.keys():
                    tinta_lex = fisiere.nume_lexic(a.get(k))
                    opus = fisiere.nume_lexic(b.get(k))
                    if tinta_lex == opus:
                        continue
                    eticheta = fisiere.nume_lexic(acum.get(k))
                    if eticheta not in (opus, tinta_lex):
                        raise registru.Eroare(f"Conflict de recuperare: {fisiere.eticheta(n, k)}.")
                    if eticheta != tinta_lex:
                        fisiere.schimba_nume(lex, k, tinta_lex)
                        modificat = True
                dorit = productie.codifica(lex) if modificat else curent
            if dorit != curent:
                inlocuiri[tinta] = dorit
        for tinta, continut in inlocuiri.items():
            productie.scrie_atomic(tinta, continut)
        jurnal.rename(copie / ("confirmat" if confirmat else "anulat"))
        productie.sincronizeaza(copie)
    return confirmat


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(dest="comanda", required=True)
    backup = cmd.add_parser("copiaza")
    backup.add_argument("sursa", type=Path)
    backup.add_argument("tinta", type=Path)
    delta = cmd.add_parser("diferente")
    delta.add_argument("baza", type=Path)
    delta.add_argument("lucru", type=Path)
    delta.add_argument("id_import")
    for nume_comanda in ("instantaneu", "diferente-fisiere"):
        mixt = cmd.add_parser(nume_comanda)
        if nume_comanda == "instantaneu":
            mixt.add_argument("dosar", type=Path)
        mixt.add_argument("baza", type=Path)
        mixt.add_argument("lucru", type=Path)
        if nume_comanda == "diferente-fisiere":
            mixt.add_argument("id_import")
        mixt.add_argument("fisiere", nargs="+")
    import_ = cmd.add_parser("importa")
    import_.add_argument("dosar", type=Path)
    import_.add_argument("diferenta", type=Path)
    a = parser.parse_args()
    try:
        if a.comanda == "copiaza":
            copiaza(a.sursa, a.tinta)
        elif a.comanda == "diferente":
            print(json.dumps(diferente(a.baza, a.lucru, a.id_import), ensure_ascii=False, indent=2, allow_nan=False))
        elif a.comanda == "instantaneu":
            instantaneu(a.dosar.resolve(), a.baza, a.lucru, a.fisiere)
        elif a.comanda == "diferente-fisiere":
            doc = diferente_fisiere(a.baza.resolve(), a.lucru.resolve(), a.id_import, a.fisiere)
            print(json.dumps(doc, ensure_ascii=False, indent=2, allow_nan=False))
        else:
            nou = importa(a.dosar, a.diferenta)
            print("OK: import verificat." if nou else "OK: diferența fusese importată și verificată.")
    except (OSError, sqlite3.Error, registru.Eroare, ValueError, KeyError, TypeError, AttributeError) as e:
        print(f"Import copie: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
