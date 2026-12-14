#!/usr/bin/env python3
"""apis.py — registrul Apis: dicționarul comun, cu tot ce a intrat vreodată în el.

Registrul (Sistem/registru_apis.json, în folderul Cognito) ține părțile de cuvânt, termenii decodabili,
noțiunile și capcanele de la toate materiile, fiecare o singură dată, și loturile: un lot = elementele noi
aduse de un material, în ordinea de citire. Lotul n-are nume: e „[materie]#[nr]”.
Apis îl citește înainte de un lot nou, ca să nu repete ce există. Aplicația Tyto îl afișează
în Dicționar (pe clase și categorii) și la materialele deschise (loturile, în ordinea lor) și îl folosește la Test.

Comenzi:
  format                         șablonul JSON pentru `adauga`
  lot "MATERIE" --sursa ID --pagini DE-LA [--sursa ID --pagini DE-LA …] [--surse S]
                                 deschide lotul nou al materiei (următorul număr); `adauga` scrie în el.
                                 --sursa = id-ul din `surse` (cognito.db, `registru.py sursa lista`),
                                 --pagini = paginile tipărite (51-57; 51 = o pagină): acoperirea lotului;
                                 --surse = descrierea în cuvinte
  lot "MATERIE" --reface [--sursa ID --pagini DE-LA …]
                                 golește ultimul lot al materiei, ca să fie scris din nou (acoperirea rămâne,
                                 dacă nu dai alta)
  lot "MATERIE" --nr N --sursa ID --pagini DE-LA [--surse S]
                                 pune sau înlocuiește acoperirea lotului N, fără să-i atingă elementele
  adauga FIȘIER.json [--doar-verifica]
                                 verifică o bucată (elementele în ordinea de citire) și o pune la sfârșitul
                                 ultimului lot al materiei
  loturi ["MATERIE"]             loturile, cu sursele, numărul de elemente și starea din Tyto
  lista [--tip T] [--materie M]  elementele cunoscute, doar numele, pe tipuri (pentru Apis, la pornire)
  cauta TEXT [TEXT …]            caută elemente după nume, cu sensul, clasa și lotul lor
  elemente [MATERIE|random] [--lot N] [--clasa C]
                                 elementele, cu id și sens (fără materie: tot registrul)
  verifica [MATERIE]             controlul gloselor (rulează singur și la `adauga` și `completeaza`)
  fise [MATERIE] [--lot N]       Apis tyto: elementele fără fișă completă (glosă, definiție, clasă, categorie)
  completeaza FIȘIER.json [--doar-verifica]
                                 Apis tyto: scrie fișele (glosa, definitie, clasa, categorie, forma_lunga, nume_lexic, sinonime…)
  simuleaza [MATERIE] [--lot N] [-n 6]
                                 Apis tyto: itemii așa cum îi vede utilizatorul în Tyto și riscurile lor
  categorii [--materie M]        arborele clasă → categorie al întregului dicționar, cu numărul de elemente
  categorii --redenumeste VECHI NOU | --uneste A B … --in NOU | --clasa CLASA CAT …
            | --aplica FIȘIER.json [--doar-verifica]
                                 Apis tyto: recategorizarea (redenumiri, uniri, mutarea categoriilor în clase)

Tipurile: parte, termen (decodabil), notiune, capcana.
Clasele (ce desemnează un termen sau o noțiune; listă închisă, aceeași la toate materiile): vezi CLASE.
La abrevieri, „forma_lunga” = ce înseamnă literele, în limba din care vin (Tyto, Piese).
Fiecare parte, termen și noțiune are o glosă: ideea în cel mult ~6–8 cuvinte (Tyto, Definiții, treapta 1;
la părți, Piese); termenii și noțiunile au și o definiție (Definiții, treptele 2–3). Capcanele n-au glosă.
Un element cu „lexic”: false rămâne în registru și în Dicționar, dar nu se întreabă.
Opțiune comună: --dosar CALE   folderul Cognito (implicit: se caută singur).
Doar biblioteca standard; Python 3.8+.
"""

import argparse
import contextlib
import datetime as _dt
import fcntl
import json
import os
import re
import sys
import tempfile
import time
import unicodedata
from pathlib import Path

NUME_HARTA = "Harta_cunoasterii.md"
TIPURI = ["parte", "termen", "notiune", "capcana"]
NUME_TIP = {"parte": "PĂRȚI", "termen": "TERMENI DECODABILI", "notiune": "NOȚIUNI", "capcana": "CAPCANE"}

SABLON = {
    "materie": "Genetică medicală",
    "elemente": [
        {"element": "-ploid", "tip": "parte", "subtip": "sufix", "origine": "gr. -ploos „de … ori”",
         "sens": "cu un anumit număr de seturi de cromozomi"},
        {"element": "haploid", "tip": "termen", "sursa": "Pascanu 2005, p. 16 (PDF 20)", "descompunere": "haplo- „simplu” + -ploid „cu … seturi” → „cu un singur set”",
         "sens": "cu un singur set de cromozomi: n = 23"},
        {"element": "satelit", "tip": "notiune", "sens": "…", "origine": "lat. satelles „însoțitor”"},
        {"element": "grupele A–G", "tip": "notiune", "sens": "…", "lexic": False},
        {"element": "haploid ↔ diploid", "tip": "capcana", "sens": "criteriul care le deosebește"},
        {"element": "termen deja în registru, cu un detaliu nou", "tip": "termen", "sens": "doar detaliul nou",
         "completare": True},
        {"element": "termen deja în registru, cu alt sens aici", "tip": "termen", "sens": "sensul din această materie",
         "alt_sens": True}
    ]
}


# ---------------------------------------------------------------- utilitare

def norm(text):
    t = unicodedata.normalize("NFD", str(text or "")).lower()
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", t).strip()


def slug(text):
    t = norm(text)
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:40] or "x"


def gol(x):
    return not isinstance(x, str) or not x.strip() or x.strip() == "…"


def forme_parte(parte):
    """„sub- (sus-, sup-)” → sub-, sus-, sup-; „hem(at)-/-emie” → hem-, hemat-, -emie."""
    forme = set()
    for var in re.findall(r"\s\(([^)]*)\)", parte):
        forme.update(norm(v) for v in var.split(",") if "-" in v)
    baza = re.sub(r"\s+\([^)]*\)", "", parte)
    for f in baza.split("/"):
        f = f.strip()
        if f:
            forme.add(norm(re.sub(r"\(([^)]*)\)", r"\1", f)))
            forme.add(norm(re.sub(r"\([^)]*\)", "", f)))
    return {f for f in forme if f}


def cheie_element(element, tip):
    """Identitatea unui element: părțile, termenii (decodabili și noțiuni) și capcanele au spații separate."""
    if tip == "capcana":
        laturi = sorted(norm(x) for x in re.split(r"↔|<->", element) if x.strip())
        return "c:" + " ↔ ".join(laturi)
    if tip == "parte":
        return "p:" + norm(element)
    return "t:" + norm(element)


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
    sys.exit("EROARE: nu găsesc folderul Cognito (cel cu Harta/Harta_cunoasterii.md). Dă-l cu --dosar CALE.")


def cale_registru(dosar):
    d = dosar / "Sistem"
    d.mkdir(parents=True, exist_ok=True)
    return d / "registru_apis.json"


# Ce conținea fiecare JSON din Sistem/ la citire (None = lipsea): scrierea refuză dacă între timp l-a schimbat altcineva.
_CITIT = {}
LACAT_ASTEPTARE_S = 10


def citeste_registru(dosar):
    c = cale_registru(dosar)
    if c.is_file():
        brut = c.read_bytes()
        _CITIT[c.resolve()] = brut
        return json.loads(brut.decode("utf-8"))
    _CITIT[c.resolve()] = None
    return {"elemente": []}


def scrie_atomic(cale, continut):
    """Fișier temporar unic în același folder, fsync pe fișier, os.replace, fsync pe folder (ca importa.py)."""
    cale = Path(cale)
    if isinstance(continut, str):
        continut = continut.encode("utf-8")
    mod = cale.stat().st_mode & 0o777 if cale.exists() else None
    fd, nume = tempfile.mkstemp(prefix=f".{cale.name}.", suffix=".tmp", dir=cale.parent)
    temporar = Path(nume)
    try:
        with os.fdopen(fd, "wb") as f:
            if mod is not None:
                os.fchmod(f.fileno(), mod)
            f.write(continut)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temporar, cale)
        fd_dir = os.open(cale.parent, os.O_RDONLY)
        try:
            os.fsync(fd_dir)
        finally:
            os.close(fd_dir)
    finally:
        temporar.unlink(missing_ok=True)


@contextlib.contextmanager
def lacat_sistem(dosar):
    """Lacătul comun cu importa.py: flock pe folderul Sistem/. Așteaptă cel mult LACAT_ASTEPTARE_S secunde."""
    fd = os.open(Path(dosar) / "Sistem", os.O_RDONLY)
    try:
        t0 = time.time()
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.time() - t0 > LACAT_ASTEPTARE_S:
                    sys.exit(f"EROARE: Sistem/ e ocupat de alt proces (un import cu importa.py sau altă scriere) de peste "
                             f"{LACAT_ASTEPTARE_S} secunde. Nu am scris nimic; încearcă din nou.")
                time.sleep(0.05)
        yield
    finally:
        os.close(fd)


