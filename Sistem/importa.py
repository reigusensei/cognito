#!/usr/bin/env python3
"""Importă un capitol în registru, dicționar și banca de date."""
import argparse
from collections import Counter
from contextlib import closing, contextmanager, redirect_stdout
from copy import deepcopy
from datetime import datetime
import fcntl
import io
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import sys
import tempfile
import time

import apis
import registru
import tyto


NUME_JSON = ("registru_apis.json", "date.json")
MARCA = "ultima_tranzactie_import"
PENDINTA = "in_curs"
Eroare = registru.Eroare
# Linterul redactării (sarcina 36): avertismente, nu erori. Pragurile sunt calibrate pe cele 442 de grile
# din 11.12.2026: nicio trimitere, nicio negație, 13 grile cu absolute doar la greșite, 38 cu corecte lungi.
TRIMITERE = re.compile(
    r"\b(?:cart(?:e|ea|ii)|manual(?:ul|ului)?|autor(?:ul|ului|ii|ilor)?|tabel(?:ul|ului|e|ele)?|"
    r"figur(?:a|ă|ii|ile)|fig\.|pagin(?:a|ă|ii|ile)|pp?\.\s*\d+|capitol(?:ul|ului)?|"
    r"(?:textul|pasajul|sursa) (?:de mai sus|citat|dat))(?!\w)", re.I)
NEGATIE = re.compile(
    r"\bcu excepția\b|\bniciuna\b|\bnu\s+(?:este|e|sunt|se|poate|pot|apare|apar|reprezintă|caracterizează|"
    r"corespunde|corespund|aparține|aparțin|explică|justifică|confirmă|include|conține|are|au)\b|"
    r"\b(?:sunt|este|e)\s+(?:false|falsă|fals|incorect[eă]?|greșit[eă]?|neadevărat[eă]?)\b|"
    r"\bafirmați\w*\s+(?:false|falsă|incorect\w*|greșit\w*)", re.I)
ABSOLUT = re.compile(r"\b(?:întotdeauna|totdeauna|niciodată|mereu|exclusiv|numai|doar|obligatoriu|invariabil|"
                     r"în toate cazurile|absolut|niciun|nicio|toți|toate)\b", re.I)
PRAG_ABSOLUTE = 2
RAPORT_LUNGIME = 1.5


def citeste(cale):
    def obiect(perechi):
        rezultat = {}
        for cheie, valoare in perechi:
            if cheie in rezultat:
                raise Eroare(f"{cale}: cheia JSON „{cheie}” apare de două ori.")
            rezultat[cheie] = valoare
        return rezultat

    return json.loads(cale.read_text(encoding="utf-8"), object_pairs_hook=obiect)


def codifica(valoare):
    return (json.dumps(valoare, ensure_ascii=False, indent=1) + "\n").encode()


def sincronizeaza(dosar):
    fd = os.open(dosar, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def scrie_atomic(cale, continut, mod=None):
    if cale.exists() and mod is None:
        mod = cale.stat().st_mode & 0o777
    fd, nume = tempfile.mkstemp(prefix=".importa-", dir=cale.parent)
    temporar = Path(nume)
    try:
        with os.fdopen(fd, "wb") as f:
            if mod is not None:
                os.fchmod(f.fileno(), mod)
            f.write(continut)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temporar, cale)
        sincronizeaza(cale.parent)
    finally:
        temporar.unlink(missing_ok=True)


@contextmanager
def lacat(sistem):
    # Nu schimbăm directorul și nu lăsăm un lacăt părăsit după oprirea procesului.
    # Același lacăt îl iau, pe scurt, și apis.py și tyto.py când scriu registrul sau banca: așteptăm puțin.
    fd = os.open(sistem, os.O_RDONLY)
    try:
        t0 = time.time()
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.time() - t0 > apis.LACAT_ASTEPTARE_S:
                    raise Eroare(f"{sistem} e ocupat de alt proces de peste {apis.LACAT_ASTEPTARE_S} secunde "
                                 "(alt import sau o scriere apis.py/tyto.py). Nu am scris nimic; reia.")
                time.sleep(0.05)
        yield
    finally:
        os.close(fd)


def pendinte(sistem):
    return sorted((sistem / ".copii").glob(f"import-*/{PENDINTA}"))


