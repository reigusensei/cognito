#!/usr/bin/env python3
"""Extrage candidați Apis din pagini OCR, prin instanța locală Ollama."""
import argparse
import json
from pathlib import Path
import re
import sys
import time
import unicodedata
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

SISTEM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SISTEM))
from apis import cheie_element, forme_parte

MODEL = "apis-local-v2:latest"
CONTEXT = 8192
TIPURI = ("termen", "notiune", "parte")
CAMPI = {
    "termen": {"type": "string"},
    "tip": {"type": "string", "enum": TIPURI},
    "pagina": {"type": "integer"},
    "fragment": {"type": "string"},
}
SCHEMA = {
    "type": "object", "required": ["candidati"], "additionalProperties": False,
    "properties": {"candidati": {"type": "array", "items": {
        "type": "object", "required": list(CAMPI), "additionalProperties": False,
        "properties": CAMPI,
    }}},
}


def interval(text):
    m = re.fullmatch(r"([0-9]+)(?:-([0-9]+))?", text)
    if m:
        inceput, sfarsit = int(m[1]), int(m[2] or m[1])
        if 1 <= inceput <= sfarsit:
            return range(inceput, sfarsit + 1)
    raise ValueError("Pagini trebuie să fie o pagină tipărită sau un interval, de exemplu 51-57.")


def citeste_pagini(dosar, pagini):
    texte = {}
    for pagina in pagini:
        cale = dosar / f"p-{pagina:03d}.txt"
        text = " ".join(unicodedata.normalize("NFC", cale.read_text(encoding="utf-8-sig")).split())
        if not text:
            raise ValueError(f"Pagina {pagina} este goală: {cale}")
        texte[pagina] = text
    return texte


def index_registru(cale):
    elemente = json.loads(cale.read_text(encoding="utf-8"))["elemente"]
    index = {}
    for element in elemente:
        nume, tip = element["element"], element["tip"]
        forme = [nume, element.get("nume_lexic") or nume]
        if tip == "parte":
            forme.extend(sorted(forme_parte(nume)))
        for forma in forme:
            index.setdefault(cheie_element(forma, tip), set()).add(nume)
    return {cheie: sorted(nume) for cheie, nume in index.items()}


def cere(pagina, text, num_ctx):
    cerere = {
        "model": MODEL, "stream": False, "think": False, "format": SCHEMA,
        "options": {"temperature": 0, "num_ctx": num_ctx},
        "messages": [{"role": "user", "content": f"Pagina tipărită {pagina}\n\n{text}"}],
    }
    req = Request("http://127.0.0.1:11434/api/chat", json.dumps(cerere).encode(),
                  {"Content-Type": "application/json"})
    try:
        with build_opener(ProxyHandler({})).open(req, timeout=180) as raspuns:
            date = json.load(raspuns)
    except HTTPError as e:
        raise ValueError(f"Ollama HTTP {e.code}: {e.read(400).decode(errors='replace')}") from e
    if not isinstance(date, dict) or date.get("done") is not True or date.get("done_reason") == "length":
        raise ValueError("Ollama a întors un răspuns incomplet.")
    mesaj = json.loads(date["message"]["content"])
    if not isinstance(mesaj, dict) or mesaj.keys() != {"candidati"} or not isinstance(mesaj["candidati"], list):
        raise ValueError("Ollama nu a întors lista de candidați.")
    return mesaj["candidati"], date.get("prompt_eval_count"), date.get("eval_count")


def verifica_candidat(candidat, pagina, text):
    if not isinstance(candidat, dict) or candidat.keys() != CAMPI.keys():
        return None, "câmpuri nevalide"
    if type(candidat["pagina"]) is not int or candidat["pagina"] != pagina:
        return None, "pagină diferită de cea cerută"
    termen, tip, fragment = (candidat[camp] for camp in ("termen", "tip", "fragment"))
    if tip not in TIPURI or any(not isinstance(s, str) or not s.strip() or s.strip() != s
                               for s in (termen, fragment)):
        return None, "termen, tip sau fragment nevalid"
    if fragment not in text:
        return None, "fragmentul nu apare exact în OCR"
    potrivire = re.search(rf"(?<![^\W_]){re.escape(termen)}(?![^\W_])", fragment, re.IGNORECASE)
    if not potrivire:
        return None, "termenul nu apare întreg în fragment"
    return {**candidat, "termen": potrivire[0]}, None


def extrage(texte, cunoscute, num_ctx):
    inceput = time.monotonic()
    rezultate, pagini, respinse = {}, [], []
    intrare, iesire = [], []
    for pagina, text in texte.items():
        start = time.monotonic()
        try:
            candidati, tokeni_intrare, tokeni_iesire = cere(pagina, text, num_ctx)
        except (OSError, KeyError, TypeError, ValueError) as e:
            raise ValueError(f"Pagina {pagina}: {e}") from e
        intrare.append(tokeni_intrare)
        iesire.append(tokeni_iesire)
        vazute = set()
        for propunere in candidati:
            candidat, motiv = verifica_candidat(propunere, pagina, text)
            if motiv:
                respinse.append({"pagina": pagina, "motiv": motiv, "candidat": propunere})
                continue
            nume, tip = candidat["termen"], candidat["tip"]
            cheie = cheie_element(nume, tip)
            if cheie in vazute:
                respinse.append({"pagina": pagina, "motiv": "duplicat pe pagină", "candidat": candidat})
                continue
            vazute.add(cheie)
            inregistrare = rezultate.setdefault(cheie, {
                "potriviri_registru": cunoscute.get(cheie, []), "aparitii": [],
            })
            inregistrare["aparitii"].append(candidat)
        pagini.append({"pagina": pagina, "secunde": round(time.monotonic() - start, 2),
                       "propuneri": len(candidati), "validate_ocr": len(vazute)})
    return {
        "model": MODEL, "num_ctx": num_ctx, "secunde": round(time.monotonic() - inceput, 2),
        "tokeni_intrare": sum(intrare) if all(type(n) is int for n in intrare) else None,
        "tokeni_iesire": sum(iesire) if all(type(n) is int for n in iesire) else None,
        "pagini": pagini, "candidati": list(rezultate.values()), "respinse": respinse,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--text-ocr", required=True, type=Path, help="directorul fișierelor p-NNN.txt")
    parser.add_argument("--pagini", required=True, help="număr tipărit sau interval, de exemplu 51-57")
    parser.add_argument("--registru", type=Path, default=SISTEM / "registru_apis.json")
    parser.add_argument("--num-ctx", type=int, default=CONTEXT)
    a = parser.parse_args()
    if a.num_ctx < 1:
        parser.error("--num-ctx trebuie să fie pozitiv.")
    try:
        texte = citeste_pagini(a.text_ocr, interval(a.pagini))
        raport = extrage(texte, index_registru(a.registru), a.num_ctx)
        raport["dosar_ocr"] = str(a.text_ocr.resolve())
    except (OSError, KeyError, TypeError, ValueError) as e:
        print(f"Apis local: {e}", file=sys.stderr)
        return 1
    print(json.dumps(raport, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
