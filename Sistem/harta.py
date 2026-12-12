#!/usr/bin/env python3
"""harta.py — harta cunoașterii din sistemul de studiu Cognito.

Modelul judecă ce se scrie; scriptul face tot ce e mecanic: citește jurnalul,
verifică formatul liniilor, adaugă blocurile și calculează starea consolidată.

Comenzi:
  rezumat                       faza, domeniile, lacunele, punctele slabe, progresul pe materii
  concepte [--domeniu D ...] [--materie M] [--complet]
                                conceptele cu ultima stare (fără filtre: toate numele)
  slabe [--materie M]           punctele slabe GREȘIT nerezolvate
  progres [--materie M]         progresul fiecărei materii (ultima linie PROGRES)
  surse                         liniile SURSĂ vechi (istoric, dinainte de Nucleu v1.18)
  radacini                      părțile din liniile RĂDĂCINI vechi (istoric; lista curentă: apis.py lista --tip parte)
  scoruri [--materie M]         liniile SCOR, în ordine
  adauga [FIȘIER | -]           verifică un bloc [ACTUALIZARE HARTĂ] și îl adaugă la jurnal
         [--doar-verifica]      (fără fișier sau cu „-”: blocul se citește de la intrarea standard)
  verifica                      verifică tot jurnalul, fără să scrie nimic
  genereaza                     rescrie Harta_consolidata.md din jurnal

Opțiune comună: --dosar CALE   folderul Cognito (implicit: se caută singur).
Doar biblioteca standard; Python 3.8+.
"""

import argparse
import contextlib
import datetime as _dt
import difflib
import os
import re
import sys
import unicodedata
from pathlib import Path

NUME_HARTA = "Harta_cunoasterii.md"
NUME_CONSOLIDATA = "Harta_consolidata.md"
MARCAJ_JURNAL = "# JURNAL DE ACTUALIZĂRI"

SISTEME = {"corvus": "Corvus", "tyto": "Tyto", "apis": "Apis", "octopus": "Octopus"}
STARI = ["[✓]", "[~]", "[✗]"]
NIVELURI = {"FUNDAMENTAL": "FUNDAMENTAL", "STANDARD": "STANDARD", "PREMISĂ": "PREMISĂ", "PREMISA": "PREMISĂ"}
MODURI = ["grile", "redactare", "oracol", "lexic", "date"]
RANG_RE = re.compile(r"^(D|C|B|A|S|SS)!?$")
LUNGIME_NUME = 90  # peste atât, numele nu mai e o etichetă scurtă

# tipul liniei -> (numele canonic, număr minim de câmpuri, număr maxim de câmpuri)
TIPURI = {
    "DOMENIU NOU": ("DOMENIU NOU", 1, 1),
    "CONCEPT": ("CONCEPT", 5, 6),
    "PROGRES": ("PROGRES", 1, 1),
    "SURSĂ": ("SURSĂ", 3, 3),
    "SURSA": ("SURSĂ", 3, 3),
    "SCOR": ("SCOR", 2, 2),
    "GREȘIT": ("GREȘIT", 1, 2),
    "GREŞIT": ("GREȘIT", 1, 2),
    "GRESIT": ("GREȘIT", 1, 2),
    "REZOLVAT": ("REZOLVAT", 1, 1),
    "EROARE": ("EROARE", 1, 1),
    "RĂDĂCINI": ("RĂDĂCINI", 3, 3),
    "RADACINI": ("RĂDĂCINI", 3, 3),
    "CURIOZITATE": ("CURIOZITATE", 1, 1),
}

FORMATE = {
    "DOMENIU NOU": "DOMENIU NOU | [nume]",
    "CONCEPT": "CONCEPT | [domeniu] | [nume] | [stare] | [nivel] | [lanțul] | [notă]",
    "PROGRES": "PROGRES | [ce s-a parcurs din harta materiei; ce s-a sărit; de unde continui]",
    "SURSĂ": "SURSĂ | [material] | terminat / neterminat | [detalii] (format vechi, doar în istoric; acum: PROGRES)",
    "SCOR": "SCOR | [mod] [rang] | [scorurile rundelor]",
    "GREȘIT": "GREȘIT | [element] | [confuzia]",
    "REZOLVAT": "REZOLVAT | [element, exact ca în GREȘIT]",
    "EROARE": "EROARE | [tiparul]",
    "RĂDĂCINI": "RĂDĂCINI | [materie] | [material] | [părțile noi, separate prin virgulă]",
    "CURIOZITATE": "CURIOZITATE | [digresiunea]",
}


# ---------------------------------------------------------------- utilitare

def norm(text):
    """Cheia de identitate: NFC, ş/ţ cu virgulă, litere mici, spații comprimate."""
    t = unicodedata.normalize("NFC", text or "")
    t = t.replace("ş", "ș").replace("Ş", "Ș").replace("ţ", "ț").replace("Ţ", "Ț")
    t = t.casefold()
    t = re.sub(r"\s+", " ", t).strip()
    return t.rstrip(" .;,")


def fara_diacritice(text):
    t = unicodedata.normalize("NFD", norm(text))
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def asemanatoare(cheie, candidati, prag=0.82):
    """Candidații (chei normalizate) care seamănă cu cheia, cei mai apropiați primii."""
    baza = fara_diacritice(cheie)
    cuvinte = set(re.findall(r"\w{3,}", baza))
    rez = []
    for c in candidati:
        if c == cheie:
            continue
        alt = fara_diacritice(c)
        r = difflib.SequenceMatcher(None, baza, alt).ratio()
        cuv_alt = set(re.findall(r"\w{3,}", alt))
        # un nume scurtat („Farmacocinetica ADME”) e conținut, ca vorbe, în cel lung
        if cuvinte and cuv_alt and (cuvinte <= cuv_alt or cuv_alt <= cuvinte):
            r = max(r, prag)
        if r >= prag:
            rez.append((r, c))
    return [c for _, c in sorted(rez, reverse=True)]


