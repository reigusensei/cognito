#!/usr/bin/env python3
"""Pregătește textul, scanurile și contextul pentru producția unui capitol sau a uneia ori mai multor secțiuni."""

import argparse
from collections import Counter, defaultdict
from contextlib import closing
import csv
import os
from pathlib import Path
import re
import shlex
import sqlite3
import subprocess
import sys
import tempfile

import apis
import harta
import importa
from pachet_verificare import Scan, dosar_text
import registru


def interval(text):
    m = re.fullmatch(r"([0-9]+)(?:[-–]([0-9]+))?", text.strip())
    if m:
        de, la = int(m[1]), int(m[2] or m[1])
        if 0 < de <= la:
            return de, la
    raise argparse.ArgumentTypeError("dă o pagină sau un interval pozitiv, de exemplu 51-53")


def compacteaza_pagini(numere):
    sortate = sorted(set(numere))
    if not sortate:
        return []
    rezultat = [[sortate[0], sortate[0]]]
    for p in sortate[1:]:
        if p == rezultat[-1][1] + 1:
            rezultat[-1][1] = p
        else:
            rezultat.append([p, p])
    return [(a, b) for a, b in rezultat]


def intervale(text):
    parti = [p.strip() for p in text.split(",")]
    if not parti or any(not p for p in parti):
        raise argparse.ArgumentTypeError("dă pagini sau intervale separate prin virgulă, de exemplu 51-53 sau 1-2,5-6")
    numere = set()
    for parte in parti:
        de, la = interval(parte)
        numere.update(range(de, la + 1))
    return compacteaza_pagini(numere)


def formateaza_pagini_titlu(intervale_pag):
    return ", ".join(f"{a}–{b}" if a != b else str(a) for a, b in intervale_pag)


def formateaza_pagini_dosar(intervale_pag):
    return "_".join(f"{a}-{b}" for a, b in intervale_pag)


def intindere(s):
    return s["pagina_de"], s["pagina_la"]


def cuprinde(exterior, interior):
    return exterior[0] <= interior[0] <= interior[1] <= exterior[1]


def citeste_proiecte(dosar):
    proiecte, avertismente = [], []
    for cale in sorted((dosar / "Lucru").rglob("*.json")):
        if cale.is_symlink():
            continue
        nume = cale.relative_to(dosar).as_posix()
        try:
            d = importa.citeste(cale)
            if not isinstance(d, dict) or not ({"materie", "sectiuni"} & d.keys()):
                continue
            if not ({"sectiuni", "cerinte", "lot", "grile"} & d.keys()):
                continue
            sectiuni = importa.randuri(d, "sectiuni")
            for s in sectiuni:
                registru.id_valid(s, "Secțiune")
                registru.id_valid(s, "Secțiune", "sursa")
                de = registru.intreg(s, "pagina_de", "Secțiune")
                la = registru.intreg(s, "pagina_la", "Secțiune")
                if not 0 < de <= la:
                    raise registru.Eroare(f"intervalul secțiunii {s['id']} este invalid")
            lot = importa.obiect(d.get("lot", {}), "lot")
            importa.randuri(lot, "elemente")
            for c in importa.randuri(d, "cerinte"):
                try:
                    registru.tip_cerinta(c.get("tip"), f"cerința {c.get('id', '?')}")
                except registru.Eroare as e:
                    avertismente.append(f"`{nume}` — {e} Importul o refuză.")
            proiecte.append((nume, sectiuni, importa.randuri(d, "cerinte"), importa.randuri(d, "grile"),
                             lot, d.get("materie")))
        except (OSError, ValueError, registru.Eroare) as e:
            avertismente.append(f"`{nume}` — {e}")
    return proiecte, avertismente


def radacina_sectiunii(sec, sectiuni):
    curenta, vazute = sec, set()
    while curenta and curenta["id"] not in vazute:
        vazute.add(curenta["id"])
        parinte = curenta.get("parinte")
        if not parinte:
            return curenta
        curenta = sectiuni.get(parinte)
    return None