def rezolva(con, sistem, jurnal):
    copie = jurnal.parent
    if copie.name.startswith("import-copie-"):
        from import_copie import rezolva_fisiere
        return rezolva_fisiere(con, sistem, jurnal)
    rand = con.execute("SELECT valoare FROM meta WHERE cheie = ?", (MARCA,)).fetchone()
    confirmat = bool(rand and rand[0] == copie.name)
    inlocuiri = []
    for nume in NUME_JSON:
        tinta = sistem / nume
        anterior = (copie / nume).read_bytes()
        nou = (copie / f"{nume}.nou").read_bytes()
        curent = tinta.read_bytes()
        if curent not in (anterior, nou):
            raise Eroare(f"{tinta}: fișier schimbat după import. Verifică jurnalul {copie}.")
        dorit = nou if confirmat else anterior
        if dorit != curent:
            inlocuiri.append((tinta, dorit))
    for tinta, continut in inlocuiri:
        scrie_atomic(tinta, continut)
    jurnal.rename(copie / ("confirmat" if confirmat else "anulat"))
    sincronizeaza(copie)
    return confirmat


def recupereaza(dosar):
    sistem = dosar / "Sistem"
    with lacat(sistem), closing(registru.deschide(dosar)) as con:
        con.execute("BEGIN IMMEDIATE")
        for jurnal in pendinte(sistem):
            stare = "confirmat" if rezolva(con, sistem, jurnal) else "anulat"
            print(f"Import {stare} din {jurnal.parent}.")
        con.execute("ROLLBACK")


def copie_sqlite(dosar, cale):
    with closing(registru.deschide(dosar)) as src, closing(sqlite3.connect(cale)) as dst:
        src.backup(dst)
    with cale.open("rb") as f:
        os.fsync(f.fileno())


def continut_sqlite(dosar, copie):
    """Instantaneu pentru probă, fără să deschidem baza ori WAL-ul din dosarul verificat."""
    cale = registru.cale_baza(dosar)
    if not cale.is_file():
        raise Eroare(f"Baza {cale} lipsește. Rulează întâi registru.py init.")
    cai = (cale, cale.with_name(cale.name + "-wal"))
    for _ in range(3):
        try:
            date = {p.name: p.read_bytes() for p in cai if p.exists()}
            for nume, randuri in date.items():
                (copie / nume).write_bytes(randuri)
            if all(p.read_bytes() == date[p.name] if p.name in date else not p.exists() for p in cai):
                return
        except FileNotFoundError:
            pass
        for p in cai:
            (copie / p.name).unlink(missing_ok=True)
    raise Eroare("Baza se schimbă în timpul probei. Reia când este disponibilă.")


def verifica_baza(con):
    erori = registru.verifica_tot(con)
    integritate = [r[0] for r in con.execute("PRAGMA quick_check") if r[0] != "ok"]
    if erori or integritate:
        raise Eroare("\n".join(erori + integritate))


def verifica_in_copie(dosar, pregateste):
    with tempfile.TemporaryDirectory(prefix="cognito-importa-") as temporar:
        copie = Path(temporar) / "Sistem"
        copie.mkdir()
        continut_sqlite(dosar, copie)
        with closing(registru.deschide(copie.parent)) as con:
            con.execute("BEGIN IMMEDIATE")
            rezultat = pregateste(con, dosar, *(citeste(dosar / "Sistem" / n) for n in NUME_JSON))
            verifica_baza(con)
            return rezultat


