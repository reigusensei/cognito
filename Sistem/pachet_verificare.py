#!/usr/bin/env python3
"""Pregătește grile pentru verificare oarbă și transmite verdictul către registru."""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
import csv
from datetime import date
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata

sys.dont_write_bytecode = True
import registru


VERDICTE = "verdicte.json"
CHEIE = re.compile(r"A?B?C?D?E?")
INSTRUCTIUNI = f"""# Verificare oarbă a grilelor

1. Citește grilele, paginile și imaginile indicate mai jos. Rezolvă fiecare grilă din sursă și consemnează cheia în `cheia_din_sursa` din `{VERDICTE}`, ca litere (de exemplu `AC`). Folosește `""` dacă sursa nu susține nicio variantă.
2. În etapa de comparație, citește `propunere.json` și folosește cheile deja consemnate. Compară cheile, justificările și pasul decisiv cu sursa. Semnalele mecanice sunt indicii. Parafrazarea fidelă este validă.
3. Completează `verdict` (`ok`, `corectura` sau `respinsa`), `motiv` și `pagina` (număr tipărit). Folosește `ok` când cheia coincide și dovezile susțin grila. Pentru `corectura`, adaugă `variante_corectate`, doar cu variantele schimbate, fiecare cu `litera`, `text`, `corecta` (boolean), `justificare` și `pagina`. Folosește `respinsa` dacă grila cere refacere. Păstrează ID-urile și amprentele. Scrie doar în `{VERDICTE}`.

Textul OCR poate conține erori. Liniile marcate cu 0 se referă la întreaga pagină.
"""
TERMENI_COMUNI = set("acest aceasta aceste acela aceea astfel care ceea cele celor celelalte este fost fiind pentru poate prin precum sunt intre dintre catre toate unor unei unui numai timp sursa pagina descrie mentioneaza explica arata".split())
NUMAR_FORMULA = re.compile(
    r"(?<!\w)(?:\d*n\s*[+−–-]\s*\d+|\d+(?:[.,]\d+)?n?)(?!\w)"
    r"|[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻]|\b\w+\s*(?:[=<>≤≥±/%×^])\s*\w+"
)
CANTITATE = re.compile(r"\b\d+(?:[.,]\d+)?\s*(?:kb|bp|ore?|minute|secunde|zile)\b"
                       r"|\b\d+\s*%|\b\d+\s*,\s*[xy]{1,3}\b", re.I)
FIGURA = re.compile(r"\b(?:fig(?:ura|urii)?\.?|tabel(?:ul|ului)?)\s*(?:nr\.?\s*)?\d+", re.I)
FURNIZORI = {"google": ("gemini", "agy", "antigravity", "google"),
             "anthropic": ("claude", "opus", "sonnet", "haiku", "anthropic"),
             "openai": ("gpt", "codex", "openai", "chatgpt")}


def furnizor(model):
    """Furnizorul unui model după nume; None dacă numele nu e recunoscut sau e ambiguu."""
    text = (model or "").casefold()
    gasiti = {f for f, nume in FURNIZORI.items() if any(re.search(rf"\b{n}", text) for n in nume)}
    return gasiti.pop() if len(gasiti) == 1 else None


def refuza_acelasi_furnizor(grila, model):
    producator, verificator = furnizor(grila["generat_de"]), furnizor(model)
    if None in (producator, verificator):
        raise registru.Eroare(f"furnizorul lui {grila['generat_de']!r} sau al lui {model!r} nu e recunoscut.")
    if producator == verificator:
        raise registru.Eroare(f"grila a fost generată de {grila['generat_de']}; verificarea cere alt furnizor.")


def json_scrie(cale, doc):
    cale.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def json_citeste(cale):
    def obiect(perechi):
        rezultat = {}
        for cheie, valoare in perechi:
            if cheie in rezultat:
                raise registru.Eroare(f"{cale}: câmpul {cheie!r} apare de două ori.")
            rezultat[cheie] = valoare
        return rezultat

    return json.loads(cale.read_text(encoding="utf-8"), object_pairs_hook=obiect)


def alege(candidati, numar):
    """Eșantion determinist, cu prioritate pentru secțiunile și rangurile mai puțin reprezentate."""
    candidati = list(candidati)
    sectiuni, ranguri = Counter(), Counter()
    for _ in range(min(numar, len(candidati))):
        pozitie = min(range(len(candidati)),
                      key=lambda j: (sectiuni[candidati[j]["sectiune"]], ranguri[candidati[j]["rang"]]))
        rand = candidati.pop(pozitie)
        sectiuni[rand["sectiune"]] += 1
        ranguri[rand["rang"]] += 1
        yield rand["id"]