def rezolva_capitol(valoare, sursa_ceruta, sectiuni):
    val = valoare.strip()
    if val in sectiuni:
        sec = sectiuni[val]
        if sursa_ceruta and sec["sursa"] != sursa_ceruta:
            raise registru.Eroare(f"Capitolul {val} aparține sursei {sec['sursa']}, nu {sursa_ceruta}.")
        if sec.get("parinte"):
            raise registru.Eroare(
                f"Secțiunea {val} are părintele {sec['parinte']} și nu este un capitol; folosește --sectiune."
            )
        return sec["sursa"], intindere(sec), sec
    if re.fullmatch(r"[0-9]+(?:[-–][0-9]+)?", val):
        try:
            lim = interval(val)
        except argparse.ArgumentTypeError as e:
            raise registru.Eroare(str(e))
        return sursa_ceruta, lim, None
    raise registru.Eroare(f"Capitolul {val} nu există în registru sau în Lucru și nu este un interval DE-LA valid.")


def parseaza_sectiuni(valori):
    iduri = []
    for valoare in valori:
        for bucata in valoare.split(","):
            curat = bucata.strip()
            if not curat:
                raise registru.Eroare("ID-ul secțiunii nu poate fi gol.")
            iduri.append(curat)
    return list(dict.fromkeys(iduri))


def alege_intinderea(args, sectiuni):
    cap_sursa, cap_lim, cap_sec = (
        rezolva_capitol(args.capitol, args.sursa, sectiuni) if args.capitol else (None, None, None)
    )

    if args.sectiuni:
        iduri = parseaza_sectiuni(args.sectiuni)
        alese = []
        for sid in iduri:
            sec = sectiuni.get(sid)
            if not sec:
                raise registru.Eroare(f"Secțiunea {sid} nu există în registru sau în Lucru.")
            alese.append(sec)
        surse_alese = {s["sursa"] for s in alese}
        if len(surse_alese) > 1:
            raise registru.Eroare("Secțiunile cerute aparțin mai multor surse.")
        sursa = next(iter(surse_alese))
        if args.sursa and sursa != args.sursa:
            raise registru.Eroare(f"Secțiunile cerute aparțin sursei {sursa}, nu {args.sursa}.")
        if cap_sursa and cap_sursa != sursa:
            raise registru.Eroare(f"Secțiunile cerute aparțin sursei {sursa}, nu {cap_sursa}.")
        numere_pagini = sorted({p for s in alese for p in range(s["pagina_de"], s["pagina_la"] + 1)})
        intervale_pag = compacteaza_pagini(numere_pagini)
        if cap_lim:
            if not all(cuprinde(cap_lim, intindere(s)) for s in alese):
                raise registru.Eroare("Secțiunile cerute trebuie să fie incluse în --capitol.")
            capitol_lim, capitol_sec, presupus = cap_lim, cap_sec, False
        else:
            radacini = [radacina_sectiunii(s, sectiuni) for s in alese]
            if any(r is None for r in radacini):
                raise registru.Eroare("Capitolul părinte nu este disponibil. Specifică --capitol DE-LA.")
            unice = {r["id"]: r for r in radacini}
            if len(unice) > 1:
                raise registru.Eroare(
                    "Secțiunile cerute aparțin mai multor capitole. Alege secțiuni din același capitol sau specifică --capitol DE-LA."
                )
            capitol_sec = next(iter(unice.values()))
            capitol_lim, presupus = intindere(capitol_sec), False
        mod = "capitol" if len(alese) == 1 and not alese[0].get("parinte") else ("sectiuni" if len(alese) > 1 else "sectiune")
        return sursa, numere_pagini, intervale_pag, capitol_lim, alese, capitol_sec, mod, presupus

    if args.pagini:
        sursa = args.sursa or cap_sursa
        if not sursa:
            raise registru.Eroare("--pagini cere --sursa.")
        if cap_sursa and cap_sursa != sursa:
            raise registru.Eroare(f"Capitolul aparține sursei {cap_sursa}, nu {sursa}.")
        numere_pagini = sorted({p for a, b in args.pagini for p in range(a, b + 1)})
        intervale_pag = compacteaza_pagini(numere_pagini)
        extrema = (numere_pagini[0], numere_pagini[-1])
        mod = "sectiuni" if len(intervale_pag) > 1 else "sectiune"
        if cap_lim:
            if not cuprinde(cap_lim, extrema):
                raise registru.Eroare("Paginile cerute trebuie să fie incluse în --capitol.")
            return sursa, numere_pagini, intervale_pag, cap_lim, [], cap_sec, mod, False
        radacini = [s for s in sectiuni.values() if s["sursa"] == sursa and not s.get("parinte")
                    and cuprinde(intindere(s), extrema)]
        if not radacini and any(s["sursa"] == sursa and not s.get("parinte")
                                   and any(s["pagina_de"] <= p <= s["pagina_la"] for p in numere_pagini)
                                   for s in sectiuni.values()):
            raise registru.Eroare("Intervalul trece peste limitele unui capitol. Verifică --pagini și --capitol.")
        limite = {intindere(s) for s in radacini}
        if len(limite) > 1:
            raise registru.Eroare("Intervalul aparține mai multor capitole. Specifică --capitol DE-LA.")
        capitol_sec = radacini[0] if len(radacini) == 1 else None
        return sursa, numere_pagini, intervale_pag, next(iter(limite), extrema), [], capitol_sec, mod, not limite

    sursa = cap_sursa or args.sursa
    if not sursa:
        raise registru.Eroare("--capitol DE-LA cere --sursa.")
    if cap_sec is None:
        potriviri = [s for s in sectiuni.values()
                     if s["sursa"] == sursa and not s.get("parinte") and intindere(s) == cap_lim]
        if len(potriviri) == 1:
            cap_sec = potriviri[0]
    numere_pagini = list(range(cap_lim[0], cap_lim[1] + 1))
    alese = [cap_sec] if cap_sec else []
    return sursa, numere_pagini, [cap_lim], cap_lim, alese, cap_sec, "capitol", False