def aplica(dosar, pregateste, proba=False):
    """Pregătește toate schimbările sub același lacăt. Confirmarea este marcată în SQLite."""
    sistem = dosar / "Sistem"
    with lacat(sistem):
        if pendinte(sistem):
            raise Eroare("Există un import întrerupt. Rulează întâi importa.py --recupereaza.")
        if proba:
            return verifica_in_copie(dosar, pregateste)
        # Validăm înainte să deschidem baza reală. Refacerea controalelor în
        # tranzacție asigură că rezultatul folosește starea blocată pentru scriere.
        mesaje = io.StringIO()
        try:
            with redirect_stdout(mesaje):
                verifica_in_copie(dosar, pregateste)
        except (Exception, SystemExit):
            print(mesaje.getvalue(), end="")
            raise
        initial = {n: (sistem / n).read_bytes() for n in NUME_JSON}
        with closing(registru.deschide(dosar)) as con:
            con.execute("BEGIN IMMEDIATE")
            jurnal = None
            try:
                reg, date, rezumat = pregateste(con, dosar, *(citeste(sistem / n) for n in NUME_JSON))
                verifica_baza(con)
                arhiva = sistem / ".copii"
                arhiva.mkdir(exist_ok=True)
                copie = arhiva / datetime.now().strftime("import-%Y-%m-%d_%H-%M-%S-%f")
                copie.mkdir(mode=0o700)
                copie_sqlite(dosar, copie / "cognito.db")
                for nume, valoare in zip(NUME_JSON, (reg, date)):
                    scrie_atomic(copie / nume, initial[nume])
                    scrie_atomic(copie / f"{nume}.nou", codifica(valoare))
                sincronizeaza(arhiva)
                if any((sistem / n).read_bytes() != initial[n] for n in NUME_JSON):
                    raise Eroare("Fișierele JSON au fost schimbate în timpul importului.")
                jurnal = copie / PENDINTA
                scrie_atomic(jurnal, b"")
                con.execute("INSERT OR REPLACE INTO meta (cheie,valoare) VALUES (?,?)", (MARCA, copie.name))
                for nume in NUME_JSON:
                    scrie_atomic(sistem / nume, (copie / f"{nume}.nou").read_bytes())
                con.execute("COMMIT")
            finally:
                if con.in_transaction:
                    con.execute("ROLLBACK")
                if jurnal is not None and jurnal.exists():
                    rezolva(con, sistem, jurnal)
            return rezumat


def obiect(valoare, unde, chei=None):
    if not isinstance(valoare, dict):
        raise Eroare(f"{unde} trebuie să fie un obiect.")
    if chei is not None and (diferenta := valoare.keys() - set(chei)):
        raise Eroare(f"{unde}: câmpuri necunoscute: {', '.join(sorted(diferenta))}.")
    return valoare


def randuri(d, cheie, *, obligatoriu=False):
    valori = d.get(cheie, [])
    if not isinstance(valori, list) or (obligatoriu and not valori):
        raise Eroare(f"„{cheie}” trebuie să fie o listă{' nevidă' if obligatoriu else ''}.")
    return [obiect(v, f"{cheie}[{i}]") for i, v in enumerate(valori, 1)]


def lista_text(o, cheie, unde):
    valori = o.get(cheie, [])
    if not isinstance(valori, list) or any(apis.gol(v) for v in valori):
        raise Eroare(f"{unde}: „{cheie}” trebuie să fie o listă de texte completate.")
    return valori


def citare(o, unde):
    sursa = registru.text_cerut(o, "sursa", unde)
    if not re.search(r"\b(?:pp?\.|pag\.|slide(?:-ul|-urile|uri)?)\s*\d+", sursa, re.IGNORECASE):
        raise Eroare(f"{unde}: „sursa” dă materialul și pagina tipărită sau slide-ul.")
    return sursa


def uneste_provenienta(vechi, nou):
    if nou.get("sursa"):
        parti = (vechi.get("sursa") or "").split("; ") + nou["sursa"].split("; ")
        vechi["sursa"] = "; ".join(dict.fromkeys(s for s in parti if s))
    if nou.get("surse"):
        vechi["surse"] = list(dict.fromkeys((vechi.get("surse") or []) + nou["surse"]))