def imparte_parti(text):
    """Împarte după virgulă, dar nu în interiorul parantezelor: „sub- (sus-, sup-)” rămâne întreg."""
    parti, curent, adanc = [], [], 0
    for ch in text:
        if ch in "([":
            adanc += 1
        elif ch in ")]":
            adanc = max(0, adanc - 1)
        if ch == "," and adanc == 0:
            parti.append("".join(curent).strip())
            curent = []
        else:
            curent.append(ch)
    parti.append("".join(curent).strip())
    return [p for p in parti if p]


def forme_parte(parte):
    """Formele unei părți, pentru a recunoaște o parte deja cunoscută:
    „sub- (sus-, sup-)” → sub-, sus-, sup-; „hem(at)-/-emie” → hem-, hemat-, -emie.
    Paranteza după spațiu e variantă sau sens; cea lipită de cuvânt e o literă opțională."""
    forme = set()
    for var in re.findall(r"\s\(([^)]*)\)", parte):
        forme.update(norm(v) for v in var.split(",") if "-" in v)
    baza = re.sub(r"\s+\([^)]*\)", "", parte)
    for f in baza.split("/"):
        f = f.strip()
        if not f:
            continue
        forme.add(norm(re.sub(r"\(([^)]*)\)", r"\1", f)))
        forme.add(norm(re.sub(r"\([^)]*\)", "", f)))
    return {f for f in forme if f}


def materii_alese(stare, filtru):
    """Materiile care corespund filtrului: întâi numele exact; altfel, materiile care conțin toate
    cuvintele filtrului ca vorbe întregi („Biologie” nu aduce „Microbiologie”)."""
    cunoscute = {fara_diacritice(m): norm(m) for m in stare.materii()}
    f = fara_diacritice(filtru)
    if f in cunoscute:
        return {cunoscute[f]}
    vorbe = re.findall(r"\w+", f)
    return {n for m, n in cunoscute.items()
            if vorbe and all(re.search(rf"(?<!\w){re.escape(v)}(?!\w)", m) for v in vorbe)}


def _apis():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import apis
    return apis


def gaseste_dosar(explicit=None):
    """Folderul Cognito = folderul care conține Harta/Harta_cunoasterii.md."""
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
    for baza in (acasa / "mnt", Path("/mnt"), Path("/mnt/user-data/uploads"), acasa):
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
    # căutare mai adâncă, limitată la 3 niveluri, fără arhivă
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
    sys.exit(f"EROARE: nu găsesc {NUME_HARTA}. Dă folderul Cognito cu --dosar CALE.")


# ---------------------------------------------------------------- citirea

class Bloc:
    def __init__(self, antet, nr_linie):
        self.antet = antet
        self.nr_linie = nr_linie
        self.data = self.sisteme = self.materie = self.tema = None
        self.linii = []  # (nr_linie, tip, câmpuri, text brut)
        self.erori = []


def citeste_antet(text, nr_linie):
    bloc = Bloc(text.strip(), nr_linie)
    corp = text.strip()[3:].strip()
    bucati = [b.strip() for b in re.split(r"\s+—\s+", corp, maxsplit=3)]
    if len(bucati) != 4 or not all(bucati):
        bloc.erori.append(f"linia {nr_linie}: antetul trebuie să fie „### AAAA-LL-ZZ — [sistem(e)] — [materie] — [temă]”")
        return bloc
    data, sisteme, materie, tema = bucati
    try:
        _dt.date.fromisoformat(data)
        bloc.data = data
    except ValueError:
        bloc.erori.append(f"linia {nr_linie}: data „{data}” nu e de forma AAAA-LL-ZZ")
    sist = []
    for s in re.split(r"\s*,\s*", sisteme):
        if norm(s) in SISTEME:
            sist.append(SISTEME[norm(s)])
        else:
            bloc.erori.append(f"linia {nr_linie}: sistemul „{s}” nu scrie în hartă (doar Corvus, Tyto, Apis)")
    bloc.sisteme, bloc.materie, bloc.tema = sist, materie, tema
    return bloc


def citeste_linie(bloc, text, nr_linie):
    bucati = [b.strip() for b in text.split("|")]
    tip_brut = unicodedata.normalize("NFC", bucati[0]).upper()
    if tip_brut not in TIPURI:
        bloc.erori.append(f"linia {nr_linie}: tip necunoscut „{bucati[0]}” (tipuri: {', '.join(FORMATE)})")
        return
    tip, minim, maxim = TIPURI[tip_brut]
    campuri = bucati[1:]
    if campuri and campuri[-1] == "" and len(campuri) > minim:
        campuri = campuri[:-1]
    if not (minim <= len(campuri) <= maxim) or any(c == "" for c in campuri[:minim]):
        bloc.erori.append(
            f"linia {nr_linie}: {tip} are {len(campuri)} câmpuri; formatul e „{FORMATE[tip]}” "
            f"(câmpurile se despart doar prin |, iar textul nu conține |)")
        return
    bloc.linii.append((nr_linie, tip, campuri, text.strip()))


def citeste_blocuri(text, nr_start=1):
    """Întoarce (blocuri, erori în afara blocurilor). Textul începe după marcajul jurnalului."""
    blocuri, erori, curent = [], [], None
    for i, linie in enumerate(text.splitlines(), start=nr_start):
        s = linie.strip()
        if not s or s.startswith("```"):
            continue
        if s.startswith("### "):
            curent = citeste_antet(s, i)
            blocuri.append(curent)
        elif s.startswith("#"):
            continue
        elif curent is None:
            if "|" in s and s.split("|")[0].strip().upper() in TIPURI:
                erori.append(f"linia {i}: linie de hartă fără antet de bloc deasupra")
        else:
            citeste_linie(curent, s, i)
    return blocuri, erori