def citeste_pagini(dosar, sursa, numere_pagini):
    folder = dosar_text(dosar, {**sursa, "sursa": sursa["id"]})
    pagini = {p: (folder / f"p-{p:03d}.txt").read_text(encoding="utf-8-sig")
              for p in numere_pagini}
    if goale := [str(p) for p, continut in pagini.items() if not continut.strip()]:
        raise registru.Eroare(f"Text OCR gol la paginile {', '.join(goale)}.")
    nume_pagini = {f"p-{p:03d}.txt": p for p in pagini}
    semnale = defaultdict(list)
    with (folder / "Semnalari.tsv").open(encoding="utf-8-sig", newline="") as fisier:
        randuri_tsv = csv.DictReader(fisier, delimiter="\t", quoting=csv.QUOTE_NONE)
        if not {"fișier", "PDF", "linie", "motiv", "fragment"} <= set(randuri_tsv.fieldnames or []):
            raise registru.Eroare("Semnalari.tsv trebuie să conțină fișier, PDF, linie, motiv și fragment.")
        for r in randuri_tsv:
            if r["fișier"] in nume_pagini:
                semnale[nume_pagini[r["fișier"]]].append(r)
    return pagini, semnale


def apis_in_text(elemente, pagini):
    # Limitele de cuvânt evită potrivirile de tipul „X” în „exemplu”.
    texte = {p: apis.norm(re.sub(r"(?<=\w)[-\u00ad]\s*\n\s*(?=\w)", "", t)) for p, t in pagini.items()}
    potriviri = []
    for e in elemente:
        nume = e["element"]
        if e["tip"] == "capcana":
            forme = re.split(r"\s*↔\s*", nume)
        elif e["tip"] == "parte":
            forme = apis.forme_parte(nume)
        else:
            forme = [nume, e.get("nume_lexic"), *(e.get("sinonime") or [])]
        modele = [re.compile(rf"(?<!\w){re.escape(apis.norm(f))}(?!\w)") for f in forme if apis.norm(f)]
        prezente = [p for p, t in texte.items() if modele and
                    (all(m.search(t) for m in modele) if e["tip"] == "capcana" else any(m.search(t) for m in modele))]
        if prezente:
            potriviri.append((e, prezente))
    return sorted(potriviri, key=lambda x: (x[1][0], x[0]["id"]))


def chei_din_baza(con, sectiuni):
    cerinte, chei = {}, {}
    for sectiune in sectiuni:
        for r in con.execute("SELECT id, sectiune, pagina, text, element, exclusa FROM cerinte WHERE sectiune=?",
                             (sectiune,)):
            cerinte[r["id"]] = (dict(r), "bază")
        for r in con.execute("""
            SELECT i.id, v.litera, v.corecta FROM itemi i JOIN variante v ON v.item=i.id
            WHERE i.tip='grila' AND i.stare!='exclus' AND EXISTS (
                SELECT 1 FROM item_cerinte ic JOIN cerinte c ON c.id=ic.cerinta
                WHERE ic.item=i.id AND c.sectiune=? AND c.exclusa IS NULL
            ) ORDER BY v.litera
        """, (sectiune,)):
            cheie = chei.setdefault(r["id"], set())
            if r["corecta"]:
                cheie.add(r["litera"])
    return cerinte, {i: (tuple(sorted(k)), "bază") for i, k in chei.items()}


