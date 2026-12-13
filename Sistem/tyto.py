#!/usr/bin/env python3
"""tyto.py — cheia rundelor Tyto, scrisă înainte să vezi întrebările.

Modelul nu are memorie ascunsă între mesaje: o cheie nescrisă nu mai există când
corectează. De aceea cheia se salvează într-un fișier înaintea rundei, iar la
grile scorul îl calculează scriptul.

Comenzi:
  format MOD                        șablonul JSON al cheii (grile, lexic, date, redactare, oracol)
  salveaza FIȘIER.json              verifică cheia și o pune în Sistem/chei/; nu afișează conținutul
  corecteaza CHEIE "RĂSPUNSURI"     doar la grile: scorul (tot sau nimic) și grilele greșite
  arata CHEIE                       afișează cheia (doar după ce am răspuns)
  contest CHEIE NR LITERE --motiv "…"   schimbă cheia unei grile, păstrează schimbarea, recalculează
  rezultat CHEIE "1 da, 2 nu, …"    doar la lexic: înregistrează evaluarea și mută termenii pe trepte
                                    (--inlocuieste: refaci evaluarea aceleiași chei, după contest)
  alege --mod piese|definitii [random] [--materie M] [--lot N] [--clasa C] [-n 10]
                                    lexic: itemii rundei următoare, din registrul Apis, cu treapta lor
                                    (la piese: părțile și formele lungi ale abrevierilor; la definiții: termenii
                                    ale căror piese sunt stăpânite)
  progres --mod piese|definitii [random] [--materie M] [--lot N] [--clasa C] [--de-la AAAA-LL-ZZ]
                                    lexic: stăpânite, trepte, nevăzute, blocate, scorul și greșelile la treapta 3

Lexicul: elementele vin din registrul Apis (Sistem/registru_apis.json, dicționarul comun); treptele stau în
Sistem/lexic.json, separat pe moduri: la piese, id-ul părții sau „fl:” + id-ul abrevierii; la definiții, id-ul.
  lista                             cheile salvate, cele mai noi primele
  banca verifica|adauga FIȘIER.json [--inlocuieste "MODULE"]
                                    banca de date comună (Sistem/date.json): verifică modulele noi ale unei materii
                                    (fiecare item legat de registru prin „leg”; dublurile se caută în toată banca)
                                    și le adaugă; --inlocuieste: modulele refăcute
  casete "MATERIE"                  textul casetelor păstrate în bancă, pe module, ca markdown (pentru „Date de examen.pdf”)

CHEIE = calea fișierului, numele lui din Sistem/chei/ sau „ultima”.
Opțiune comună: --dosar CALE   folderul Cognito (implicit: se caută singur).
Doar biblioteca standard; Python 3.8+.
"""

import argparse
import contextlib
import datetime as _dt
import json
import os
import random
import re
import socket
import sys
import threading
import time
import unicodedata
from pathlib import Path

NUME_HARTA = "Harta_cunoasterii.md"
LITERE = ["A", "B", "C", "D", "E"]
RANG_RE = re.compile(r"^(D|C|B|A|S|SS)!?$")
TIPURI_LEXIC = ["sens-termen", "termen-sens"]
TIPURI_DATE = ["valoare", "nume", "lista", "ordine", "formula"]
GRUP_DATE = {"cifre": ("valoare", "formula"), "nume": ("nume",), "liste": ("lista", "ordine")}
TIPURI_REDACTARE = ["cauzalitate", "comparatie", "aplicare"]
SURSE_VERIGA = ["material", "liceu", "harta", "enunt"]
TREPTE = (1, 2, 3)
TIP_TREAPTA = {1: "termen-sens", 2: "sens-termen", 3: "sens-termen"}

SABLOANE = {
    "grile": {
        "mod": "grile", "rang": "B", "materie": "Microbiologie", "intindere": "modulele 11–19 (opțional)",
        "grile": [{
            "nr": 1,
            "enunt": "…",
            "variante": {"A": "…", "B": "…", "C": "…", "D": "…", "E": "…"},
            "corecte": ["A", "C"],
            "explicatii": {"A": "de ce e adevărată", "B": "de ce e falsă: tipul capcanei",
                           "C": "…", "D": "…", "E": "…"},
            "incredere": "ridicată"
        }]
    },
    "lexic": {
        "mod": "lexic", "mod_lexic": "definitii (sau „piese”)", "rang": "C", "materie": "Farmacologie",
        "intindere": "materia, „lotul 2”, o clasă, „random” sau „extras din material”", "runda": 1, "reluare": False,
        "itemi": [
            {"nr": 1, "tip": "termen-sens", "treapta": 1, "id": "t:… (cheia din `tyto.py alege`)", "termen": "…", "enunt": "termenul",
             "variante": ["glosa (la piese: sensul sau forma lungă)", "…", "…", "…"], "raspuns": "identic cu una dintre variante"},
            {"nr": 2, "tip": "sens-termen", "treapta": 2, "id": "t:…", "termen": "…", "enunt": "definiția (la piese: sensul sau forma lungă)",
             "indiciu": "a _ r o c _ n _ r _ c", "raspuns": "termenul exact"},
            {"nr": 3, "tip": "sens-termen", "treapta": 3, "id": "fl:t:… (la piese, forma lungă a unei abrevieri)", "termen": "…",
             "enunt": "forma lungă", "raspuns": "abrevierea exactă"}
        ]
    },
    "date-banca": {
        "materie": "Genetică medicală",
        "sursa": "casetele [DATE DE EXAMEN] Corvus", "module": {"1": "Elementele facultative și tipurile morfologice"},
        "casete": {"1": "textul casetei modulului 1, exact ca în Casete.md al materiei"},
        "surse": ["carte LP", "caiet LP"],
        "itemi": [
            {"id": "genetica-1-01 (materia, modulul, numărul; unic în toată banca)", "modul": "1", "tip": "lista (sau valoare, nume, ordine, formula)",
             "sursa": "Banescu 2015, p. 34 (PDF 40) (fișierul și pagina; Nucleu §3)",
             "leg": "t:satelit (sat) (id-ul elementului din registru, `apis.py cauta`; o dată despre un grup se leagă de termenul care îl adună)",
             "intrebare": "Acrocentricii care au sateliți", "raspuns": "13, 14, 15, 21, 22",
             "variante": ["13, 14, 15, 21, 22, Y", "1, 9, 16, Y", "1, 3, 16, 19, 20"],
             "accepta": ["formele acceptate, opțional"], "nota": "diferența carte / literatură, opțional"}
        ]
    },
    "date": {
        "mod": "date", "tip_runda": "cifre (sau „nume”, „liste”)", "rang": "B", "materie": "Genetică medicală",
        "intindere": "ramura 1 (modulele 1–10), opțional", "runda": 1,
        "itemi": [
            {"nr": 1, "tip": "valoare (la cifre: valoare sau formula; la nume: nume; la liste: lista sau ordine)",
             "element": "Forma B a ADN: pasul elicei", "enunt": "întrebarea",
             "raspuns": "valoarea exactă, cu unitatea", "legatura": "doar dacă se deduce din alte date din material"},
            {"nr": 2, "tip": "lista", "element": "…", "enunt": "întrebarea, cu numărul elementelor (la liste)",
             "raspuns": "lista", "elemente": ["…", "…"]}
        ]
    },
    "redactare": {
        "mod": "redactare", "rang": "A", "materie": "Fiziologie", "intindere": "edemele",
        "probleme": [
            {"nr": 1, "tip": "cauzalitate", "enunt": "…", "verigi": ["…", "…"], "raspuns_model": "…"},
            {"nr": 2, "tip": "comparatie", "enunt": "…", "verigi": ["…"], "raspuns_model": "…"},
            {"nr": 3, "tip": "aplicare", "enunt": "…", "verigi": ["…"], "raspuns_model": "…"}
        ]
    },
    "oracol": {
        "mod": "oracol", "rang": "S", "materie": "Fiziologie", "intindere": "edemele",
        "enunt": "…",
        "solutie": [{"veriga": "…", "sursa": "material"}, {"veriga": "…", "sursa": "enunt"}],
        "alternative_valide": ["…"],
        "incredere": "medie"
    },
}


# ---------------------------------------------------------------- dosarul

def gaseste_dosar(explicit=None):
    dat = explicit or os.environ.get("COGNITO_DIR")
    if dat:   # folderul dat e singurul căutat: altfel o cale greșită ar duce tăcut la folderul real
        c = Path(dat).expanduser()
        if (c / "Harta" / NUME_HARTA).is_file():
            return c
        sys.exit(f"EROARE: nu găsesc Harta/{NUME_HARTA} în „{dat}” (dat cu {'--dosar' if explicit else 'COGNITO_DIR'}). "
                 "Nu caut în altă parte, ca să nu scriu în alt folder Cognito.")
    candidati = []
    candidati += [Path(__file__).resolve().parent.parent, Path(__file__).resolve().parent, Path.cwd()]
    acasa = Path.home()
    for baza in (acasa / "mnt", Path("/mnt"), acasa):
        if baza.is_dir():
            try:
                candidati += sorted(p for p in baza.iterdir() if p.is_dir())
            except OSError:
                pass
    proprii = Path(__file__).resolve().parent.parent
    if (proprii / "Sistem").is_dir() and not (proprii / "Harta" / NUME_HARTA).is_file():
        sys.exit(f"EROARE: scriptul e într-o copie a folderului Cognito ({proprii}) fără Harta/{NUME_HARTA}. "
                 "Nu caut în altă parte, ca să nu scriu în folderul real: dă folderul cu --dosar CALE.")
    for c in candidati:
        if (c / "Harta" / NUME_HARTA).is_file():
            return c
    for baza in (acasa / "mnt", Path("/mnt")):
        if not baza.is_dir():
            continue
        for radacina, dosare, fisiere in os.walk(baza):
            adancime = len(Path(radacina).relative_to(baza).parts)
            dosare[:] = [d for d in dosare if not d.startswith(".") and d != "Arhivă"]
            if adancime >= 3:
                dosare[:] = []
            if NUME_HARTA in fisiere and Path(radacina).name == "Harta":
                return Path(radacina).parent
    sys.exit("EROARE: nu găsesc folderul Cognito (cel cu Harta/Harta_cunoasterii.md). Dă-l cu --dosar CALE.")