def citeste_harta(dosar):
    cale = dosar / "Harta" / NUME_HARTA
    text = cale.read_text(encoding="utf-8")
    linii = text.splitlines()
    idx = next((i for i, l in enumerate(linii) if l.strip() == MARCAJ_JURNAL), None)
    if idx is None:
        sys.exit(f"EROARE: în {NUME_HARTA} lipsește rândul „{MARCAJ_JURNAL}”.")
    faza = None
    for i, l in enumerate(linii[:idx]):
        if l.strip().lower() == "## faza":
            faza = next((x.strip() for x in linii[i + 1:idx] if x.strip()), None)
            break
    jurnal = "\n".join(linii[idx + 1:])
    blocuri, erori = citeste_blocuri(jurnal, nr_start=idx + 2)
    return text, faza, blocuri, erori


# ---------------------------------------------------------------- starea

class Stare:
    def __init__(self):
        self.domenii = {}      # cheie -> nume afișat
        self.concepte = {}     # (domeniu, nume) normalizate -> dict: omonimele din domenii diferite rămân separate
        self.slabe = {}        # (materie, element) normalizate -> dict (deschise și rezolvate)
        self.surse = {}        # cheie -> dict (liniile SURSĂ vechi)
        self.progres = {}      # materia (cheie) -> ultima linie PROGRES / SURSĂ a materiei
        self.scoruri = []
        self.erori_rec = {}    # cheie -> dict
        self.radacini = {}     # cheie -> dict
        self.curiozitati = []
        self.nr_blocuri = 0
        self.ultima_data = None

    def materii(self):
        m = set()
        for c in self.concepte.values():
            m.update(c.get("materii") or [])
        m.update(v["materie"] for v in self.slabe.values())
        m.update(s["materie"] for s in self.scoruri)
        m.update(s["materie"] for s in self.surse.values())
        m.update(s["materie"] for s in self.progres.values())
        return {x for x in m if x}

    def aplica(self, bloc, avertismente=None, strict=False):
        """Aplică blocul. Cu strict=True, întoarce erorile de sens, fără să modifice starea."""
        erori = []
        avert = avertismente if avertismente is not None else []
        domenii_noi = {}
        for nr, tip, c, _ in bloc.linii:
            if tip == "DOMENIU NOU":
                k = norm(c[0])
                if k in self.domenii:
                    avert.append(f"linia {nr}: domeniul „{c[0]}” există deja; linia DOMENIU NOU nu era necesară")
                else:
                    sim = asemanatoare(k, list(self.domenii))
                    if sim:
                        avert.append(f"linia {nr}: domeniul nou „{c[0]}” seamănă cu „{self.domenii[sim[0]]}”; "
                                     f"dacă e același, folosește numele existent")
                domenii_noi[k] = c[0]
        toate_domeniile = dict(self.domenii, **domenii_noi)

        for nr, tip, c, _ in bloc.linii:
            if tip == "CONCEPT":
                dom, nume, stare, nivel, lant = c[:5]
                nota = c[5] if len(c) > 5 else ""
                if norm(dom) not in toate_domeniile:
                    sim = asemanatoare(norm(dom), list(toate_domeniile), prag=0.7)
                    sugestie = f" Seamănă cu: „{toate_domeniile[sim[0]]}”." if sim else ""
                    erori.append(f"linia {nr}: domeniul „{dom}” nu există; adaugă întâi „DOMENIU NOU | {dom}” "
                                 f"sau folosește un domeniu existent.{sugestie}")
                if stare not in STARI:
                    erori.append(f"linia {nr}: starea „{stare}” nu e una dintre {', '.join(STARI)}")
                if nivel.upper() not in NIVELURI:
                    erori.append(f"linia {nr}: nivelul „{nivel}” nu e FUNDAMENTAL, STANDARD sau PREMISĂ")
                if stare in ("[~]", "[✗]") and not nota:
                    erori.append(f"linia {nr}: la {stare} nota (ce anume lipsește) e obligatorie")
                if len(nume) > LUNGIME_NUME:
                    avert.append(f"linia {nr}: numele are {len(nume)} caractere; numele e o etichetă scurtă, "
                                 f"lanțul merge în câmpul [lanțul]")
                k = (norm(dom), norm(nume))
                if k not in self.concepte:
                    pe_nume = {n: c for (_, n), c in self.concepte.items()}
                    if k[1] in pe_nume:
                        avert.append(f"linia {nr}: conceptul „{nume}” există și în domeniul „{pe_nume[k[1]]['domeniu']}”; "
                                     f"aici intră ca alt concept, în „{dom}”. Dacă e același concept, folosește domeniul existent")
                    else:
                        sim = asemanatoare(k[1], list(pe_nume))
                        if sim:
                            avert.append(f"linia {nr}: conceptul nou „{nume}” seamănă cu „{pe_nume[sim[0]]['nume']}”; "
                                         f"dacă e același concept, folosește exact numele existent")
            elif tip == "SURSĂ":
                if norm(c[1]) not in ("terminat", "neterminat"):
                    erori.append(f"linia {nr}: al doilea câmp al SURSĂ e „terminat” sau „neterminat”, nu „{c[1]}”")
                k = norm(c[0])
                if k not in self.surse:
                    sim = asemanatoare(k, list(self.surse))
                    if sim:
                        avert.append(f"linia {nr}: sursa nouă „{c[0]}” seamănă cu „{self.surse[sim[0]]['material']}”; "
                                     f"dacă e aceeași, folosește exact numele existent")
            elif tip == "SCOR":
                parti = c[0].split()
                if len(parti) != 2 or parti[0].lower() not in MODURI or not RANG_RE.match(parti[1].upper()):
                    erori.append(f"linia {nr}: SCOR începe cu „[mod] [rang]” (ex.: „grile B”, „lexic C!”), nu „{c[0]}”")
                elif parti[0].lower() == "lexic" and parti[1].upper().rstrip("!") in ("S", "SS"):
                    erori.append(f"linia {nr}: la lexic rangurile sunt D, C, B, A")
                elif parti[0].lower() == "date" and parti[1].upper().rstrip("!") not in ("D", "B"):
                    erori.append(f"linia {nr}: la date rangurile sunt D și B")
                if not re.search(r"\d", c[1]):
                    erori.append(f"linia {nr}: SCOR nu conține niciun scor")
            elif tip == "GREȘIT":
                m = norm(bloc.materie or "")
                k = (m, norm(c[0]))
                if len(c) == 1 and re.search(r"\s[—–]\s", c[0]):
                    avert.append(f"linia {nr}: elementul GREȘIT conține „—”; dacă după el e confuzia, "
                                 f"mut-o în câmpul al doilea: „GREȘIT | [element] | [confuzia]”")
                if k not in self.slabe:
                    sim = asemanatoare(k[1], [e for mm, e in self.slabe if mm == m])
                    if sim:
                        avert.append(f"linia {nr}: punctul slab nou „{c[0]}” seamănă cu „{self.slabe[(m, sim[0])]['element']}”; "
                                     f"dacă e același, folosește exact numele existent")
            elif tip == "REZOLVAT":
                m = norm(bloc.materie or "")
                k = (m, norm(c[0]))
                deschis = k in self.slabe and self.slabe[k]["rezolvat"] is None
                greșit_acum = any(t == "GREȘIT" and norm(x[0]) == k[1] for _, t, x, _ in bloc.linii)
                if not deschis and not greșit_acum:
                    deschise = [e for (mm, e), v in self.slabe.items() if mm == m and v["rezolvat"] is None]
                    sim = asemanatoare(k[1], deschise, prag=0.6)
                    aiurea = sorted(v["materie"] for (mm, e), v in self.slabe.items()
                                    if e == k[1] and mm != m and v["rezolvat"] is None)
                    sugestie = (f" E deschis la {', '.join(aiurea)}: REZOLVAT se scrie într-un bloc al acelei materii." if aiurea
                                else f" Seamănă cu: „{self.slabe[(m, sim[0])]['element']}”." if sim else "")
                    erori.append(f"linia {nr}: „{c[0]}” nu e un punct slab deschis; REZOLVAT folosește exact "
                                 f"numele din GREȘIT (vezi `harta.py slabe`).{sugestie}")
                elif greșit_acum and not deschis:
                    erori.append(f"linia {nr}: „{c[0]}” e GREȘIT în același bloc; REZOLVAT vine doar într-un chat ulterior")
            elif tip == "RĂDĂCINI":
                parti = imparte_parti(c[2])
                if not parti:
                    erori.append(f"linia {nr}: RĂDĂCINI fără părți")
                index = {}
                for r in self.radacini.values():
                    for f in forme_parte(r["parte"]):
                        index.setdefault(f, r["parte"])
                for p in parti:
                    if norm(p) in self.radacini:
                        avert.append(f"linia {nr}: „{p}” e deja în hartă; nu mai trebuie scrisă")
                        continue
                    comune = sorted({index[f] for f in forme_parte(p) if f in index})
                    if comune:
                        avert.append(f"linia {nr}: „{p}” seamănă cu partea cunoscută „{comune[0]}”; dacă e aceeași, "
                                     f"scoate-o din linie; dacă e alt sens (ex.: in- „în” / in- negativ), las-o")
            elif tip == "EROARE":
                k = norm(c[0])
                if k not in self.erori_rec:
                    sim = asemanatoare(k, list(self.erori_rec), prag=0.75)
                    if sim:
                        avert.append(f"linia {nr}: tiparul „{c[0][:60]}…” seamănă cu unul existent; "
                                     f"dacă e același, folosește exact textul existent")

        if strict:
            return erori
        self._inregistreaza(bloc, domenii_noi)
        return erori

    def _inregistreaza(self, bloc, domenii_noi):
        self.nr_blocuri += 1
        if bloc.data and (self.ultima_data is None or bloc.data > self.ultima_data):
            self.ultima_data = bloc.data
        for k, v in domenii_noi.items():
            self.domenii.setdefault(k, v)
        for nr, tip, c, _ in bloc.linii:
            ref = {"data": bloc.data, "materie": bloc.materie, "tema": bloc.tema}
            if tip == "CONCEPT":
                dom, nume, stare, nivel, lant = c[:5]
                k = (norm(dom), norm(nume))
                vechi = self.concepte.get(k)
                self.domenii.setdefault(norm(dom), dom)
                self.concepte[k] = dict(ref, nume=vechi["nume"] if vechi else nume, domeniu=self.domenii[norm(dom)], stare=stare,
                                        nivel=NIVELURI[nivel.upper()] if nivel.upper() in NIVELURI else nivel,
                                        lant=lant, nota=c[5] if len(c) > 5 else "",
                                        prima=vechi["prima"] if vechi else bloc.data,
                                        materii=(vechi["materii"] if vechi else set()) | {bloc.materie},
                                        istoric=(vechi["istoric"] if vechi else []) + [(bloc.data, stare)])
            elif tip == "SURSĂ":
                self.surse[norm(c[0])] = dict(ref, material=c[0], stadiu=norm(c[1]), detalii=c[2])
                self.progres[norm(bloc.materie or "")] = dict(ref, text=f"{c[0]} — {c[1]} — {c[2]}", vechi=True)
            elif tip == "PROGRES":
                self.progres[norm(bloc.materie or "")] = dict(ref, text=c[0], vechi=False)
            elif tip == "SCOR":
                self.scoruri.append(dict(ref, mod_rang=c[0], scor=c[1]))
            elif tip == "GREȘIT":
                k = (norm(bloc.materie or ""), norm(c[0]))
                vechi = self.slabe.get(k)
                self.slabe[k] = dict(ref, element=c[0],
                                     confuzie=c[1] if len(c) > 1 and c[1] else (vechi["confuzie"] if vechi else ""),
                                     ori=(vechi["ori"] if vechi else 0) + 1,
                                     prima=vechi["prima"] if vechi else bloc.data, rezolvat=None)
            elif tip == "REZOLVAT":
                k = (norm(bloc.materie or ""), norm(c[0]))
                if k in self.slabe:
                    self.slabe[k]["rezolvat"] = bloc.data
            elif tip == "EROARE":
                k = norm(c[0])
                vechi = self.erori_rec.get(k)
                self.erori_rec[k] = dict(text=vechi["text"] if vechi else c[0], ori=(vechi["ori"] if vechi else 0) + 1,
                                         prima=vechi["prima"] if vechi else bloc.data, ultima=bloc.data)
            elif tip == "RĂDĂCINI":
                for p in imparte_parti(c[2]):
                    self.radacini.setdefault(norm(p), dict(parte=p, materie=c[0], material=c[1], data=bloc.data))
            elif tip == "CURIOZITATE":
                self.curiozitati.append(dict(ref, text=c[0]))