def cheie_proiect(grila):
    variante = grila.get("variante")
    if not isinstance(variante, list) or len(variante) != len(registru.LITERE):
        return None
    litere, corecte = set(), []
    for implicita, v in zip(registru.LITERE, variante):
        if not isinstance(v, dict) or type(v.get("corecta")) not in (int, bool) or v["corecta"] not in (0, 1):
            return None
        litera = v.get("litera") or implicita
        if litera not in registru.LITERE or litera in litere:
            return None
        litere.add(litera)
        if v["corecta"]:
            corecte.append(litera)
    return tuple(sorted(corecte)) if 1 <= len(corecte) <= 4 else None


def provenienta_apartine(citare, sursa, capitol):
    nume = Path(sursa["fisier"]).stem.split(" - ", 1)[0]
    repere = [apis.norm(t) for t in (sursa["id"], sursa["titlu"], nume) if t]
    for fragment in apis.norm(citare).split(";"):
        if not any(re.search(rf"(?<!\w){re.escape(t)}(?!\w)", fragment) for t in repere):
            continue
        for m in re.finditer(r"\b(?:pp?|pag)\.\s*(\d+(?:\s*[-–—]\s*\d+)?(?:\s*,\s*\d+(?:\s*[-–—]\s*\d+)?)*)", fragment):
            for parte in m[1].split(","):
                numere = [int(n) for n in re.findall(r"\d+", parte)]
                if cuprinde(capitol, (numere[0], numere[-1])):
                    return True
    return False


def istoric(con, sursa, capitol, sectiuni, sectiuni_baza, proiecte, apis_reg, avertismente):
    sec_capitol = {i for i, s in sectiuni.items() if s["sursa"] == sursa["id"] and cuprinde(capitol, intindere(s))}
    cerinte, chei = chei_din_baza(con, sec_capitol & sectiuni_baza)
    elemente = {e["id"]: e for e in apis_reg["elemente"]}
    termeni = {}
    for i, e in elemente.items():
        for aparitie in (e, *e.get("aparitii", [])):
            citare = aparitie.get("sursa") or apis_reg.get("loturi", {}).get(aparitie.get("lot"), {}).get("surse")
            if provenienta_apartine(citare, sursa, capitol):
                termeni[i] = (e["element"], "bază")
                break

    def cerinta_capitol(c):
        return (c.get("sectiune") in sec_capitol and type(c.get("pagina")) is int
                and capitol[0] <= c["pagina"] <= capitol[1])

    for nume, sec, cer, _, lot, materie in proiecte:
        for c in cer:
            if isinstance(c.get("id"), str) and cerinta_capitol(c):
                cerinte.setdefault(c["id"], (c, nume))
        # Un lot fără proveniență recunoscută se poate atribui numai unui proiect dintr-un singur capitol.
        numai_capitol = bool(sec or cer) and all(s["id"] in sec_capitol for s in sec) and all(map(cerinta_capitol, cer))
        for e in lot.get("elemente", []):
            citare = e.get("sursa") or lot.get("surse")
            if not (numai_capitol or provenienta_apartine(citare, sursa, capitol)):
                continue
            if not isinstance(e.get("element"), str) or e.get("tip") not in apis.TIPURI:
                continue
            i = apis.cheie_element(e["element"], e["tip"])
            if e.get("alt_sens") and i in elemente and materie and e["tip"] != "capcana":
                i += f"#{apis.slug(materie)}"
            termeni.setdefault(i, (e["element"], nume))

    for nume, _, _, grile, _, _ in proiecte:
        for g in grile:
            i = g.get("id")
            legaturi = g.get("cerinte", [])
            if isinstance(legaturi, str):
                legaturi = [legaturi]
            if not isinstance(i, str) or i in chei or g.get("stare") == "exclus" or not isinstance(legaturi, list):
                continue
            if not any(isinstance(c, str) and c in cerinte and not cerinte[c][0].get("exclusa") for c in legaturi):
                continue
            # Un import prezent și în Lucru poate avea între timp grila exclusă sau mutată.
            if con.execute("SELECT 1 FROM itemi WHERE id=?", (i,)).fetchone():
                continue
            cheie = cheie_proiect(g)
            if cheie:
                chei[i] = (cheie, nume)
            else:
                avertismente.append(f"`{nume}` — grila `{i}` are cheia incompletă sau invalidă; lipsește din distribuție.")

    for c, loc in cerinte.values():
        if isinstance(i := c.get("element"), str):
            termeni.setdefault(i, (elemente.get(i, {}).get("element", i), loc))
    return termeni, cerinte, chei