def termeni(text):
    simplu = unicodedata.normalize("NFKD", text.lower())
    simplu = "".join(c for c in simplu if not unicodedata.combining(c))
    return {w[:6] for w in re.findall(r"[^\W\d_]+", simplu)
            if len(w) >= 4 and w not in TERMENI_COMUNI}


def seamana(justificare, text):
    cauta = termeni(justificare)
    if not cauta:
        return bool(justificare.strip()) and justificare.casefold() in text.casefold()
    linii = [termeni(linie) for linie in text.splitlines() if linie.strip()]
    return any(len(cauta & set.union(*linii[j:j + 5])) / len(cauta) >= 0.5
               for j in range(len(linii)))


def scan_necesar(semnalari, texte_grila, pagina):
    teme = [(text, termeni(text)) for text in texte_grila]
    cantitati = {re.sub(r"\s+", "", m.lower()).replace(",", ".")
                 for text in texte_grila for m in CANTITATE.findall(text)}
    for rand in semnalari:
        fragment = rand.get("fragment") or ""
        if not fragment.strip() or fragment.strip() == str(pagina):
            continue
        figura = FIGURA.search(fragment)
        if figura:
            subiect = termeni(FIGURA.sub("", fragment))
            if any(len(subiect & tema) >= 2 for _, tema in teme):
                return True
            if any(m.casefold() == figura[0].casefold() for text, _ in teme for m in FIGURA.findall(text)):
                return True
            continue
        # Elimină numerotarea paragrafelor. Un număr ori o formulă din OCR
        # contează dacă grila folosește date cantitative pe aceeași temă.
        fragment = re.sub(r"^\d+(?:[.,]\d+)*[.)]\s+", "", fragment.strip())
        if any(re.sub(r"\s+", "", m.lower()).replace(",", ".") in cantitati for m in CANTITATE.findall(fragment)):
            return True
        subiect = termeni(fragment)
        if NUMAR_FORMULA.search(fragment) and any(
            subiect & tema and NUMAR_FORMULA.search(text) for text, tema in teme
        ):
            return True
    return False


def dosar_text(dosar, referinta):
    stem = Path(referinta["fisier"]).stem
    radacina = dosar / "Texte"
    candidati = (stem, stem.split(" - ", 1)[0], referinta["sursa"])
    return next((radacina / nume for nume in candidati if (radacina / nume).is_dir()),
                radacina / candidati[1])


class Scan:
    def __init__(self):
        self.executabil = None
        self.eroare_compilare = None

    def compileaza(self):
        executabil = Path(tempfile.mkdtemp(prefix="cognito-scan-")) / "randeaza_pagina"
        sursa = Path(__file__).with_name("randeaza_pagina.m")
        optiuni = ["-fobjc-arc", str(sursa), "-o", str(executabil), "-framework", "Foundation",
                   "-framework", "CoreGraphics", "-framework", "ImageIO"]
        try:
            self.ruleaza(["clang", *optiuni])
        except registru.Eroare:
            # Un Xcode sau CLT actualizat poate indica implicit un SDK prea nou pentru linker.
            sdk = Path(self.ruleaza(["xcrun", "--show-sdk-path"]).strip()).resolve()
            versiuni = sorted(sdk.parent.glob("MacOSX[0-9]*.sdk"), reverse=True)
            for alternativ in versiuni:
                if alternativ.resolve() == sdk:
                    continue
                try:
                    self.ruleaza(["clang", "-isysroot", str(alternativ), *optiuni])
                    return executabil
                except registru.Eroare:
                    continue
            raise
        return executabil

    def imagine(self, pdf, numar, destinatie, tipar, *, decupeaza_cotor=False):
        if not pdf.is_file():
            raise registru.Eroare(f"scanul {pdf} lipsește")
        if sys.platform == "darwin" and shutil.which("clang") and self.executabil is None and self.eroare_compilare is None:
            try:
                self.executabil = self.compileaza()
            except (registru.Eroare, OSError, subprocess.TimeoutExpired) as e:
                self.eroare_compilare = str(e)
        if self.executabil is not None:
            comanda = [str(self.executabil), str(pdf), str(numar), str(destinatie), str(tipar)]
            if decupeaza_cotor:
                comanda.append("--cotor")
        elif shutil.which("pdftoppm"):
            comanda = ["pdftoppm", "-f", str(numar), "-l", str(numar), "-scale-to", "1600",
                       "-png", "-singlefile", str(pdf), str(destinatie.with_suffix(""))]
        else:
            raise registru.Eroare(self.eroare_compilare or "este necesar clang pe macOS sau pdftoppm")
        self.ruleaza(comanda)
        if not destinatie.is_file():
            raise registru.Eroare("rendererul nu a produs imaginea")

    @staticmethod
    def ruleaza(comanda):
        executie = subprocess.run(comanda, capture_output=True, text=True, timeout=60)
        if executie.returncode:
            randuri = executie.stderr.strip().splitlines()
            mesaj = randuri[0] if randuri else f"cod {executie.returncode}"
            raise registru.Eroare(f"{Path(comanda[0]).name}: {mesaj}")
        return executie.stdout