def construieste(dosar, strict_jurnal=False):
    text, faza, blocuri, erori_libere = citeste_harta(dosar)
    stare = Stare()
    probleme = list(erori_libere)
    for b in blocuri:
        if b.erori:
            probleme += [f"[{b.antet}] {e}" for e in b.erori]
        erori_sens = stare.aplica(b)
        probleme += [f"[{b.antet}] {e}" for e in erori_sens]
    return text, faza, blocuri, stare, probleme


# ---------------------------------------------------------------- afișarea

def filtreaza_domenii(stare, domenii):
    if not domenii:
        return None
    alese = set()
    for d in domenii:
        nd = norm(d)
        potriviri = [k for k in stare.domenii if nd == k or nd in k]
        if not potriviri:
            sim = asemanatoare(nd, list(stare.domenii), prag=0.6)
            potriviri = sim[:1]
        if not potriviri:
            print(f"(domeniul „{d}” nu există în hartă)")
        alese.update(potriviri)
    return alese


def text_concepte(stare, domenii=None, materie=None, complet=False, titlu_nivel="##"):
    out = []
    pe_domenii = {}
    alese = materii_alese(stare, materie) if materie else None
    for c in stare.concepte.values():
        if domenii is not None and norm(c["domeniu"]) not in domenii:
            continue
        if alese is not None and not ({norm(m) for m in c["materii"]} & alese):
            continue
        pe_domenii.setdefault(c["domeniu"], []).append(c)
    for dom in sorted(pe_domenii, key=lambda d: fara_diacritice(d)):
        lst = pe_domenii[dom]
        n = {s: sum(1 for c in lst if c["stare"] == s) for s in STARI}
        out.append(f"{titlu_nivel} {dom}  ({n['[✓]']} ✓ · {n['[~]']} ~ · {n['[✗]']} ✗)")
        for c in sorted(lst, key=lambda c: (STARI.index(c["stare"]) if c["stare"] in STARI else 9, fara_diacritice(c["nume"]))):
            linie = f"- {c['stare']} {c['nume']} — {c['nivel']} — {c['data']}"
            if c["nota"]:
                linie += f" — {c['nota']}"
            out.append(linie)
            if complet:
                out.append(f"    lanțul: {c['lant']}")
        out.append("")
    if not out:
        out.append("(niciun concept)")
    return "\n".join(out).rstrip()