def distributie(chei):
    total = len(chei)
    baza = sum(loc == "bază" for _, loc in chei.values())
    pozitii = Counter(l for k, _ in chei.values() for l in k)
    numere = Counter(len(k) for k, _ in chei.values())
    sabloane = Counter("".join(k) for k, _ in chei.values())
    return [f"- Grile active cu cheie — {total} (bază {baza}, proiecte {total - baza}).",
            "- Număr de răspunsuri corecte — " + ", ".join(f"{n} → {numere[n]}" for n in range(1, 5)),
            "- Poziții corecte — " + ", ".join(f"{l} → {pozitii[l]}" for l in registru.LITERE),
            "- Chei — " + (", ".join(f"{k} × {n}" for k, n in sorted(sabloane.items())) or "—")]


def randeaza_scanuri(dosar, sursa, semnale, destinatie):
    scanner = Scan()
    pdf = dosar.parent / "Biblioteca" / sursa["fisier"]
    scanuri = {}
    for p, randuri_ocr in sorted(semnale.items()):
        numere = {r["PDF"] for r in randuri_ocr}
        numar = next(iter(numere))
        if len(numere) != 1 or not numar or not numar.isdecimal() or int(numar) < 1:
            raise registru.Eroare(f"Numărul PDF pentru p. {p} lipsește sau este ambiguu în Semnalari.tsv.")
        numar_pdf = int(numar)
        nume = f"p-{p:03d}.png"
        tipar = p if sursa["id"] == "pascanu2005" else 0
        scanner.imagine(pdf, numar_pdf, destinatie / nume, tipar, decupeaza_cotor=bool(tipar))
        scanuri[p] = (numar_pdf, nume)
    return scanuri


def bloc(titlu, randuri_md, implicit):
    return f"## {titlu}\n\n" + ("\n".join(randuri_md) or implicit)


def criterii_ranguri(dosar):
    protocoale = dosar / "Protocoale"
    cale = protocoale / "Tyto_v1.31.md"
    if not cale.is_file():
        candidati = sorted(protocoale.glob("Tyto_v*.md"))
        if not candidati:
            raise registru.Eroare("Nu găsesc Protocoale/Tyto_v1.31.md pentru criteriile rangurilor.")
        cale = candidati[-1]
    text = cale.read_text(encoding="utf-8")
    m = re.search(r"^## 2\. Rangurile\s*\n(.*?)(?=^## |\Z)", text, flags=re.MULTILINE | re.DOTALL)
    if not m or not m[1].strip():
        raise registru.Eroare(f"Secțiunea „## 2. Rangurile” lipsește din {cale.name}.")
    return cale.name, m[1].strip()


def reguli_suplimentare():
    clase_md = ", ".join(f"`{c}`" for c in apis.CLASE)
    return "\n".join([
        f"- **Clase Apis acceptate (listă închisă):** {clase_md}.",
        "- **Tipul cerinței (`tip`, listă închisă; importul refuză orice alt tip):** "
        + ", ".join(f"`{t}`" for t in registru.TIPURI_CERINTA) + ".",
        "- **Secțiunile din registru:** cele listate mai jos fără „proiect în Lucru” există deja (cuprinsul cărții). Le treci în `sectiuni` cu același `id`, `sursa`, `parinte`, `pagina_de` și `pagina_la`; importul le păstrează pe cele din registru. Subsecțiunile noi, în interiorul lor, primesc id-uri noi.",
        "- **Glosa și definiția Apis (fără dezvăluirea termenului):** glosa (cel mult ~6–8 cuvinte) și definiția (o propoziție, cel mult ~25 de cuvinte; fără cifre, decât dacă cifra identifică termenul) nu trebuie să conțină numele termenului sau rădăcina lui distinctivă (la părți de cuvânt, nici partea însăși: ex. *sub-* → „dedesubt”), deoarece la scriere în Tyto ar dezvălui răspunsul. Nu trimit la alt termen („alt nume pentru…”, „sinonim cu…”, „vezi…”; sinonimele se trec în `sinonime`) și nu sunt formulate ca întrebare.",
        "- **Enunțul grilei (fără trimiteri la sursă):** enunțul grilei nu trimite la carte, autor, tabel, figură sau pagină (nici la manual, ediție, capitol, secțiune sau schemă). Enunțul trebuie să fie autonom: include direct în enunț datele sau condițiile necesare judecării (de ex. valorile dintr-un tabel). Referința de pagină apare doar în câmpul `pagina` al cerinței și al fiecărei variante.",
        "- **Modulele la Date:** când subiectul nu are încă un modul propriu în *Modulele materiei*, asociază itemii de date cu cel mai apropiat modul existent din listă (nu inventa ID-uri din afara hărții).",
    ])