def copie_de_siguranta(cale, n=10):
    """Înainte de fiecare scriere: o copie în Sistem/.copii/, în n locuri care se rotesc (se suprascrie cea mai veche,
    fără ștergeri). O copie ratată oprește scrierea."""
    cale = Path(cale)
    if not cale.is_file():
        return
    try:
        d = cale.parent / ".copii"
        d.mkdir(exist_ok=True)
        locuri = [d / f"{cale.stem}.{i}{cale.suffix}" for i in range(n)]
        tinta = next((x for x in locuri if not x.exists()), None) or min(locuri, key=lambda x: x.stat().st_mtime)
        scrie_atomic(tinta, cale.read_bytes())
    except OSError as ex:
        sys.exit(f"EROARE: nu pot face copia de siguranță a lui {cale.name} în {cale.parent / '.copii'} ({ex}). "
                 "Nu am scris nimic.")


def scrie_json_sigur(dosar, cale, valoare):
    """Scrie un JSON din Sistem/ sub lacătul comun, după copia de siguranță, doar dacă fișierul e cel citit."""
    cale = Path(cale)
    with lacat_sistem(dosar):
        # Un import pe copii poate avea deja fișiere publicate și aștepta recuperarea.
        if any((Path(dosar) / "Sistem" / ".copii").glob("import-copie-*/in_curs")):
            sys.exit("EROARE: există un import întrerupt. Rulează întâi importa.py --recupereaza.")
        cheie = cale.resolve()
        if cheie in _CITIT:
            acum = cale.read_bytes() if cale.is_file() else None
            if acum != _CITIT[cheie]:
                sys.exit(f"EROARE: {cale.name} a fost schimbat de alt proces după ce l-am citit. Nu am scris nimic; "
                         "rulează din nou comanda.")
        continut = json.dumps(valoare, ensure_ascii=False, indent=1).encode("utf-8")
        copie_de_siguranta(cale)
        scrie_atomic(cale, continut)
        _CITIT[cheie] = continut


def ordoneaza_registru(reg):
    nr_lot = lambda e: reg.get("loturi", {}).get(e.get("lot") or "", {}).get("nr", 10 ** 6)
    reg["elemente"].sort(key=lambda e: (norm(e["materie"]), nr_lot(e), e.get("ordine", 10 ** 6),
                                        TIPURI.index(e["tip"]), norm(e["element"])))


def scrie_registru(dosar, reg):
    ordoneaza_registru(reg)
    scrie_json_sigur(dosar, cale_registru(dosar), reg)


def lot_id(materie, nr):
    return f"{materie}#{nr}"


def eticheta_lot(materie, lot):
    """Eticheta unei apariții în sensul elementului din `materie`: „lotul N” sau, din altă materie, „M, lotul N”."""
    m, nr = str(lot).rsplit("#", 1)
    return f"lotul {nr}" if materie == m else f"{m}, lotul {nr}"


def adaos_lot(materie, lot, detaliu):
    """Textul pe care o completare din `lot` îl adaugă sensului elementului din `materie` (singurul loc care îl face)."""
    return f" [{eticheta_lot(materie, lot)}] {detaliu}"


def reeticheteaza(e, nume):
    """Mută aparițiile elementului `e` pe loturile noi din `nume` (vechi → nou) și rescrie eticheta lor
    peste tot unde apare: în `adaos`, în `sens` și în orice alt câmp text al elementului. Schimbă `e` pe loc."""
    for a in e.get("aparitii") or []:
        if not isinstance(a, dict) or a.get("lot") not in nume:
            continue
        vechi, nou = a["lot"], nume[a["lot"]]
        a["lot"] = nou
        adaos = a.get("adaos")
        if not isinstance(adaos, str) or "#" not in str(vechi):
            continue
        ev, en = f"[{eticheta_lot(e.get('materie'), vechi)}]", f"[{eticheta_lot(e.get('materie'), nou)}]"
        if ev not in adaos:
            continue
        a["adaos"] = adaos.replace(ev, en, 1)
        for camp, val in e.items():
            if camp != "aparitii" and isinstance(val, str) and adaos in val:
                e[camp] = val.replace(adaos, a["adaos"])
    return e


ETICHETA = re.compile(r"\[((?:[^\[\]]+, )?lotul \d+)\]")


def controale_etichete(elemente, doar=None):
    """Etichetele de lot din completări care nu corespund cu `aparitii[].lot` (ex.: rămase după o renumerotare)."""
    erori = []
    for e in elemente:
        if doar is not None and e["id"] not in doar:
            continue
        bune = set()
        for a in e.get("aparitii") or []:
            if not isinstance(a, dict) or not a.get("adaos") or "#" not in str(a.get("lot", "")):
                continue
            eticheta = eticheta_lot(e["materie"], a["lot"])
            bune.add(eticheta)
            if not str(a["adaos"]).startswith(f" [{eticheta}] "):
                erori.append(f"„{e['element']}”: completarea din {a['lot']} are eticheta greșită („{str(a['adaos']).strip()}”); "
                             f"trebuie „[{eticheta}]”")
            elif a["adaos"] not in (e.get("sens") or ""):
                erori.append(f"„{e['element']}”: completarea din {a['lot']} („{a['adaos'].strip()}”) lipsește din sens")
        for eticheta in ETICHETA.findall(e.get("sens") or ""):
            if eticheta not in bune:
                erori.append(f"„{e['element']}”: sensul are eticheta „[{eticheta}]”, dar elementul n-are completare din acel lot")
    return erori


def loturi_materiei(reg, materie):
    """Loturile unei materii, după număr."""
    return sorted((v for v in reg.get("loturi", {}).values() if v["materie"] == materie), key=lambda v: v["nr"])


def lot_curent(reg, materie):
    l = loturi_materiei(reg, materie)
    return l[-1] if l else None


def potriveste_materie(reg, q):
    """Numele exact al materiei din registru, după un text dat (sau None)."""
    materii = sorted({v["materie"] for v in reg.get("loturi", {}).values()} | {e["materie"] for e in reg["elemente"]})
    exact = [m for m in materii if norm(m) == norm(q)]
    if exact:
        return exact[0]
    # potrivire parțială doar pe cuvinte întregi: „Biologie” prinde „Biologie celulară”, nu și „Microbiologie”
    vorbe = re.findall(r"\w+", norm(q))
    part = [m for m in materii if vorbe and all(re.search(rf"(?<!\w){re.escape(v)}(?!\w)", norm(m)) for v in vorbe)]
    if len(part) > 1:
        sys.exit(f"EROARE: „{q}” se potrivește cu mai multe materii: {', '.join(part)}")
    return part[0] if part else None


def in_materie(e, materie):
    """Elementul ține de materie: a intrat prin ea sau a fost completat de un lot al ei."""
    return e["materie"] == materie or any(a.get("lot", "").rsplit("#", 1)[0] == materie for a in e.get("aparitii", []))


def in_lot(e, lot):
    return e.get("lot") == lot or any(a.get("lot") == lot for a in e.get("aparitii", []))


def filtreaza(reg, materie=None, lot=None, clasa=None):
    el = reg["elemente"]
    if materie and norm(materie) != "random":
        m = potriveste_materie(reg, materie)
        if not m:
            sys.exit(f"EROARE: materia „{materie}” nu e în registru. Vezi `apis.py loturi`.")
        el = [e for e in el if in_materie(e, m)]
        if lot is not None:
            el = [e for e in el if in_lot(e, lot_id(m, lot))]
    elif lot is not None:
        sys.exit("EROARE: --lot cere și materia (numărul lotului e pe materie).")
    if clasa:
        el = [e for e in el if norm(clasa) in norm(e.get("clasa") or "")]
    return el