def text_slabe(stare, materie=None):
    alese = materii_alese(stare, materie) if materie else None
    deschise = [v for v in stare.slabe.values() if v["rezolvat"] is None
                and (alese is None or norm(v["materie"] or "") in alese)]
    if not deschise:
        return "(niciun punct slab nerezolvat)"
    out, pe_materii = [], {}
    for v in deschise:
        pe_materii.setdefault(v["materie"], []).append(v)
    for m in sorted(pe_materii):
        out.append(f"## {m}")
        for v in sorted(pe_materii[m], key=lambda v: v["prima"] or ""):
            ori = f" (greșit de {v['ori']} ori)" if v["ori"] > 1 else ""
            conf = f" — {v['confuzie']}" if v["confuzie"] else ""
            out.append(f"- {v['element']}{conf} — din {v['prima']}{ori}")
        out.append("")
    return "\n".join(out).rstrip()


def text_surse(stare, doar_neterminate=False):
    lst = [s for s in stare.surse.values() if not doar_neterminate or s["stadiu"] == "neterminat"]
    if not lst:
        return "(nicio sursă)" if not doar_neterminate else "(nicio sursă neterminată)"
    return "\n".join(f"- {s['material']} — {s['stadiu']} — {s['data']} — {s['detalii']}"
                     for s in sorted(lst, key=lambda s: s["data"] or ""))


def text_progres(stare, materie=None):
    alese = materii_alese(stare, materie) if materie else None
    lst = [p for k, p in stare.progres.items() if alese is None or k in alese]
    if not lst:
        return "(niciun progres scris)"
    return "\n".join(f"- {p['materie']} — {p['data']} — {p['text']}"
                     + (" (linie veche SURSĂ; o înlocuiește primul PROGRES al materiei)" if p.get("vechi") else "")
                     for p in sorted(lst, key=lambda p: fara_diacritice(p["materie"] or "")))


def text_scoruri(stare, materie=None, ultimele=None):
    alese = materii_alese(stare, materie) if materie else None
    lst = [s for s in stare.scoruri if alese is None or norm(s["materie"] or "") in alese]
    if ultimele:
        lst = lst[-ultimele:]
    if not lst:
        return "(niciun scor)"
    return "\n".join(f"- {s['data']} — {s['materie']} — {s['tema']} — {s['mod_rang']}: {s['scor']}" for s in lst)