def pregateste_apis(reg, materie, lot):
    obiect(lot, "lot", ("surse", "presupune", "elemente"))
    elemente = randuri(lot, "elemente")
    if not elemente:
        return "fără lot nou"
    surse = registru.text_cerut(lot, "surse", "Lotul Apis")
    presupune = lot.get("presupune", "")
    if not isinstance(presupune, str):
        raise Eroare("Lotul Apis: „presupune” trebuie să fie text.")
    fise, intrari, id_fise = [], [], set()
    for e in elemente:
        nume = registru.text_cerut(e, "element", "Elementul Apis")
        tip = registru.text_cerut(e, "tip", f"Apis {nume}")
        obiect(e, f"Apis {nume}", ("element", "tip", "sens", "sursa", "subtip", "lexic",
                                 "alt_sens", "completare", "fisa", *apis.CAMPURI_FISA, "sinonime"))
        for k in ("lexic", "alt_sens", "completare"):
            if k in e and type(e[k]) is not bool:
                raise Eroare(f"Apis {nume}: „{k}” trebuie să fie true sau false.")
        if e.get("completare") and e.get("alt_sens"):
            raise Eroare(f"Apis {nume}: alege un singur câmp dintre „completare” și „alt_sens”.")
        citare(e, f"Apis {nume}")
        intrare = {k: v for k, v in e.items() if k != "fisa"}
        fisa = e.get("fisa")
        if fisa is not None:
            campuri = (*apis.CAMPURI_FISA, "sinonime", "lexic")
            obiect(fisa, f"Fișa „{nume}”", campuri)
            if "lexic" in fisa and type(fisa["lexic"]) is not bool:
                raise Eroare(f"Fișa „{nume}”: „lexic” trebuie să fie true sau false.")
            for k in fisa.keys() & set(apis.CAMPURI_FISA):
                registru.text_cerut(fisa, k, f"Fișa „{nume}”")
            lista_text(fisa, "sinonime", f"Fișa „{nume}”")
        if tip != "capcana":
            i = apis.cheie_element(nume, tip)
            if e.get("alt_sens") and any(x["id"] == i for x in reg["elemente"]):
                i += f"#{apis.slug(materie)}"
            id_fise.add(i)
            if fisa is not None:
                fise.append({**fisa, "id": i})
        intrari.append(intrare)
    detalii = apis.lot_nou(reg, materie, surse, presupune)
    apis.adauga_elemente(reg, {"materie": detalii["materie"], "elemente": intrari})
    if fise:
        apis.completeaza_fise(reg, {"materie": detalii["materie"], "fise": fise})
    erori = [f"Apis „{e['element']}”: fișă incompletă ({', '.join(apis.fisa_lipsa(e))})."
             for e in reg["elemente"] if e["id"] in id_fise and apis.fisa_lipsa(e)]
    if erori:
        raise Eroare("\n".join(erori))
    apis.ordoneaza_registru(reg)
    return f"lotul {detalii['nr']} (intrări Apis {len(elemente)})"


def pregateste_date(dosar, reg, date, materie, continut):
    obiect(continut, "date", ("module", "casete", "itemi", "proveniente", "surse"))
    itemi = randuri(continut, "itemi")
    proveniente = randuri(continut, "proveniente")
    module = obiect(continut.get("module", {}), "date.module")
    casete = obiect(continut.get("casete", {}), "date.casete")
    surse = lista_text(continut, "surse", "Date")
    banci = date["banci"]
    banca = next((b for b in banci if tyto.norm(b["materie"]) == tyto.norm(materie)), None)
    if not (itemi or proveniente or module or casete or surse):
        return "0 date noi"
    if banca is None:
        banca = {"materie": materie, "nume": tyto.nume_banca(materie), "module": {}, "itemi": []}
        banci.append(banca)
    vechi = {x["id"]: x for b in banci for x in b["itemi"]}
    din_banca = {x["id"]: x for x in banca["itemi"]}
    materie_de = {x["id"]: b["materie"] for b in banci for x in b["itemi"]}
    module_banca = banca["module"]
    for k in module:
        titlu = registru.text_cerut(module, k, "Module")
        if k in module_banca and module_banca[k] != titlu:
            raise Eroare(f"Modulul {k} există cu titlul „{module_banca[k]}”.")
        module_banca[k] = titlu
    for k in casete:
        text = registru.text_cerut(casete, k, "Casete")
        if k not in module_banca:
            raise Eroare(f"Caseta {k}: modul inexistent.")
        casete_banca = banca.setdefault("casete", {})
        anterior = casete_banca.get(k, "")
        if f"\n\n{text}\n\n" not in f"\n\n{anterior}\n\n":   # o casetă trimisă din nou nu se lipește a doua oară
            casete_banca[k] = anterior + "\n\n" + text if anterior else text
    ids_noi = set()
    for x in itemi:
        i = registru.text_cerut(x, "id", "Dată")
        registru.text_cerut(x, "modul", f"Data {i}")
        if i in vechi or i in ids_noi:
            raise Eroare(f"Data {i}: ID-ul există deja.")
        ids_noi.add(i)
        if "ref" in x:
            registru.text_cerut(x, "ref", f"Data {i}")
            obiect(x, f"Data {i}", ("id", "modul", "ref"))
            continue
        for k in ("tip", "intrebare", "raspuns", "leg", "context"):
            registru.text_cerut(x, k, f"Data {i}")
        citare(x, f"Data {i}")
        for k in ("variante", "accepta", "surse"):
            lista_text(x, k, f"Data {i}")
    folosite = module.keys() | casete.keys() | {x["modul"] for x in itemi}
    d = {"materie": banca["materie"], "nume": banca["nume"], "module": {k: module_banca[k] for k in folosite if k in module_banca},
         "itemi": itemi, "surse": surse}
    erori, avert = tyto.verifica_banca(d) if itemi else ([], [])
    erori += tyto._legaturi_banca(dosar, d, registru=reg["elemente"])
    if folosite:
        erori += tyto._module_in_harta(dosar, d)
    if erori:
        raise Eroare("\n".join(erori))
    avert += tyto._definitii_in_banca(dosar, d, registru=reg["elemente"])
    existente = [x for x in vechi.values() if not x.get("ref")]
    noi, _, conflicte, posibile = tyto.uneste_itemii_bancii(d, existente, materie_de, capitol=True)
    if conflicte:
        raise Eroare("\n".join(f"Aceeași întrebare, alt răspuns: {c}." for c in conflicte))
    canonice = {x["id"] for x in existente}
    for x in noi:
        if x.get("ref") and x["ref"] not in canonice:
            raise Eroare(f"Data {x['id']}: „ref” trebuie să trimită direct la o dată existentă (cu răspuns).")
    for x in proveniente:
        obiect(x, "proveniență", ("id", "sursa", "surse"))
        i = registru.text_cerut(x, "id", "Proveniență")
        if i not in din_banca or din_banca[i].get("ref"):
            raise Eroare(f"Proveniență {i}: dă ID-ul unei date canonice din banca materiei.")
        citare(x, f"Proveniență {i}")
        lista_text(x, "surse", f"Proveniență {i}")
        uneste_provenienta(din_banca[i], x)
    if surse:
        banca["surse"] = list(dict.fromkeys((banca.get("surse") or []) + surse))
    banca["itemi"].extend(noi)
    avert += [f"Posibil dublet: {p}" for p in posibile]
    for a in dict.fromkeys(avert[:6]):
        print(f"Avertisment: {a}")
    if len(avert) > 6:
        print(f"Alte avertismente despre date: {len(avert)-6}.")
    referinte = sum(bool(x.get("ref")) for x in noi)
    return f"date noi {len(noi)-referinte}, referințe {referinte}, proveniențe {len(proveniente)}"