def dosar_chei(dosar):
    d = dosar / "Sistem" / "chei"
    d.mkdir(parents=True, exist_ok=True)
    return d


def scrie_cheie(cale, d):
    """O cheie din Sistem/chei: copia celei vechi în chei/.copii, apoi scriere atomică (temporar unic, fsync)."""
    apis = _apis()
    apis.copie_de_siguranta(cale)   # o copie ratată oprește scrierea
    apis.scrie_atomic(cale, json.dumps(d, ensure_ascii=False, indent=2))


def gaseste_cheie(dosar, cheie):
    if cheie == "ultima":
        fisiere = sorted(dosar_chei(dosar).glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
        if not fisiere:
            sys.exit("EROARE: nu există nicio cheie salvată.")
        return fisiere[0]
    p = Path(cheie).expanduser()
    if p.is_file():
        return p
    q = dosar_chei(dosar) / cheie
    if q.is_file():
        return q
    if (q.with_suffix(".json")).is_file():
        return q.with_suffix(".json")
    sys.exit(f"EROARE: nu găsesc cheia „{cheie}”.")


def slug(text):
    t = unicodedata.normalize("NFD", text or "")
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = re.sub(r"[^A-Za-z0-9]+", "-", t).strip("-")
    return t[:40] or "material"


# ---------------------------------------------------------------- verificarea

def norm(text):
    t = unicodedata.normalize("NFD", str(text or "")).lower()
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", t).strip()


def gol(x):
    return not isinstance(x, str) or not x.strip() or x.strip() == "…"


def verifica_cheie(d):
    """Întoarce (erori, avertismente). Mesajele nu dezvăluie variantele corecte."""
    erori, avert = [], []
    if not isinstance(d, dict):
        return ["cheia trebuie să fie un obiect JSON"], []
    mod = d.get("mod")
    if mod not in SABLOANE:
        return [f"„mod” trebuie să fie unul dintre: {', '.join(SABLOANE)}"], []
    rang = str(d.get("rang", "")).upper()
    if not RANG_RE.match(rang):
        erori.append("„rang” trebuie să fie D, C, B, A, S sau SS, eventual cu „!”")
    elif mod == "lexic" and rang.rstrip("!") in ("S", "SS"):
        erori.append("la lexic rangurile sunt D, C, B, A")
    elif mod == "date" and rang.rstrip("!") not in ("D", "B"):
        erori.append("la date rangurile sunt D și B")
    if gol(d.get("materie")):
        erori.append("lipsește „materie”")

    if mod == "grile":
        grile = d.get("grile")
        if not isinstance(grile, list) or not grile:
            return erori + ["„grile” trebuie să fie o listă nevidă"], avert
        if len(grile) != 10:
            avert.append(f"runda are {len(grile)} grile, nu 10")
        numere = [g.get("nr") for g in grile if isinstance(g, dict)]
        if sorted(numere) != list(range(1, len(grile) + 1)):
            erori.append("grilele trebuie numerotate 1, 2, 3… fără goluri sau repetări")
        nr_corecte, frecventa = [], {l: 0 for l in LITERE}
        for g in grile:
            if not isinstance(g, dict):
                erori.append("fiecare grilă e un obiect")
                continue
            n = g.get("nr")
            if gol(g.get("enunt")):
                erori.append(f"grila {n}: lipsește enunțul")
            var = g.get("variante") or {}
            if sorted(var) != LITERE or any(gol(var.get(l)) for l in LITERE):
                erori.append(f"grila {n}: trebuie exact 5 variante, A–E, toate completate")
            cor = [str(x).upper() for x in (g.get("corecte") or [])]
            if len(set(cor)) != len(cor) or not set(cor) <= set(LITERE):
                erori.append(f"grila {n}: „corecte” conține litere invalide sau repetate")
            elif not (1 <= len(cor) <= 4):
                erori.append(f"grila {n}: numărul de variante corecte trebuie să fie între 1 și 4")
            else:
                nr_corecte.append(len(cor))
                for l in cor:
                    frecventa[l] += 1
            exp = g.get("explicatii") or {}
            lipsa = [l for l in LITERE if gol(exp.get(l))]
            if lipsa:
                erori.append(f"grila {n}: variante fără explicație: {len(lipsa)} (fiecare variantă are explicația ei)")
        if len(nr_corecte) >= 5 and len(set(nr_corecte)) == 1:
            avert.append("toate grilele au același număr de variante corecte; distribuția trebuie să fie aleatorie")
        if len(nr_corecte) >= 5 and max(frecventa.values()) >= 0.8 * len(nr_corecte):
            avert.append("o literă e corectă în aproape toate grilele; poziția variantelor corecte trebuie să fie aleatorie")

    elif mod == "lexic":
        itemi = d.get("itemi")
        if not isinstance(itemi, list) or not itemi:
            return erori + ["„itemi” trebuie să fie o listă nevidă"], avert
        if len(itemi) != 10 and not d.get("reluare"):
            avert.append(f"runda are {len(itemi)} itemi, nu 10")
        tipuri, pozitii, termeni = set(), [], []
        for it in itemi:
            n = it.get("nr") if isinstance(it, dict) else "?"
            if not isinstance(it, dict) or it.get("tip") not in TIPURI_LEXIC:
                erori.append(f"itemul {n}: „tip” e unul dintre {', '.join(TIPURI_LEXIC)}")
                continue
            tipuri.add(it["tip"])
            for camp in ("termen", "enunt", "raspuns"):
                if gol(it.get(camp)):
                    erori.append(f"itemul {n}: lipsește „{camp}”")
            tr = it.get("treapta")
            if tr not in TREPTE:
                erori.append(f"itemul {n}: „treapta” e 1 (cuvânt → sens, alegere), 2 (sens → cuvânt, cu indicii) sau 3 (sens → cuvânt, scris)")
            elif it["tip"] != TIP_TREAPTA[tr]:
                erori.append(f"itemul {n}: la treapta {tr}, „tip” e {TIP_TREAPTA[tr]}")
            elif tr == 2:
                if gol(it.get("indiciu")) or "_" not in it["indiciu"]:
                    erori.append(f"itemul {n}: la treapta 2, „indiciu” arată cuvântul cu litere lipsă („a _ r o c _ n _ r _ c”)")
            elif tr == 1:
                var = it.get("variante")
                if not isinstance(var, list) or len(var) != 4 or any(gol(v) for v in var):
                    erori.append(f"itemul {n}: la treapta {tr}, „variante” are exact 4 variante, toate completate")
                elif len({norm(v) for v in var}) != 4:
                    erori.append(f"itemul {n}: cele 4 variante trebuie să fie diferite")
                elif sum(1 for v in var if norm(v) == norm(it.get("raspuns", ""))) != 1:
                    erori.append(f"itemul {n}: la treapta {tr}, „raspuns” e identic cu exact una dintre variante")
                else:
                    pozitii.append([norm(v) for v in var].index(norm(it["raspuns"])))
            if not gol(it.get("termen")):
                termeni.append(norm(it["termen"]))
        if d.get("mod_lexic") not in MODURI_LEXIC:
            erori.append("„mod_lexic” e „piese” sau „definitii”: o rundă are un singur mod")
        if "reluare" in d and not isinstance(d["reluare"], bool):
            erori.append("„reluare” e true (runda cu itemii greșiți, reluați imediat) sau false")
        if len(pozitii) >= 3 and len(set(pozitii)) == 1:
            avert.append("la treapta 1, varianta corectă stă mereu pe aceeași poziție; poziția trebuie să fie aleatorie")
        if len(set(termeni)) != len(termeni):
            avert.append("același termen apare de două ori în rundă")

    elif mod == "date":
        itemi = d.get("itemi")
        if not isinstance(itemi, list) or not itemi:
            return erori + ["„itemi” trebuie să fie o listă nevidă"], avert
        if len(itemi) != 10:
            avert.append(f"runda are {len(itemi)} itemi, nu 10")
        grup = d.get("tip_runda")
        if grup not in GRUP_DATE:
            erori.append("„tip_runda” e „cifre”, „nume” sau „liste”: o rundă are un singur tip")
        for it in itemi:
            n = it.get("nr") if isinstance(it, dict) else "?"
            if not isinstance(it, dict) or it.get("tip") not in TIPURI_DATE:
                erori.append(f"itemul {n}: „tip” e unul dintre {', '.join(TIPURI_DATE)}")
                continue
            if grup in GRUP_DATE and it["tip"] not in GRUP_DATE[grup]:
                erori.append(f"itemul {n}: la o rundă „{grup}”, „tip” e {' sau '.join(GRUP_DATE[grup])}")
            for camp in ("element", "enunt", "raspuns"):
                if gol(it.get(camp)):
                    erori.append(f"itemul {n}: lipsește „{camp}”")
            if it["tip"] in ("lista", "ordine"):
                el = it.get("elemente")
                if not isinstance(el, list) or len(el) < 2 or any(gol(x) for x in el):
                    erori.append(f"itemul {n}: la „lista”, „elemente” are cel puțin 2 elemente, toate completate")
                elif str(len(el)) not in it.get("enunt", ""):
                    avert.append(f"itemul {n}: enunțul listei nu pare să spună câte elemente are ({len(el)})")

    elif mod == "redactare":
        prob = d.get("probleme")
        if not isinstance(prob, list) or len(prob) != 3:
            return erori + ["„probleme” are exact 3 probleme"], avert
        tipuri = [p.get("tip") for p in prob if isinstance(p, dict)]
        if sorted(t for t in tipuri if t) != sorted(TIPURI_REDACTARE):
            erori.append("cele trei probleme sunt de tipuri diferite: cauzalitate, comparatie, aplicare")
        for p in prob:
            n = p.get("nr") if isinstance(p, dict) else "?"
            if not isinstance(p, dict) or gol(p.get("enunt")) or gol(p.get("raspuns_model")):
                erori.append(f"problema {n}: lipsește enunțul sau răspunsul-model")
            elif not p.get("verigi") or not all(not gol(v) for v in p["verigi"]):
                erori.append(f"problema {n}: lipsesc verigile răspunsului-model")

    elif mod == "oracol":
        if gol(d.get("enunt")):
            erori.append("lipsește enunțul")
        sol = d.get("solutie")
        if not isinstance(sol, list) or not sol:
            erori.append("„solutie” e lanțul de verigi, o listă nevidă")
        else:
            for i, v in enumerate(sol, 1):
                if not isinstance(v, dict) or gol(v.get("veriga")):
                    erori.append(f"veriga {i}: lipsește textul")
                elif v.get("sursa") not in SURSE_VERIGA:
                    erori.append(f"veriga {i}: „sursa” e una dintre {', '.join(SURSE_VERIGA)} (regula anti-delir)")
    return erori, avert


# ---------------------------------------------------------------- grilele

def citeste_raspunsuri(text, n_grile):
    """„1 AC, 2 E, 3 BDE” → {1: {"A","C"}, 2: {"E"}, …}. Acceptă și „1.ac 2-e”, rânduri noi, „?”."""
    t = text.upper().replace("?", " ")
    rasp, erori = {}, []
    bucati = re.split(r"(\d+)", t)
    if bucati[0].strip(" ,;.\n\t"):
        erori.append(f"nu înțeleg „{bucati[0].strip()}” de la început")
    for i in range(1, len(bucati), 2):
        nr = int(bucati[i])
        litere = set()
        for tok in re.findall(r"[A-ZĂÂÎȘȚ]+|(?<![\w])-(?![\w])", bucati[i + 1]):
            if tok in ("-", "NIMIC"):
                continue
            if set(tok) <= set(LITERE):
                litere |= set(tok)
            else:
                erori.append(f"grila {nr}: nu înțeleg „{tok}”")
        if nr < 1 or nr > n_grile:
            erori.append(f"nu există grila {nr}")
        elif nr in rasp:
            erori.append(f"grila {nr} apare de două ori")
        else:
            rasp[nr] = litere
    return rasp, erori


def corecteaza(cheie, rasp):
    rez = []
    for g in cheie["grile"]:
        cor = set(x.upper() for x in g["corecte"])
        dat = rasp.get(g["nr"])
        rez.append(dict(nr=g["nr"], corecte=cor, date=dat, ok=(dat == cor)))
    return rez


def scor(rez):
    return sum(1 for r in rez if r["ok"])


def fmt(litere):
    return " ".join(sorted(litere)) if litere else "nimic"


def cmd_corecteaza(dosar, args):
    cale = gaseste_cheie(dosar, args.cheie)
    d = json.loads(cale.read_text(encoding="utf-8"))
    if d.get("mod") != "grile":
        sys.exit(f"EROARE: `corecteaza` e doar pentru grile; la {d.get('mod')} evaluezi tu, după `tyto.py arata`.")
    n = len(d["grile"])
    rasp, erori = citeste_raspunsuri(args.raspunsuri, n)
    if erori:
        for e in erori:
            print(f"EROARE: {e}")
        sys.exit("Răspunsurile nu se pot citi fără ambiguitate; cere-mi-le din nou.")
    rez = corecteaza(d, rasp)
    s = scor(rez)
    incercari = d.setdefault("incercari", [])
    incercari.append({"moment": _dt.datetime.now().isoformat(timespec="seconds"),
                      "raspunsuri": {str(k): sorted(v) for k, v in sorted(rasp.items())}, "scor": s})
    scrie_cheie(cale, d)

    print(f"Scor: {s}/{n}")
    if len(incercari) > 1:
        print(f"(încercarea {len(incercari)}; în hartă intră scorul primei încercări: {incercari[0]['scor']}/{n})")
    lipsa = [r["nr"] for r in rez if r["date"] is None]
    if lipsa:
        print(f"Fără răspuns (numărate greșite): {', '.join(map(str, lipsa))}")
    pe_nr = {g["nr"]: g for g in d["grile"]}
    for r in rez:
        if r["ok"]:
            continue
        g = pe_nr[r["nr"]]
        dat = r["date"] or set()
        print(f"\nGrila {r['nr']} — corect: {fmt(r['corecte'])}; ai bifat: {fmt(dat)}")
        for l in sorted(dat - r["corecte"]):
            print(f"  bifată greșit {l}: {g['explicatii'][l]}")
        for l in sorted(r["corecte"] - dat):
            print(f"  omisă {l}: {g['explicatii'][l]}")
        if str(g.get("incredere", "")).lower() in ("medie", "scăzută", "scazuta"):
            print(f"  (încrederea în cheie: {g['incredere']})")
    contestari = d.get("contestari") or []
    if contestari:
        print(f"\n(cheia a fost modificată prin contestare la grilele: {', '.join(str(c['nr']) for c in contestari)})")


def cmd_contest(dosar, args):
    cale = gaseste_cheie(dosar, args.cheie)
    d = json.loads(cale.read_text(encoding="utf-8"))
    if d.get("mod") != "grile":
        sys.exit("EROARE: `contest` schimbă cheia doar la grile; la celelalte moduri reevaluezi în chat.")
    g = next((g for g in d["grile"] if g["nr"] == args.nr), None)
    if g is None:
        sys.exit(f"EROARE: nu există grila {args.nr}.")
    noi = sorted(set(re.findall(r"[A-E]", args.litere.upper())))
    if not (1 <= len(noi) <= 4):
        sys.exit("EROARE: o grilă are între 1 și 4 variante corecte.")
    vechi = sorted(x.upper() for x in g["corecte"])
    if noi == vechi:
        sys.exit("Cheia e deja aceasta; nu am schimbat nimic.")
    g["corecte"] = noi
    d.setdefault("contestari", []).append({"moment": _dt.datetime.now().isoformat(timespec="seconds"),
                                           "nr": args.nr, "vechi": vechi, "nou": noi, "motiv": args.motiv})
    for inc in d.get("incercari", []):
        rasp = {int(k): set(v) for k, v in inc["raspunsuri"].items()}
        inc["scor"] = scor(corecteaza(d, rasp))
    scrie_cheie(cale, d)
    print(f"Grila {args.nr}: cheia schimbată din {fmt(vechi)} în {fmt(noi)}. Motiv păstrat în fișier.")
    if d.get("incercari"):
        n = len(d["grile"])
        print(f"Scor recalculat: {d['incercari'][0]['scor']}/{n}" +
              (f" (prima încercare); ultima: {d['incercari'][-1]['scor']}/{n}" if len(d["incercari"]) > 1 else ""))

# ---------------------------------------------------------------- lexicul: registrul Apis și harta lexicului

MODURI_LEXIC = ("piese", "definitii")
NUME_TREAPTA_MOD = {
    "piese": {1: "piesă → sens, alegere", 2: "sens → piesă, cu indicii", 3: "sens → piesă, scris"},
    "definitii": {1: "cuvânt → glosă, alegere", 2: "definiție → cuvânt, cu indicii", 3: "definiție → cuvânt, scris"},
}


def _apis():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import apis
    return apis


def citeste_reg(dosar):
    c = Path(dosar) / "Sistem" / "registru_apis.json"
    if not c.is_file():
        return {"elemente": [], "loturi": {}}
    return json.loads(c.read_text(encoding="utf-8"))


def citeste_registru(dosar):
    return citeste_reg(dosar)["elemente"]


def cale_lexic(dosar):
    d = Path(dosar) / "Sistem"
    d.mkdir(parents=True, exist_ok=True)
    return d / "lexic.json"


def citeste_lexic(dosar):
    c = cale_lexic(dosar)
    if c.is_file():
        lex = json.loads(c.read_text(encoding="utf-8"))
        lex.setdefault("elemente", {})
        lex.setdefault("istoric", [])
        return lex
    return {"elemente": {}, "istoric": []}


def scrie_lexic(dosar, lex):
    """Se cheamă doar sub `lacat_lexic`, după ce lexicul a fost citit tot sub el."""
    c = cale_lexic(dosar)
    apis = _apis()
    apis.copie_de_siguranta(c)   # o copie ratată oprește scrierea
    apis.scrie_atomic(c, json.dumps(lex, ensure_ascii=False, indent=1))   # temporar unic, cu fsync


# Lacătul comun cu aplicația Tyto (Aplicatia/fisiere.js), pe Sistem/lexic.json: `lexic.json.lock`, creat exclusiv,
# ținut pe toată citirea, schimbarea și scrierea. Conținutul spune cine îl ține ({pid, host, cine, moment}).
# Un lacăt e părăsit dacă procesul lui nu mai trăiește (pe același calculator) sau dacă e mai vechi de 30 de secunde;
# cel părăsit se scoate prin redenumire, ca doi care îl găsesc deodată să nu scoată unul lacătul nou al celuilalt.
LACAT_VECHI_S = 30
LACAT_ASTEPTARE_S = 10


def _traieste(pid):
    try:
        os.kill(pid, 0)
        return True
    except PermissionError:
        return True
    except OSError:
        return False


def _lacat_parasit(lacat):
    """Conținutul lacătului, dacă e părăsit; None dacă e încă ținut (sau a dispărut între timp)."""
    try:
        mtime = lacat.stat().st_mtime
        text = lacat.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None
    try:
        info = json.loads(text)
    except ValueError:
        info = {}
    pid = info.get("pid") if isinstance(info, dict) else None
    mort = isinstance(info, dict) and info.get("host") == socket.gethostname() and isinstance(pid, int) and not _traieste(pid)
    return text if mort or time.time() - mtime > LACAT_VECHI_S else None


def _scoate_lacat_parasit(lacat, text):
    mutat = lacat.with_name(f"{lacat.name}.parasit-{os.getpid()}-{random.randrange(1 << 30):x}")
    try:
        os.rename(lacat, mutat)
    except FileNotFoundError:
        return
    try:
        if mutat.read_text(encoding="utf-8") != text:   # altcineva pusese între timp un lacăt nou: îl pun la loc
            try:
                os.link(mutat, lacat)
            except OSError:
                pass
    except OSError:
        pass
    try:
        os.unlink(mutat)
    except OSError:
        pass


@contextlib.contextmanager
def lacat_lexic(dosar, *, reinnoieste=False):
    lacat = cale_lexic(dosar).with_name("lexic.json.lock")
    text = json.dumps({"pid": os.getpid(), "host": socket.gethostname(), "cine": "tyto.py",
                       "moment": _dt.datetime.now().isoformat(timespec="seconds")})
    t0 = time.time()
    while True:
        try:
            fd = os.open(lacat, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
        except FileExistsError:
            vechi = _lacat_parasit(lacat)
            if vechi is not None:
                _scoate_lacat_parasit(lacat, vechi)
                continue
            if time.time() - t0 > LACAT_ASTEPTARE_S:
                sys.exit(f"EROARE: Sistem/lexic.json e ocupat de alt proces (lacătul {lacat.name}) de peste "
                         f"{LACAT_ASTEPTARE_S} secunde. Nu am scris nimic; încearcă din nou.")
            time.sleep(0.04 + random.random() * 0.04)
            continue
        break
    oprire = threading.Event() if reinnoieste else None
    fir = None

    def reinnoire():
        while not oprire.wait(LACAT_VECHI_S / 4):
            try:
                os.utime(fd, None)
            except OSError:
                return

    try:
        os.write(fd, text.encode("utf-8"))
        if oprire is not None:
            # Importul mixt poate aștepta discul. Reînnoim doar inode-ul lacătului nostru.
            fir = threading.Thread(target=reinnoire, daemon=True)
            fir.start()
        yield
    finally:
        if fir is not None:
            oprire.set()
            fir.join()
        os.close(fd)
        try:
            if lacat.read_text(encoding="utf-8") == text:   # doar lacătul nostru
                os.unlink(lacat)
        except OSError:
            pass


def e_liber(d):
    return norm(d.get("intindere") or d.get("glosar") or "") == norm("extras din material")


def cheie_item(d, it):
    if e_liber(d):
        return "liber:" + slug(d["materie"]) + ":" + norm(it["termen"])
    return it.get("id")


def in_lexic(e):
    return e["tip"] != "capcana" and e.get("lexic") is not False and bool(e.get("glosa"))


def baza_nume(nume):
    return norm(re.sub(r"\s*[\(（].*?[\)）]", "", nume))


def _pare_sigla(x):
    """SNC, 5-HIAA, mGluR, GABA-T, bp: fără spații, cel mult 8 litere, cel mult 3 mici, cel puțin o majusculă (sau cel mult 3 litere)."""
    lit = [c for c in x if c.isalpha()]
    mici = sum(c.islower() for c in lit)
    return bool(lit) and not re.search(r"\s", x) and len(lit) <= 8 and mici <= 3 and (len(lit) - mici >= 1 or len(lit) <= 3)


def abreviere(e):
    """Abrevierea unui termen cu formă lungă: numele, dacă e o siglă (SNC, bp (pereche de baze)), altfel sigla din paranteză
    (GABA-transaminază (GABA-T), AMP ciclic (AMPc)) sau din nume (receptor AMPA)."""
    baza = re.sub(r"\s*\([^)]*\)", "", e["element"]).strip()
    if _pare_sigla(baza):
        return baza
    for grup in re.findall(r"\(([^)]*)\)", e["element"]):
        for x in re.split(r"[,;]", grup):
            if _pare_sigla(x.strip()):
                return x.strip()
    cuv = baza.split()
    return next((x for x in cuv if _pare_sigla(x) and any(c.isupper() for c in x)), None) or next((x for x in cuv if _pare_sigla(x)), baza)


def itemi_mod(reg, mod):
    """Itemii posibili ai unui mod: cheia din harta lexicului, elementul, întrebarea și răspunsul fiecărei trepte."""
    rez = []
    for e in reg:
        if e.get("lexic") is False or e["tip"] == "capcana":
            continue
        if mod == "piese":
            if e["tip"] == "parte" and e.get("glosa"):
                rez.append({"cheie": e["id"], "e": e, "termen": e["element"], "sens": e["glosa"]})
            elif e["tip"] in ("termen", "notiune") and e.get("forma_lunga"):
                rez.append({"cheie": "fl:" + e["id"], "e": e, "termen": abreviere(e), "sens": e["forma_lunga"]})
        elif e["tip"] in ("termen", "notiune") and e.get("glosa") and e.get("definitie"):
            rez.append({"cheie": e["id"], "e": e, "termen": e.get("nume_lexic") or e["element"],
                        "glosa": e["glosa"], "definitie": e["definitie"]})
    return rez


TOK_PARTE = re.compile(r"(?:^|[\s+])(-?[^\W\d_()]*(?:[()][^\W\d_()]*)*-(?![^\W\d_])|-[^\W\d_()]+(?:[()][^\W\d_()]*)*)")


def parti_termen(e, forme):
    """Părțile din registru folosite în descompunerea unui termen (id-urile lor)."""
    d = e.get("descompunere") or ""
    if "→" not in d:
        return set()
    ids = set()
    # „co- (con- „împreună”) + …” → con-; „di(a)- „prin”” → dia-; „-om „tumoră”” → -om (la fel ca aplicația)
    for tok in TOK_PARTE.findall(d.split("→")[0]):
        t = tok.lstrip("(").rstrip(")")
        for c in ([re.sub(r"[()]", "", t), re.sub(r"\([^)]*\)", "", t)] if "(" in t else [t]):
            parti = forme.get(norm(c))
            if parti:
                # o formă comună mai multor părți (omonime): întâi partea din materia termenului
                p = next((x for x in parti if x.get("materie") == e.get("materie")), parti[0])
                ids.add(p["id"])
                break
    return ids


def index_forme(reg):
    ap = _apis()
    f = {}
    for e in reg:
        if e["tip"] == "parte":
            for x in ap.forme_parte(e["element"]):
                f.setdefault(x, []).append(e)   # toate părțile cu forma; parti_termen alege după materie
    return f


def potriveste_materie(reg_tot, q):
    materii = sorted({v["materie"] for v in reg_tot.get("loturi", {}).values()} | {e["materie"] for e in reg_tot["elemente"]})
    exact = [m for m in materii if norm(m) == norm(q)]
    if exact:
        return exact[0]
    # potrivire parțială doar pe cuvinte întregi: „Biologie” prinde „Biologie celulară”, nu și „Microbiologie”
    vorbe = re.findall(r"\w+", norm(q))
    part = [m for m in materii if vorbe and all(re.search(rf"(?<!\w){re.escape(v)}(?!\w)", norm(m)) for v in vorbe)]
    if len(part) > 1:
        sys.exit(f"EROARE: „{q}” se potrivește cu mai multe materii: {', '.join(part)}")
    return part[0] if part else None


def in_materie(e, m):
    return e["materie"] == m or any(a.get("lot", "").rsplit("#", 1)[0] == m for a in e.get("aparitii", []))


def in_lot(e, lot):
    return e.get("lot") == lot or any(a.get("lot") == lot for a in e.get("aparitii", []))


def stapanit(st, k):
    x = st.get(k) or {}
    return bool(x.get("stapanit")) or bool(x.get("exclus"))


def intindere_din(args, reg_tot):
    """(eticheta, filtrul elementelor) din argumentele de întindere: random, --materie, --lot, --clasa."""
    if args.intindere and norm(args.intindere) == "random":
        return "tot registrul (random)", (lambda e: True), None, None
    materie = args.materie or args.intindere
    m = potriveste_materie(reg_tot, materie) if materie else None
    if materie and not m:
        sys.exit(f"EROARE: materia „{materie}” nu e în registrul Apis. Vezi `apis.py loturi`.")
    if args.lot is not None and not m:
        sys.exit("EROARE: --lot cere și materia (numărul lotului e pe materie).")
    if not m and not args.clasa:
        sys.exit("EROARE: dă întinderea: „random”, --materie „…” (cu --lot N, opțional) sau --clasa „…”.")
    lot = f"{m}#{args.lot}" if args.lot is not None else None
    if lot and lot not in reg_tot.get("loturi", {}):
        sys.exit(f"EROARE: materia „{m}” n-are lotul {args.lot}. Vezi `apis.py loturi`.")
    def f(e):
        if m and not in_materie(e, m):
            return False
        if lot and not in_lot(e, lot):
            return False
        if args.clasa and norm(args.clasa) not in norm(e.get("clasa") or ""):
            return False
        return True
    et = (m or "toate materiile") + (f", lotul {args.lot}" if lot else "") + (f", clasa „{args.clasa}”" if args.clasa else "")
    return et, f, lot, m


def stare_intindere(dosar, args, de_la):
    reg_tot = citeste_reg(dosar)
    reg = reg_tot["elemente"]
    eticheta, f, lot, m = intindere_din(args, reg_tot)
    lex = citeste_lexic(dosar)
    st = lex["elemente"]
    toate = itemi_mod(reg, args.mod)
    forme = index_forme(reg)
    in_int = {e["id"] for e in reg if f(e)}
    if args.mod == "piese":
        # piesele din întindere și părțile de care au nevoie termenii ei, cât nu sunt stăpânite
        nevoie = set()
        for e in reg:
            if e["id"] in in_int and e["tip"] in ("termen", "notiune"):
                nevoie |= parti_termen(e, forme)
        itemi = [x for x in toate if x["e"]["id"] in in_int or (x["cheie"] in nevoie and not stapanit(st, x["cheie"]))]
    else:
        itemi = [x for x in toate if x["e"]["id"] in in_int]
    itemi = [x for x in itemi if not (st.get(x["e"]["id"]) or {}).get("exclus") and not (st.get(x["cheie"]) or {}).get("exclus")]
    blocate = []
    if args.mod == "definitii":
        pe_id = {e["id"]: e for e in reg}
        lib = []
        for x in itemi:
            lipsa = [pe_id[p]["element"] for p in parti_termen(x["e"], forme) if p in pe_id and in_lexic(pe_id[p]) and not stapanit(st, p)]
            if x["e"].get("forma_lunga") and not stapanit(st, "fl:" + x["e"]["id"]):
                lipsa.append(f"forma lungă a lui {abreviere(x['e'])}")
            (blocate if lipsa else lib).append((x, lipsa) if lipsa else x)
        itemi = lib
    grupe = {"lucru": [], "noi": [], "stap_vechi": [], "stap_azi": []}
    for x in itemi:
        intr = st.get(x["cheie"])
        if intr is None or intr.get("treapta") is None:
            grupe["noi"].append(x)
        elif intr.get("stapanit"):
            grupe["stap_azi" if intr["stapanit"][:10] >= de_la else "stap_vechi"].append(x)
        else:
            grupe["lucru"].append(x)
    return (eticheta, m), itemi, grupe, blocate, lex, reg


def confuzii(reg_toate):
    """Pentru fiecare element din lexic: elementele cu care formează o capcană (variante greșite la treapta 1)."""
    dupa_nume = {}
    for e in reg_toate:
        if in_lexic(e):
            dupa_nume.setdefault(baza_nume(e["element"]), e)
    rez = {}
    for c in reg_toate:
        if c["tip"] != "capcana":
            continue
        laturi = [dupa_nume.get(baza_nume(x)) for x in c["element"].split("↔")]
        laturi = [x for x in laturi if x]
        for a in laturi:
            for b in laturi:
                if a is not b and b not in rez.setdefault(a["id"], []):
                    rez[a["id"]].append(b)
    return rez


def treapta_asteptata(intrare):
    if intrare is None or intrare.get("treapta") is None:
        return 1
    return 3 if intrare.get("stapanit") else intrare["treapta"]


def verifica_trepte(dosar, d):
    """La salvare: id-urile din registru, modul și treapta fiecărui item, comparată cu harta lexicului."""
    if d.get("mod") != "lexic":
        return [], []
    reg = citeste_registru(dosar)
    posibile = {x["cheie"]: x for x in itemi_mod(reg, d.get("mod_lexic"))} if d.get("mod_lexic") in MODURI_LEXIC else {}
    lex = citeste_lexic(dosar)["elemente"]
    erori, av = [], []
    for it in d["itemi"]:
        n = it["nr"]
        if not e_liber(d):
            id_ = it.get("id")
            if gol(id_):
                erori.append(f"itemul {n}: lipsește „id” (cheia elementului, dată de `tyto.py alege`)")
                continue
            if id_ not in posibile:
                erori.append(f"itemul {n}: „{id_}” nu se întreabă la {d.get('mod_lexic')} (nu e în registru, n-are fișa completă "
                             f"sau e de alt mod: la piese, părțile și „fl:” + id-ul abrevierilor; la definiții, termenii și noțiunile)")
                continue
        astept = treapta_asteptata(lex.get(cheie_item(d, it)))
        if it["treapta"] != astept:
            ce = "element nou" if lex.get(cheie_item(d, it)) is None else f"elementul e la treapta {astept}"
            av.append(f"itemul {n}: {ce}, dar itemul e la treapta {it['treapta']}")
    return erori, av


RASP_DA = {"da", "corect", "ok", "+", "✓", "v"}
RASP_NU = {"nu", "gresit", "greșit", "-", "x", "✗"}


def citeste_evaluare(text, numere):
    ev, erori = {}, []
    for nr, val in re.findall(r"(\d+)\s*[.:)=\-]?\s*(da|nu|corect|gre[sș]it|ok|\+|-|x|✓|✗|v)(?![a-zăâîșț])", text.lower()):
        nr = int(nr)
        if nr not in numere:
            erori.append(f"nu există itemul {nr}")
        elif nr in ev:
            erori.append(f"itemul {nr} apare de două ori")
        else:
            ev[nr] = val in RASP_DA
    lipsa = sorted(set(numere) - set(ev))
    if lipsa:
        erori.append(f"lipsește evaluarea itemilor: {', '.join(map(str, lipsa))}")
    return ev, erori


def cmd_rezultat(dosar, args):
    cale = gaseste_cheie(dosar, args.cheie)
    d = json.loads(cale.read_text(encoding="utf-8"))
    if d.get("mod") != "lexic":
        sys.exit("EROARE: `rezultat` e doar pentru lexic.")
    if d.get("mod_lexic") not in MODURI_LEXIC or any(it.get("treapta") not in TREPTE for it in d["itemi"]):
        sys.exit("EROARE: cheia e din formatul vechi (fără „mod_lexic” sau „treapta”); treptele nu se pot ține.")
    numere = [it["nr"] for it in d["itemi"]]
    ev, erori = citeste_evaluare(args.evaluare, numere)
    if erori:
        for e in erori:
            print(f"EROARE: {e}")
        sys.exit("Evaluarea nu e completă sau nu se poate citi; scrie-o ca „1 da, 2 nu, …”.")
    with lacat_lexic(dosar):   # aplicația Tyto poate scrie în același timp; lacătul ține de la citire până la scriere
        lex = citeste_lexic(dosar)
        rez = d.get("rezultate") or []
        if rez and not args.inlocuieste:
            sys.exit("EROARE: cheia are deja un rezultat. După `contest`, rulează din nou cu --inlocuieste.")
        if rez and args.inlocuieste:
            schimbate = sorted(k for k in rez[-1]["inainte"]
                               if (lex["elemente"].get(k) or {}).get("ultima") != rez[-1]["moment"])
            if schimbate:
                sys.exit(f"EROARE: după rezultatul din {rez[-1]['moment']}, progresul s-a schimbat (o rundă din aplicație "
                         f"sau din altă cheie) la: {', '.join(schimbate)}. --inlocuieste l-ar șterge; nu am schimbat nimic.")
            for k, intr in rez[-1]["inainte"].items():
                if intr is None:
                    lex["elemente"].pop(k, None)
                else:
                    lex["elemente"][k] = intr
            lex["istoric"] = [h for h in lex["istoric"] if h.get("cheie") != cale.name]
            rez = rez[:-1]
        acum = _dt.datetime.now().isoformat(timespec="seconds")
        inainte, revin, stapaniti, t3_gresiti = {}, [], [], []
        t3_total = t3_cor = 0
        for it in d["itemi"]:
            k = cheie_item(d, it)
            intr = lex["elemente"].get(k)
            inainte.setdefault(k, dict(intr) if intr else None)   # un termen repetat păstrează starea de dinaintea cheii
            tr, ok = it["treapta"], ev[it["nr"]]
            nou = dict(intr) if intr else {"element": it["termen"], "treapta": 1, "stapanit": None, "greseli_t3": 0}
            if tr == 3:
                t3_total += 1
                t3_cor += ok
            if ok:
                if tr == 3:
                    nou.update(treapta=3, stapanit=acum)
                    stapaniti.append(it["termen"])
                else:
                    nou.update(treapta=tr + 1, stapanit=None)
            else:
                nou.update(treapta=max(1, tr - 1), stapanit=None)
                if tr == 3:
                    nou["greseli_t3"] = nou.get("greseli_t3", 0) + 1
                    t3_gresiti.append(it["termen"])
                revin.append((it["nr"], it["termen"], nou["treapta"]))
            nou["ultima"] = acum
            lex["elemente"][k] = nou
        lex["istoric"].append({"moment": acum, "cheie": cale.name, "mod_lexic": d["mod_lexic"], "materie": d["materie"],
                               "intindere": d.get("intindere") or "", "random": norm(d.get("intindere") or "") == "random",
                               "sursa": "chat", "rang": d.get("rang"), "reluare": bool(d.get("reluare")),
                               "t3_total": t3_total, "t3_corecte": t3_cor, "t3_gresiti": t3_gresiti})
        rez.append({"moment": acum, "evaluare": {str(k): v for k, v in sorted(ev.items())}, "inainte": inainte})
        d["rezultate"] = rez
        cheia_veche = cale.read_bytes()
        scrie_cheie(cale, d)
        try:
            scrie_lexic(dosar, lex)
        except BaseException:
            # lexicul nu s-a scris: cheia revine la forma dinainte, ca rezultatul să poată fi dat din nou
            _apis().scrie_atomic(cale, cheia_veche)
            raise

    print(f"Rezultat înregistrat: {sum(ev.values())}/{len(ev)} corecte" + (" (reluare)" if d.get("reluare") else ""))
    if t3_total and not d.get("reluare"):
        print(f"Treapta 3, prima încercare: {t3_cor}/{t3_total}")
    if revin:
        print("Revin imediat, cu treapta nouă:")
        for nr, term, tr in revin:
            print(f"  {nr}. {term} → treapta {tr} ({NUME_TREAPTA_MOD[d['mod_lexic']][tr]})")
    else:
        print("Niciun item nu revine: runda e închisă.")
    if stapaniti:
        print(f"Stăpânite acum: {', '.join(stapaniti)}")


def istoric_intindere(lex, mod, materie, random_, de_la):
    """Rundele din chat ale modului, de la o dată: pe materie (sau pe tot registrul, la random)."""
    return [h for h in lex["istoric"] if h.get("moment", "")[:10] >= de_la and h.get("mod_lexic") == mod
            and (bool(h.get("random")) if random_ else (materie is None or h.get("materie") == materie))]


def cmd_progres(dosar, args):
    de_la = args.de_la or _dt.date.today().isoformat()
    (eticheta, materie), itemi, g, blocate, lex, reg = stare_intindere(dosar, args, de_la)
    if not itemi and not blocate:
        sys.exit(f"EROARE: niciun item la {args.mod} în această întindere ({eticheta}).")
    st = lex["elemente"]
    nume = NUME_TREAPTA_MOD[args.mod]
    stap = g["stap_vechi"] + g["stap_azi"]
    lucru = {k: sorted(x["termen"] for x in g["lucru"] if st[x["cheie"]]["treapta"] == k) for k in TREPTE}
    print(f"Întinderea: {eticheta} · modul {args.mod}")
    print(f"Stăpânite: {len(stap)}/{len(itemi)} elemente (de la {de_la}: {len(g['stap_azi'])}) · "
          f"treapta 1: {len(lucru[1])} · treapta 2: {len(lucru[2])} · treapta 3: {len(lucru[3])} · nevăzute: {len(g['noi'])}")
    for k in TREPTE:
        if lucru[k]:
            print(f"  în lucru, treapta {k} ({nume[k]}): {', '.join(lucru[k])}")
    if g["stap_azi"]:
        print(f"  stăpânite de la {de_la} (nu mai revin în acest chat): {', '.join(sorted(x['termen'] for x in g['stap_azi']))}")
    if blocate:
        print(f"  blocate ({len(blocate)}), până la stăpânirea pieselor lor la Piese: "
              + "; ".join(f"{x['termen']} ({', '.join(l)})" for x, l in blocate[:15]) + (" …" if len(blocate) > 15 else ""))
    ist = istoric_intindere(lex, args.mod, materie, bool(args.intindere and norm(args.intindere) == "random"), de_la)
    tot = sum(h["t3_total"] for h in ist if not h.get("reluare"))
    if tot:
        print(f"Treapta 3, prima încercare, de la {de_la}: {sum(h['t3_corecte'] for h in ist if not h.get('reluare'))}/{tot} (pentru SCOR)")
    in_int = intindere_din(args, citeste_reg(dosar))[1]
    ids = {e["id"] for e in reg if in_int(e)}
    neclare = sorted(v.get("element", k) for k, v in st.items() if v.get("glosa_neclara") and (k in ids or k[3:] in ids and k.startswith("fl:")))
    if neclare:
        print(f"Glose semnalate ca neclare ({len(neclare)}): {', '.join(neclare)}")
    scoase = sorted(v.get("element", k) for k, v in st.items() if v.get("exclus") and k in ids)
    if scoase:
        print(f"Scoase din lexic de utilizator ({len(scoase)}): {', '.join(scoase)}")
    gres = sorted({x for h in ist for x in h.get("t3_gresiti", [])})
    if gres:
        print(f"Greșite la treapta 3, de la {de_la} (pentru GREȘIT): {', '.join(gres)}")


def cmd_alege(dosar, args):
    import math
    import random as _r
    de_la = args.de_la or _dt.date.today().isoformat()
    (eticheta, materie), itemi, g, blocate, lex, reg = stare_intindere(dosar, args, de_la)
    st = lex["elemente"]
    rnd = _r.Random()
    for k in g:
        rnd.shuffle(g[k])
    g["lucru"].sort(key=lambda x: -st[x["cheie"]].get("greseli_t3", 0))
    n = args.n
    alese = []

    def ia(lista, cate):
        for x in lista:
            if cate <= 0:
                break
            if x not in alese:
                alese.append(x)
                cate -= 1

    if args.intindere and norm(args.intindere) == "random":
        ia(g["lucru"], 4); ia(g["noi"], 3); ia(g["stap_vechi"], 3)
        for lst in (g["lucru"], g["noi"], g["stap_vechi"]):
            ia(lst, n - len(alese))
    else:
        ia(g["lucru"], math.ceil(0.6 * n))
        for lst in (g["noi"], g["lucru"], g["stap_vechi"]):
            ia(lst, n - len(alese))
    if not alese:
        azi = sorted(g["stap_azi"], key=lambda x: -st[x["cheie"]].get("greseli_t3", 0))
        ia(azi, n)
        if alese:
            print("Toate elementele sunt stăpânite în acest chat: runda reia întâi elementele greșite la treapta 3.")
    if not alese:
        print(f"(niciun item de întrebat la {args.mod} în această întindere: {eticheta})"
              + (f"; {len(blocate)} definiții așteaptă piesele lor (`--mod piese`)" if blocate else ""))
        return
    conf = confuzii(reg)
    nume = NUME_TREAPTA_MOD[args.mod]
    print(f"Elementele rundei ({len(alese)}), modul {args.mod}, {eticheta}; treapta e cea la care se pune itemul:")
    for x in alese:
        tr = treapta_asteptata(st.get(x["cheie"]))
        if args.mod == "piese":
            ce = f"răspunsul (sensul): {x['sens']}" if tr == 1 else f"enunțul (sensul): {x['sens']} | răspunsul: {x['termen']}"
        else:
            ce = f"răspunsul (glosa): {x['glosa']}" if tr == 1 else f"enunțul (definiția): {x['definitie']} | răspunsul: {x['termen']}"
        c = conf.get(x["e"]["id"], []) if not x["cheie"].startswith("fl:") else []
        print(f"{x['cheie']} | {x['termen']} | treapta {tr} ({nume[tr]}) | {ce}"
              + (" | se confundă cu: " + "; ".join(f"{y['element']} ({y['glosa']})" for y in c) if c else "")
              + (f" | {x['e']['materie']}" if args.intindere and norm(args.intindere) == "random" else ""))
    print(f"(rămase: în lucru {len(g['lucru'])}, nevăzute {len(g['noi'])}, stăpânite înainte de {de_la} {len(g['stap_vechi'])}"
          + (f"; blocate până la piese: {len(blocate)}" if blocate else "") + ")")


# ---------------------------------------------------------------- celelalte comenzi

def cmd_salveaza(dosar, args):
    sursa = Path(args.fisier).expanduser()
    try:
        d = json.loads(sursa.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"EROARE: fișierul nu e JSON valid (linia {e.lineno}, coloana {e.colno}): {e.msg}")
    erori, avert = verifica_cheie(d)
    if not erori:
        e2, a2 = verifica_trepte(dosar, d)
        erori += e2
        avert += a2
    for a in avert:
        print(f"avertisment: {a}")
    if erori:
        for e in erori:
            print(f"EROARE: {e}")
        sys.exit("Cheia nu e salvată. Corectează și rulează din nou.")
    acum = _dt.datetime.now()
    d["rang"] = str(d["rang"]).upper()
    d["salvata"] = acum.isoformat(timespec="seconds")
    baza = f"{acum:%Y-%m-%d_%H%M%S}_{d['mod']}_{d['rang'].replace('!', 'plus')}_{slug(d.get('intindere') or d.get('material') or d['materie'])}"
    for n in range(1, 1000):   # două salvări în aceeași secundă primesc nume diferite; nicio cheie nu se suprascrie
        nume = f"{baza}.json" if n == 1 else f"{baza}-{n}.json"
        tinta = dosar_chei(dosar) / nume
        try:
            os.close(os.open(tinta, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644))
            break
        except FileExistsError:
            continue
    else:
        sys.exit("EROARE: nu găsesc un nume liber pentru cheie. Nu am salvat nimic.")
    try:
        _apis().scrie_atomic(tinta, json.dumps(d, ensure_ascii=False, indent=2))
    except BaseException:
        tinta.unlink(missing_ok=True)
        raise
    n = {"grile": lambda: len(d["grile"]), "lexic": lambda: len(d["itemi"]), "date": lambda: len(d["itemi"]),
         "redactare": lambda: 3, "oracol": lambda: 1}[d["mod"]]()
    print(f"Cheie salvată: {nume} ({d['mod']} {d['rang']}, {n} itemi). Conținutul nu se afișează.")


def cmd_arata(dosar, args):
    cale = gaseste_cheie(dosar, args.cheie)
    print(f"[{cale.name}]")
    print(cale.read_text(encoding="utf-8"))


def cmd_lista(dosar, args):
    fisiere = sorted(dosar_chei(dosar).glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not fisiere:
        print("(nicio cheie salvată)")
    for p in fisiere[:args.n]:
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            inc = d.get("incercari") or []
            s = f" — scor {inc[0]['scor']}/{len(d['grile'])}" if inc and d.get("mod") == "grile" else ""
        except (json.JSONDecodeError, KeyError):
            s = " — (fișier ilizibil)"
        print(f"- {p.name}{s}")


def _nd(text):
    t = norm(text).replace("–", "-").replace("—", "-").replace("−", "-").replace("×", "*")
    return re.sub(r"\s+", "", t)


def verifica_banca(d):
    erori, avert = [], []
    for camp in ("materie", "nume"):
        if gol(d.get(camp)):
            erori.append(f"lipsește „{camp}”")
    if not isinstance(d.get("itemi"), list) or not d["itemi"]:
        erori.append("„itemi” e o listă nevidă")
    if not isinstance(d.get("module"), dict) or not d["module"]:
        erori.append("„module” dă titlul fiecărui modul: {\"3\": \"…\"}")
    if erori:
        return erori, avert
    ids = set()
    for i, x in enumerate(d["itemi"], 1):
        et = f"itemul {i} („{x.get('id', '?')}”)"
        if x.get("ref"):
            if x.get("modul") not in d["module"]:
                erori.append(f"{et}: modulul „{x.get('modul')}” nu e în „module”")
            if gol(x.get("id")):
                erori.append(f"{et}: lipsește „id”")
            elif x["id"] in ids:
                erori.append(f"{et}: id-ul se repetă")
            else:
                ids.add(x["id"])
            if x["ref"] == x.get("id"):
                erori.append(f"{et}: „ref” trimite la el însuși")
            continue
        for camp in ("id", "modul", "tip", "intrebare", "raspuns"):
            if gol(str(x.get(camp)) if x.get(camp) is not None else None):
                erori.append(f"{et}: lipsește „{camp}”")
        if gol(x.get("id")) or gol(x.get("raspuns")):
            continue
        if x["id"] in ids:
            erori.append(f"{et}: id-ul se repetă")
        ids.add(x["id"])
        if x.get("tip") not in TIPURI_DATE:
            erori.append(f"{et}: „tip” e unul dintre {', '.join(TIPURI_DATE)}")
        if x.get("modul") not in d["module"]:
            erori.append(f"{et}: modulul „{x.get('modul')}” nu e în „module”")
        var = x.get("variante")
        bune = {_nd(x["raspuns"])} | {_nd(a) for a in x.get("accepta", [])}
        if not isinstance(var, list) or len(var) != 3 or any(gol(v) for v in var):
            erori.append(f"{et}: „variante” are exact 3 variante greșite, completate")
        elif len({_nd(v) for v in var}) != 3:
            erori.append(f"{et}: variantele greșite trebuie să fie diferite între ele")
        elif {_nd(v) for v in var} & bune:
            erori.append(f"{et}: o variantă greșită e de fapt un răspuns acceptat")
        r = _nd(x["raspuns"])
        if len(r) >= 3 and r in _nd(x["intrebare"]):
            erori.append(f"{et}: răspunsul apare în întrebare")
        if len(x["raspuns"].split()) > 10:
            avert.append(f"{et}: răspunsul are {len(x['raspuns'].split())} cuvinte; o dată de scris trebuie să fie scurtă")
    trimiteri = {x.get("id") for x in d["itemi"] if x.get("ref")}
    for i, x in enumerate(d["itemi"], 1):
        if x.get("ref") and x["ref"] != x.get("id") and x["ref"] in trimiteri:
            erori.append(f"itemul {i} („{x.get('id', '?')}”): „ref” trimite la „{x['ref']}”, care e tot o trimitere; "
                         f"dă id-ul itemului cu întrebarea")
    return erori, avert


def _refuri_banca_finala(itemi, materie_de):
    """Pe banca de după scriere (toate materiile): id-uri unice și fiecare „ref” spre un item cu întrebarea (fără „ref”)."""
    er, vazute = [], set()
    for x in itemi:
        if x["id"] in vazute:
            er.append(f"id-ul „{x['id']}” ar apărea de două ori în bancă")
        vazute.add(x["id"])
    canonice = {x["id"] for x in itemi if not x.get("ref")}
    for x in itemi:
        if x.get("ref") and x["ref"] not in canonice:
            er.append(f"itemul „{x['id']}” ({materie_de.get(x['id'], '?')}, modulul {x.get('modul')}) ar trimite cu „ref” la "
                      f"„{x['ref']}”, care {'e tot o trimitere' if x['ref'] in vazute else 'nu mai e în bancă'}")
    return er


def _definitii_in_banca(dosar, d, *, registru=None):
    """Itemii de tip „nume” al căror răspuns e un termen din registrul Apis: poate fi o definiție pusă invers
    (îl verifică Definițiile, nu Datele). Decizia e a modelului: legătura dintre două lucruri rămâne în bancă."""
    try:
        reg = citeste_registru(Path(dosar)) if registru is None else registru
    except (OSError, ValueError, KeyError):
        return []
    nume = {}
    for e in reg:
        if e.get("tip") in ("termen", "notiune"):
            for n in [e["element"].split(" (")[0]] + list(e.get("sinonime") or []):
                nume[_nd(n)] = e["element"]
    av = []
    for i, x in enumerate(d.get("itemi") or [], 1):
        if x.get("ref") or x.get("tip") != "nume" or gol(x.get("raspuns")):
            continue
        t = nume.get(_nd(str(x["raspuns"]).split(" (")[0]))
        if t:
            av.append(f"itemul {i} („{x.get('id', '?')}”): răspunsul e termenul „{t}” din registru; dacă întrebarea îl definește, "
                      f"scoate itemul (îl verifică Definițiile); dacă cere o legătură între două lucruri, rămâne")
    return av


def _legaturi_banca(dosar, d, *, registru=None):
    """Fiecare dată e legată de un element din registru (id); o dată despre un grup, de termenul care îl adună."""
    try:
        reg = citeste_registru(Path(dosar)) if registru is None else registru
    except (OSError, ValueError, KeyError):
        return ["nu pot citi registrul Apis, deci nu pot verifica legăturile („leg”)"]
    ids = {e["id"] for e in reg}
    er = []
    for i, x in enumerate(d.get("itemi") or [], 1):
        if not isinstance(x, dict) or x.get("ref"):
            continue
        leg = x.get("leg")
        et = f"itemul {i} („{x.get('id', '?')}”)"
        if gol(leg):
            er.append(f"{et}: lipsește „leg” (id-ul elementului din registru, din `apis.py cauta`)")
        elif leg.startswith("cat:"):
            er.append(f"{et}: „{leg}” leagă data de o categorie; leag-o de termenul din registru despre care e "
                      f"(o dată despre un grup: de termenul care îl adună, de ex. meioză, mitoză, citogenetică)")
        elif leg not in ids:
            er.append(f"{et}: „{leg}” nu e un id din registru (vezi `apis.py cauta`)")
    return er


def _module_in_harta(dosar, d):
    """Modulele băncii trebuie să existe în harta materiei (Materii/[Materie]/Harta materiei.md), ca „5a” sau „34"."""
    import unicodedata
    fd = lambda t: "".join(c for c in unicodedata.normalize("NFD", str(t).lower()) if unicodedata.category(c) != "Mn").strip()
    baza = Path(dosar) / "Materii"
    folder = next((x for x in baza.iterdir() if x.is_dir() and fd(x.name) == fd(d["materie"])), None) if baza.is_dir() else None
    cale = folder / "Harta materiei.md" if folder else None
    if not cale or not cale.is_file():
        return [f"nu găsesc harta materiei „{d['materie']}” (Materii/[Materie]/Harta materiei.md), deci nu pot verifica numerele modulelor"]
    ids = set()
    for l in cale.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*(\d+[a-z]?)\.\s+", l)
        if m and not l.lstrip().startswith("#"):
            ids.add(m.group(1))
    er = []
    for k in (d.get("module") or {}):
        if str(k) not in ids:
            er.append(f"modulul „{k}” nu e în harta materiei {d['materie']} (vezi `harta.py stare --materie`)")
    for i, x in enumerate(d.get("itemi") or [], 1):
        if isinstance(x, dict) and str(x.get("modul", "")) not in ids:
            er.append(f"itemul {i} („{x.get('id', '?')}”): modulul „{x.get('modul')}” nu e în harta materiei")
    return er


def nume_banca(materie):
    return f"{materie.strip()} – date"


def uneste_itemii_bancii(d, exist, materie_de, *, capitol=False):
    """Leagă întrebările identice și semnalează cheile divergente și posibilele dubluri."""
    unite, conflicte, posibile, noi = 0, [], [], []
    for x in d["itemi"]:
        if x.get("ref"):
            noi.append(x)
            continue
        q, bune = _nd(x["intrebare"]), {_nd(x["raspuns"])} | {_nd(a) for a in x.get("accepta", [])}
        gasit, omonime = None, []
        for y in exist:
            by = {_nd(y["raspuns"])} | {_nd(a) for a in y.get("accepta", [])}
            if _nd(y["intrebare"]) == q:
                if bune & by and x.get("leg") != y.get("leg"):
                    # aceeași formă, dar legată de alt termen (de obicei din altă materie): nu se unesc singure.
                    # Sarcina 144: căutarea continuă, poate mai jos e unul cu același `leg`.
                    omonime.append(f"„{x['intrebare']}” ({x['id']}, legată de {x.get('leg')}) are aceeași întrebare și "
                                    f"același răspuns ca {y['id']} ({materie_de.get(y['id'], d['materie'])}, modulul "
                                    f"{y['modul']}, legată de {y.get('leg')}); rămân separate. Dacă e aceeași dată, "
                                    f"pune „ref”: \"{y['id']}\"; altfel spune în întrebare la ce se referă")
                    continue
                elif bune & by:
                    gasit = y
                else:
                    conflicte.append(f"„{x['intrebare']}”: aici „{x['raspuns']}”, la {materie_de.get(y['id'], d['materie'])}, modulul {y['modul']}: „{y['raspuns']}” ({y['id']})")
                break
            cq = {w[:5] for w in re.findall(r"[a-z0-9]{4,}", norm(x["intrebare"]))}; cy = {w[:5] for w in re.findall(r"[a-z0-9]{4,}", norm(y["intrebare"]))}
            if cq and cy and len(cq & cy) / len(cq | cy) >= 0.5 and bune & by:
                posibile.append(f"„{x['intrebare']}” ({x['id']}) pare aceeași dată cu „{y['intrebare']}” ({y['id']}, {materie_de.get(y['id'], d['materie'])}, modulul {y['modul']}); dacă e, pune „ref”: \"{y['id']}\"")
        if not gasit:
            posibile.extend(omonime)
        if gasit:
            gasit.setdefault("surse", [])
            for sursa in (d.get("surse") or []) + (x.get("surse") or [] if capitol else []):
                if sursa not in gasit["surse"]:
                    gasit["surse"].append(sursa)
            if capitol and x.get("sursa"):
                surse = (gasit.get("sursa") or "").split("; ") + x["sursa"].split("; ")
                gasit["sursa"] = "; ".join(dict.fromkeys(s for s in surse if s))
            noi.append({"id": x["id"], "modul": x["modul"], "ref": gasit["id"]})
            unite += 1
        else:
            noi.append(x)
            if capitol:
                exist.append(x)
    return noi, unite, conflicte, posibile


def cmd_banca(dosar, args):
    try:
        d = json.loads(Path(args.fisier).expanduser().read_text(encoding="utf-8"))
    except json.JSONDecodeError as ex:
        sys.exit(f"EROARE: fișierul nu e JSON valid (linia {ex.lineno}): {ex.msg}")
    if gol(d.get("materie")):
        sys.exit("EROARE: lipsește „materie”. Banca de date e una pe materie.")
    d["nume"] = nume_banca(d["materie"])
    d.pop("material", None)
    erori, avert = verifica_banca(d)
    erori += _legaturi_banca(dosar, d)
    erori += _module_in_harta(dosar, d)
    avert += _definitii_in_banca(dosar, d)
    for a in avert:
        print(f"avertisment: {a}")
    if erori:
        for e in erori:
            print(f"EROARE: {e}")
        sys.exit("Banca nu e scrisă. Corectează și rulează din nou.")
    cale = Path(dosar) / "Sistem" / "date.json"
    brut = cale.read_bytes() if cale.exists() else None
    _apis()._CITIT[cale.resolve()] = brut   # scrierea refuză dacă altcineva (importa.py) schimbă banca între timp
    cur = json.loads(brut.decode("utf-8")) if brut is not None else {"versiune": 1, "banci": []}
    banci = cur.setdefault("banci", [])
    exista = next((b for b in banci if norm(b.get("materie", "")) == norm(d["materie"])), None)
    inloc = {m.strip() for m in re.split(r"[,;]", args.inlocuieste or "") if m.strip()}
    if exista:
        deja = set(exista.get("module", {}))
        if inloc - deja:
            sys.exit(f"EROARE: modulele {', '.join(sorted(inloc - deja))} nu sunt în banca „{exista['nume']}”.")
        ciocniri = sorted((set(d["module"]) & deja) - inloc, key=_natural)
        if ciocniri:
            sys.exit(f"EROARE: modulele {', '.join(ciocniri)} sunt deja în banca „{exista['nume']}”. Modulele noi au "
                     f"numerele din harta materiei; dacă refaci module, dă-le cu --inlocuieste \"…\".")
        pastrate = [x for x in exista["itemi"] if x.get("modul") not in inloc]
    else:
        if inloc:
            sys.exit(f"EROARE: materia „{d['materie']}” n-are încă date în bancă; --inlocuieste nu are ce înlocui.")
        pastrate = []
    # banca e comună: id-urile, legăturile „ref” și dublurile se caută în toate materiile
    alte = [x for b in banci if b is not exista for x in b.get("itemi", [])]
    ids_vechi = {x["id"] for x in pastrate + alte}
    dubluri = sorted({x["id"] for x in d["itemi"]} & ids_vechi)
    if dubluri:
        sys.exit(f"EROARE: id-urile {', '.join(dubluri[:5])} sunt deja în bancă; dă itemilor noi id-uri noi (cu materia în ele).")
    refuri_rupte = [x["id"] for x in d["itemi"] if x.get("ref") and x["ref"] not in ids_vechi | {y["id"] for y in d["itemi"]}]
    if refuri_rupte:
        sys.exit(f"EROARE: „ref” trimite la un item care nu există în bancă: {', '.join(refuri_rupte[:5])}.")
    exist = [x for x in pastrate + alte if not x.get("ref")]
    materie_de = {x["id"]: b.get("materie", "") for b in banci for x in b.get("itemi", [])}
    noi, unite, conflicte, posibile = uneste_itemii_bancii(d, exist, materie_de)
    if conflicte:
        for c in conflicte:
            print(f"EROARE: aceeași întrebare, alt răspuns: {c}. Spune sursa în întrebare („…după carte”, „…după curs”, „…la [materie]”) sau unește-le într-un singur item, cu „nota”.")
        sys.exit("Banca nu e scrisă. Corectează și rulează din nou.")
    materie_de.update({x["id"]: d["materie"] for x in noi})
    rupte = _refuri_banca_finala(pastrate + alte + noi, materie_de)
    if rupte:
        for r in rupte:
            print(f"EROARE: {r}")
        sys.exit("Banca nu e scrisă: păstrează id-urile la care trimit alți itemi sau refă și itemii care trimit la ele.")
    for p in posibile:
        print(f"avertisment: posibil dublet: {p}")
    if args.actiune == "verifica":
        print(f"Modulele sunt corecte: {len(noi)} itemi ({unite} date deja în bancă, legate, nu dublate). Nu am scris nimic.")
        return
    if exista:
        exista["itemi"] = pastrate + noi
        for camp in ("module", "casete"):
            vechi = {k: v for k, v in (exista.get(camp) or {}).items() if k not in inloc}
            vechi.update(d.get(camp) or {})
            exista[camp] = dict(sorted(vechi.items(), key=lambda kv: _natural(kv[0])))
        exista["surse"] = list(dict.fromkeys((exista.get("surse") or []) + (d.get("surse") or [])))
        if d.get("sursa"):
            exista["sursa"] = d["sursa"]
        exista["nume"] = d["nume"]
        exista.pop("material", None)
    else:
        d["itemi"] = noi
        banci.append(d)
    _apis().scrie_json_sigur(dosar, cale, cur)   # lacătul comun cu importa.py, copia de siguranță, scriere atomică
    print(f"{'Refăcut' if inloc else 'Adăugat'} în banca „{d['nume']}”: modulele {', '.join(sorted(d['module'], key=_natural))} — {len(noi)} itemi"
          + (f", dintre care {unite} date deja în bancă (legate de itemul existent: același progres, sursele adunate)." if unite else "."))


def _natural(c):
    return [int(t) if t.isdigit() else t for t in re.findall(r"\d+|\D+", str(c))]


def cmd_casete(dosar, args):
    cale = Path(dosar) / "Sistem" / "date.json"
    cur = json.loads(cale.read_text(encoding="utf-8")) if cale.exists() else {"banci": []}
    b = [x for x in cur.get("banci", []) if norm(args.banca) in norm(x.get("nume", "")) or norm(args.banca) == norm(x.get("materie", ""))]
    if len(b) != 1:
        sys.exit(f"EROARE: „{args.banca}” se potrivește cu {len(b)} bănci: {', '.join(x.get('nume', '?') for x in cur.get('banci', []))}")
    b = b[0]
    if not b.get("casete"):
        sys.exit("EROARE: banca nu are casetele păstrate („casete”).")
    print(f"# {b['materie']} — Date de examen\n")
    for m, txt in sorted(b["casete"].items(), key=lambda kv: _natural(kv[0])):
        print(f"## M{m}. {b.get('module', {}).get(m, '')}\n\n{txt}\n")


def main():
    p = argparse.ArgumentParser(description="Cheile rundelor Tyto.")
    p.add_argument("--dosar", help="folderul Cognito (cel cu Harta/Harta_cunoasterii.md)")
    sub = p.add_subparsers(dest="comanda", required=True)
    f = sub.add_parser("format")
    f.add_argument("mod", choices=list(SABLOANE))
    s = sub.add_parser("salveaza")
    s.add_argument("fisier")
    c = sub.add_parser("corecteaza")
    c.add_argument("cheie")
    c.add_argument("raspunsuri")
    a = sub.add_parser("arata")
    a.add_argument("cheie")
    k = sub.add_parser("contest")
    k.add_argument("cheie")
    k.add_argument("nr", type=int)
    k.add_argument("litere")
    k.add_argument("--motiv", required=True)
    r = sub.add_parser("rezultat")
    r.add_argument("cheie")
    r.add_argument("evaluare")
    r.add_argument("--inlocuieste", action="store_true")
    for nume in ("progres", "alege"):
        x = sub.add_parser(nume)
        x.add_argument("intindere", nargs="?", help="„random” sau numele materiei")
        x.add_argument("--mod", required=True, choices=["piese", "definitii"])
        x.add_argument("--materie")
        x.add_argument("--lot", type=int)
        x.add_argument("--clasa")
        x.add_argument("--de-la", dest="de_la")
        if nume == "alege":
            x.add_argument("-n", type=int, default=10)
    l = sub.add_parser("lista")
    l.add_argument("-n", type=int, default=10)
    cs = sub.add_parser("casete")
    cs.add_argument("banca")
    bn = sub.add_parser("banca")
    bn.add_argument("actiune", choices=["verifica", "adauga"])
    bn.add_argument("fisier")
    bn.add_argument("--inlocuieste", metavar="MODULE", help="modulele refăcute, ex.: \"3, 4a\"")
    args = p.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.comanda == "format":
        print(json.dumps(SABLOANE[args.mod], ensure_ascii=False, indent=2))
        return
    dosar = gaseste_dosar(args.dosar)
    {"salveaza": cmd_salveaza, "corecteaza": cmd_corecteaza, "arata": cmd_arata,
     "contest": cmd_contest, "rezultat": cmd_rezultat, "progres": cmd_progres, "alege": cmd_alege,
     "lista": cmd_lista, "banca": cmd_banca, "casete": cmd_casete}[args.comanda](dosar, args)


if __name__ == "__main__":
    main()