def incarca_pagini(dosar, grile):
    pagini, semnalari, erori_ocr = {}, {}, {}
    for grila in grile:
        variante = grila["variante"]
        referinte = grila["referinte"]
        if len({r["sursa"] for r in referinte}) != 1:
            grila["pagini"] = []
            continue
        prima = referinte[0]
        sursa = prima["sursa"]
        folder = dosar_text(dosar, prima)
        if sursa not in semnalari:
            semnalari[sursa] = defaultdict(list)
            try:
                with (folder / "Semnalari.tsv").open(encoding="utf-8-sig", newline="") as fisier:
                    randuri = csv.DictReader(fisier, delimiter="\t", quoting=csv.QUOTE_NONE)
                    if not {"fișier", "PDF", "linie", "motiv", "fragment"} <= set(randuri.fieldnames or []):
                        raise ValueError("coloane lipsă din Semnalari.tsv")
                    for rand in randuri:
                        semnalari[sursa][rand["fișier"]].append(rand)
            except (OSError, ValueError, csv.Error) as e:
                erori_ocr[sursa] = str(e)
        numere = sorted({r["pagina"] for r in referinte} | {v["pagina"] for v in variante})
        grila["pagini"] = [(sursa, numar) for numar in numere]
        for numar in numere:
            cheie_pagina = sursa, numar
            if cheie_pagina not in pagini:
                cale = folder / f"p-{numar:03d}.txt"
                pagina = {"text": None, "fisier": cale.relative_to(dosar), "erori": [],
                          "ocr": semnalari[sursa][cale.name], "scan": False, "decalaje": set(),
                          "pdf": dosar.parent / "Biblioteca" / prima["fisier"]}
                try:
                    pagina["text"] = cale.read_text(encoding="utf-8").strip()
                    if not pagina["text"]:
                        pagina["erori"].append("fișierul paginii este gol")
                except (OSError, ValueError) as e:
                    pagina["erori"].append(f"pagina nu poate fi citită ({e.strerror if isinstance(e, OSError) else e})")
                if sursa in erori_ocr:
                    pagina["erori"].append(f"semnalările OCR nu pot fi citite ({erori_ocr[sursa]})")
                pagini[cheie_pagina] = pagina
            pagina = pagini[cheie_pagina]
            pagina["decalaje"].update(r["decalaj_pdf"] for r in referinte
                                      if r["pagina_de"] <= numar <= r["pagina_la"] and r["decalaj_pdf"] is not None)
            texte = [grila["enunt"], grila["pas_decisiv"] or ""]
            for v in variante:
                if v["pagina"] == numar:
                    texte += [f"{v['text']} {v['justificare']}"]
            pagina["scan"] |= scan_necesar(pagina["ocr"], texte, numar)
    return pagini