def text_radacini(stare):
    if not stare.radacini:
        return "(nicio parte cunoscută)"
    parti = sorted(stare.radacini.values(), key=lambda r: fara_diacritice(r["parte"]).lstrip("-"))
    return f"{len(parti)} părți: " + ", ".join(r["parte"] for r in parti)


def text_erori(stare):
    if not stare.erori_rec:
        return "(niciun tipar)"
    lst = sorted(stare.erori_rec.values(), key=lambda e: (-e["ori"], e["prima"] or ""))
    return "\n".join(f"- {e['text']}" + (f" (de {e['ori']} ori, ultima {e['ultima']})" if e["ori"] > 1 else f" ({e['prima']})")
                     for e in lst)


def rezumat(faza, stare, probleme):
    nc = len(stare.concepte)
    n = {s: sum(1 for c in stare.concepte.values() if c["stare"] == s) for s in STARI}
    out = [
        f"FAZA: {faza or '(nescrisă)'}",
        f"JURNAL: {stare.nr_blocuri} blocuri; ultimul din {stare.ultima_data or '-'}",
        f"CONCEPTE: {nc} ({n['[✓]']} ✓ · {n['[~]']} ~ · {n['[✗]']} ✗) în {len(stare.domenii)} domenii",
        "",
        "DOMENII:",
    ]
    for k, dom in sorted(stare.domenii.items(), key=lambda kv: fara_diacritice(kv[1])):
        lst = [c for c in stare.concepte.values() if norm(c["domeniu"]) == k]
        m = {s: sum(1 for c in lst if c["stare"] == s) for s in STARI}
        out.append(f"- {dom}  ({m['[✓]']} ✓ · {m['[~]']} ~ · {m['[✗]']} ✗)")
    out += ["", "LACUNE ȘI FISURI ([~] și [✗]):"]
    lac = [c for c in stare.concepte.values() if c["stare"] in ("[~]", "[✗]")]
    if lac:
        for c in sorted(lac, key=lambda c: (fara_diacritice(c["domeniu"]), c["stare"])):
            out.append(f"- {c['stare']} {c['nume']} ({c['domeniu']}) — {c['nota']}")
    else:
        out.append("(niciuna)")
    out += ["", "PUNCTE SLABE NEREZOLVATE:", text_slabe(stare), "",
            "PROGRESUL PE MATERII:", text_progres(stare), "",
            "ERORI RECURENTE:", text_erori(stare), "",
            "ULTIMELE SCORURI:", text_scoruri(stare, ultimele=5), "",
            f"CURIOZITĂȚI PARCATE: {len(stare.curiozitati)}"]
    if probleme:
        out += ["", f"ATENȚIE: jurnalul are {len(probleme)} probleme de format; rulează `harta.py verifica`."]
    return "\n".join(out)


def scrie_consolidata(dosar, faza, stare, probleme):
    acum = _dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    rezolvate = sum(1 for v in stare.slabe.values() if v["rezolvat"])
    parti = [
        "# HARTA CONSOLIDATĂ",
        f"Generată automat de harta.py la {acum}, din jurnalul din {NUME_HARTA}. "
        "Nu o edita: se rescrie la fiecare bloc nou.",
        "",
        f"**Faza:** {faza or '(nescrisă)'} · **Blocuri în jurnal:** {stare.nr_blocuri} · "
        f"**Concepte:** {len(stare.concepte)} · **Puncte slabe:** "
        f"{sum(1 for v in stare.slabe.values() if v['rezolvat'] is None)} nerezolvate, {rezolvate} rezolvate",
        "",
        "## Domenii de concepte",
        "",
        text_concepte(stare, complet=True, titlu_nivel="###"),
        "",
        "## Puncte slabe nerezolvate (Tyto)",
        "",
        text_slabe(stare).replace("## ", "### "),
        "",
        "## Progresul pe materii",
        "",
        text_progres(stare),
        "",
        "## Surse (istoric: liniile SURSĂ de dinainte de Nucleu v1.18)",
        "",
        text_surse(stare),
        "",
        "## Scoruri (Tyto)",
        "",
        text_scoruri(stare),
        "",
        "## Erori recurente",
        "",
        text_erori(stare),
        "",
        "## Rădăcini din jurnal (istoric; lista curentă: registrul Apis, `apis.py lista`)",
        "",
        text_radacini(stare),
        "",
        "## Curiozități parcate",
        "",
        "\n".join(f"- {c['text']} ({c['data']})" for c in stare.curiozitati) or "(niciuna)",
        "",
    ]
    if probleme:
        parti += ["## Probleme de format în jurnal", ""] + [f"- {p}" for p in probleme] + [""]
    _apis().scrie_atomic(dosar / "Harta" / NUME_CONSOLIDATA, "\n".join(parti))


# ---------------------------------------------------------------- comenzile