def citeste_lex(dosar):
    c = dosar / "Sistem" / "lexic.json"
    if not c.is_file():
        return {}
    try:
        return json.loads(c.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def stare_loturi(reg, lex):
    """Folosește selecția din Tyto, cu ordinea registrului pentru lexicul vechi."""
    inchise = lex.get("loturi_inchise") or {}
    manual = (lex.get("tyto_app") or {}).get("stari_loturi")
    pline = {e.get("lot") for e in reg["elemente"]} | {a.get("lot") for e in reg["elemente"] for a in e.get("aparitii", [])}
    toate = sorted(reg.get("loturi", {}).values(), key=lambda v: (v.get("creat") or v.get("data") or "", v["materie"], v["nr"]))
    stare, deschise = {}, 0
    for v in toate:
        k = lot_id(v["materie"], v["nr"])
        if k not in pline:
            stare[k] = "gol"
        elif k in inchise:
            stare[k] = "închis"
        elif manual is not None and manual.get(k) == "pauza":
            stare[k] = "în pauză"
        elif deschise < 2 and (manual is None or manual.get(k) == "activ"):
            stare[k] = "deschis"
            deschise += 1
        else:
            stare[k] = "în așteptare"
    return stare


# ---------------------------------------------------------------- controlul gloselor

GENERICE = ("cromoz", "celul")
GOALE = set("de la a al ale in din pe cu si sau mai un o cel cea care are este se nu ca dupa intre spre".split())
TRIMITERE = re.compile(r"^(alt nume|sinonim|vezi|acelasi lucru|la fel ca)\b")
CLASE = ["structură", "substanță endogenă", "substanță exogenă", "material genetic", "proces normal", "anomalie și proces patologic",
         "boală și sindrom", "semn, simptom, efect", "metodă", "organism", "calificativ", "noțiune și mărime"]
CLASE_N = {norm(c): c for c in CLASE}
# Apis §7: categoria e un fel de lucru, nu o disciplină, o materie, o clasă sau un cuvânt generic.
CATEGORII_GENERICE = set("proces structura metoda boala notiune calificativ enzima proteina molecula substanta termen concept "
               "altele diverse lucru element tip fel grup grupa clasa".split()) | {"clasa de molecule", "clasa de enzime", "tip de molecula"}
DISCIPLINA_RE = re.compile(r"(genetic[a]?|logie|logia|nomie|grafie|metrie|terapie|chimie|fizica)$")


def categorie_invalida(cat, materii=()):
    """De ce o categorie nu e un fel de lucru (Apis §7); None dacă e bună."""
    c = str(cat or "").strip()
    if not c:
        return None
    n = norm(c)
    if n in CLASE_N:
        return "e numele unei clase"
    if n in CATEGORII_GENERICE:
        return "e un cuvânt generic"
    for m in materii:
        if n == norm(m) or (len(n) > 5 and n in norm(m)):
            return f"e numele materiei „{m}”"
    cuvinte = n.split()
    if DISCIPLINA_RE.search(cuvinte[0]):
        return "e numele unei discipline (spune unde se studiază lucrul, nu ce e)"
    primul = c.split()[0]
    if primul[0].isupper() and not primul.isupper():
        return "începe cu majusculă: o disciplină, un capitol sau un nume propriu, nu un fel de lucru"
    return None


def pagini_din_sursa(sursa):
    """Paginile tipărite numite într-un câmp `sursa` („p. 44”, „pp. 22–23”, „p. 97, 111”)."""
    pagini = set()
    text = re.sub(r"\(PDF[^)]*\)", "", str(sursa or ""))
    for m in re.finditer(r"\bpp?\.\s*([\d,\s–\-]+)", text):
        for parte in re.split(r"[,;]", m.group(1)):
            r = re.match(r"\s*(\d+)\s*(?:[–\-]\s*(\d+))?\s*$", parte)
            if not r:
                continue
            de, la = int(r.group(1)), int(r.group(2) or r.group(1))
            if 0 < de <= la <= de + 60:
                pagini.update(range(de, la + 1))
    return pagini


def pare_abreviere(e):
    """Primul cuvânt al elementului are cel puțin două majuscule (SNC, 5-HIAA, mGluR): probabil abreviere."""
    t = re.split(r"[ (]", e["element"].strip())[0]
    return e["tip"] in ("termen", "notiune") and sum(ch.isupper() for ch in t) >= 2 and bool(re.fullmatch(r"[0-9A-Za-z\-–]+", t))


def _baza(e):
    return norm(re.sub(r"\s*\([^)]*\)", "", e.get("nume_lexic") or e["element"])).strip("- ")


def _cuvinte(text):
    return {w for w in re.findall(r"[a-z0-9]+", norm(text)) if len(w) >= 3 and w not in GOALE}


def _sensuri(e):
    g = e.get("glosa") or ""
    eticheta = " ".join(sorted(re.findall(r"\((?:gr|lat)\.?\)|\(la [^)]*\)", norm(g))))
    fara = re.sub(r"\((?:gr|lat)\.?\)|\(la [^)]*\)", "", norm(g))
    return frozenset(x.strip() for x in re.split(r"[,;]", fara) if x.strip()), eticheta


def controale(elemente, doar=None):
    """Erorile de glosă care fac un item Tyto Lexic ambiguu. `doar`: id-urile verificate (implicit toate)."""
    lex = [e for e in elemente if e["tip"] != "capcana" and e.get("lexic", True) is not False and e.get("glosa")]
    tinta = lambda *xs: doar is None or any(x["id"] in doar for x in xs)
    erori = []
    for e in lex:
        if not tinta(e):
            continue
        g = norm(e["glosa"])
        if TRIMITERE.match(g):
            erori.append(f"„{e['element']}”: glosa trimite la alt termen („{e['glosa']}”); spune ce este")
        if re.match(r"^(cat|cate|ce|cum|unde|cand)\b", g) or g.rstrip().endswith("?"):
            erori.append(f"„{e['element']}”: glosa sună ca o întrebare („{e['glosa']}”); spune sensul ca afirmație")
        if e["tip"] == "parte":
            pr = norm(e["element"]).strip("- ").split("/")[0].strip("- ")
            if len(pr) >= 3 and any(x.startswith(pr[:4]) for x in re.findall(r"[a-z]+", g)):
                erori.append(f"„{e['element']}”: glosa conține chiar partea („{e['glosa']}”); dă sensul cu alte cuvinte (sub- → „dedesubt”)")
        d = e.get("descompunere") or ""
        if "→" in d:
            for seg in d.split("→")[0].split("+"):
                x = seg.strip()
                if x and "-" in x and "„" not in x and "(" not in x:
                    erori.append(f"„{e['element']}”: în descompunere, „{x}” n-are sensul („{d}”); fiecare parte își spune sensul")
                    break
        if e["tip"] in ("notiune", "termen"):
            if e.get("clasa") and norm(e["clasa"]) not in CLASE_N:
                erori.append(f"„{e['element']}”: clasa „{e['clasa']}” nu e în lista claselor")
            df = e.get("definitie") or ""
            if df and TRIMITERE.match(norm(df)):
                erori.append(f"„{e['element']}”: definiția trimite la alt termen („{df}”); spune ce este (sinonimele se trec în „sinonime”)")
            if not df:
                erori.append(f"„{e['element']}”: lipsește „definitie” (definiția într-o propoziție, cel mult ~25 de cuvinte)")
            elif len(df.split()) > 30:
                erori.append(f"„{e['element']}”: definiția are {len(df.split())} de cuvinte; scurteaz-o la ~25, păstrând ce o deosebește de vecini")
            else:
                for w in re.findall(r"[a-z0-9]+", _baza(e)):
                    if len(w) >= 4 and not w.startswith(GENERICE) and any(x.startswith(w[:5]) for x in re.findall(r"[a-z0-9]+", norm(df))):
                        erori.append(f"„{e['element']}”: definiția conține numele („{df}”); la scriere, răspunsul e dat")
                        break
            for w in re.findall(r"[a-z0-9]+", _baza(e)):
                if len(w) >= 4 and not w.startswith(GENERICE) and any(x.startswith(w[:5]) for x in re.findall(r"[a-z0-9]+", g)):
                    erori.append(f"„{e['element']}”: glosa conține numele („{e['glosa']}”); la scriere, răspunsul e dat")
                    break
    vazut_d = {}
    for e in lex:
        k = norm(e.get("definitie") or "")
        if k and k in vazut_d and tinta(e, vazut_d[k]) and vazut_d[k]["element"] not in (e.get("sinonime") or []):
            erori.append(f"„{vazut_d[k]['element']}” și „{e['element']}” au aceeași definiție")
        if k:
            vazut_d.setdefault(k, e)
    vazut = {}
    for e in lex:
        k = norm(e["glosa"])
        if k in vazut and tinta(e, vazut[k]):
            erori.append(f"„{vazut[k]['element']}” și „{e['element']}” au aceeași glosă („{e['glosa']}”)")
        vazut.setdefault(k, e)
    parti = [e for e in lex if e["tip"] == "parte"]
    for i, a in enumerate(parti):
        sa, ea = _sensuri(a)
        for b in parti[i + 1:]:
            sb, eb = _sensuri(b)
            if sa == sb and not (ea and eb and ea != eb) and norm(a["glosa"]) != norm(b["glosa"]) and tinta(a, b):
                erori.append(f"„{a['element']}” și „{b['element']}” au același sens („{a['glosa']}” / „{b['glosa']}”); "
                             f"deosebește-le prin limbă, nuanță sau poziție: „(gr.)”, „(lat.)”, „(la început de cuvânt)”")
    alti = [e for e in lex if e["tip"] != "parte"]
    for i, a in enumerate(alti):
        ba = _baza(a)
        for b in alti[i + 1:]:
            bb = _baza(b)
            if len(ba) < 5 or len(bb) < 5 or not tinta(a, b):
                continue
            prim = ba.split()[0] == bb.split()[0] and len(ba.split()[0]) >= 6
            if not (ba in bb or bb in ba or prim):
                continue
            ca, cb = _cuvinte(a["glosa"]), _cuvinte(b["glosa"])
            if ca and cb and len(ca & cb) / len(ca | cb) > 0.5:
                erori.append(f"„{a['element']}” și „{b['element']}” sunt din aceeași familie, dar glosele nu spun prin ce diferă "
                             f"(„{a['glosa']}” / „{b['glosa']}”)")
    return erori


# ---------------------------------------------------------------- comenzile

def citeste_intrare(fisier):
    try:
        return json.loads(Path(fisier).expanduser().read_text(encoding="utf-8"))
    except json.JSONDecodeError as ex:
        sys.exit(f"EROARE: fișierul nu e JSON valid (linia {ex.lineno}): {ex.msg}")
    except OSError as ex:
        sys.exit(f"EROARE: nu pot citi fișierul: {ex}")


def cmd_adauga(dosar, args):
    adauga_elemente(citeste_registru(dosar), citeste_intrare(args.fisier),
                    doar_verifica=args.doar_verifica, salveaza=lambda reg: scrie_registru(dosar, reg))


def adauga_elemente(reg, d, *, doar_verifica=False, salveaza=None):
    if not isinstance(d, dict):
        sys.exit("EROARE: fișierul e un obiect JSON cu „materie” și „elemente” (vezi `apis.py format`).")
    erori, avert = [], []
    if gol(d.get("materie")):
        erori.append("lipsește „materie”")
    el = d.get("elemente")
    if not isinstance(el, list) or not el:
        erori.append("„elemente” e o listă nevidă")
        el = []
    if erori:
        for e in erori:
            print(f"EROARE: {e}")
        sys.exit("Nu am scris nimic în registru.")
    for camp in ("sectiuni", "surse", "presupune", "material", "glosar"):
        if d.get(camp):
            avert.append(f"„{camp}” nu se mai folosește în bucată: sursele se dau la `apis.py lot`; „presupune” nu mai există (Apis v1.37)")
    reg.setdefault("loturi", {})
    m = potriveste_materie(reg, d["materie"].strip())
    if not m or norm(m) != norm(d["materie"]):
        sys.exit(f"EROARE: materia „{d['materie']}” n-are niciun lot. Deschide-l întâi: apis.py lot \"{d['materie'].strip()}\" --surse \"…\"")
    cur = lot_curent(reg, m)
    L = lot_id(m, cur["nr"])
    if any(str(x.get("sectiune", "")).strip() for x in el if isinstance(x, dict)):
        avert.append("„sectiune” nu se mai folosește: elementele intră în lot, în ordinea din fișier")

    restul = reg["elemente"]
    existente = {e["id"]: e for e in restul}
    forme_cunoscute = {}
    for e in restul:
        if e["tip"] == "parte":
            for f in forme_parte(e["element"]):
                forme_cunoscute.setdefault(f, e)
    poz = [e.get("ordine", 0) for e in restul if e["materie"] == m]
    poz += [a.get("ordine", 0) for e in restul for a in e.get("aparitii", []) if a.get("lot", "").rsplit("#", 1)[0] == m]
    baza = max(poz, default=0)
    noi, vazute, completari = [], set(), []
    azi = _dt.date.today().isoformat()
    for i, x in enumerate(el, 1):
        if not isinstance(x, dict):
            erori.append(f"elementul {i} nu e un obiect")
            continue
        nume, tip = x.get("element"), x.get("tip")
        eticheta = f"elementul {i} („{nume}”)"
        if gol(nume):
            erori.append(f"elementul {i}: lipsește „element”")
            continue
        if tip not in TIPURI:
            erori.append(f"{eticheta}: „tip” e unul dintre {', '.join(TIPURI)}")
            continue
        if gol(x.get("sens")):
            erori.append(f"{eticheta}: lipsește „sens”")
        if tip == "capcana" and "↔" not in nume:
            erori.append(f"{eticheta}: o capcană e o pereche „A ↔ B”")
        in_lex = tip != "capcana" and x.get("lexic", True) is not False
        if in_lex and not gol(x.get("glosa")) and len(x["glosa"].split()) > 8:
            avert.append(f"{eticheta}: glosa are {len(x['glosa'].split())} cuvinte; scurteaz-o la cel mult ~6–8")
        k = cheie_element(nume, tip)
        if k in vazute:
            erori.append(f"{eticheta}: apare de două ori în bucată")
            continue
        vazute.add(k)
        id_ = k
        if k in existente:
            sursa = existente[k]
            if x.get("alt_sens"):
                id_ = f"{k}#{slug(m)}"
                if id_ in existente:
                    erori.append(f"{eticheta}: există deja cu alt sens și în această materie (lotul {str(existente[id_].get('lot', '-')).rsplit('#', 1)[-1]})")
            elif x.get("completare"):
                if gol(x.get("sens")):
                    erori.append(f"{eticheta}: o completare spune ce aduce sursa nouă, în „sens”")
                elif any(a.get("lot") == L for a in sursa.get("aparitii", [])) or sursa.get("lot") == L:
                    erori.append(f"{eticheta}: e deja în acest lot")
                elif deja := next((a for a in sursa.get("aparitii", []) if norm(str(a.get("adaos", "")).split("] ", 1)[-1])
                                   == norm(x["sens"])), None):
                    erori.append(f"{eticheta}: completarea „{x['sens'].strip()}” e deja adăugată (lotul "
                                 f"{str(deja.get('lot', '-')).rsplit('#', 1)[-1]}); scoate-o din bucată")
                else:
                    completari.append((sursa, x["sens"].strip(), baza + i, x.get("sursa")))
                continue
            else:
                erori.append(f"{eticheta}: e deja în registru ({sursa['materie']}, lotul {str(sursa.get('lot', '-')).rsplit('#', 1)[-1]}: "
                             f"{sursa['sens'] or 'fără sens'}). Scoate-l din bucată; dacă sursa nouă îi adaugă un detaliu, "
                             f"marchează-l „completare”: true, cu detaliul în „sens”; dacă aici are alt sens, „alt_sens”: true")
                continue
        elif x.get("alt_sens") or x.get("completare"):
            avert.append(f"{eticheta}: e marcat „{'alt_sens' if x.get('alt_sens') else 'completare'}”, dar nu există în registru; intră ca element nou")
        if tip == "parte" and k not in existente:
            comune = {forme_cunoscute[f]["element"] for f in forme_parte(nume) if f in forme_cunoscute}
            if comune:
                avert.append(f"{eticheta}: seamănă cu partea cunoscută „{sorted(comune)[0]}”; dacă e aceeași, "
                             f"scoate-o; dacă e alt sens (ex.: in- „în” / in- negativ), las-o")
        rec = {"id": id_, "element": nume.strip(), "tip": tip, "sens": (x.get("sens") or "").strip(),
               "materie": m, "lot": L,
               "data": x.get("data") or azi, "ordine": baza + i}
        for opt in ("subtip", "origine", "descompunere", "glosa", "definitie", "nume_lexic", "categorie", "clasa", "forma_lunga", "sursa"):
            if isinstance(x.get(opt), str) and not gol(x.get(opt)):
                rec[opt] = x[opt].strip()
        if tip != "capcana" and not rec.get("sursa"):
            avert.append(f"{eticheta}: fără „sursa” (fișierul și pagina; Nucleu §3)")
        if rec.get("clasa"):
            if norm(rec["clasa"]) not in CLASE_N:
                erori.append(f"{eticheta}: clasa „{rec['clasa']}” nu e în listă ({'; '.join(CLASE)})")
            else:
                rec["clasa"] = CLASE_N[norm(rec["clasa"])]
        if rec.get("categorie") and (motiv := categorie_invalida(rec["categorie"], materii_registru(reg))):
            erori.append(f"{eticheta}: categoria „{rec['categorie']}” {motiv}; categoria e un fel de lucru, cu cel puțin trei membri (Apis §7)")
        if isinstance(x.get("sinonime"), list) and x["sinonime"]:
            rec["sinonime"] = [str(v).strip() for v in x["sinonime"] if str(v).strip()]
        if tip != "capcana" and not in_lex:
            rec["lexic"] = False
        if id_ != k:
            rec["alt_sens"] = True
        noi.append(rec)

    erori += controale(restul + noi, {r["id"] for r in noi})
    avert += avertisment_densitate(noi, cur)
    for a in avert:
        print(f"avertisment: {a}")
    if erori:
        for e in erori:
            print(f"EROARE: {e}")
        sys.exit(f"Nu am scris nimic în registru (erori: {len(erori)}). Corectează și rulează din nou.")
    numar = {t: sum(1 for r in noi if r["tip"] == t) for t in TIPURI}
    rezumat = ", ".join(f"{numar[t]} {NUME_TIP[t].lower()}" for t in TIPURI if numar[t]) or "niciun element nou"
    if doar_verifica:
        print(f"Bucata e corectă: {len(noi)} elemente ({rezumat}), completări: {len(completari)}. Nu am scris nimic (--doar-verifica).")
        return
    for e, detaliu, p, provenienta in completari:
        adaos = adaos_lot(e["materie"], L, detaliu)
        if adaos not in e["sens"]:
            e["sens"] = f"{e['sens']}{adaos}".strip()
        aparitie = {"lot": L, "ordine": p, "adaos": adaos}
        if not gol(provenienta):
            aparitie["sursa"] = provenienta.strip()
        e.setdefault("aparitii", []).append(aparitie)
        e["fisa_de_revizuit"] = True
    reg["elemente"] = restul + noi
    if salveaza is not None:
        salveaza(reg)
    total = sum(1 for e in reg["elemente"] if in_lot(e, L))
    print(f"Adăugat în lotul {cur['nr']} al materiei „{m}”: {len(noi)} elemente ({rezumat})"
          + (f", {len(completari)} {'completare' if len(completari) == 1 else 'completări'} (termeni deja în dicționar, cu detalii noi; fișele lor se revizuiesc la Apis tyto)" if completari else "")
          + f"; în lot acum: {total}.")
    fara = [r for r in noi if fisa_lipsa(r)]
    if fara:
        print(f"Fără fișă completă: {len(fara)} elemente. Le completează `Apis tyto` (apis.py fise / completeaza / simuleaza).")


DENSITATE_MAX = 3.0  # elemente pe pagină tipărită (Apis §2: semnal, nu limită)


def materii_registru(reg):
    return sorted({v["materie"] for v in reg.get("loturi", {}).values()} | {e["materie"] for e in reg.get("elemente", [])})


def avertisment_densitate(noi, lot):
    """Apis §2: o bucată cu peste ~3 elemente pe pagină se recitește; paginile vin din `sursa` sau din acoperirea lotului."""
    elemente = [r for r in noi if r["tip"] != "parte"]
    if not elemente:
        return []
    pagini = set()
    for r in elemente:
        pagini |= pagini_din_sursa(r.get("sursa"))
    if not pagini:
        for a in (lot or {}).get("acoperire") or []:
            pagini.update(range(int(a.get("pagina_de", 0)), int(a.get("pagina_la", a.get("pagina_de", 0))) + 1))
    if not pagini:
        return []
    dens = len(elemente) / len(pagini)
    if dens <= DENSITATE_MAX:
        return []
    nume = ", ".join(r["element"] for r in elemente[:12]) + (" …" if len(elemente) > 12 else "")
    return [f"densitate mare: {len(elemente)} elemente pe {len(pagini)} pagini ({dens:.1f} pe pagină, peste {DENSITATE_MAX:g}); "
            f"recitește bucata cu regula „nume, nu descriere” (Apis §2) înainte să continui: {nume}"]


def cmd_lista(dosar, args):
    reg = citeste_registru(dosar)
    el = filtreaza(reg, args.materie) if args.materie else reg["elemente"]
    tipuri = [args.tip] if args.tip else TIPURI
    if not el:
        print("(registrul e gol)")
        return
    for t in tipuri:
        lst = sorted({e["element"] for e in el if e["tip"] == t}, key=lambda s: norm(s).lstrip("-"))
        if lst:
            print(f"{NUME_TIP[t]} ({len(lst)}): " + ", ".join(lst))
            print()
    fara = sum(1 for e in el if not e["sens"])
    if fara:
        print(f"({fara} elemente fără sens)")


def _unde(e):
    lot = str(e.get("lot") or "-")
    return f"{e['materie']}, lotul {lot.rsplit('#', 1)[-1]}" + (f"; clasa: {e['clasa']}" if e.get("clasa") else "")


def cmd_cauta(dosar, args):
    reg = citeste_registru(dosar)
    for q in args.text:
        nq = norm(q)
        exacte = [e for e in reg["elemente"] if norm(e["element"]) == nq or norm(re.sub(r"\s*\([^)]*\)", "", e["element"])) == nq
                  or nq in [norm(s) for s in e.get("sinonime") or []]
                  or (e["tip"] == "parte" and nq in forme_parte(e["element"]))
                  or (e["tip"] == "capcana" and nq in [norm(x) for x in e["element"].split("↔")])]
        apropiate = [e for e in reg["elemente"] if e not in exacte and nq in norm(e["element"])]
        if not exacte and not apropiate:
            print(f"„{q}”: nu e în registru")
            continue
        for e in exacte:
            print(f"„{q}”: {e['element']} [{e['tip']}] (id: {e['id']}) — {e['sens'] or '(fără sens)'} — {_unde(e)}")
        if apropiate:
            print(f"   conțin „{q}”: " + "; ".join(f"{e['element']} [{e['tip']}]" for e in apropiate[:8]))


def cmd_elemente(dosar, args):
    reg = citeste_registru(dosar)
    el = filtreaza(reg, args.materie, args.lot, args.clasa)
    if not el:
        sys.exit("EROARE: niciun element pentru această întindere. Vezi `apis.py loturi`.")
    for e in el:
        g = e.get("glosa") or ("—" if e["tip"] == "capcana" or e.get("lexic") is False else "(fără glosă)")
        print(f"{e['id']} | {e['tip']} | {e['element']} | glosa: {g} | {e['sens'] or '(fără sens)'} | {_unde(e)}")
    print(f"({len(el)} elemente)")


CAMPURI_FISA = ("glosa", "definitie", "clasa", "categorie", "forma_lunga", "nume_lexic", "origine", "descompunere")


def fisa_lipsa(e):
    """Ce îi lipsește unui element din Lexic ca să intre în Tyto (listă goală = fișa e completă)."""
    if e["tip"] == "capcana":
        return []
    if e.get("lexic") is False:
        return ["clasa"] if e["tip"] in ("termen", "notiune") and not e.get("clasa") else []
    lipsa = [] if e.get("glosa") else ["glosa"]
    if e.get("fisa_de_revizuit"):
        lipsa.append("revizuire (sursă nouă: " + e["sens"][-120:] + ")")
    if e["tip"] in ("termen", "notiune"):
        lipsa += [c for c in ("definitie", "clasa", "categorie") if not e.get(c)]
    return lipsa


def cmd_fise(dosar, args):
    reg = citeste_registru(dosar)
    el = filtreaza(reg, args.materie, args.lot)
    if not el:
        sys.exit("EROARE: niciun element pentru această întindere. Vezi `apis.py loturi`.")
    lipsa = [(e, fisa_lipsa(e)) for e in el if fisa_lipsa(e)]
    for e, l in lipsa:
        print(f"{e['id']} | {e['tip']} | {e['element']} | lipsește: {', '.join(l)} | sens: {e['sens']}"
              + (f" | descompunere: {e['descompunere']}" if e.get("descompunere") else "") + f" | {_unde(e)}")
    abrev = [e for e in el if pare_abreviere(e) and not e.get("forma_lunga") and e.get("lexic") is not False]
    if abrev:
        print(f"avertisment: par abrevieri, dar n-au „forma_lunga”: {', '.join(e['element'] for e in abrev)}")
    print(f"({len(lipsa)} elemente fără fișă completă din {len(el)})")


def cmd_completeaza(dosar, args):
    completeaza_fise(citeste_registru(dosar), citeste_intrare(args.fisier),
                     doar_verifica=args.doar_verifica, salveaza=lambda reg: scrie_registru(dosar, reg))


def completeaza_fise(reg, d, *, doar_verifica=False, salveaza=None):
    if not isinstance(d, dict) or not isinstance(d.get("fise"), list) or not d["fise"]:
        sys.exit("EROARE: fișierul e un obiect JSON cu „fise”: o listă nevidă (vezi Apis, §7).")
    pe_id = {e["id"]: e for e in reg["elemente"]}
    erori, schimbate, avert = [], set(), []
    for i, f in enumerate(d.get("fise") or [], 1):
        k = f.get("id") or (cheie_element(f.get("element", ""), f.get("tip", "")) if f.get("element") and f.get("tip") else None)
        e = pe_id.get(k)
        if e is None:
            erori.append(f"fișa {i} („{f.get('element') or f.get('id')}”): nu e în registru (dă „id” sau „element” + „tip”; vezi `apis.py fise`)")
            continue
        sensuri = [x for x in reg["elemente"] if x["id"] == k or x["id"].startswith(k + "#")]
        if not f.get("id") and len(sensuri) > 1:
            # termenul are și alte sensuri („alt_sens”): fără id, fișa merge doar la sensul unic al materiei date
            potrivite = [x for x in sensuri if norm(x["materie"]) == norm(d.get("materie") or "")]
            if len(potrivite) != 1:
                erori.append(f"fișa {i} („{f.get('element')}”): termenul are mai multe sensuri ({', '.join(x['id'] for x in sensuri)}); "
                             f"dă „id”-ul celui pe care îl completezi")
                continue
            e = potrivite[0]
        for c in CAMPURI_FISA:
            if isinstance(f.get(c), str) and not gol(f.get(c)):
                e[c] = f[c].strip()
        if isinstance(f.get("sinonime"), list):
            e["sinonime"] = [str(v).strip() for v in f["sinonime"] if str(v).strip()]
        if f.get("lexic") is False:
            e["lexic"] = False
        if e.get("clasa"):
            if norm(e["clasa"]) not in CLASE_N:
                erori.append(f"„{e['element']}”: clasa „{e['clasa']}” nu e în listă ({'; '.join(CLASE)})")
            else:
                e["clasa"] = CLASE_N[norm(e["clasa"])]
        if e.get("categorie") and (motiv := categorie_invalida(e["categorie"], materii_registru(reg))):
            erori.append(f"„{e['element']}”: categoria „{e['categorie']}” {motiv}; categoria e un fel de lucru, cu cel puțin trei membri (Apis §7)")
        if re.search(r"\d", e.get("definitie") or ""):
            avert.append(f"„{e['element']}”: definiția conține o cifră („{e['definitie']}”); rămâne doar dacă e identitatea lucrului (5-HT: carbonul 5)")
        if pare_abreviere(e) and not e.get("forma_lunga"):
            avert.append(f"„{e['element']}”: pare abreviere, dar n-are „forma_lunga” (ce înseamnă literele)")
        e.pop("fisa_de_revizuit", None)
        schimbate.add(e["id"])
    erori += controale(reg["elemente"], schimbate)
    avert += avertisment_categorii_mici(reg["elemente"], schimbate)
    lipsa = [e for e in reg["elemente"] if fisa_lipsa(e)]
    for e in erori:
        print(f"EROARE: {e}")
    if erori:
        sys.exit(f"Nu am scris nimic (erori: {len(erori)}). Corectează fișele și rulează din nou.")
    for a in avert:
        print(f"avertisment: {a}")
    if doar_verifica:
        print(f"Fișele sunt corecte: {len(schimbate)} completate; mai lipsesc {len(lipsa)}. Nu am scris nimic (--doar-verifica).")
        return
    if salveaza is not None:
        salveaza(reg)
    print(f"Fișe completate: {len(schimbate)}; fără fișă completă: {len(lipsa)}." + (" Rulează `apis.py simuleaza`." if not lipsa else " Vezi `apis.py fise`."))


def avertisment_categorii_mici(elemente, schimbate):
    """Apis §7: o categorie nouă are cel puțin trei elemente; altfel se unește cu cea mai apropiată existentă."""
    pe_cat = {}
    for e in elemente:
        if e.get("categorie"):
            pe_cat.setdefault(norm(e["categorie"]), []).append(e)
    atinse = {norm(e["categorie"]) for e in elemente if e["id"] in schimbate and e.get("categorie")}
    mici = {c: v for c, v in pe_cat.items() if c in atinse and len(v) < 3}
    if not mici:
        return []
    cuv = lambda c: {w[:5] for w in re.findall(r"[a-z0-9]+", c) if len(w) >= 4 and w not in FAMGOL}
    randuri = []
    for c, v in sorted(mici.items()):
        vecine = sorted((len(cuv(c) & cuv(alt)), len(pe_cat[alt]), alt) for alt in pe_cat if alt != c and len(pe_cat[alt]) >= 3 and cuv(c) & cuv(alt))
        sugestie = ", ".join(f"„{pe_cat[alt][0]['categorie']}” ({len(pe_cat[alt])})" for _, _, alt in vecine[-3:][::-1]) if vecine else "niciuna înrudită"
        randuri.append(f"categoria „{v[0]['categorie']}” are {len(v)} element{'e' if len(v) != 1 else ''} ({', '.join(x['element'] for x in v)}); "
                       f"adu-i trei sau unește-o cu una existentă (`apis.py categorii`): {sugestie}")
    return randuri


FAMGOL = set("tip tipul fel parte partea grupa grup structura element forma unui unei din care pentru".split())


def _familie(x, e):
    fx, fe = norm(x.get("clasa") or ""), norm(e.get("clasa") or "")
    if fx and fe:
        return fx == fe
    cuv = lambda y: {w[:5] for w in re.findall(r"[a-z0-9]+", norm(y.get("categorie") or "")) if len(w) >= 4 and w not in FAMGOL}
    return bool(cuv(x) & cuv(e))


def _jac(a, b):
    A, B = _cuvinte(a or ""), _cuvinte(b or "")
    return len(A & B) / len(A | B) if A and B else 0.0


def cmd_simuleaza(dosar, args):
    import random
    reg = citeste_registru(dosar)
    cu_fisa = lambda e: e["tip"] != "capcana" and e.get("lexic") is not False and e.get("glosa")
    toate = [e for e in reg["elemente"] if cu_fisa(e)]
    el = [e for e in filtreaza(reg, args.materie, args.lot) if cu_fisa(e)]
    if not el:
        sys.exit("EROARE: niciun element cu fișă în această întindere.")
    pe_cat = {}
    for e in toate:
        pe_cat.setdefault(norm(e.get("categorie") or ""), []).append(e)
    riscuri, singuri = [], []
    for e in el:
        cat = norm(e.get("categorie") or "")
        if e["tip"] != "parte" and not cat:
            riscuri.append(f"„{e['element']}”: fără categorie; variantele greșite vor fi la întâmplare")
            continue
        vecini = [x for x in pe_cat.get(cat, []) if x is not e and x["tip"] == e["tip"]] if cat else []
        if e["tip"] != "parte" and len(vecini) < 3 and len(vecini) + sum(1 for x in toate if x is not e and x["tip"] == e["tip"] and x not in vecini and _familie(x, e)) < 3:
            singuri.append(e["element"])
        sin = set(e.get("sinonime") or [])
        in_el = {y["id"] for y in el}
        for x in vecini:
            if x["element"] in sin or e["element"] in (x.get("sinonime") or []) or (x["id"] in in_el and e["id"] > x["id"]):
                continue
            if _jac(e["glosa"], x["glosa"]) >= 0.5:
                riscuri.append(f"„{e['element']}” / „{x['element']}”: glose apropiate („{e['glosa']}” / „{x['glosa']}”); verifică dacă diferența e spusă clar, altfel la alegere amândouă par corecte")
            if e.get("definitie") and x.get("definitie") and _jac(e["definitie"], x["definitie"]) >= 0.45:
                riscuri.append(f"„{e['element']}” / „{x['element']}”: definiții apropiate; verifică dacă diferența e spusă clar")
        for x in vecini:
            nx = norm(re.sub(r"\s*\([^)]*\)", "", x.get("nume_lexic") or x["element"])).strip("- ")
            if len(nx) >= 4 and x["element"] not in sin:
                for camp in ("glosa", "definitie"):
                    if re.search(r"\b" + re.escape(nx) + r"\b", norm(e.get(camp) or "")):
                        riscuri.append(f"„{e['element']}”: {camp} conține „{x['element']}”, alt cuvânt din aceeași categorie (răspuns greșit sugerat)")
    for e in el:
        if e["tip"] != "parte" and re.search(r"\d", e.get("definitie") or ""):
            riscuri.append(f"„{e['element']}”: definiția conține o cifră („{e['definitie']}”); scoate datele, lasă doar identitatea")
        if pare_abreviere(e) and not e.get("forma_lunga"):
            riscuri.append(f"„{e['element']}”: abreviere fără „forma_lunga”")
    for r in riscuri:
        print(f"RISC: {r}")
    print(f"{len(riscuri)} riscuri." if riscuri else "Niciun risc găsit.")
    if singuri:
        print(f"Info: {len(singuri)} cuvinte au sub 3 vecini în categorie; variantele lor greșite vin din categoriile înrudite și din clasă "
              f"(se rezolvă singur pe măsură ce crește vocabularul): {', '.join(singuri[:12])}{' …' if len(singuri) > 12 else ''}")
    rnd = random.Random(1)
    print("\nExemple, cum le vede utilizatorul:")
    for e in rnd.sample(el, min(args.n, len(el))):
        cat = norm(e.get("categorie") or "")
        vec = [x for x in pe_cat.get(cat, el) if x is not e and x["tip"] == e["tip"]]
        opts = rnd.sample(vec, min(3, len(vec))) + [e]
        rnd.shuffle(opts)
        print(f"- {e.get('nume_lexic') or e['element']} → ? | " + " | ".join(o["glosa"] for o in opts))
        if e.get("definitie"):
            print(f"  definiție → ? : „{e['definitie']}”")


def cmd_verifica(dosar, args):
    reg = citeste_registru(dosar)
    doar = None
    if args.materie:
        doar = {e["id"] for e in filtreaza(reg, args.materie)}
    erori = controale(reg["elemente"], doar) + controale_etichete(reg["elemente"], doar)
    for e in erori:
        print(f"EROARE: {e}")
    print(f"{len(erori)} probleme." if erori else "Glosele trec controlul.")


EXEMPLU_LOT = 'apis.py lot "Genetică medicală" --surse "Pașcanu 2005, cap. V" --sursa pascanu2005 --pagini 51-57'


def citeste_surse(dosar):
    """Sursele din cognito.db: id → (autor, an). None dacă baza lipsește sau nu se poate citi."""
    if not (Path(dosar) / "Sistem" / "cognito.db").is_file():
        return None
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import registru
    try:
        con = registru.deschide(Path(dosar), doar_citire=True)
        try:
            return {r[0]: (r[1], r[2]) for r in con.execute("SELECT id, autor, an FROM surse")}
        finally:
            con.close()
    except (registru.Eroare, registru.sqlite3.Error):
        return None


def interval_pagini(text):
    m = re.fullmatch(r"\s*(\d+)\s*(?:[-–—]\s*(\d+)\s*)?", text or "")
    if not m:
        sys.exit(f"EROARE: --pagini „{text}” nu e un interval de pagini tipărite (ex.: 51-57, sau 51 pentru o pagină).")
    de, la = int(m.group(1)), int(m.group(2) or m.group(1))
    if de < 1 or la < de:
        sys.exit(f"EROARE: --pagini „{text}”: prima pagină trebuie să fie cel puțin 1 și cel mult ultima.")
    return de, la


def acoperire_din(dosar, surse_id, pagini):
    """Perechile --sursa/--pagini → lista `acoperire`, verificată față de `surse` din cognito.db. [] dacă nu s-a dat nimic."""
    surse_id, pagini = surse_id or [], pagini or []
    if len(surse_id) != len(pagini):
        sys.exit(f"EROARE: fiecare --sursa vrea --pagini după ea ({len(surse_id)} surse, {len(pagini)} intervale). "
                 f"Ex.: {EXEMPLU_LOT}")
    if not surse_id:
        return []
    cunoscute = citeste_surse(dosar)
    if cunoscute is None:
        sys.exit("EROARE: nu pot citi sursele din Sistem/cognito.db, deci nu pot verifica --sursa. Nu am schimbat nimic.")
    rez = []
    for s, p in zip(surse_id, pagini):
        s = s.strip()
        if s not in cunoscute:
            sys.exit(f"EROARE: sursa „{s}” nu e în registru (cognito.db). Sursele: {', '.join(sorted(cunoscute)) or '(niciuna)'} "
                     "(`registru.py sursa lista`). Nu am schimbat nimic.")
        de, la = interval_pagini(p)
        rez.append({"sursa": s, "pagina_de": de, "pagina_la": la})
    return rez


def text_acoperire(acoperire, surse=None):
    """„Pașcanu 2005, p. 51–57; …” (autorul = numele primului autor; fără cognito.db, id-ul sursei)."""
    bucati, ordine = {}, []
    for a in acoperire or []:
        s = a.get("sursa")
        if s not in bucati:
            bucati[s] = []
            ordine.append(s)
        de, la = a.get("pagina_de"), a.get("pagina_la")
        bucati[s].append(f"{de}" if de == la or la is None else f"{de}–{la}")
    parti = []
    for s in ordine:
        nume = s
        if surse and s in surse:
            autor, an = surse[s]
            primul = (autor or "").split(",")[0].strip().split()
            nume = " ".join(x for x in ((primul[-1] if primul else s), str(an) if an else "") if x)
        parti.append(f"{nume}, p. {', '.join(bucati[s])}")
    return "; ".join(parti)


def cmd_lot(dosar, args):
    acoperire = acoperire_din(dosar, args.sursa, args.pagini)
    reg = citeste_registru(dosar)
    salveaza = lambda r: scrie_registru(dosar, r)
    if args.nr is not None:
        if args.reface or args.presupune:
            sys.exit("EROARE: --nr schimbă doar acoperirea (și descrierea --surse) unui lot existent; "
                     "nu merge cu --reface sau --presupune.")
        return acopera_lot(reg, args.materie, args.nr, acoperire, args.surse, salveaza=salveaza)
    lot_nou(reg, args.materie, args.surse, args.presupune, acoperire=acoperire, cere_acoperire=True,
            refacere=dosar if args.reface else None, salveaza=salveaza)


def acopera_lot(reg, materie, nr, acoperire, surse=None, *, salveaza=None):
    """Pune sau înlocuiește acoperirea lotului `nr` al materiei; elementele lui rămân neatinse."""
    if not acoperire:
        sys.exit(f"EROARE: --nr cere cel puțin o pereche --sursa ID --pagini DE-LA. "
                 f'Ex.: apis.py lot "{materie}" --nr {nr} --sursa pascanu2005 --pagini 51-57')
    exist = potriveste_materie(reg, materie.strip())
    if not exist or norm(exist) != norm(materie):
        sys.exit(f"EROARE: materia „{materie}” nu e în registru" + (f" (numele exact e „{exist}”)." if exist else "."))
    lot = reg.get("loturi", {}).get(lot_id(exist, nr))
    if not lot:
        sys.exit(f"EROARE: materia „{exist}” n-are lotul {nr}.")
    vechi = lot.get("acoperire")
    lot["acoperire"] = acoperire
    if surse:
        lot["surse"] = surse.strip()
    if salveaza is not None:
        salveaza(reg)
    print(f"Lotul {nr} al materiei „{exist}”: acoperirea {'înlocuită' if vechi else 'pusă'} "
          f"({len(acoperire)} {'interval' if len(acoperire) == 1 else 'intervale'}); elementele au rămas neatinse.")
    return lot


def referinte_externe(dosar, ids):
    """Cine trimite la aceste id-uri Apis: datele din banca (date.json, „leg”) și cerințele din cognito.db („element”)."""
    if not ids:
        return []
    sistem = Path(dosar) / "Sistem"
    rez = []
    banca = sistem / "date.json"
    if banca.is_file():
        for b in json.loads(banca.read_text(encoding="utf-8")).get("banci", []):
            rez += [f"data {x.get('id')} → {x['leg']}" for x in b.get("itemi", []) if x.get("leg") in ids]
    if (sistem / "cognito.db").is_file():
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import registru
        try:
            con = registru.deschide(Path(dosar), doar_citire=True)
            try:
                semne = ",".join("?" * len(ids))
                rez += [f"cerința {r[0]} → {r[1]}" for r in
                        con.execute(f"SELECT id, element FROM cerinte WHERE element IN ({semne}) ORDER BY id", sorted(ids))]
            finally:
                con.close()
        except (registru.Eroare, registru.sqlite3.Error) as ex:
            sys.exit(f"EROARE: nu pot citi cognito.db ca să văd ce trimite la elementele lotului ({ex}). Nu am schimbat nimic.")
    return rez


def lot_nou(reg, materie, surse, presupune, *, acoperire=None, cere_acoperire=False, refacere=None, salveaza=None):
    """Deschide lotul nou (sau reia ultimul, gol) ori, cu `refacere`, golește ultimul lot. `acoperire` = lista
    {"sursa", "pagina_de", "pagina_la"}; cu `cere_acoperire` (comanda `lot`), un lot nou fără ea e refuzat."""
    reg.setdefault("loturi", {})
    materie = materie.strip()
    if gol(materie):
        sys.exit("EROARE: lipsește materia.")
    exist = potriveste_materie(reg, materie)
    if exist and norm(exist) == norm(materie):
        materie = exist
    elif exist:
        sys.exit(f"EROARE: „{materie}” nu e numele exact al materiei; în registru e „{exist}”. Folosește numele exact.")
    cur = lot_curent(reg, materie)
    acum = _dt.datetime.now().isoformat(timespec="seconds")
    if refacere is not None:
        if not cur:
            sys.exit(f"EROARE: materia „{materie}” n-are încă niciun lot.")
        L = lot_id(materie, cur["nr"])
        scoase = [e for e in reg["elemente"] if e.get("lot") == L]
        legate = referinte_externe(refacere, {e["id"] for e in scoase})
        if legate:
            sys.exit(f"EROARE: lotul {cur['nr']} al materiei „{materie}” nu se golește: alte date trimit la elementele lui "
                     f"({'; '.join(legate[:8])}{' …' if len(legate) > 8 else ''}). Dacă le scot, legăturile se rup. "
                     "Corectează elementele cu `adauga` (completare) sau `completeaza`, fără să refaci lotul.")
        ramase = [e for e in reg["elemente"] if e.get("lot") != L]
        for e in ramase:
            ap = [a for a in e.get("aparitii", []) if a.get("lot") == L]
            for a in ap:
                if a.get("adaos"):
                    e["sens"] = e["sens"].replace(a["adaos"], "").strip()
            if ap:
                e.pop("fisa_de_revizuit", None)
                e["aparitii"] = [a for a in e["aparitii"] if a.get("lot") != L]
                if not e["aparitii"]:
                    e.pop("aparitii")
        lex = (citeste_lex(refacere).get("elemente") or {})
        exersate = [e["element"] for e in scoase if any(k == e["id"] or k.endswith(":" + e["id"]) for k in lex)]
        reg["elemente"] = ramase
        if acoperire:
            cur["acoperire"] = acoperire
        if surse:
            cur["surse"] = surse.strip()
        if presupune:
            cur["presupune"] = presupune.strip()
        if salveaza is not None:
            salveaza(reg)
        print(f"Lotul {cur['nr']} al materiei „{materie}” e gol ({len(scoase)} elemente scoase); scrie-l din nou cu `adauga`.")
        if exersate:
            print(f"avertisment: {len(exersate)} elemente exersate în Tyto au ieșit: {', '.join(exersate)}. Dacă revin, "
                  f"păstrează-le exact numele vechi: progresul lor rămâne în harta lexicului și se leagă din nou.")
        return
    reia = cur and not any(in_lot(e, lot_id(materie, cur["nr"])) for e in reg["elemente"])
    if cere_acoperire and not acoperire and not (reia and cur.get("acoperire")):
        sys.exit("EROARE: lotul nou cere acoperirea: cel puțin o pereche --sursa ID --pagini DE-LA (Apis §6), "
                 f"ca aplicația să-l lege de capitol. Ex.: {EXEMPLU_LOT}")
    if reia:
        if acoperire:
            cur["acoperire"] = acoperire
        if surse:
            cur["surse"] = surse.strip()
        if presupune:
            cur["presupune"] = presupune.strip()
        if salveaza is not None:
            salveaza(reg)
        print(f"Ultimul lot al materiei „{materie}” (lotul {cur['nr']}) e încă gol: îl folosesc pe el. `adauga` scrie în el.")
        return cur
    nr = (cur["nr"] + 1) if cur else 1
    if not exist:
        print(f"avertisment: „{materie}” e o materie nouă în registru; verifică dacă numele e exact cel pe care îl vrea utilizatorul.")
    lot = {"materie": materie, "nr": nr, "data": _dt.date.today().isoformat(), "creat": acum,
                                          "surse": (surse or "").strip(), "presupune": (presupune or "").strip(),
           **({"acoperire": acoperire} if acoperire else {})}
    reg["loturi"][lot_id(materie, nr)] = lot
    if salveaza is not None:
        salveaza(reg)
    print(f"Deschis lotul {nr} al materiei „{materie}”. `adauga` scrie în el. În aplicație apare după prima bucată scrisă.")
    return lot


def cmd_loturi(dosar, args):
    reg = citeste_registru(dosar)
    st = stare_loturi(reg, citeste_lex(dosar))
    surse = citeste_surse(dosar) if any(v.get("acoperire") for v in reg.get("loturi", {}).values()) else None
    lot = reg.get("loturi", {})
    if not lot:
        print("(niciun lot)")
        return
    materie = potriveste_materie(reg, args.materie) if args.materie else None
    if args.materie and not materie:
        print(f"Materia „{args.materie}” nu există încă: primul ei lot va fi lotul 1.")
        return
    for m in sorted({v["materie"] for v in lot.values()}, key=norm):
        if materie and m != materie:
            continue
        print(m)
        for v in loturi_materiei(reg, m):
            L = lot_id(m, v["nr"])
            noi = sum(1 for e in reg["elemente"] if e.get("lot") == L)
            compl = sum(1 for e in reg["elemente"] if any(a.get("lot") == L for a in e.get("aparitii", [])))
            print(f"  lotul {v['nr']} ({v.get('data', '-')}) — {st.get(L, '?')} — {noi} elemente noi"
                  + (f", {compl} {'completare' if compl == 1 else 'completări'}" if compl else "") + (f" — {text_acoperire(v['acoperire'], surse)}" if v.get("acoperire") else "")
                  + (f" — {v['surse']}" if v.get("surse") else ""))


def _cu_categorie(reg, materie=None):
    if materie:
        m = potriveste_materie(reg, materie)
        if not m:
            sys.exit(f"EROARE: materia „{materie}” nu e în registru. Vezi `apis.py loturi`.")
        materie = m
    return [e for e in reg["elemente"] if e["tip"] in ("termen", "notiune") and (not materie or e["materie"] == materie)]


def arata_categorii(el, materii=()):
    arbore = {}
    for e in el:
        if e.get("categorie"):
            arbore.setdefault(e.get("clasa") or "", {}).setdefault(e["categorie"], []).append(e["element"])
    for fam in sorted(arbore, key=lambda f: (f == "", norm(f))):
        cats = arbore[fam]
        print(f"{fam or '(fără clasă)'} — {sum(len(v) for v in cats.values())} elemente, {len(cats)} categorii")
        for c in sorted(cats, key=norm):
            v = cats[c]
            motiv = categorie_invalida(c, materii)
            print(f"   {c} ({len(v)}): " + ", ".join(v[:6]) + (" …" if len(v) > 6 else "") + (f"   ← de refăcut: {motiv}" if motiv else ""))
    fara = [e["element"] for e in el if not e.get("categorie") and e.get("lexic") is not False]
    if fara:
        print(f"(fără categorie: {len(fara)} termeni și noțiuni; le completează `completeaza`: " + ", ".join(fara[:10]) + (" …)" if len(fara) > 10 else ")"))
    toate = {}
    for e in el:
        if e.get("categorie"):
            toate.setdefault(norm(e["categorie"]), []).append(e)
    nepotrivite = sum(1 for c in toate if categorie_invalida(toate[c][0]["categorie"], materii))
    mici = sum(1 for v in toate.values() if len(v) < 3)
    if nepotrivite or mici:
        print(f"(de refăcut, Apis §7: {nepotrivite} categorii care nu sunt un fel de lucru; {mici} categorii cu sub 3 elemente, de unit sau de completat)")


def cmd_categorii(dosar, args):
    reg = citeste_registru(dosar)
    el = _cu_categorie(reg, args.materie)
    if not (args.redenumeste or args.uneste or args.familie or args.aplica):
        arata_categorii(el, materii_registru(reg))
        return
    pe_cat = {}
    for e in el:
        if e.get("categorie"):
            pe_cat.setdefault(norm(e["categorie"]), []).append(e)
    redenumiri, familii = {}, {}
    if args.redenumeste:
        redenumiri[args.redenumeste[0]] = args.redenumeste[1]
    if args.uneste:
        if gol(args.in_):
            sys.exit("EROARE: --uneste cere și --in NOU (numele categoriei unite).")
        for c in args.uneste:
            redenumiri[c] = args.in_
    if args.familie:
        if not args.categorii:
            sys.exit("EROARE: --clasa CLASA cere categoriile care intră în ea.")
        familii[args.familie] = list(args.categorii)
    if args.aplica:
        try:
            d = json.loads(Path(args.aplica).expanduser().read_text(encoding="utf-8"))
        except json.JSONDecodeError as ex:
            sys.exit(f"EROARE: fișierul nu e JSON valid (linia {ex.lineno}): {ex.msg}")
        redenumiri.update(d.get("redenumiri") or {})
        familii.update(d.get("familii") or {})
        familii.update(d.get("clase") or {})
    erori = []
    for vechi_c, nou_c in redenumiri.items():
        if norm(vechi_c) not in pe_cat:
            erori.append(f"redenumire: nu există categoria „{vechi_c}”")
        if gol(nou_c):
            erori.append(f"redenumire: „{vechi_c}” n-are nume nou")
    harta_r = {norm(k): v.strip() for k, v in redenumiri.items() if not gol(v)}
    finale = {norm(harta_r.get(norm(e["categorie"]), e["categorie"])) for e in el if e.get("categorie")}
    vazute = {}
    for fam, cats in familii.items():
        if gol(fam):
            erori.append("clasă fără nume")
        elif norm(fam) not in CLASE_N:
            erori.append(f"„{fam}” nu e o clasă din listă ({'; '.join(CLASE)})")
        for c in cats:
            if norm(c) not in finale:
                erori.append(f"clasa „{fam}”: categoria „{c}” nu există (după redenumiri)")
            if norm(c) in vazute and vazute[norm(c)] != fam:
                erori.append(f"categoria „{c}” e pusă în două clase („{vazute[norm(c)]}”, „{fam}”)")
            vazute[norm(c)] = fam
    for e in erori:
        print(f"EROARE: {e}")
    if erori:
        sys.exit(f"Nu am schimbat nimic (erori: {len(erori)}).")
    schimbate = set()
    harta_f = {norm(c): CLASE_N.get(norm(fam), fam.strip()) for fam, cats in familii.items() for c in cats}
    for e in el:
        if not e.get("categorie"):
            continue
        c = harta_r.get(norm(e["categorie"]))
        if c and c != e["categorie"]:
            e["categorie"] = c
            schimbate.add(e["id"])
        f = harta_f.get(norm(e["categorie"]))
        if f and f != e.get("clasa"):
            e["clasa"] = f
            schimbate.add(e["id"])
    fam_cat = {}
    for e in el:
        if e.get("categorie") and e.get("clasa"):
            fam_cat.setdefault(norm(e["categorie"]), set()).add(e["clasa"])
    impartite = [c for c, f in fam_cat.items() if len(f) > 1]
    if impartite:
        print("avertisment: categorii cu elemente în clase diferite (pune toată categoria într-o clasă): " + ", ".join(impartite))
    if args.doar_verifica:
        print(f"Corect: s-ar schimba {len(schimbate)} elemente. Nu am scris nimic (--doar-verifica).")
        arata_categorii(el, materii_registru(reg))
        return
    scrie_registru(dosar, reg)
    print(f"Categorii actualizate: {len(schimbate)} elemente schimbate.")
    arata_categorii(el, materii_registru(reg))


def main():
    p = argparse.ArgumentParser(description="Registrul Apis: dicționarul comun și loturile.")
    p.add_argument("--dosar", help="folderul Cognito (cel cu Harta/Harta_cunoasterii.md)")
    sub = p.add_subparsers(dest="comanda", required=True)
    sub.add_parser("format")
    lt = sub.add_parser("lot")
    lt.add_argument("materie")
    lt.add_argument("--surse")
    lt.add_argument("--presupune")
    lt.add_argument("--reface", action="store_true")
    lt.add_argument("--sursa", action="append", metavar="ID", help="id-ul sursei din cognito.db (se poate repeta)")
    lt.add_argument("--pagini", action="append", metavar="DE-LA", help="paginile tipărite ale sursei de dinainte (51-57)")
    lt.add_argument("--nr", type=int, help="lotul existent căruia îi pui acoperirea")
    a = sub.add_parser("adauga")
    a.add_argument("fisier")
    a.add_argument("--doar-verifica", action="store_true")
    lo = sub.add_parser("loturi")
    lo.add_argument("materie", nargs="?")
    l = sub.add_parser("lista")
    l.add_argument("--tip", choices=TIPURI)
    l.add_argument("--materie")
    c = sub.add_parser("cauta")
    c.add_argument("text", nargs="+")
    e = sub.add_parser("elemente")
    e.add_argument("materie", nargs="?")
    e.add_argument("--lot", type=int)
    e.add_argument("--clasa")
    v = sub.add_parser("verifica")
    v.add_argument("materie", nargs="?")
    fz = sub.add_parser("fise")
    fz.add_argument("materie", nargs="?")
    fz.add_argument("--lot", type=int)
    cz = sub.add_parser("completeaza")
    cz.add_argument("fisier")
    cz.add_argument("--doar-verifica", action="store_true")
    sm = sub.add_parser("simuleaza")
    sm.add_argument("materie", nargs="?")
    sm.add_argument("--lot", type=int)
    sm.add_argument("-n", type=int, default=6)
    ct = sub.add_parser("categorii")
    ct.add_argument("--materie")
    ct.add_argument("--redenumeste", nargs=2, metavar=("VECHI", "NOU"))
    ct.add_argument("--uneste", nargs="+", metavar="CAT")
    ct.add_argument("--in", dest="in_", metavar="NOU")
    ct.add_argument("--clasa", "--familie", dest="familie", metavar="CLASA")
    ct.add_argument("categorii", nargs="*", help="categoriile pentru --clasa")
    ct.add_argument("--aplica", metavar="FIȘIER.json", help='{"redenumiri": {"vechi": "nou"}, "familii": {"CLASA": ["cat", …]}} („clase” e sinonim pentru „familii”)')
    ct.add_argument("--doar-verifica", action="store_true")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    vechi = {"glosare": "loturi", "sectiuni": "loturi"}
    if len(sys.argv) > 1 and sys.argv[1] in vechi:
        sys.exit(f"EROARE: `{sys.argv[1]}` nu mai există (dicționarul comun nu mai are glosare și secțiuni): folosește `apis.py {vechi[sys.argv[1]]}`.")
    argv = sys.argv[1:]
    if "cauta" in argv and "--" not in argv:
        i = argv.index("cauta")
        argv = argv[:i + 1] + ["--"] + argv[i + 1:]   # părțile de cuvânt încep cu „-” (-tor, -oză)
    args = p.parse_args(argv)
    if args.comanda == "format":
        print(json.dumps(SABLON, ensure_ascii=False, indent=2))
        return
    dosar = gaseste_dosar(args.dosar)
    {"lot": cmd_lot, "adauga": cmd_adauga, "loturi": cmd_loturi, "lista": cmd_lista, "cauta": cmd_cauta,
     "elemente": cmd_elemente, "verifica": cmd_verifica, "fise": cmd_fise, "completeaza": cmd_completeaza,
     "simuleaza": cmd_simuleaza, "categorii": cmd_categorii}[args.comanda](dosar, args)


if __name__ == "__main__":
    main()