def pagini_markdown(pagini, destinatie):
    blocuri = ["## Pagini citate"]
    renderer = Scan()
    surse = {sursa: i for i, sursa in enumerate(sorted({sursa for sursa, _ in pagini}), 1)}
    for (sursa, numar), pagina in sorted(pagini.items()):
        ancora = f"{sursa}-p{numar:03d}"
        blocuri += [f'<a id="{ancora}"></a>\n\n### {sursa}, p. {numar}', f"`{pagina['fisier']}`"]
        if pagina["text"]:
            blocuri.append("\n".join(f"> {linie}" for linie in pagina["text"].splitlines()))
        else:
            blocuri.append("Textul OCR al paginii lipsește.")
        ocr = pagina["ocr"]
        if ocr:
            blocuri.append("Semnalări OCR\n\n" + "\n".join(
                f"- Linia {r['linie']}, PDF {r['PDF']} — {r['motiv']}"
                + (f" — {r['fragment']}" if r["fragment"] else "") for r in ocr))
        else:
            blocuri.append("Semnalări OCR indisponibile." if any("OCR" in e for e in pagina["erori"])
                           else "Fișierul OCR nu semnalează linii pentru această pagină.")
        if pagina["scan"]:
            numere_pdf = {int(r["PDF"]) for r in ocr if (r.get("PDF") or "").isdecimal()}
            if not numere_pdf:
                numere_pdf = {numar + decalaj for decalaj in pagina["decalaje"]}
            prefix = "" if len(surse) == 1 else f"s{surse[sursa]:02d}-"
            nume = f"{prefix}p{numar:03d}.png"
            try:
                if len(numere_pdf) != 1:
                    raise registru.Eroare("numărul paginii din PDF lipsește sau este ambiguu")
                renderer.imagine(pagina["pdf"], numere_pdf.pop(), destinatie / nume,
                                 numar if sursa == "pascanu2005" else 0)
                blocuri.append(f"![Scanul paginii {numar}]({nume})")
            except (registru.Eroare, OSError, subprocess.TimeoutExpired) as e:
                pagina["erori"].append(f"imaginea cerută de semnalările OCR lipsește ({e})")
                blocuri.append("Scan necesar pentru o semnalare OCR. Imaginea nu a putut fi extrasă.")
                blocuri.append(f"![Scanul necesar al paginii {numar}]({nume})")
    return blocuri


def cheie_variante(variante):
    return "".join(sorted(v["litera"] for v in variante if v["corecta"]))


def propunere(grile, pagini, semnale_item):
    propuneri = {}
    semnale = list(semnale_item)
    for grila in grile:
        i = grila["id"]
        propuneri[i] = {"amprenta": grila["amprenta"], "cheie": cheie_variante(grila["variante"]),
                        "pas_decisiv": grila["pas_decisiv"], "justificari": [
                            {k: v[k] for k in ("litera", "justificare", "pagina")} for v in grila["variante"]]}
        if not grila["pagini"]:
            semnale.append(f"{i} · pagină · sursă nedeterminată")
            continue
        sursa = grila["pagini"][0][0]
        for v in grila["variante"]:
            text = pagini[sursa, v["pagina"]]["text"]
            if text and not seamana(v["justificare"], text):
                semnale.append(f"{i}, {v['litera']}, p. {v['pagina']} · justificare · "
                               "potrivire textuală slabă; verifică sensul în sursă")
    semnale.extend(f"{sursa}, p. {n} · pagină · {e}" for (sursa, n), p in sorted(pagini.items())
                   for e in p["erori"])
    for grila in grile:
        i = grila["id"]
        proprii = [s for s in semnale if s.startswith((f"{i} ·", f"{i},"))]
        for sursa, n in grila["pagini"]:
            proprii += [s for s in semnale if s.startswith(f"{sursa}, p. {n} ·")]
            if pagini[sursa, n]["scan"]:
                proprii.append(f"{sursa}, p. {n} · OCR · semnalare OCR pe tema grilei; scanul e în pachet")
        propuneri[i]["semnale"] = proprii
    return {"grile": propuneri, "semnale_mecanice": semnale}


def dezvaluie(dosar, pachet):
    pachet = pachet.resolve()
    if pachet.parent != (dosar / "Lucru").resolve() or not (pachet / "pachet.md").is_file():
        raise registru.Eroare("Pachetul trebuie să se afle în Lucru/.")
    verdicte = json_citeste(pachet / VERDICTE)
    if not isinstance(verdicte, dict) or not verdicte or any(
        not registru.ID_RE.fullmatch(i) or not isinstance(v, dict)
        or not isinstance(v.get("cheia_din_sursa"), str) or not CHEIE.fullmatch(v["cheia_din_sursa"])
        for i, v in verdicte.items()
    ):
        raise registru.Eroare("Cheile din sursă trebuie consemnate înainte de dezvăluire.")
    grile, semnale = [], []
    with closing(registru.deschide(dosar, doar_citire=True)) as con:
        con.execute("BEGIN")
        for i, v in verdicte.items():
            grila = registru.verifica_amprenta_grilei(con, i, v.get("amprenta"))
            grile.append({**grila, "amprenta": v["amprenta"]})
            semnale.extend(f"{i} · format · {e}" for e in registru.verifica_item(con, i))
    print(json.dumps(propunere(grile, incarca_pagini(dosar, grile), semnale), ensure_ascii=False))