# Sarcina 179: Echipa/ a dirijorului, când stă în atelier (o pune dirijorul în mediu), și marcajul lăsat în
# Cognito/Echipa la mutare (primul rând: calea Echipa/ din atelier). Aceleași nume ca în Echipa/dirijor.py.
VAR_ECHIPA = "COGNITO_ECHIPA"
MARCAJ_MUTARE = "MUTAT_IN_ATELIER.md"


def dosar_echipa(dosar):
    """Echipa/ din care se ia fișa de import: COGNITO_ECHIPA (pusă de dirijor), altfel ținta marcajului de mutare
    din Cognito/Echipa, altfel Cognito/Echipa."""
    if os.environ.get(VAR_ECHIPA):
        return Path(os.environ[VAR_ECHIPA]).expanduser()
    echipa = Path(dosar) / "Echipa"
    marcaj = echipa / MARCAJ_MUTARE
    if marcaj.is_file():
        tinta = Path(marcaj.read_text(encoding="utf-8").partition("\n")[0].strip()).expanduser()
        if not tinta.is_absolute():
            raise registru.Eroare(f"Marcajul {marcaj} nu începe cu calea absolută a Echipa/ din atelier.")
        return tinta
    return echipa


def scrie_pachet(dosar, args, sursa, intervale_pag, mod, antet, context, pagini, semnale):
    fisa = (dosar_echipa(dosar) / "Import/FISA.md").read_text(encoding="utf-8").rstrip()
    nume_tyto, text_ranguri = criterii_ranguri(dosar)
    lucru = dosar / "Lucru"
    final = lucru / f"{sursa['id']}-p{formateaza_pagini_dosar(intervale_pag)}"
    if final.exists() or final.is_symlink():
        raise registru.Eroare(f"Pachetul există deja în {final}.")
    nume_json = {"capitol": "capitol.json", "sectiuni": "sectiuni.json"}.get(mod, "sectiune.json")
    cale_json = final / nume_json
    if not args.dosar:
        cale_json = cale_json.relative_to(dosar)
    dosar_proba = f" --dosar {shlex.quote(str(dosar))}" if args.dosar else ""
    instructiune = "\n".join([
        "1. Citește `pachet.md` și consultă scanurile indicate pentru pasajele folosite.",
        f"2. Scrie un singur JSON, `{nume_json}`, lângă pachet.",
        f"3. Din rădăcina Cognito, rulează `python3 Sistem/importa.py{dosar_proba} --proba {shlex.quote(str(cale_json))}` până trece.",
        "4. Lasă aplicarea pentru etapa următoare.",
        "5. Oprește-te după proba reușită.",
    ]) + "\n"

    lucru.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".pregateste-", dir=lucru) as tmp:
        pachet = Path(tmp) / "pachet"
        (pachet / "pagini").mkdir(parents=True)
        scanuri = randeaza_scanuri(dosar, sursa, semnale, pachet / "pagini")
        scan_md = [f"- [p. {p} (PDF {pdf})](pagini/{nume})" for p, (pdf, nume) in scanuri.items()]
        blocuri = ["\n\n".join(antet), "## Fișa de import\n\n" + fisa,
                   "## Reguli suplimentare de producție\n\n" + reguli_suplimentare(),
                   f"## Criteriile rangurilor ({nume_tyto} §2)\n\n{text_ranguri}",
                   bloc("Pagini de verificat pe scan", scan_md, "Semnalările OCR nu indică pagini de verificat."), *context,
                   "## Textul paginilor și semnalările OCR"]
        for p, continut in pagini.items():
            blocuri.append(f"### p. {p}\n\n" + "\n".join(f"> {linie}" for linie in continut.splitlines()))
            note = []
            for r in semnale.get(p, []):
                loc = "Pagina întreagă" if r["linie"] == "0" else f"Linia {r['linie']}"
                nota = f"- {loc} · PDF {r['PDF']} — {r['motiv']}"
                if r.get("încredere"):
                    nota += f" (încredere OCR {r['încredere']})"
                if r["fragment"]:
                    nota += f" — {r['fragment']}"
                note.append(nota)
            blocuri.append("Semnalări OCR\n\n" + ("\n".join(note) or "Nicio semnalare în fișierul OCR."))
        text_md = "\n\n".join(blocuri) + "\n"
        (pachet / "pachet.md").write_text(text_md, encoding="utf-8")
        (pachet / "instructiune.md").write_text(instructiune, encoding="utf-8")
        pachet.rename(final)

    estimare = (len(text_md) + len(instructiune) + 3) // 4
    return f"{final.relative_to(dosar)} · ~{estimare} tokeni text (caractere / 4) · {len(scanuri)} imagini"


