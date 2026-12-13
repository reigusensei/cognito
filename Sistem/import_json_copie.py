"""Diferențe și verificări pentru fișierele JSON ale unei lucrări private."""

from collections import Counter, defaultdict
from copy import deepcopy
import hashlib
import json
from pathlib import Path

import apis
import importa
import tyto

Eroare = importa.Eroare
LEXIC = "lexic.json"
APIS = "registru_apis.json"
DATE = "date.json"
NUME = (APIS, DATE, LEXIC)


def amprenta(valoare):
    brut = json.dumps(valoare, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()
    return hashlib.sha256(brut).hexdigest()


def eticheta(nume, cheie):
    return f"{nume}[{' / '.join(cheie)}]"


def pe_cheie(lista, cheie, unde):
    if not isinstance(lista, list):
        raise Eroare(f"{unde}: aștept o listă.")
    rezultat = {}
    for rand in lista:
        k = cheie(importa.obiect(rand, unde))
        if not isinstance(k, str) or not k.strip() or k in rezultat:
            raise Eroare(f"{unde}: identificator lipsă sau repetat: {k!r}.")
        rezultat[k] = rand
    return rezultat


def intrari(nume, doc):
    importa.obiect(doc, nume)
    if nume == LEXIC:
        elemente = importa.obiect(doc.get("elemente", {}), f"{nume}.elemente")
        return {("elemente", k): importa.obiect(v, eticheta(nume, (k,))) for k, v in elemente.items()}
    if nume == APIS:
        elemente = pe_cheie(doc["elemente"], lambda e: e.get("id"), f"{nume}.elemente")
        loturi = importa.obiect(doc.get("loturi", {}), f"{nume}.loturi")
        rezultat = {("elemente", k): v for k, v in elemente.items()}
        rezultat.update({("loturi", k): importa.obiect(v, eticheta(nume, (k,))) for k, v in loturi.items()})
        rezultat[("antet",)] = {k: v for k, v in doc.items() if k not in ("elemente", "loturi")}
        return rezultat
    banci = pe_cheie(doc["banci"], lambda b: tyto.norm(b["materie"]), f"{nume}.banci")
    rezultat = {("antet",): {k: v for k, v in doc.items() if k != "banci"}}
    for k, banca in banci.items():
        rezultat[("banci", k)] = {c: v for c, v in banca.items() if c not in ("module", "casete", "itemi")}
        itemi = pe_cheie(banca["itemi"], lambda x: x.get("id"), eticheta(nume, (k, "itemi")))
        rezultat.update({("banci", k, "itemi", i): x for i, x in itemi.items()})
        for camp in ("module", "casete"):
            valori = importa.obiect(banca.get(camp, {}), eticheta(nume, (k, camp)))
            for i, x in valori.items():
                if not isinstance(x, str):
                    raise Eroare(f"{eticheta(nume, (k, camp, i))}: aștept text.")
                rezultat[("banci", k, camp, i)] = x
    return rezultat


def reface(nume, curent, randuri):
    if nume == APIS:
        doc = {**randuri[("antet",)], "elemente": [], "loturi": {}}
        for cheie, valoare in randuri.items():
            if cheie[0] == "elemente":
                doc["elemente"].append(valoare)
            elif cheie[0] == "loturi":
                doc["loturi"][cheie[1]] = valoare
        if not doc["loturi"] and "loturi" not in curent:
            del doc["loturi"]
        return doc
    banci = {k[1]: {**v, "module": {}, "itemi": []} for k, v in randuri.items() if len(k) == 2}
    vechi = {tyto.norm(b["materie"]): b for b in curent["banci"]}
    for k, banca in banci.items():
        if "casete" in vechi.get(k, {}):
            banca["casete"] = {}
    for cheie, valoare in randuri.items():
        if len(cheie) != 4:
            continue
        _, banca, camp, k = cheie
        if banca not in banci:
            raise Eroare(f"Conflict: {eticheta(nume, ('banci', banca))} mai are intrări ({camp} / {k}).")
        if camp == "itemi":
            banci[banca][camp].append(valoare)
        elif camp in ("casete", "module"):
            banci[banca].setdefault(camp, {})[k] = valoare
    return {**randuri[("antet",)], "banci": list(banci.values())}


def nume_lexic(rand):
    return (rand or {}).get("element")


def fara_nume(rand):
    return {k: v for k, v in (rand or {}).items() if k != "element"}


def schimba_nume(doc, cheie, nume):
    elemente = doc.setdefault("elemente", {})
    if nume is not None:
        if not isinstance(nume, str) or not nume.strip():
            raise Eroare(f"{eticheta(LEXIC, cheie)}: eticheta trebuie să fie text nevid.")
        elemente.setdefault(cheie[1], {})["element"] = nume
    elif cheie[1] in elemente:
        rand = elemente[cheie[1]]
        rand.pop("element", None)
        if not rand:
            del elemente[cheie[1]]


def refuza_reordonarea(nume, vechi, noi):
    comune = vechi.keys() & noi.keys()

    def ordine(randuri):
        liste = defaultdict(list)
        for k in randuri:
            if k not in comune:
                continue
            if (nume == APIS and k[0] == "elemente") or (
                    nume == DATE and (len(k) == 2 or len(k) == 4 and k[2] == "itemi")):
                liste[k[:-1]].append(k[-1])
        return liste

    ulterioare = ordine(noi)
    for cale, initiale in ordine(vechi).items():
        if initiale != ulterioare[cale]:
            raise Eroare(f"Reordonare refuzată: {eticheta(nume, cale)}. Păstrează ordinea intrărilor existente.")


def diferente(nume, baza, lucru):
    vechi, noi = intrari(nume, baza), intrari(nume, lucru)
    refuza_reordonarea(nume, vechi, noi)
    if nume == LEXIC and amprenta({k: v for k, v in baza.items() if k != "elemente"}) != amprenta(
            {k: v for k, v in lucru.items() if k != "elemente"}):
        raise Eroare(f"{LEXIC}: istoricul, loturile și runda sunt protejate.")
    delta = []
    for cheie in dict.fromkeys((*vechi, *noi)):
        a, b = vechi.get(cheie), noi.get(cheie)
        if amprenta(a) == amprenta(b):
            continue
        if nume == LEXIC:
            if amprenta(fara_nume(a)) != amprenta(fara_nume(b)) or nume_lexic(a) == nume_lexic(b):
                raise Eroare(f"Progres protejat: {eticheta(nume, cheie)}.")
            delta.append([cheie, amprenta(a), nume_lexic(b)])
        else:
            delta.append([cheie, a, b])
    return delta


def pozitii(element):
    return [rand for rand in (element, *element.get("aparitii", []))
            if rand.get("lot") and type(rand.get("ordine")) is int]


def aseaza_pozitii(doc, curent, chei_schimbate):
    vechi = {e["id"]: e for e in curent["elemente"]}
    ocupate, de_asezat = defaultdict(set), defaultdict(list)
    for i, element in enumerate(doc["elemente"]):
        id_ = element["id"]
        if ("elemente", id_) not in chei_schimbate:
            for rand in pozitii(element):
                ocupate[rand["lot"]].add(rand["ordine"])
            continue
        copie = doc["elemente"][i] = deepcopy(element)
        pastrate = Counter((rand["lot"], rand["ordine"]) for rand in pozitii(vechi.get(id_, {})))
        for rand in pozitii(copie):
            lot, ordine = rand["lot"], rand["ordine"]
            if pastrate[lot, ordine]:
                pastrate[lot, ordine] -= 1
                ocupate[lot].add(ordine)
            else:
                de_asezat[lot].append(rand)

    # Repoziționăm doar pozițiile noi care se suprapun, în ordinea propusă în lucrare.
    for lot, randuri in de_asezat.items():
        ultima = None
        for rand in sorted(randuri, key=lambda r: r["ordine"]):
            ordine = rand["ordine"]
            if ordine in ocupate[lot] or (ultima is not None and ordine <= ultima):
                ordine = rand["ordine"] = max(ocupate[lot]) + 1
            ocupate[lot].add(ordine)
            ultima = ordine


def imbina(nume, curent, delta):
    randuri = intrari(nume, curent)
    conflicte, vazute = [], set()
    for cale, inainte, dupa in delta:
        if not isinstance(cale, list) or not cale or any(not isinstance(k, str) or not k for k in cale):
            raise Eroare(f"Cheie nevalidă în diferența pentru {nume}.")
        cheie = tuple(cale)
        if cheie in vazute:
            raise Eroare(f"Cheie repetată: {eticheta(nume, cheie)}.")
        vazute.add(cheie)
        if dupa is None:
            raise Eroare(f"Rând protejat: {eticheta(nume, cheie)} nu poate fi șters.")
        valoare = randuri.get(cheie)
        if nume == LEXIC:
            if len(cheie) != 2 or cheie[0] != "elemente":
                raise Eroare(f"Intrare protejată: {eticheta(nume, cheie)}.")
            if amprenta(valoare) != inainte:
                conflicte.append(eticheta(nume, cheie))
            else:
                schimba_nume(curent, cheie, dupa)
        elif amprenta(valoare) != amprenta(inainte):
            conflicte.append(eticheta(nume, cheie))
        else:
            randuri[cheie] = dupa
    if conflicte or nume == LEXIC:
        return curent, conflicte
    doc = reface(nume, curent, randuri)
    if intrari(nume, doc) != randuri:
        raise Eroare(f"{nume}: diferența conține chei sau valori nevalide.")
    if nume == APIS:
        aseaza_pozitii(doc, curent, vazute)
        apis.ordoneaza_registru(doc)
    return doc, []


def verifica_intrebari(itemi, anterior, materii):
    """Refuză dublurile ori cheile divergente create prin reunirea predărilor."""
    vechi = {x["id"]: x for banca in anterior["banci"] for x in banca["itemi"]}
    canonice = {}
    for x in itemi:
        if not x.get("ref"):
            canonice.setdefault(tyto._nd(x["intrebare"]), []).append(x)
    erori = []
    for grup in canonice.values():
        if len(grup) < 2:
            continue
        for x in grup:
            campuri = ("intrebare", "raspuns", "accepta", "leg")
            if all(x.get(c) == vechi.get(x["id"], {}).get(c) for c in campuri):
                continue
            perechi = [{**y, "surse": list(y.get("surse") or [])} for y in grup if y is not x]
            noi, unite, conflicte, _ = tyto.uneste_itemii_bancii(
                {"itemi": [x], "materie": materii[x["id"]]}, perechi, materii)
            erori.extend(f"{DATE}[{x['id']}]: {c}" for c in conflicte)
            if unite:
                erori.append(f"{DATE}[{x['id']}]: dată dublată, folosește ref către {noi[0]['ref']}.")
    return erori


def verifica(dosar, con, propuse):
    erori = []
    if propuse.keys() & {APIS, DATE}:
        sistem = dosar / "Sistem"
        reg = propuse.get(APIS)
        if reg is None:
            reg = importa.citeste(sistem / APIS)
        elemente = reg["elemente"]
        ids = {e["id"] for e in elemente}
        if APIS in propuse:
            erori.extend(apis.controale(elemente))
            loturi = reg.get("loturi", {})
            for k, lot in loturi.items():
                if type(lot.get("nr")) is not int or lot["nr"] < 1 or apis.lot_id(lot["materie"], lot["nr"]) != k:
                    erori.append(f"{APIS}: lot nevalid {k}.")
            for e in elemente:
                referinte = [e.get("lot"), *(a.get("lot") for a in e.get("aparitii", []))]
                erori.extend(f"{APIS}: {e['id']} indică lotul lipsă {k}." for k in referinte if k and k not in loturi)
            erori.extend(f"cerința {r['id']} indică termenul lipsă {r['element']}." for r in con.execute(
                "SELECT id, element FROM cerinte WHERE element IS NOT NULL") if r["element"] not in ids)
        date = propuse.get(DATE)
        if date is None and (sistem / DATE).is_file():
            date = importa.citeste(sistem / DATE)
        if date is not None:
            itemi, materii = [], {}
            for banca in date["banci"]:
                itemi.extend(banca["itemi"])
                materii.update({x["id"]: banca["materie"] for x in banca["itemi"]})
                if DATE in propuse:
                    erori.extend(tyto.verifica_banca(banca)[0])
                    erori.extend(tyto._module_in_harta(dosar, banca))
                    erori.extend(f"{DATE}: caseta {k} din {banca['materie']} nu are modul." for k in
                                 banca.get("casete", {}).keys() - banca["module"].keys())
                erori.extend(tyto._legaturi_banca(dosar, banca, registru=elemente))
            erori.extend(tyto._refuri_banca_finala(itemi, materii))
            if DATE in propuse and not erori:
                erori.extend(verifica_intrebari(itemi, importa.citeste(sistem / DATE), materii))
    if erori:
        raise Eroare("Verificarea JSON a refuzat importul:\n  " + "\n  ".join(erori))


def regulat(cale):
    if not cale.is_file() or cale.resolve() != cale:
        raise Eroare(f"Fișierul lipsește sau trece printr-o legătură: {cale}.")
    return cale


def citeste(cale):
    return importa.citeste(regulat(Path(cale).absolute()))