def pregateste(dosar, a):
    with closing(registru.deschide(dosar, doar_citire=True)) as con:
        con.execute("BEGIN")
        candidati = registru.grile_nesigure(con, a.profil, a.id_uri or ())
        if a.id_uri:
            eligibile = {r["id"] for r in candidati}
            lipsa = dict.fromkeys(i for i in a.id_uri if i not in eligibile)
            if lipsa:
                raise registru.Eroare("ID-uri fără grilă nesigură eligibilă: " + ", ".join(lipsa))
        if not candidati:
            raise registru.Eroare("Filtrul nu găsește grile nesigure.")
        grile, semnale_item = [], []
        for i in alege(candidati, a.numar or len(candidati)):
            grila = registru.versiune_grila(con, i)
            grila["amprenta"] = registru.amprenta_grilei(grila)
            grile.append(grila)
            if not a.fara_propunere:  # fără propunere, formatul îl verifică `dezvaluie`
                semnale_item +=[f"{i} · format · {e}" for e in registru.verifica_item(con, i)]
        if a.verificator:
            refuzate = []
            for grila in grile:
                try:
                    refuza_acelasi_furnizor(grila, a.verificator)
                except registru.Eroare:
                    refuzate.append(f"{grila['id']} ({grila['generat_de']})")
            if refuzate:
                raise registru.Eroare(f"verificatorul {a.verificator} are același furnizor ca producătorul: "
                                      + ", ".join(refuzate))
    pagini = incarca_pagini(dosar, grile)
    lucru = dosar / "Lucru"
    lucru.mkdir(exist_ok=True)
    for n in range(1, sys.maxsize):
        destinatie = lucru / f"verificare-{date.today()}-{n}"
        try:
            destinatie.mkdir()
            break
        except FileExistsError:
            continue

    scrie_pachet(grile, pagini, destinatie)
    fisiere = ["pachet.md", VERDICTE]
    raport = f"{len(list(destinatie.glob('*.png')))} imagini"
    if not a.fara_propunere:
        doc = propunere(grile, pagini, semnale_item)
        json_scrie(destinatie / "propunere.json", doc)
        fisiere.append("propunere.json")
        raport += f", {len(doc['semnale_mecanice'])} semnale mecanice"
    print(f"{destinatie}\n{len(grile)} din {len(candidati)} grile, {len(pagini)} pagini, {raport}.")
    for nume in fisiere:
        caractere = len((destinatie / nume).read_text(encoding="utf-8"))
        print(f"{nume}: {caractere} caractere, ~{caractere / 4:.0f} tokeni.")


def scrie_pachet(grile, pagini, destinatie):
    """pachet.md (grilele fără chei, paginile, scanurile) și șablonul verdictelor, în `destinatie`."""
    blocuri, verdicte = [INSTRUCTIUNI.rstrip(), "## Grile"], {}
    for grila in grile:
        i, amprenta = grila["id"], grila["amprenta"]
        blocuri += [f"### {i} · rang {grila['rang']}", f"Amprentă `{amprenta}`", grila["enunt"]]
        blocuri.append("\n".join(f"- **{v['litera']}.** {v['text']}" for v in grila["variante"]))
        legaturi = [f"[{sursa}, p. {n}](#{sursa}-p{n:03d})" for sursa, n in grila["pagini"]]
        blocuri.append("Pagini citate · " + (", ".join(legaturi) if legaturi else "sursă nedeterminată"))
        verdicte[i] = {"cheia_din_sursa": None, "verdict": None, "motiv": None,
                       "pagina": None, "amprenta": amprenta}

    blocuri += pagini_markdown(pagini, destinatie)
    pachet = "\n\n".join(blocuri) + "\n"
    (destinatie / "pachet.md").write_text(pachet, encoding="utf-8")
    json_scrie(destinatie / VERDICTE, verdicte)