def avertismente_grila(grila):
    """Indiciile de redactare ale unei grile: le citește modelul la retrimitere, nu opresc importul."""
    enunt = grila.get("enunt") if isinstance(grila.get("enunt"), str) else ""
    variante = [v for v in grila.get("variante") or [] if isinstance(v, dict) and isinstance(v.get("text"), str)]
    corecte = [v["text"] for v in variante if v.get("corecta") is True]
    gresite = [v["text"] for v in variante if v.get("corecta") is False]
    avert = []
    if m := TRIMITERE.search(enunt):
        avert.append(f"enunțul trimite la sursă („{m[0]}”); dă datele direct în enunț")
    # Doar propoziția care pune întrebarea: un „nu” din scenariu este o condiție, nu o negație a cerinței.
    intrebare = re.split(r"(?<=[.!])\s+", enunt.strip())[-1]
    if m := NEGATIE.search(intrebare):
        avert.append(f"enunțul e formulat prin negație („{m[0]}”); întreabă ce este corect")
    absolute = [l for l, v in zip(registru.LITERE, variante) if v.get("corecta") is False and ABSOLUT.search(v["text"])]
    if len(absolute) >= PRAG_ABSOLUTE and not any(ABSOLUT.search(t) for t in corecte):
        avert.append(f"cuvinte absolute doar în variantele greșite ({', '.join(absolute)}); "
                     "ele trădează cheia")
    if corecte and gresite:
        medie_c, medie_g = sum(map(len, corecte)) / len(corecte), sum(map(len, gresite)) / len(gresite)
        if medie_c > RAPORT_LUNGIME * medie_g:
            avert.append(f"variantele corecte sunt de {medie_c / medie_g:.1f} ori mai lungi decât cele greșite; "
                         "echilibrează lungimile")
    return avert


def linteaza_grile(itemi):
    avert = [f"grila {it.get('id', '?')}: {a}" for it in itemi for a in avertismente_grila(it)]
    for a in avert:
        print(f"Avertisment de redactare: {a}")
    return len(avert)