def descrie_sectiune(s, in_baza):
    parinte = f" · părinte `{s['parinte']}`" if s.get("parinte") else ""
    reper = "" if in_baza else " · proiect în Lucru"
    return f"- `{s['id']}` — {s.get('titlu', '')} (p. {s['pagina_de']}–{s['pagina_la']}){parinte}{reper}"


def pregateste(dosar, args):
    apis_reg = apis.citeste_registru(dosar)
    proiecte, avertismente = citeste_proiecte(dosar)
    with tempfile.TemporaryDirectory(prefix="cognito-pregateste-") as tmp:
        copie = Path(tmp)
        (copie / "Sistem").mkdir()
        importa.continut_sqlite(dosar, copie / "Sistem")
        with closing(registru.deschide(copie, doar_citire=True)) as con:
            surse = [dict(s) for s in con.execute("SELECT * FROM surse ORDER BY id")]
            existente = {s["id"]: dict(s) for s in con.execute(
                "SELECT * FROM sectiuni ORDER BY sursa, pagina_de, ordine, id")}
            sectiuni = existente.copy()
            for _, sec, _, _, _, _ in proiecte:
                for s in sec:
                    sectiuni.setdefault(s["id"], s)
            i, numere_pagini, intervale_pag, capitol, alese, capitol_sec, mod, presupus = alege_intinderea(args, sectiuni)
            sursa = next((s for s in surse if s["id"] == i), None)
            if not sursa or not registru.ID_RE.fullmatch(i):
                raise registru.Eroare(f"Sursa {i} nu există în registru.")
            candidat = args.materie or Path(sursa["fisier"]).parent.name
            if args.materie and harta.module_harta_materiei(dosar, args.materie) is not None:
                # Fără potrivire parțială pentru o materie cerută explicit.
                materie = next((e["materie"] for e in apis_reg["elemente"]
                                if apis.norm(e["materie"]) == apis.norm(candidat)), candidat)
            else:
                materie = (apis.potriveste_materie(apis_reg, candidat) or candidat) if candidat else ""
            module = harta.module_harta_materiei(dosar, materie)
            if module is None:
                raise registru.Eroare(f"Nu găsesc harta materiei {materie or '(nedeterminată)'}. Specifică --materie.")
            termeni, cerinte, chei = istoric(con, sursa, capitol, sectiuni, existente.keys(),
                                            proiecte, apis_reg, avertismente)

    if len(alese) == 1:
        titlu = alese[0].get("titlu") or alese[0]["id"]
    elif len(alese) > 1:
        baza_titlu = (capitol_sec.get("titlu") or capitol_sec["id"]) if capitol_sec else sursa["titlu"]
        titlu = f"{baza_titlu} — {len(alese)} secțiuni"
    else:
        titlu = (capitol_sec.get("titlu") or capitol_sec["id"]) if (mod == "capitol" and capitol_sec) else sursa["titlu"]

    if mod == "capitol":
        scop = (f"Pachet de capitol întreg (pp. {capitol[0]}–{capitol[1]}). "
                "Produce toate secțiunile, termenii, cerințele, datele și grilele capitolului într-un singur JSON; "
                "profilul acoperă întregul capitol.")
    elif mod == "sectiuni" and alese:
        scop = (f"Pachet pentru {len(alese)} secțiuni din capitolul pp. {capitol[0]}–{capitol[1]}. "
                "Produce toate secțiunile incluse într-un singur JSON; "
                "profilul acoperă cerințele și grilele acestui pachet.")
    else:
        scop = (f"Capitolul cuprinde pp. {capitol[0]}–{capitol[1]}. "
                "Profilul JSON-ului acoperă cerințele și grilele produse pentru acest pachet.")

    antet = [f"# {titlu} · p. {formateaza_pagini_titlu(intervale_pag)}",
             f"Materia **{materie}** · Sursa `{i}` · {sursa['autor']} · {sursa['editia'] or sursa['an'] or ''}",
             scop,
             "Pentru proba producătorului urmează `instructiune.md`. Aplicarea menționată în fișă are loc în etapa următoare."]
    if presupus:
        antet.append("Intervalul cerut a fost tratat ca întinderea capitolului. Pentru o secțiune dintr-un capitol nou, dă limitele capitolului cu `--capitol`.")

    pagini, semnale = citeste_pagini(dosar, sursa, numere_pagini)
    apis_md = [f"- `{e['id']}` — {e['element']} (p. {', '.join(map(str, pp))})"
               for e, pp in apis_in_text(apis_reg["elemente"], pagini)]
    sectiuni_md = []
    for s in sectiuni.values():
        if s["sursa"] != i:
            continue
        in_baza = s["id"] in existente
        if not in_baza and not cuprinde(capitol, intindere(s)):
            continue
        sectiuni_md.append(descrie_sectiune(s, in_baza))

    sectiuni_incluse = []
    if len(alese) > 1:
        sectiuni_incluse = alese
    elif mod == "capitol":
        sectiuni_incluse = [
            s for s in sectiuni.values()
            if s["sursa"] == i and cuprinde(capitol, intindere(s))
        ]

    istoric_md = [f"- `{i}` — {nume} ({loc})" for i, (nume, loc) in sorted(termeni.items())]
    cerinte_md = [f"- `{j}` · `{c['sectiune']}` · p. {c['pagina']} — {c.get('text') or '(text încă nescris)'}"
                  + (f" · `{c['element']}`" if c.get("element") else "")
                  + f" ({loc}{', exclusă' if c.get('exclusa') else ''})"
                  for j, (c, loc) in sorted(cerinte.items(), key=lambda x: (x[1][0]["pagina"], x[0]))]
    context = [bloc("ID-uri Apis întâlnite în text", apis_md, "Nicio potrivire normalizată."),
               bloc("Modulele materiei", (f"- `{j}` — {titlu}" for j, titlu in module), "Niciun modul în hartă."),
               bloc("Surse din registru", (f"- `{s['id']}` — {s['titlu']}" for s in surse), "Nicio sursă.")]
    if sectiuni_incluse:
        context.append(bloc("Secțiuni incluse în pachet",
                            [descrie_sectiune(s, s["id"] in existente) for s in sectiuni_incluse], ""))
    context.extend([
        bloc("Secțiuni ale sursei", sectiuni_md, "Nicio secțiune pentru sursă."),
        bloc("Termeni deja lucrați în capitol", istoric_md, "Niciun termen identificat pentru capitol."),
        bloc("Cerințe deja lucrate în capitol", cerinte_md, "Nicio cerință pentru capitol."),
        bloc("Distribuția cheilor în capitol", distributie(chei), ""),
    ])
    if avertismente:
        context.append(bloc("Observații la proiectele din Lucru", (f"- {a}" for a in avertismente), ""))
    return scrie_pachet(dosar, args, sursa, intervale_pag, mod, antet, context, pagini, semnale)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dosar", type=Path, help="folderul Cognito")
    parser.add_argument("--sursa", help="ID-ul sursei din registru")
    selectie = parser.add_mutually_exclusive_group(required=False)
    selectie.add_argument("--pagini", type=intervale, metavar="DE-LA[,DE-LA...]",
                          help="paginile tipărite din pachet; cere --sursa dacă --capitol nu dă un ID")
    selectie.add_argument("--sectiune", "--sectiuni", dest="sectiuni", action="extend", nargs="+", metavar="ID",
                          help="unul sau mai multe ID-uri de secțiuni din registru sau dintr-un proiect din Lucru")
    parser.add_argument("--capitol", metavar="DE-LA|ID",
                        help="capitol întreg (interval DE-LA sau ID de capitol) ori limitele capitolului pentru --pagini/--sectiune")
    parser.add_argument("--materie", help="materia, dacă nu se poate deduce din calea sursei în Bibliotecă")
    args = parser.parse_args(argv)
    if not (args.pagini or args.sectiuni or args.capitol):
        parser.error("Specifică --capitol, --pagini sau --sectiune.")
    if args.pagini and not args.sursa and not args.capitol:
        parser.error("--pagini cere --sursa")
    try:
        print(pregateste(registru.dosar_cognito(args.dosar), args))
    except (OSError, ValueError, registru.Eroare, sqlite3.Error, csv.Error, subprocess.TimeoutExpired) as e:
        print(f"EROARE: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