def copie_baza(dosar, tinta):
    """Copia consistentă a bazei (API-ul de backup SQLite, din o conexiune doar de citire) în tinta/Sistem/."""
    sursa = registru.cale_baza(dosar)
    if not sursa.is_file():
        raise registru.Eroare(f"Baza {sursa} nu există.")
    (tinta / "Sistem").mkdir(parents=True)
    with closing(registru.conecteaza(sursa, doar_citire=True)) as con, \
            closing(registru.sqlite3.connect(registru.cale_baza(tinta))) as copie:
        con.backup(copie)
        # Copia rămâne fără -wal/-shm: altfel deschiderea ei doar pentru citire nu reușește.
        copie.execute("PRAGMA journal_mode = DELETE")
    return tinta


def grile_verificate(con, profil):
    """Grilele verificate (și neînlocuite) ale profilului, în ordinea familiilor."""
    if not registru.exista(con, "profiluri", profil):
        raise registru.Eroare(f"Profilul {profil} nu există.")
    return list(con.execute("""SELECT i.id, i.rang, c.sectiune FROM itemi i JOIN cerinte c ON c.id = i.familie
                               WHERE i.tip = 'grila' AND i.stare = 'verificat' AND i.inlocuit_de IS NULL
                                 AND i.id IN (SELECT item FROM profil_itemi WHERE profil = ?)
                               ORDER BY i.familie, i.nr_familie""", (profil,)))


def comparatie(dosar, a):
    """Pachetul orb pentru comparația verificatorilor: grilele deja verificate ale profilului, citite dintr-o
    copie temporară a bazei. Cheile verificate merg în `--referinta`, în afara pachetului. Nu scrie în date."""
    destinatie, referinta = a.destinatie.resolve(), a.referinta.resolve()
    if destinatie in referinta.parents:
        raise registru.Eroare("Referința nu poate sta în pachet: verificatorii ar vedea cheile.")
    if destinatie.exists() and (not destinatie.is_dir() or any(destinatie.iterdir())):
        raise registru.Eroare(f"{destinatie} există și nu e un dosar gol.")
    with tempfile.TemporaryDirectory(prefix="cognito-comparatie-") as tmp:
        with closing(registru.deschide(copie_baza(dosar, Path(tmp)), doar_citire=True)) as con:
            con.execute("BEGIN")
            candidati = grile_verificate(con, a.profil)
            if not candidati:
                raise registru.Eroare(f"Profilul {a.profil} nu are grile verificate.")
            grile = []
            for i in alege(candidati, a.numar or len(candidati)):
                grila = registru.versiune_grila(con, i)
                grila["amprenta"] = registru.amprenta_grilei(grila)
                grila["verificat_de"] = con.execute("SELECT verificat_de FROM itemi WHERE id = ?", (i,)).fetchone()[0]
                grile.append(grila)
    pagini = incarca_pagini(dosar, grile)
    destinatie.mkdir(parents=True, exist_ok=True)
    scrie_pachet(grile, pagini, destinatie)
    referinta.parent.mkdir(parents=True, exist_ok=True)
    json_scrie(referinta, {g["id"]: {"cheie": cheie_variante(g["variante"]), "amprenta": g["amprenta"],
                                     "generat_de": g["generat_de"], "verificat_de": g.pop("verificat_de"),
                                     "pagini": [f"{sursa}, p. {n}" for sursa, n in g["pagini"]]} for g in grile})
    print(f"{destinatie}\n{len(grile)} din {len(candidati)} grile verificate, {len(pagini)} pagini, "
          f"{len(list(destinatie.glob('*.png')))} imagini.")