def cheie_distributie(con, itemi):
    grile = []
    sabloane = Counter()
    for i, it in enumerate(itemi, 1):
        id_ = it["id"]
        variante = con.execute("SELECT litera,text,corecta,justificare FROM variante WHERE item=? ORDER BY litera", (id_,)).fetchall()
        texte = [apis.norm(v["text"]) for v in variante]
        if len(set(texte)) != 5:
            raise Eroare(f"Grila {id_}: variantele trebuie să fie distincte.")
        if any(apis.gol(v["justificare"]) or apis.gol(v["text"]) for v in variante):
            raise Eroare(f"Grila {id_}: completează textul și justificarea fiecărei variante.")
        if any(re.match(r"^(?:toate|niciuna|nici una) (?:variantele|dintre variante|cele de mai sus|dintre cele de mai sus)", t) for t in texte):
            raise Eroare(f"Grila {id_}: fiecare variantă trebuie să poată fi judecată separat.")
        corecte = [v["litera"] for v in variante if v["corecta"]]
        sabloane[tuple(corecte)] += 1
        grile.append({"nr": i, "enunt": it["enunt"], "variante": dict(zip(registru.LITERE, texte)),
                      "corecte": corecte, "explicatii": {v["litera"]: v["justificare"] for v in variante}})
    # Tyto verifică și distribuția cheii la pragurile folosite pentru rundele de grile.
    erori, avert = tyto.verifica_cheie({"mod": "grile", "rang": "D", "materie": "Capitol", "grile": grile})
    if erori:
        raise Eroare("\n".join(erori))
    for a in avert:
        if not a.startswith("runda are "):
            print(f"Avertisment de distribuție: {a}")
    if len(grile) >= 5 and len(sabloane) == 1:
        raise Eroare("Distribuție: toate grilele repetă exact aceleași poziții corecte. Reordonează variantele.")
    numere = Counter(len(g["corecte"]) for g in grile)
    litere = Counter(l for g in grile for l in g["corecte"])
    n = ", ".join(f"{i}={numere[i]}" for i in range(1, 5))
    p = ", ".join(f"{l}={litere[l]}" for l in registru.LITERE)
    return f"Chei după numărul de corecte ({n}), după poziție ({p})"


def sectiuni_de_scris(con, sectiuni):
    """Secțiunile capitolului care lipsesc din registru. O carte intrată în registru cu cuprinsul ei (Bănescu 2015,
    sarcina 265) are deja capitolul și subcapitolele: producția le trimite cu același id, iar importul le păstrează
    pe cele din registru. Sursa, părintele și paginile trebuie să fie aceleași; un titlu diferit doar se semnalează."""
    noi = []
    for s in sectiuni:
        i = s.get("id")
        r = con.execute("SELECT sursa, parinte, titlu, pagina_de, pagina_la FROM sectiuni WHERE id = ?",
                        (i,)).fetchone() if isinstance(i, str) else None
        if r is None:
            noi.append(s)
            continue
        diferite = [k for k in ("sursa", "parinte", "pagina_de", "pagina_la") if s.get(k) != r[k]]
        if diferite:
            raise Eroare(f"Secțiunea {i} există în registru cu "
                         + ", ".join(f"{k} = {json.dumps(r[k], ensure_ascii=False)}" for k in diferite)
                         + "; trimite-o cu aceleași valori sau folosește alt id.")
        if s.get("titlu") != r["titlu"]:
            print(f"Avertisment: secțiunea {i} rămâne cu titlul din registru („{r['titlu']}”).")
    return noi