def cmd_adauga(args, dosar):
    if args.fisier in (None, "-"):
        brut = sys.stdin.read()
    else:
        brut = Path(args.fisier).expanduser().read_text(encoding="utf-8")
    brut = brut.replace("[ACTUALIZARE HARTĂ]", "").strip()
    blocuri, erori_libere = citeste_blocuri(brut)
    if not blocuri:
        sys.exit("EROARE: nu găsesc niciun bloc; blocul începe cu „### AAAA-LL-ZZ — [sistem(e)] — [materie] — [temă]”.")
    if len(blocuri) > 1:
        sys.exit("EROARE: un singur bloc pe rulare.")
    bloc = blocuri[0]
    if not bloc.linii and not bloc.erori:
        sys.exit("EROARE: blocul nu are nicio linie.")

    text, faza, existente, stare, probleme = construieste(dosar)
    for b in existente:
        if norm(b.antet) == norm(bloc.antet) and [x[3] for x in b.linii] == [x[3] for x in bloc.linii]:
            sys.exit(f"EROARE: blocul „{bloc.antet}” e deja în hartă, identic. Nu l-am adăugat a doua oară.")

    if any(t == "SURSĂ" for _, t, _, _ in bloc.linii):
        sys.exit("EROARE: SURSĂ nu se mai scrie: harta ține progresul pe materie, nu pe material. "
                 "Folosește „PROGRES | [ce s-a parcurs din harta materiei; ce s-a sărit; de unde continui]”.")
    if any(t == "RĂDĂCINI" for _, t, _, _ in bloc.linii):
        sys.exit("EROARE: Apis nu mai scrie în hartă. Părțile de cuvânt intră în registrul Apis, cu "
                 "`python3 apis.py adauga [fișier]`. Scoate linia RĂDĂCINI din bloc.")
    avert = []
    erori = erori_libere + bloc.erori + stare.aplica(bloc, avertismente=avert, strict=True)
    for a in avert:
        print(f"avertisment: {a}")
    if erori:
        for e in erori:
            print(f"EROARE: {e}")
        sys.exit(f"Nu am scris nimic în hartă (erori: {len(erori)}). Corectează blocul și rulează din nou.")
    if args.doar_verifica:
        print(f"Blocul e corect ({len(bloc.linii)} linii). Nu am scris nimic (--doar-verifica).")
        return

    linii_bloc = [bloc.antet] + [x[3] for x in bloc.linii]
    cale = dosar / "Harta" / NUME_HARTA
    apis = _apis()
    # lacătul comun al scrierilor din Sistem/ (apis.py, tyto.py, importa.py)
    with apis.lacat_sistem(dosar) if (dosar / "Sistem").is_dir() else contextlib.nullcontext():
        brut = cale.read_bytes()
        if cale.read_text(encoding="utf-8") != text:
            sys.exit(f"EROARE: {NUME_HARTA} s-a schimbat după ce am citit-o (altă scriere în paralel). "
                     "Nu am scris nimic; rulează din nou.")
        sufix = "" if text.endswith("\n\n") else ("\n" if text.endswith("\n") else "\n\n")
        apis.copie_de_siguranta(cale)   # o copie ratată oprește scrierea
        apis.scrie_atomic(cale, brut + (sufix + "\n".join(linii_bloc) + "\n").encode("utf-8"))
        _, faza, _, stare_noua, probleme_noi = construieste(dosar)
        if len(probleme_noi) > len(probleme):
            apis.scrie_atomic(cale, brut)
            for p in probleme_noi[len(probleme):]:
                print(f"EROARE: {p}")
            sys.exit("Blocul ar fi adus probleme noi în jurnal; harta a rămas cum era.")
        scrie_consolidata(dosar, faza, stare_noua, probleme_noi)
    print(f"Adăugat în hartă: {bloc.antet}")
    print(f"({len(bloc.linii)} linii; {NUME_CONSOLIDATA} regenerată)")


# ---------------------------------------------------------------- starea unei materii, pe module

def _id_ord(x):
    m = re.match(r"(\d+)([a-z]*)$", x)
    return (int(m.group(1)), m.group(2)) if m else (10 ** 6, x)


def _dosar_materie(dosar, materie):
    """Folderul Materii/[Materie], găsit fără diacritice și fără majuscule („Genetică medicală” → Genetica medicala)."""
    baza = Path(dosar) / "Materii"
    if not baza.is_dir():
        return None
    tinta = fara_diacritice(materie)
    return next((d for d in baza.iterdir() if d.is_dir() and fara_diacritice(d.name) == tinta), None)


def module_harta_materiei(dosar, materie):
    """Modulele din Harta materiei.md, în ordinea lor: [(id, titlu)]; None dacă harta lipsește."""
    d = _dosar_materie(dosar, materie)
    cale = d / "Harta materiei.md" if d else None
    if not cale or not cale.is_file():
        return None
    out = []
    for l in cale.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*(\d+[a-z]?)\.\s+(.*)", l)
        if m and not l.lstrip().startswith("#"):
            out.append((m.group(1), m.group(2).strip()))
    return out


def _module_casete(dosar, materie):
    d = _dosar_materie(dosar, materie)
    cale = d / "Casete.md" if d else None
    if not cale or not cale.is_file():
        return []
    ids = []
    for l in cale.read_text(encoding="utf-8").splitlines():
        m = re.match(r"##\s.*\((\d+[a-z]?)\)\s*$", l)
        if m:
            ids.append(m.group(1))
    return ids