def corectura_grila(grila, modificari, cheie, motiv):
    if not isinstance(modificari, list) or not modificari:
        raise registru.Eroare("corectura cere o listă `variante_corectate`.")
    originale = {v["litera"]: v for v in grila["variante"]}
    variante = originale.copy()
    schimbate = set()
    for v in modificari:
        if not isinstance(v, dict) or set(v) != {"litera", "text", "corecta", "justificare", "pagina"}:
            raise registru.Eroare("fiecare variantă corectată cere litera, text, corecta, justificare și pagina.")
        litera = v["litera"]
        if not isinstance(litera, str) or litera not in registru.LITERE or len(litera) != 1 or litera in schimbate:
            raise registru.Eroare("variantele corectate trebuie să aibă litere distincte din A–E.")
        if type(v["corecta"]) is not bool or type(v["pagina"]) is not int:
            raise registru.Eroare(f"{litera}: corecta trebuie să fie boolean, iar pagina număr întreg.")
        text = registru.text_cerut(v, "text", litera)
        justificare = registru.text_cerut(v, "justificare", litera)
        variante[litera] = {**v, "text": text, "justificare": justificare}
        schimbate.add(litera)
    rezultat = [variante[l] for l in registru.LITERE if l in variante]
    if rezultat == grila["variante"]:
        raise registru.Eroare("corectura nu schimbă nicio variantă.")
    if list(sorted(variante)) != list(registru.LITERE) or not 1 <= len(cheie_variante(rezultat)) <= 4:
        raise registru.Eroare("grila corectată cere variantele A–E și între una și patru variante corecte.")
    referinte = grila["referinte"]
    if not referinte or any(r["exclusa"] is not None for r in referinte):
        raise registru.Eroare("grila trebuie să aibă cerințe active.")
    for v in rezultat:
        litera = v["litera"]
        if litera in originale and v["text"] == originale[litera]["text"] and bool(v["corecta"]) != (litera in cheie):
            raise registru.Eroare(f"{litera}: verdictul variantei păstrate contrazice cheia din sursă.")
        if not any(r["pagina_de"] <= v["pagina"] <= r["pagina_la"] for r in referinte):
            raise registru.Eroare(f"{v['litera']}: pagina corecturii e în afara secțiunilor grilei.")
    return {"id": grila["id"], "variante": rezultat, "motiv": motiv}


def actiune_verdict(dosar, i, v, model):
    if not registru.ID_RE.fullmatch(i) or not isinstance(v, dict):
        raise registru.Eroare("intrarea trebuie să asocieze ID-ul grilei cu un obiect de verdict.")
    verdict = v.get("verdict")
    if verdict is None:
        return None, "necompletat"
    if verdict not in ("ok", "corectura", "respinsa"):
        raise registru.Eroare("verdictul trebuie să fie ok, corectura sau respinsa.")
    if verdict != "corectura" and v.get("variante_corectate"):
        raise registru.Eroare("variantele corectate cer verdictul corectura.")
    cheie = v.get("cheia_din_sursa")
    if not isinstance(cheie, str) or not CHEIE.fullmatch(cheie):
        raise registru.Eroare("cheia_din_sursa cere litere distincte din A–E, în ordine alfabetică.")
    motiv = registru.text_cerut(v, "motiv", i)
    pagina = v.get("pagina")
    if type(pagina) is not int or pagina < 1:
        raise registru.Eroare("pagina trebuie să fie un număr tipărit pozitiv.")
    amprenta = v.get("amprenta")
    if not isinstance(amprenta, str) or not re.fullmatch(r"[a-f0-9]{64}", amprenta):
        raise registru.Eroare("amprenta grilei lipsește sau are format invalid.")

    nota = f"Verificare în pachet de {model}, p. {pagina}, cheia din sursă {cheie or 'fără răspuns'}: {motiv}"
    with closing(registru.deschide(dosar, doar_citire=True)) as con:
        con.execute("BEGIN")
        grila = registru.verifica_amprenta_grilei(con, i, amprenta)
        refuza_acelasi_furnizor(grila, model)
        if verdict == "respinsa":
            return None, f"respinsă în raport, p. {pagina} — {motiv}"
        if verdict == "corectura":
            doc = corectura_grila(grila, v.get("variante_corectate"), cheie, nota)

            def corecteaza(con):   # ca `registru.py item corecteaza - --amprenta=…`, în tranzacția lotului
                registru.verifica_amprenta_grilei(con, i, amprenta)
                registru.scrie_item(con, doc, corectare=True)
            return corecteaza, "corectură, rămâne nesigură"
        if not 1 <= len(cheie) <= 4 or cheie != cheie_variante(grila["variante"]):
            raise registru.Eroare("verdictul ok contrazice cheia din sursă.")
        erori = registru.verifica_item(con, i)
        if erori:
            raise registru.Eroare("registrul refuză grila: " + ", ".join(erori))

    def verifica(con):   # ca `registru.py item verifica ID --amprenta=… --de=… --nota=…`, în tranzacția lotului
        registru.verifica_amprenta_grilei(con, i, amprenta)
        registru.verifica_de_celalalt(con, i, model, nota)
    return verifica, "verificare ok"