def pregateste_capitol(con, dosar, reg, date, d):
    obiect(d, "Capitol", ("materie", "surse", "sectiuni", "lot", "cerinte", "date", "grile", "profil", "texte"))
    materie = registru.text_cerut(d, "materie", "Capitol")
    existente = apis.potriveste_materie(reg, materie)
    if existente and apis.norm(materie) == apis.norm(existente):
        materie = existente
    sectiuni = randuri(d, "sectiuni", obligatoriu=True)
    cerinte = randuri(d, "cerinte", obligatoriu=True)
    itemi = randuri(d, "grile", obligatoriu=True)
    texte = randuri(d, "texte")
    profil = obiect(d.get("profil"), "profil")
    for it in itemi:
        obiect(it, f"Grila {it.get('id', '?')}", ("id", "tip", "rang", "cerinte", "familie",
                                               "nr_familie", "enunt", "variante", "pas_decisiv",
                                               "stare", "generat_de", "motiv"))
        if it.get("tip", "grila") != "grila":
            raise Eroare(f"Grila {it.get('id', '?')}: câmpul „tip”, dacă este dat, trebuie să fie „grila”.")
        if apis.gol(it.get("pas_decisiv")):
            raise Eroare(f"Grila {it.get('id', '?')}: lipsește „pas_decisiv”.")
        it["tip"] = "grila"
    mesaje = io.StringIO()
    try:
        with redirect_stdout(mesaje):
            lot = pregateste_apis(reg, materie, d.get("lot", {}))
    finally:
        for linie in mesaje.getvalue().splitlines():
            if linie.startswith(("avertisment:", "EROARE:")):
                print(linie)
    erori = apis.controale(reg["elemente"])
    if erori:
        raise Eroare("\n".join(erori))
    ids = {e["id"] for e in reg["elemente"]}
    for c in cerinte:
        if (el := c.get("element")) is not None and (not isinstance(el, str) or el not in ids):
            raise Eroare(f"Cerința {c.get('id', '?')}: elementul Apis „{el}” nu există.")
    for t in texte:
        if con.execute("SELECT 1 FROM texte WHERE sursa=? AND pagina=?", (t.get("sursa"), t.get("pagina"))).fetchone():
            raise Eroare(f"Textul {t.get('sursa')}, p. {t.get('pagina')} există deja în index.")
    if len({(t.get("sursa"), t.get("pagina")) for t in texte}) != len(texte):
        raise Eroare("Două texte din capitol au aceeași sursă și pagină.")
    registru.importa(con, {"surse": randuri(d, "surse"), "sectiuni": sectiuni_de_scris(con, sectiuni), "cerinte": cerinte,
                           "itemi": itemi, "profiluri": [profil], "texte": texte})
    p = profil["id"]
    for tabel, camp, lista in (("profil_cerinte", "cerinta", cerinte), ("profil_itemi", "item", itemi)):
        incluse = {r[0] for r in con.execute(f"SELECT {camp} FROM {tabel} WHERE profil=?", (p,))}
        if lipsa := {r["id"] for r in lista} - incluse:
            raise Eroare(f"Profilul {p} omite {len(lipsa)} înregistrări din capitol: {', '.join(sorted(lipsa)[:5])}.")
    distributie = cheie_distributie(con, itemi)
    redactare = linteaza_grile(itemi)
    banca = pregateste_date(dosar, reg, date, materie, d.get("date", {}))
    return reg, date, (f"Secțiuni {len(sectiuni)}, cerințe {len(cerinte)}, grile {len(itemi)}, "
                       f"texte {len(texte)}, profilul {p}; {lot}; {banca}.\n{distributie}."
                       + (f"\nAvertismente de redactare: {redactare}." if redactare else ""))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fisier", nargs="?", type=Path, help="fișierul JSON al capitolului")
    parser.add_argument("--dosar", type=Path, help="folderul Cognito")
    mod = parser.add_mutually_exclusive_group()
    mod.add_argument("--proba", action="store_true", help="validează fără să scrie în dosar")
    mod.add_argument("--recupereaza", action="store_true", help="închide o tranzacție întreruptă")
    args = parser.parse_args(argv)
    if args.recupereaza == bool(args.fisier):
        parser.error("Dă fie un fișier JSON, fie --recupereaza.")
    try:
        dosar = registru.dosar_cognito(args.dosar)
        if args.recupereaza:
            recupereaza(dosar)
        else:
            d = citeste(args.fisier.expanduser())
            # Validatorii Apis și registru primesc obiecte pe care le pot modifica în memorie.
            rezultat = aplica(dosar, lambda con, root, reg, date: pregateste_capitol(con, root, reg, date, deepcopy(d)),
                              args.proba)
            rezumat = rezultat[2] if args.proba else rezultat
            print(("Probă reușită. Nu am scris în dosar. " if args.proba else "Import aplicat. ") + rezumat)
    except (Eroare, OSError, sqlite3.Error, ValueError, TypeError, KeyError) as e:
        print(f"EROARE: {e}", file=sys.stderr)
        return 1
    except SystemExit as e:
        print(str(e), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