def _module_banca(dosar, materie):
    cale = Path(dosar) / "Sistem" / "date.json"
    if not cale.is_file():
        return set()
    try:
        import json
        d = json.loads(cale.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return set()
    tinta = fara_diacritice(materie)
    return {str(k) for b in d.get("banci", []) if fara_diacritice(b.get("materie", "")) == tinta for k in (b.get("module") or {})}


def _parcurse_din_progres(text, ordine):
    """Modulele date drept parcurse în textul liniei PROGRES (citire automată, aproximativă)."""
    poz = {x: i for i, x in enumerate(ordine)}
    ID = r"\d+[a-z]?"
    LISTA = rf"{ID}(?:\s*[–-]\s*{ID})?(?:\s*(?:,|și)\s*{ID}(?:\s*[–-]\s*{ID})?)*"
    def extinde(lista):
        out = set()
        for parte in re.split(r"\s*(?:,|și)\s*", lista):
            m = re.match(rf"({ID})\s*[–-]\s*({ID})$", parte.strip())
            if m and m.group(1) in poz and m.group(2) in poz:
                out.update(ordine[poz[m.group(1)]:poz[m.group(2)] + 1])
            elif parte.strip() in poz:
                out.add(parte.strip())
        return out
    parcurse = set()
    for fraza in re.split(r"[;.]\s+", text):
        f = fraza.lower()
        if "parcurs" not in f or "neparcurs" in f:
            continue
        dupa = re.search(rf"parcurs[ea]?\s+({LISTA})", fraza)
        inainte = re.search(rf"modul(?:ele|ul)\s+({LISTA})", fraza)
        if dupa:
            parcurse |= extinde(dupa.group(1))
        elif inainte:
            parcurse |= extinde(inainte.group(1))
    return parcurse


def text_stare(dosar, stare, materie):
    harta = module_harta_materiei(dosar, materie)
    if harta is None:
        return f"EROARE: nu găsesc Materii/[{materie}]/Harta materiei.md."
    ordine = [x for x, _ in harta]
    titlu = dict(harta)
    pr = next((p for p in stare.progres.values() if fara_diacritice(p.get("materie") or "") == fara_diacritice(materie)), None)
    parcurse = _parcurse_din_progres(pr["text"], ordine) if pr else set()
    casete = _module_casete(dosar, materie)
    banca = _module_banca(dosar, materie)
    fmt = lambda xs: ", ".join(sorted(xs, key=lambda x: (ordine.index(x) if x in ordine else 10 ** 6, _id_ord(x)))) or "—"
    linii = [f"{materie} — harta materiei: {len(ordine)} module",
             f"Ultimul PROGRES: " + (f"{pr['data']} — {pr['text']}" if pr else "(niciunul)"),
             f"Parcurse, după PROGRES (citire automată; textul de mai sus decide): {fmt(parcurse)}",
             f"Cu casetă de lucru (Casete.md): {fmt(set(casete))}",
             f"În banca de date: {fmt(banca)}"]
    nep = []
    for x in sorted(set(casete) - set(ordine), key=_id_ord):
        nep.append(f"caseta modulului {x} e în Casete.md, dar modulul {x} nu e în harta materiei")
    for x in sorted(banca - set(ordine), key=_id_ord):
        nep.append(f"modulul {x} e în banca de date, dar nu e în harta materiei")
    for x in sorted({c for c in casete if casete.count(c) > 1}, key=_id_ord):
        nep.append(f"modulul {x} are mai multe casete în Casete.md")
    for x in sorted(set(casete) & banca, key=_id_ord):
        nep.append(f"modulul {x} are casetă de lucru și e și în bancă: după verificarea băncii și a PDF-ului, secțiunea lui se scoate din Casete.md")
    for x in [c for c in ordine if c in set(casete) and c not in parcurse]:
        nep.append(f"modulul {x} ({titlu[x]}) are casetă, dar PROGRES nu-l dă drept parcurs: verifică modulul (bariera) înainte să continui")
    for x in [c for c in ordine if c in banca and c not in parcurse]:
        nep.append(f"modulul {x} e în bancă, dar PROGRES nu-l dă drept parcurs")
    linii.append("Nepotriviri: " + ("niciuna" if not nep else ""))
    linii += [f"- {n}" for n in nep]
    linii.append("(O premisă sau un modul fără date de examen fără casetă e normal.)")
    return "\n".join(linii)


def main():
    p = argparse.ArgumentParser(description="Harta cunoașterii Cognito.")
    p.add_argument("--dosar", help="folderul Cognito (cel cu Harta_cunoasterii.md)")
    sub = p.add_subparsers(dest="comanda", required=True)
    sub.add_parser("rezumat")
    c = sub.add_parser("concepte")
    c.add_argument("--domeniu", action="append")
    c.add_argument("--materie")
    c.add_argument("--complet", action="store_true", help="arată și lanțul fiecărui concept")
    s = sub.add_parser("slabe")
    s.add_argument("--materie")
    pr = sub.add_parser("progres")
    pr.add_argument("--materie")
    sub.add_parser("surse")
    sub.add_parser("radacini")
    sc = sub.add_parser("scoruri")
    sc.add_argument("--materie")
    a = sub.add_parser("adauga")
    a.add_argument("fisier", nargs="?")
    a.add_argument("--doar-verifica", action="store_true")
    sub.add_parser("verifica")
    st = sub.add_parser("stare", help="starea unei materii, pe module: casete, bancă, progres")
    st.add_argument("--materie", required=True)
    sub.add_parser("genereaza")
    args = p.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    dosar = gaseste_dosar(args.dosar)

    if args.comanda == "adauga":
        return cmd_adauga(args, dosar)

    _, faza, blocuri, stare, probleme = construieste(dosar)
    if args.comanda == "rezumat":
        print(rezumat(faza, stare, probleme))
    elif args.comanda == "concepte":
        print(text_concepte(stare, filtreaza_domenii(stare, args.domeniu), args.materie, args.complet))
    elif args.comanda == "slabe":
        print(text_slabe(stare, args.materie))
    elif args.comanda == "progres":
        print(text_progres(stare, args.materie))
    elif args.comanda == "surse":
        print(text_surse(stare))
    elif args.comanda == "radacini":
        print(text_radacini(stare))
        print("\nAtenție: e doar istoricul din jurnal. Lista curentă a părților e în registrul Apis: "
              "python3 apis.py lista --tip parte")
    elif args.comanda == "scoruri":
        print(text_scoruri(stare, args.materie))
    elif args.comanda == "stare":
        print(text_stare(dosar, stare, args.materie))
    elif args.comanda == "verifica":
        if probleme:
            for pr in probleme:
                print(f"EROARE: {pr}")
            sys.exit(f"Jurnalul are probleme: {len(probleme)} ({len(blocuri)} blocuri citite).")
        print(f"Jurnalul e corect: {len(blocuri)} blocuri, {len(stare.concepte)} concepte.")
    elif args.comanda == "genereaza":
        scrie_consolidata(dosar, faza, stare, probleme)
        print(f"{NUME_CONSOLIDATA} regenerată ({len(blocuri)} blocuri).")


if __name__ == "__main__":
    main()