def aplica(dosar, a):
    """Toate verdictele valide ale lotului se scriu într-o singură tranzacție (o singură copie a bazei): o eroare
    la scriere sau o oprire la mijloc nu lasă lotul pe jumătate. Verdictele refuzate la verificare nu opresc lotul."""
    model = a.de.strip()
    if not model:
        raise registru.Eroare("--de cere numele modelului care a verificat grilele.")
    verdicte = json_citeste(a.verdicte)
    if not isinstance(verdicte, dict):
        raise registru.Eroare("verdicte.json trebuie să fie un obiect indexat după ID-ul grilei.")
    randuri, scrieri, refuzate = [], [], 0
    for i, v in verdicte.items():
        try:
            scrie, mesaj = actiune_verdict(dosar, i, v, model)
        except registru.Eroare as e:
            randuri.append(f"REFUZAT {i}: {e}")
            refuzate += 1
            continue
        if scrie:
            scrieri.append((i, scrie, mesaj))
            randuri.append((i, mesaj))
        else:
            randuri.append(f"RAPORT {i}: {mesaj}")
    anulat = None
    if scrieri and not a.proba:
        curenta = None
        try:
            with registru.Scriere(dosar) as con:
                for curenta, scrie, _ in scrieri:
                    scrie(con)
        except (registru.Eroare, registru.sqlite3.Error) as e:
            anulat = (f"lotul s-a oprit la {curenta}: {e}" if curenta else f"lotul nu a pornit: {e}") + \
                " Nimic din lot nu s-a scris."
    for r in randuri:
        if isinstance(r, str):
            print(r, flush=True)
        elif anulat:
            print(f"REFUZAT {r[0]}: {anulat}", flush=True)
        else:
            print(f"{'PROBĂ' if a.proba else 'OK'} {r[0]}: {r[1]}", flush=True)
    if anulat:
        refuzate += len(scrieri)
        print(f"0 scrieri efectuate, {refuzate} refuzate (lotul anulat).")
    else:
        print(f"{len(scrieri)} {'scrieri propuse' if a.proba else 'scrieri efectuate'}, {refuzate} refuzate.")
    return int(refuzate > 0)


def numar_pozitiv(text):
    try:
        n = int(text)
    except ValueError:
        n = 0
    if n < 1:
        raise argparse.ArgumentTypeError("dă un număr întreg pozitiv")
    return n


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dosar", help="folderul Cognito")
    comenzi = parser.add_subparsers(dest="comanda", required=True)
    preg = comenzi.add_parser("pregateste", help="scrie pachetul în Lucru/")
    selector = preg.add_mutually_exclusive_group(required=True)
    selector.add_argument("--profil")
    selector.add_argument("--id-uri", nargs="+", metavar="ID")
    preg.add_argument("--numar", type=numar_pozitiv, metavar="N")
    preg.add_argument("--fara-propunere", action="store_true", help="pregătește etapa de rezolvare din sursă")
    preg.add_argument("--verificator", metavar="MODEL",
                      help="refuză pachetul dacă o grilă e produsă de același furnizor")
    dez = comenzi.add_parser("dezvaluie", help="scrie la ieșirea standard propunerea după consemnarea cheilor")
    dez.add_argument("pachet", type=Path)
    apl = comenzi.add_parser("aplica", help="verifică amprentele și transmite verdictele la registru")
    apl.add_argument("verdicte", type=Path)
    apl.add_argument("--de", required=True, metavar="MODEL")
    apl.add_argument("--proba", action="store_true", help="arată scrierile propuse fără să modifice baza")
    cmp = comenzi.add_parser("comparatie", help="pachetul orb al grilelor deja verificate, dintr-o copie a bazei")
    cmp.add_argument("--profil", required=True)
    cmp.add_argument("--numar", type=numar_pozitiv, metavar="N")
    cmp.add_argument("--destinatie", type=Path, required=True, help="dosarul pachetului (nou sau gol)")
    cmp.add_argument("--referinta", type=Path, required=True, help="JSON cu cheile verificate, în afara pachetului")
    for comanda in (preg, dez, apl, cmp):
        comanda.add_argument("--dosar", default=argparse.SUPPRESS, help="folderul Cognito")
    a = parser.parse_args()
    dosar = registru.dosar_cognito(a.dosar)
    if a.comanda == "pregateste":
        pregateste(dosar, a)
        return 0
    if a.comanda == "comparatie":
        comparatie(dosar, a)
        return 0
    if a.comanda == "dezvaluie":
        dezvaluie(dosar, a.pachet)
        return 0
    return aplica(dosar, a)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (registru.Eroare, registru.sqlite3.Error, OSError, ValueError) as e:
        sys.exit(f"EROARE: {e}")
