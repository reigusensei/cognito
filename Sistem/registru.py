#!/usr/bin/env python3
"""registru.py — registrul nou Cognito (Sistem/cognito.db, SQLite): singurul modul Python care deschide baza.

Ce ține baza (Aplicatia/REGISTRU.md, etapa 1): sursele, cuprinsul lor (secțiunile), cerințele verificabile ale
fiecărei secțiuni, itemii (grilele, cu cele 5 variante), profilurile de surse (bibliografiile de examen),
încercările și starea fiecărui item, plus un index de text (FTS5) peste textul OCR al paginilor.
Încercările și stările le scrie aplicația Tyto (Aplicatia/fisiere.js), nu acest script.

Comenzi (rulate din folderul Cognito: python3 Sistem/registru.py …):
  init                                   creează baza sau aplică migrările care lipsesc (mod WAL)
  versiune                               versiunea schemei din bază și cea a scriptului
  importa FIȘIER.json                    tot ce e în fișier, într-o singură tranzacție, în ordinea:
                                         surse, sectiuni, cerinte, itemi, profiluri, texte
  sursa      adauga|corecteaza FIȘIER.json · lista
  sectiune   adauga|corecteaza FIȘIER.json · lista [--sursa ID]
  cerinta    adauga|corecteaza FIȘIER.json · lista [--sectiune ID] · exclude ID --motiv "…"
             „tip” din lista închisă: definiție, mecanism, valoare, listă, ordine, clasificare, comparație,
             aplicare, excepție, metodă, formulă, eponim, interpretare, alt
  item       adauga|corecteaza FIȘIER.json · lista [--cerinta ID] [--sectiune ID] [--profil ID] [--stare S]
             arata ID · verifica ID --de MODEL · exclude ID --motiv "…" · inlocuieste ID FIȘIER.json
  profil     adauga|corecteaza FIȘIER.json · lista · arata ID
  text       adauga FIȘIER.json (pagini OCR: [{"sursa", "pagina", "text"}]) · cauta "CUVINTE" [--sursa ID]
  verifica                               toate verificările automate, pe toată baza; „ATENȚIE” la explicațiile scrise
                                         pe o revizie mai veche a grilei (explicația trebuie recitită)
  explicatii importa FIȘIER.json|DOSAR   explicațiile pentru student ([{"id", "de_ce", "capcana"}]; un dosar: toate
                                         fișierele *.json din el); a doua rulare nu schimbă nimic; raportează câte sunt
                                         noi, schimbate, neschimbate. Grila nu se atinge (starea, revizia, amprenta).
  explicatii lipsa                       grilele verificate fără explicație
  acoperire [--profil ID]                pe secțiuni: cerințele citite, testate și confirmate, pe ranguri
  citiri     lista [--sectiune ID]       cerințele marcate „Am citit” (cu secțiunea, și subsecțiunile ei), cu data
             marcheaza --sursa ID (--sectiune ID | --pagini DE-LA) [--data AAAA-LL-ZZTHH:MM:SS] [--motiv "…"]
                                         marchează „Am citit” cerințele neexcluse ale sursei din secțiune (și
                                         subsecțiunile ei) sau cu pagina în interval; cele deja citite își păstrează
                                         data; tipărește marcate, deja citite și, pe secțiune, câte au rămas necitite.
                                         Ca în aplicație, marcarea nu scrie în `modificari` (nu există formă veche);
                                         motivul doar se afișează
             anuleaza ID [ID …] [--motiv "…"] · anuleaza --sectiune ID [--motiv "…"]
                                         scoate marcajul „Am citit”: rândul din `citiri` trece în `modificari`
                                         (tabel „citiri”, cu data veche); o cerință necitită oprește tot
  rezumat                               JSON: grile și acoperirea cerințelor în întregul registru

FIȘIER.json conține un obiect sau o listă de obiecte („-” = intrarea standard); la importa, un obiect cu listele.
Pentru o grilă dintr-un pachet de verificare, item verifica și item corecteaza acceptă --amprenta.
Amprenta se compară cu forma editorială curentă în tranzacția de scriere. Corectarea cere un singur obiect.
Orice eroare de verificare oprește comanda înainte de scriere: se afișează „EROARE: …” și baza rămâne neschimbată.
Înainte de fiecare scriere, baza se copiază în Sistem/.copii/ (se păstrează ultimele 10 copii ale bazei).
Un lot (pachet_verificare.py aplica) face o singură copie și pornește comenzile cu COGNITO_COPIE_FACUTA=1.

Verificările unui item de tip grilă: 5 variante (A–E); 1–4 corecte; la fiecare variantă verdictul, justificarea
și pagina; pagina în interiorul secțiunii cerinței; un singur rang (D, C, B, A, S, cu „!” opțional);
familia e una dintre cerințele itemului. Un item nou e „nesigur” și nu intră în scor până nu îl verifică
celălalt model (`item verifica ID --de MODEL`, alt model decât cel care l-a generat).
Nimic nu se șterge: corectarea păstrează id-ul și scrie forma veche în tabelul `modificari`;
excluderea și înlocuirea doar marchează. Singura excepție e marcajul „Am citit”: anularea lui scoate rândul
din `citiri`, după ce îl scrie întreg în `modificari`.

Opțiune comună: --dosar CALE   folderul Cognito (implicit: folderul de deasupra lui Sistem/, unde stă scriptul).
Doar biblioteca standard; Python 3.8+.
"""

import argparse
import atexit
import datetime as _dt
import json
import os
import re
import hashlib
import sqlite3
import sys
from pathlib import Path

NUME_BAZA = "cognito.db"
COPII_PASTRATE = 10
ASTEPTARE_MS = 10000          # cât așteaptă o scriere după alta (aplicația scrie scurt, la fiecare răspuns)
LITERE = ("A", "B", "C", "D", "E")
RANGURI = ("D", "C", "B", "A", "S")
RANG_RE = re.compile(r"^(D|C|B|A|S)!?$")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9:._-]*$")
FELURI = ("facultate", "referinta")
STARI = ("nesigur", "verificat", "exclus")
# Tipul unei cerințe (ce fel de afirmație e), listă închisă (sarcina 133). La scriere, aceeași formă fără
# diacritice („definitie”) se aduce la forma din listă; orice alt tip e refuzat.
TIPURI_CERINTA = ("definiție", "mecanism", "valoare", "listă", "ordine", "clasificare", "comparație", "aplicare",
                  "excepție", "metodă", "formulă", "eponim", "interpretare", "alt")


def _fara_diacritice(t):
    return t.strip().lower().translate(str.maketrans("ăâîșşțţ", "aaisstt"))


_TIP_CERINTA = {_fara_diacritice(t): t for t in TIPURI_CERINTA}


def tip_cerinta(v, unde):
    """Tipul cerinței din lista închisă (forma fără diacritice e acceptată și adusă la forma din listă)."""
    t = _TIP_CERINTA.get(_fara_diacritice(v)) if isinstance(v, str) else None
    if t is None:
        raise Eroare(f"{unde}: „tip” e unul dintre {', '.join(TIPURI_CERINTA)}; nu {json.dumps(v, ensure_ascii=False)}.")
    return t

# ----------------------------------------------------------------------------------------------- schema
# Migrările numerotate: fiecare rulează o singură dată, în ordine, într-o tranzacție; versiunea stă în `meta`.
# O migrare nouă se adaugă la sfârșit, cu numărul următor; cele vechi nu se schimbă.
MIGRARI = [
    (1, """
CREATE TABLE meta (cheie TEXT PRIMARY KEY, valoare TEXT NOT NULL);

CREATE TABLE surse (
  id TEXT PRIMARY KEY,
  fisier TEXT NOT NULL,                       -- drumul relativ în Biblioteca
  autor TEXT NOT NULL,
  titlu TEXT NOT NULL,
  an INTEGER,
  editia TEXT,
  fel TEXT NOT NULL CHECK (fel IN ('facultate', 'referinta')),
  limba TEXT NOT NULL DEFAULT 'ro',
  are_text INTEGER NOT NULL DEFAULT 0 CHECK (are_text IN (0, 1)),   -- OCR făcut
  creat TEXT NOT NULL,
  modificat TEXT
);

CREATE TABLE sectiuni (
  id TEXT PRIMARY KEY,
  sursa TEXT NOT NULL REFERENCES surse(id),
  parinte TEXT REFERENCES sectiuni(id),       -- capitol → subcapitol
  titlu TEXT NOT NULL,
  pagina_de INTEGER NOT NULL,                 -- paginile tipărite
  pagina_la INTEGER NOT NULL,
  decalaj_pdf INTEGER,                        -- pagina PDF = pagina tipărită + decalaj
  ordine INTEGER NOT NULL DEFAULT 0,
  creat TEXT NOT NULL,
  modificat TEXT,
  CHECK (pagina_de <= pagina_la)
);
CREATE INDEX sectiuni_sursa ON sectiuni(sursa);

CREATE TABLE cerinte (
  id TEXT PRIMARY KEY,
  sectiune TEXT NOT NULL REFERENCES sectiuni(id),
  pagina INTEGER NOT NULL,
  text TEXT NOT NULL,                         -- o afirmație scurtă, verificabilă
  tip TEXT NOT NULL,                          -- definiție, mecanism, valoare, listă, excepție…
  element TEXT,                               -- id-ul din registru_apis.json, dacă e legată de dicționar
  ordine INTEGER NOT NULL DEFAULT 0,
  exclusa TEXT,                               -- momentul excluderii (nimic nu se șterge)
  motiv TEXT,
  creat TEXT NOT NULL,
  modificat TEXT
);
CREATE INDEX cerinte_sectiune ON cerinte(sectiune);

CREATE TABLE itemi (
  id TEXT PRIMARY KEY,
  rang TEXT NOT NULL CHECK (rang IN ('D', 'D!', 'C', 'C!', 'B', 'B!', 'A', 'A!', 'S', 'S!')),
  tip TEXT NOT NULL,                          -- grila, valoare, nume, lista…
  familie TEXT NOT NULL REFERENCES cerinte(id),
  nr_familie INTEGER NOT NULL CHECK (nr_familie >= 1),
  enunt TEXT NOT NULL,
  raspuns TEXT,                               -- la itemii care nu sunt grile
  pas_decisiv TEXT,                           -- de ce greșește rangul de dedesubt și cum decide rangul grilei
  stare TEXT NOT NULL DEFAULT 'nesigur' CHECK (stare IN ('nesigur', 'verificat', 'exclus')),
  generat_de TEXT NOT NULL,
  verificat_de TEXT,
  verificat_la TEXT,
  inlocuit_de TEXT REFERENCES itemi(id),
  motiv TEXT,
  creat TEXT NOT NULL,
  modificat TEXT,
  UNIQUE (familie, nr_familie)
);

CREATE TABLE item_cerinte (
  item TEXT NOT NULL REFERENCES itemi(id),
  cerinta TEXT NOT NULL REFERENCES cerinte(id),
  PRIMARY KEY (item, cerinta)
);
CREATE INDEX item_cerinte_cerinta ON item_cerinte(cerinta);

CREATE TABLE variante (
  item TEXT NOT NULL REFERENCES itemi(id),
  litera TEXT NOT NULL CHECK (litera IN ('A', 'B', 'C', 'D', 'E')),
  text TEXT NOT NULL,
  corecta INTEGER NOT NULL CHECK (corecta IN (0, 1)),
  justificare TEXT NOT NULL,
  pagina INTEGER NOT NULL,                    -- pagina tipărită din sursa cerinței
  PRIMARY KEY (item, litera)
);

CREATE TABLE profiluri (
  id TEXT PRIMARY KEY,
  nume TEXT NOT NULL,
  punctaj TEXT NOT NULL DEFAULT '{}',         -- regulile de punctaj la simulare (JSON)
  creat TEXT NOT NULL,
  modificat TEXT
);

CREATE TABLE profil_continut (
  profil TEXT NOT NULL REFERENCES profiluri(id),
  sursa TEXT NOT NULL REFERENCES surse(id),
  sectiune TEXT REFERENCES sectiuni(id),      -- lipsă: toată sursa (sau intervalul de pagini)
  pagina_de INTEGER,
  pagina_la INTEGER,
  ordine INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX profil_continut_profil ON profil_continut(profil);

CREATE TABLE incercari (
  id TEXT PRIMARY KEY,                        -- stabil: o încercare scrisă de două ori rămâne una
  item TEXT NOT NULL REFERENCES itemi(id),
  mod TEXT NOT NULL,
  rang TEXT,
  treapta INTEGER,
  raspuns TEXT NOT NULL,                      -- JSON
  verdict TEXT NOT NULL,
  indiciu INTEGER NOT NULL DEFAULT 0,
  in_scor INTEGER NOT NULL,                   -- 0 la itemii nesiguri
  independent INTEGER NOT NULL,               -- 1: prima încercare a itemului în acea zi
  data TEXT NOT NULL,
  timp_ms INTEGER,
  traseu TEXT
);
CREATE INDEX incercari_item ON incercari(item);

CREATE TABLE stari (
  item TEXT PRIMARY KEY REFERENCES itemi(id),
  verificat_o_data TEXT,
  confirmat_la_revenire TEXT,
  ultima_incercare TEXT,
  greseli INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE citiri (
  cerinta TEXT PRIMARY KEY REFERENCES cerinte(id),
  data TEXT NOT NULL
);

CREATE TABLE modificari (                     -- ce era înainte de o corectare sau de o marcare
  nr INTEGER PRIMARY KEY AUTOINCREMENT,
  moment TEXT NOT NULL,
  tabel TEXT NOT NULL,
  id TEXT NOT NULL,
  inainte TEXT NOT NULL,
  motiv TEXT
);

-- textul OCR, pe pagini; căutarea nu ține cont de diacritice (ș/ş, ț/ţ se aduc la aceeași formă la scriere)
CREATE VIRTUAL TABLE texte USING fts5(sursa UNINDEXED, pagina UNINDEXED, text, tokenize = 'unicode61 remove_diacritics 2');

-- secțiunea și toți strămoșii ei (ea însăși inclusă)
CREATE VIEW sectiuni_stramosi AS
WITH RECURSIVE a(sectiune, stramos) AS (
  SELECT id, id FROM sectiuni
  UNION ALL
  SELECT a.sectiune, s.parinte FROM a JOIN sectiuni s ON s.id = a.stramos WHERE s.parinte IS NOT NULL
)
SELECT sectiune, stramos FROM a;

-- cerințele (neexcluse) din bibliografia fiecărui profil: toată sursa, o secțiune cu subsecțiunile ei, un interval de pagini
CREATE VIEW profil_cerinte AS
SELECT DISTINCT pc.profil, c.id AS cerinta
FROM profil_continut pc
JOIN sectiuni s ON s.sursa = pc.sursa
JOIN cerinte c ON c.sectiune = s.id AND c.exclusa IS NULL
WHERE (pc.sectiune IS NULL OR EXISTS (SELECT 1 FROM sectiuni_stramosi st WHERE st.sectiune = s.id AND st.stramos = pc.sectiune))
  AND (pc.pagina_de IS NULL OR c.pagina >= pc.pagina_de)
  AND (pc.pagina_la IS NULL OR c.pagina <= pc.pagina_la);

-- itemii unui profil: toate cerințele lor sunt în bibliografia profilului
CREATE VIEW profil_itemi AS
SELECT p.id AS profil, i.id AS item
FROM profiluri p JOIN itemi i
WHERE EXISTS (SELECT 1 FROM item_cerinte ic WHERE ic.item = i.id)
  AND NOT EXISTS (SELECT 1 FROM item_cerinte ic WHERE ic.item = i.id
                  AND ic.cerinta NOT IN (SELECT pc.cerinta FROM profil_cerinte pc WHERE pc.profil = p.id));

-- itemii care intră în scor: verificați de celălalt model și neînlocuiți
CREATE VIEW itemi_in_scor AS
SELECT id FROM itemi WHERE stare = 'verificat' AND inlocuit_de IS NULL;

-- acoperirea: pentru fiecare cerință și rang, dacă a fost testată și confirmată (doar itemii din scor)
CREATE VIEW cerinte_ranguri AS
SELECT ic.cerinta, substr(i.rang, 1, 1) AS rang,
       COUNT(*) AS itemi,
       MAX(EXISTS (SELECT 1 FROM incercari x WHERE x.item = i.id AND x.in_scor = 1)) AS testata,
       MAX(st.verificat_o_data IS NOT NULL) AS verificata,
       MAX(st.confirmat_la_revenire IS NOT NULL) AS confirmata
FROM item_cerinte ic
JOIN itemi i ON i.id = ic.item AND i.stare = 'verificat' AND i.inlocuit_de IS NULL
LEFT JOIN stari st ON st.item = i.id
GROUP BY ic.cerinta, substr(i.rang, 1, 1);
"""),
    (2, """
-- acoperirea pe profil: doar itemii eligibili pentru profil (profil_itemi: toate cerințele lor sunt în bibliografie);
-- o grilă care cere și o pagină din afara bibliografiei nu creditează cerințele din ea, oricând ar fi fost încercată
CREATE VIEW profil_cerinte_ranguri AS
SELECT pi.profil, ic.cerinta, substr(i.rang, 1, 1) AS rang,
       COUNT(*) AS itemi,
       MAX(EXISTS (SELECT 1 FROM incercari x WHERE x.item = i.id AND x.in_scor = 1)) AS testata,
       MAX(st.verificat_o_data IS NOT NULL) AS verificata,
       MAX(st.confirmat_la_revenire IS NOT NULL) AS confirmata
FROM profil_itemi pi
JOIN itemi i ON i.id = pi.item AND i.stare = 'verificat' AND i.inlocuit_de IS NULL
JOIN item_cerinte ic ON ic.item = i.id
LEFT JOIN stari st ON st.item = i.id
GROUP BY pi.profil, ic.cerinta, substr(i.rang, 1, 1);
"""),
    (3, """
-- reviziile itemilor: id-ul și istoricul rămân; o corectare care schimbă sensul evaluării (enunțul, tipul, răspunsul,
-- textul sau corectitudinea unei variante) face o revizie nouă. „Verificat” și „confirmat” se socotesc doar din
-- încercările pe revizia curentă; încercările vechi rămân, cu revizia lor.
ALTER TABLE itemi ADD COLUMN revizie INTEGER NOT NULL DEFAULT 1 CHECK (revizie >= 1);
ALTER TABLE incercari ADD COLUMN revizie INTEGER NOT NULL DEFAULT 1;
ALTER TABLE stari ADD COLUMN revizie INTEGER NOT NULL DEFAULT 1;

-- cheia evaluării unui item, așa cum e acum (o singură definiție, pentru script și pentru aplicație)
CREATE VIEW itemi_cheie AS
SELECT i.id AS item,
       json_object('tip', i.tip, 'enunt', i.enunt, 'raspuns', i.raspuns,
                   'variante', (SELECT json_group_array(json_array(v.litera, v.text, v.corecta))
                                FROM (SELECT litera, text, corecta FROM variante WHERE item = i.id ORDER BY litera) v)) AS cheie
FROM itemi i;

CREATE TABLE item_revizii (
  item TEXT NOT NULL REFERENCES itemi(id),
  revizie INTEGER NOT NULL CHECK (revizie >= 1),
  cheie TEXT NOT NULL,                        -- JSON, din itemi_cheie: ce se evalua în această revizie
  creat TEXT NOT NULL,
  motiv TEXT,
  PRIMARY KEY (item, revizie)
);
INSERT INTO item_revizii (item, revizie, cheie, creat, motiv)
SELECT k.item, 1, k.cheie, COALESCE(i.modificat, i.creat), 'revizia inițială' FROM itemi_cheie k JOIN itemi i ON i.id = k.item;

DROP VIEW cerinte_ranguri;
DROP VIEW profil_cerinte_ranguri;

-- acoperirea: pentru fiecare cerință și rang, dacă a fost testată și confirmată (itemii din scor, revizia lor curentă)
CREATE VIEW cerinte_ranguri AS
SELECT ic.cerinta, substr(i.rang, 1, 1) AS rang,
       COUNT(*) AS itemi,
       MAX(EXISTS (SELECT 1 FROM incercari x WHERE x.item = i.id AND x.revizie = i.revizie AND x.in_scor = 1)) AS testata,
       MAX(st.verificat_o_data IS NOT NULL) AS verificata,
       MAX(st.confirmat_la_revenire IS NOT NULL) AS confirmata
FROM item_cerinte ic
JOIN itemi i ON i.id = ic.item AND i.stare = 'verificat' AND i.inlocuit_de IS NULL
LEFT JOIN stari st ON st.item = i.id AND st.revizie = i.revizie
GROUP BY ic.cerinta, substr(i.rang, 1, 1);

-- acoperirea pe profil: doar itemii eligibili pentru profil, pe revizia lor curentă
CREATE VIEW profil_cerinte_ranguri AS
SELECT pi.profil, ic.cerinta, substr(i.rang, 1, 1) AS rang,
       COUNT(*) AS itemi,
       MAX(EXISTS (SELECT 1 FROM incercari x WHERE x.item = i.id AND x.revizie = i.revizie AND x.in_scor = 1)) AS testata,
       MAX(st.verificat_o_data IS NOT NULL) AS verificata,
       MAX(st.confirmat_la_revenire IS NOT NULL) AS confirmata
FROM profil_itemi pi
JOIN itemi i ON i.id = pi.item AND i.stare = 'verificat' AND i.inlocuit_de IS NULL
JOIN item_cerinte ic ON ic.item = i.id
LEFT JOIN stari st ON st.item = i.id AND st.revizie = i.revizie
GROUP BY pi.profil, ic.cerinta, substr(i.rang, 1, 1);
"""),
    (4, """
-- runda în curs din aplicație (ca runda de Lexic din lexic.json): poziția, ordinea variantelor, răspunsurile date;
-- o scrie doar aplicația, odată cu încercarea, ca reluarea să ajungă exact unde s-a oprit
CREATE TABLE runde (
  tip TEXT PRIMARY KEY CHECK (tip IN ('grile')),
  continut TEXT NOT NULL,                     -- JSON
  modificat TEXT NOT NULL
);
"""),
    (5, """
-- explicațiile pentru student, câte una pe grilă (sursa lor rămâne Lucru/explicatii/*.json, în Git; aici e copia citită
-- de aplicație). Stau în afara grilei: scrierea lor nu schimbă starea, revizia, amprenta sau `modificat` ale grilei.
-- revizie_item: revizia grilei pe care a fost scrisă explicația; dacă grila e corectată după, explicația trebuie recitită.
CREATE TABLE explicatii (
  item TEXT PRIMARY KEY REFERENCES itemi(id),
  de_ce TEXT NOT NULL,
  capcana TEXT NOT NULL,
  revizie_item INTEGER NOT NULL CHECK (revizie_item >= 1),
  creat TEXT NOT NULL,
  modificat TEXT
);
"""),
]
VERSIUNE = MIGRARI[-1][0]


class Eroare(Exception):
    """O verificare a refuzat datele: nimic nu se scrie."""


def acum():
    return _dt.datetime.now().isoformat(timespec="seconds")


def normalizeaza_text(t):
    # ş, ţ (cu sedilă, din OCR) → ș, ț; căutarea ignoră oricum diacriticele
    return str(t).replace("ş", "ș").replace("Ş", "Ș").replace("ţ", "ț").replace("Ţ", "Ț")


# ----------------------------------------------------------------------------------------------- baza
def dosar_cognito(explicit=None):
    d = Path(explicit).expanduser().resolve() if explicit else Path(__file__).resolve().parent.parent
    if not (d / "Sistem").is_dir():
        raise Eroare(f"Nu găsesc folderul Sistem/ în {d}. Dă folderul Cognito cu --dosar.")
    return d


def cale_baza(dosar):
    return dosar / "Sistem" / NUME_BAZA


# conexiunile rămase deschise de comenzile de citire se închid la ieșire, ca SQLite să șteargă -wal și -shm
_CONEXIUNI = []


@atexit.register
def _inchide_conexiunile():
    for con in _CONEXIUNI:
        try:
            con.close()
        except Exception:
            pass


def conecteaza(cale, doar_citire=False):
    if doar_citire:
        con = None
        try:
            con = sqlite3.connect(cale.resolve().as_uri() + "?mode=ro", uri=True, isolation_level=None,
                                  timeout=ASTEPTARE_MS / 1000)
            con.execute("SELECT 1 FROM sqlite_master LIMIT 1")
        except sqlite3.OperationalError:
            if con is not None:
                con.close()
            # O bază WAL fără -wal și -shm (restaurată sau copiată curat) nu se deschide cu mode=ro:
            # o deschidem obișnuit, dar fără drept de scriere pe conexiune.
            con = sqlite3.connect(str(cale), isolation_level=None, timeout=ASTEPTARE_MS / 1000)
            con.execute("PRAGMA query_only = ON")
    else:
        con = sqlite3.connect(str(cale), isolation_level=None, timeout=ASTEPTARE_MS / 1000)
    _CONEXIUNI.append(con)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    con.execute(f"PRAGMA busy_timeout = {ASTEPTARE_MS}")
    return con


def versiune_baza(con):
    if not con.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'meta'").fetchone():
        return 0
    r = con.execute("SELECT valoare FROM meta WHERE cheie = 'versiune_schema'").fetchone()
    return int(r[0]) if r else 0


def deschide(dosar, doar_citire=False):
    """Baza existentă, la versiunea scriptului; altfel eroare (init o creează sau o migrează)."""
    c = cale_baza(dosar)
    if not c.is_file():
        raise Eroare(f"Baza {c} nu există încă. Rulează întâi: python3 Sistem/registru.py init")
    con = conecteaza(c, doar_citire=doar_citire)
    v = versiune_baza(con)
    if v > VERSIUNE:
        raise Eroare(f"Baza are schema {v}, mai nouă decât scriptul ({VERSIUNE}). Folosește registru.py actualizat.")
    if v < VERSIUNE:
        raise Eroare(f"Baza are schema {v}; scriptul cere {VERSIUNE}. Rulează: python3 Sistem/registru.py init")
    return con


def copie_de_siguranta(dosar):
    """Copia bazei înainte de o scriere (prin API-ul de backup SQLite, consistentă și în mod WAL)."""
    c = cale_baza(dosar)
    if not c.is_file():
        return None
    copii = dosar / "Sistem" / ".copii"
    copii.mkdir(exist_ok=True)
    tinta = copii / ("cognito-" + _dt.datetime.now().strftime("%Y-%m-%dT%H-%M-%S-%f") + ".db")
    # copia se face într-un temporar și primește numele „cognito-*.db” doar întreagă: o copie ratată nu rămâne
    # pe disc și nu scoate la rotație o copie bună
    temporar = tinta.with_name("." + tinta.name + ".tmp")
    try:
        src = conecteaza(c)
        try:
            dst = sqlite3.connect(str(temporar))
            try:
                src.backup(dst)
            finally:
                dst.close()
        finally:
            src.close()
        os.replace(temporar, tinta)
    finally:
        temporar.unlink(missing_ok=True)
    vechi = sorted(copii.glob("cognito-*.db"))
    for f in vechi[:-COPII_PASTRATE]:
        f.unlink()
    return tinta


def init(dosar):
    c = cale_baza(dosar)
    nou = not c.is_file()
    if not nou:
        con = conecteaza(c)
        v = versiune_baza(con)
        con.close()
        if v > VERSIUNE:
            raise Eroare(f"Baza are schema {v}, mai nouă decât scriptul ({VERSIUNE}).")
        if v == VERSIUNE:
            return f"Baza {c} e la zi (schema {VERSIUNE})."
        copie_de_siguranta(dosar)
    con = conecteaza(c)
    try:
        if con.execute("PRAGMA journal_mode = WAL").fetchone()[0].lower() != "wal":
            raise Eroare("Baza nu a putut trece în modul WAL.")
        v = versiune_baza(con)
        aplicate = []
        for nr, sql in MIGRARI:
            if nr <= v:
                continue
            con.execute("BEGIN IMMEDIATE")
            try:
                for instr in imparte_sql(sql):
                    con.execute(instr)
                con.execute("INSERT OR REPLACE INTO meta (cheie, valoare) VALUES ('versiune_schema', ?)", (str(nr),))
                con.execute("INSERT OR REPLACE INTO meta (cheie, valoare) VALUES ('migrare_' || ?, ?)", (str(nr), acum()))
                con.execute("COMMIT")
            except Exception:
                if con.in_transaction:   # altfel ROLLBACK ar ascunde eroarea adevărată
                    con.execute("ROLLBACK")
                raise
            aplicate.append(nr)
    finally:
        con.close()
    return (f"Baza creată: {c} (schema {VERSIUNE}, mod WAL)." if nou
            else f"Migrări aplicate: {', '.join(map(str, aplicate))}; schema {VERSIUNE}.")


def imparte_sql(sql):
    # instrucțiunile unei migrări, despărțite la „;” de la sfârșit de rând (vederile au „;” doar la final)
    out, cur = [], []
    for rand in sql.splitlines():
        if rand.strip().startswith("--") and not cur:
            continue
        cur.append(rand)
        if rand.rstrip().endswith(";"):
            out.append("\n".join(cur))
            cur = []
    if "".join(cur).strip():
        out.append("\n".join(cur))
    return out


class Scriere:
    """O scriere: copia bazei (o singură dată pe lot), apoi o tranzacție BEGIN IMMEDIATE; orice eroare anulează tot."""

    def __init__(self, dosar):
        self.dosar = dosar

    def __enter__(self):
        self.con = deschide(self.dosar)
        self.copie = None if os.environ.get("COGNITO_COPIE_FACUTA") == "1" else copie_de_siguranta(self.dosar)
        self.con.execute("BEGIN IMMEDIATE")
        return self.con

    def __exit__(self, tip, val, tb):
        try:
            if tip is None:
                self.con.execute("COMMIT")
            elif self.con.in_transaction:   # SQLite poate anula singur tranzacția; ROLLBACK ar ascunde eroarea
                self.con.execute("ROLLBACK")
        finally:
            self.con.close()
        return False


# ----------------------------------------------------------------------------------------------- câmpurile
def text_cerut(o, camp, unde):
    v = o.get(camp)
    if not isinstance(v, str) or not v.strip():
        raise Eroare(f"{unde}: lipsește „{camp}” (text).")
    return v.strip()


def intreg(o, camp, unde, cerut=True):
    v = o.get(camp)
    if v is None and not cerut:
        return None
    if isinstance(v, bool) or not isinstance(v, int):
        raise Eroare(f"{unde}: „{camp}” trebuie să fie un număr întreg (pagina tipărită), nu {json.dumps(v, ensure_ascii=False)}.")
    return v


def id_valid(o, unde, camp="id"):
    v = o.get(camp)
    if not isinstance(v, str) or not ID_RE.match(v):
        raise Eroare(f"{unde}: „{camp}” trebuie să fie un id stabil, cu litere mici, cifre și : . _ - (ex.: pascanu2005:c1:r03), nu {json.dumps(v, ensure_ascii=False)}.")
    return v


def exista(con, tabel, id_):
    return con.execute(f"SELECT 1 FROM {tabel} WHERE id = ?", (id_,)).fetchone() is not None


def rand_dict(r):
    return {k: r[k] for k in r.keys()}


def jurnal(con, tabel, id_, motiv=None):
    r = con.execute(f"SELECT * FROM {tabel} WHERE id = ?", (id_,)).fetchone()
    inainte = rand_dict(r)
    if tabel == "itemi":
        inainte["cerinte"] = [x[0] for x in con.execute("SELECT cerinta FROM item_cerinte WHERE item = ? ORDER BY cerinta", (id_,))]
        inainte["variante"] = [rand_dict(x) for x in con.execute("SELECT litera, text, corecta, justificare, pagina FROM variante WHERE item = ? ORDER BY litera", (id_,))]
    if tabel == "profiluri":
        inainte["continut"] = [rand_dict(x) for x in con.execute("SELECT sursa, sectiune, pagina_de, pagina_la FROM profil_continut WHERE profil = ? ORDER BY ordine", (id_,))]
    con.execute("INSERT INTO modificari (moment, tabel, id, inainte, motiv) VALUES (?, ?, ?, ?, ?)",
                (acum(), tabel, id_, json.dumps(inainte, ensure_ascii=False), motiv))


# ----------------------------------------------------------------------------------------------- surse
def scrie_sursa(con, o, corectare=False):
    unde = f"Sursa {o.get('id', '?')}"
    i = id_valid(o, unde)
    if corectare:
        if not exista(con, "surse", i):
            raise Eroare(f"{unde}: nu există; folosește „adauga”.")
        vechi = rand_dict(con.execute("SELECT * FROM surse WHERE id = ?", (i,)).fetchone())
        o = {**vechi, **o}
    elif exista(con, "surse", i):
        raise Eroare(f"{unde}: există deja; pentru o schimbare folosește „corecteaza” (id-ul rămâne).")
    fel = o.get("fel")
    if fel not in FELURI:
        raise Eroare(f"{unde}: „fel” e „facultate” sau „referinta”, nu {json.dumps(fel, ensure_ascii=False)}.")
    an = intreg(o, "an", unde, cerut=False)
    are_text = 1 if o.get("are_text") in (True, 1) else 0
    vals = (text_cerut(o, "fisier", unde), text_cerut(o, "autor", unde), text_cerut(o, "titlu", unde), an,
            o.get("editia"), fel, (o.get("limba") or "ro"), are_text)
    if corectare:
        jurnal(con, "surse", i, o.get("motiv"))
        con.execute("UPDATE surse SET fisier=?, autor=?, titlu=?, an=?, editia=?, fel=?, limba=?, are_text=?, modificat=? WHERE id=?",
                    vals + (acum(), i))
    else:
        con.execute("INSERT INTO surse (fisier, autor, titlu, an, editia, fel, limba, are_text, creat, id) VALUES (?,?,?,?,?,?,?,?,?,?)",
                    vals + (acum(), i))
    return i


# ----------------------------------------------------------------------------------------------- secțiuni
def scrie_sectiune(con, o, corectare=False):
    unde = f"Secțiunea {o.get('id', '?')}"
    i = id_valid(o, unde)
    if corectare:
        if not exista(con, "sectiuni", i):
            raise Eroare(f"{unde}: nu există; folosește „adauga”.")
        o = {**rand_dict(con.execute("SELECT * FROM sectiuni WHERE id = ?", (i,)).fetchone()), **o}
    elif exista(con, "sectiuni", i):
        raise Eroare(f"{unde}: există deja; pentru o schimbare folosește „corecteaza”.")
    sursa = id_valid(o, unde, "sursa")
    if not exista(con, "surse", sursa):
        raise Eroare(f"{unde}: sursa {sursa} nu există.")
    de, la = intreg(o, "pagina_de", unde), intreg(o, "pagina_la", unde)
    if de > la:
        raise Eroare(f"{unde}: pagina de început ({de}) e după cea de sfârșit ({la}).")
    parinte = o.get("parinte")
    if parinte is not None:
        id_valid(o, unde, "parinte")
        p = con.execute("SELECT sursa, pagina_de, pagina_la FROM sectiuni WHERE id = ?", (parinte,)).fetchone()
        if not p:
            raise Eroare(f"{unde}: părintele {parinte} nu există (adaugă întâi capitolul).")
        if p["sursa"] != sursa:
            raise Eroare(f"{unde}: părintele {parinte} e din altă sursă.")
        if de < p["pagina_de"] or la > p["pagina_la"]:
            raise Eroare(f"{unde}: paginile {de}–{la} ies din părintele {parinte} ({p['pagina_de']}–{p['pagina_la']}).")
        if parinte == i or (corectare and con.execute("SELECT 1 FROM sectiuni_stramosi WHERE sectiune = ? AND stramos = ?", (parinte, i)).fetchone()):
            raise Eroare(f"{unde}: părintele ar face un cerc.")
    vals = (sursa, parinte, text_cerut(o, "titlu", unde), de, la, intreg(o, "decalaj_pdf", unde, cerut=False), int(o.get("ordine") or 0))
    if corectare:
        jurnal(con, "sectiuni", i, o.get("motiv"))
        con.execute("UPDATE sectiuni SET sursa=?, parinte=?, titlu=?, pagina_de=?, pagina_la=?, decalaj_pdf=?, ordine=?, modificat=? WHERE id=?",
                    vals + (acum(), i))
        # paginile noi trebuie să cuprindă în continuare subsecțiunile, cerințele și paginile variantelor
        for c in con.execute("SELECT id, sursa, pagina_de, pagina_la FROM sectiuni WHERE parinte = ?", (i,)).fetchall():
            if c["sursa"] != sursa:
                raise Eroare(f"{unde}: subsecțiunea {c['id']} e din sursa {c['sursa']}; mută-le întâi pe ea sau lasă sursa {c['sursa']}.")
            if c["pagina_de"] < de or c["pagina_la"] > la:
                raise Eroare(f"{unde}: subsecțiunea {c['id']} ({c['pagina_de']}–{c['pagina_la']}) ar ieși din paginile noi {de}–{la}.")
        for c in con.execute("SELECT id, pagina FROM cerinte WHERE sectiune = ?", (i,)).fetchall():
            if not de <= c["pagina"] <= la:
                raise Eroare(f"{unde}: cerința {c['id']} (p. {c['pagina']}) ar ieși din paginile noi {de}–{la}.")
        for (profil, s) in con.execute("SELECT profil, sursa FROM profil_continut WHERE sectiune = ? AND sursa != ?", (i, sursa)).fetchall():
            raise Eroare(f"{unde}: profilul {profil} o cuprinde ca secțiune a sursei {s}; corectează întâi profilul.")
        for (it,) in con.execute("SELECT DISTINCT ic.item FROM item_cerinte ic JOIN cerinte c ON c.id = ic.cerinta WHERE c.sectiune = ?", (i,)).fetchall():
            erori = verifica_item(con, it)
            if erori:
                raise Eroare(f"{unde}: după corectare, itemul {it} nu mai trece verificările: " + "; ".join(erori))
    else:
        con.execute("INSERT INTO sectiuni (sursa, parinte, titlu, pagina_de, pagina_la, decalaj_pdf, ordine, creat, id) VALUES (?,?,?,?,?,?,?,?,?)",
                    vals + (acum(), i))
    return i


# ----------------------------------------------------------------------------------------------- cerințe
def scrie_cerinta(con, o, corectare=False):
    unde = f"Cerința {o.get('id', '?')}"
    i = id_valid(o, unde)
    if corectare:
        if not exista(con, "cerinte", i):
            raise Eroare(f"{unde}: nu există; folosește „adauga”.")
        o = {**rand_dict(con.execute("SELECT * FROM cerinte WHERE id = ?", (i,)).fetchone()), **o}
    elif exista(con, "cerinte", i):
        raise Eroare(f"{unde}: există deja; pentru o schimbare folosește „corecteaza”.")
    sec = id_valid(o, unde, "sectiune")
    s = con.execute("SELECT pagina_de, pagina_la FROM sectiuni WHERE id = ?", (sec,)).fetchone()
    if not s:
        raise Eroare(f"{unde}: secțiunea {sec} nu există.")
    pag = intreg(o, "pagina", unde)
    if not s["pagina_de"] <= pag <= s["pagina_la"]:
        raise Eroare(f"{unde}: pagina {pag} e în afara secțiunii {sec} ({s['pagina_de']}–{s['pagina_la']}).")
    el = o.get("element")
    if el is not None and (not isinstance(el, str) or not el.strip()):
        raise Eroare(f"{unde}: „element” e id-ul din registru_apis.json (text) sau lipsește.")
    vals = (sec, pag, text_cerut(o, "text", unde), tip_cerinta(o.get("tip"), unde), el, int(o.get("ordine") or 0))
    if corectare:
        jurnal(con, "cerinte", i, o.get("motiv"))
        con.execute("UPDATE cerinte SET sectiune=?, pagina=?, text=?, tip=?, element=?, ordine=?, modificat=? WHERE id=?", vals + (acum(), i))
        for it in [r[0] for r in con.execute("SELECT item FROM item_cerinte WHERE cerinta = ?", (i,))]:
            erori = verifica_item(con, it)
            if erori:
                raise Eroare(f"{unde}: după corectare, itemul {it} nu mai trece verificările: " + "; ".join(erori))
    else:
        con.execute("INSERT INTO cerinte (sectiune, pagina, text, tip, element, ordine, creat, id) VALUES (?,?,?,?,?,?,?,?)", vals + (acum(), i))
    return i


def exclude_cerinta(con, i, motiv):
    if not exista(con, "cerinte", i):
        raise Eroare(f"Cerința {i} nu există.")
    if not motiv:
        raise Eroare("Excluderea cere un motiv (--motiv).")
    jurnal(con, "cerinte", i, motiv)
    con.execute("UPDATE cerinte SET exclusa = ?, motiv = ?, modificat = ? WHERE id = ?", (acum(), motiv, acum(), i))


# ----------------------------------------------------------------------------------------------- itemi
def verifica_item(con, i):
    """Erorile unui item din bază (lista goală: itemul e valid)."""
    e = []
    it = con.execute("SELECT * FROM itemi WHERE id = ?", (i,)).fetchone()
    if not it:
        return [f"itemul {i} nu există"]
    if not RANG_RE.match(it["rang"] or ""):
        e.append(f"rangul {it['rang']!r} nu e unul singur dintre D, C, B, A, S (cu „!” opțional)")
    cer = [r[0] for r in con.execute("SELECT cerinta FROM item_cerinte WHERE item = ?", (i,))]
    if not cer:
        e.append("nu e legat de nicio cerință")
    if it["familie"] not in cer:
        e.append(f"familia {it['familie']} nu e una dintre cerințele itemului")
    sect = con.execute(f"SELECT DISTINCT s.id, s.pagina_de, s.pagina_la, s.sursa FROM cerinte c JOIN sectiuni s ON s.id = c.sectiune "
                       f"WHERE c.id IN ({','.join('?' * len(cer))})", cer).fetchall() if cer else []
    if len({s["sursa"] for s in sect}) > 1:
        e.append("cerințele itemului sunt din surse diferite (paginile n-ar avea un singur înțeles)")
    if it["tip"] == "grila":
        v = con.execute("SELECT * FROM variante WHERE item = ? ORDER BY litera", (i,)).fetchall()
        if [x["litera"] for x in v] != list(LITERE):
            e.append(f"o grilă are exact 5 variante (A–E); are {len(v)}" + (f": {', '.join(x['litera'] for x in v)}" if v else ""))
        nc = sum(1 for x in v if x["corecta"])
        if v and not 1 <= nc <= 4:
            e.append(f"o grilă are între 1 și 4 variante corecte; are {nc}")
        for x in v:
            if x["corecta"] not in (0, 1):
                e.append(f"varianta {x['litera']}: fără verdict")
            if not (x["justificare"] or "").strip():
                e.append(f"varianta {x['litera']}: fără justificare")
            if x["pagina"] is None:
                e.append(f"varianta {x['litera']}: fără pagină")
            elif sect and not any(s["pagina_de"] <= x["pagina"] <= s["pagina_la"] for s in sect):
                interv = ", ".join(f"{s['pagina_de']}–{s['pagina_la']}" for s in sect)
                e.append(f"varianta {x['litera']}: pagina {x['pagina']} e în afara secțiunii cerinței (p. {interv})")
    elif not (it["raspuns"] or "").strip():
        e.append(f"un item de tip {it['tip']} are nevoie de „raspuns”")
    if it["stare"] == "verificat":
        if not it["verificat_de"]:
            e.append("e marcat verificat, dar fără „verificat_de”")
        elif it["verificat_de"].strip().lower() == (it["generat_de"] or "").strip().lower():
            e.append("e verificat de același model care l-a generat")
    return e


def scrie_item(con, o, corectare=False):
    unde = f"Itemul {o.get('id', '?')}"
    i = id_valid(o, unde)
    if corectare:
        if not exista(con, "itemi", i):
            raise Eroare(f"{unde}: nu există; folosește „adauga”.")
        vechi = rand_dict(con.execute("SELECT * FROM itemi WHERE id = ?", (i,)).fetchone())
        if "cerinte" not in o:
            o["cerinte"] = [r[0] for r in con.execute("SELECT cerinta FROM item_cerinte WHERE item = ?", (i,))]
        if "variante" not in o:
            o["variante"] = [rand_dict(r) for r in con.execute("SELECT litera, text, corecta, justificare, pagina FROM variante WHERE item = ? ORDER BY litera", (i,))]
        o = {**vechi, **o}
    elif exista(con, "itemi", i):
        raise Eroare(f"{unde}: există deja; o corectare păstrează id-ul („corecteaza”), o grilă nouă din aceeași familie primește alt id.")
    rang = o.get("rang")
    if not isinstance(rang, str) or not RANG_RE.match(rang):
        raise Eroare(f"{unde}: un item are un singur rang, unul dintre D, C, B, A, S (cu „!” opțional), nu {json.dumps(rang, ensure_ascii=False)}.")
    tip = text_cerut(o, "tip", unde)
    cer = o.get("cerinte")
    if isinstance(cer, str):
        cer = [cer]
    if not isinstance(cer, list) or not cer:
        raise Eroare(f"{unde}: „cerinte” e lista cerințelor din care vine itemul (cel puțin una).")
    for c in cer:
        if not isinstance(c, str) or not con.execute("SELECT 1 FROM cerinte WHERE id = ? AND exclusa IS NULL", (c,)).fetchone():
            raise Eroare(f"{unde}: cerința {c} nu există (sau e exclusă).")
    familie = o.get("familie") or cer[0]
    nr = o.get("nr_familie")
    if nr is None:
        nr = (con.execute("SELECT MAX(nr_familie) FROM itemi WHERE familie = ?", (familie,)).fetchone()[0] or 0) + 1
    if isinstance(nr, bool) or not isinstance(nr, int) or nr < 1:
        raise Eroare(f"{unde}: „nr_familie” e un număr de la 1 în sus.")
    alt = con.execute("SELECT id FROM itemi WHERE familie = ? AND nr_familie = ? AND id != ?", (familie, nr, i)).fetchone()
    if alt:
        raise Eroare(f"{unde}: familia {familie} are deja grila nr. {nr} ({alt[0]}).")
    generat = text_cerut(o, "generat_de", unde)
    stare = o.get("stare") or "nesigur"
    if corectare:
        stare = "nesigur" if vechi["stare"] == "verificat" else vechi["stare"]   # conținut schimbat: se verifică din nou
    elif stare != "nesigur":
        raise Eroare(f"{unde}: un item nou e „nesigur”; îl marchează verificat celălalt model, cu „item verifica”.")
    vals = (rang, tip, familie, nr, text_cerut(o, "enunt", unde), o.get("raspuns"), o.get("pas_decisiv"), stare, generat)
    if corectare:
        jurnal(con, "itemi", i, o.get("motiv"))
        con.execute("UPDATE itemi SET rang=?, tip=?, familie=?, nr_familie=?, enunt=?, raspuns=?, pas_decisiv=?, stare=?, generat_de=?, "
                    "verificat_de=NULL, verificat_la=NULL, modificat=? WHERE id=?", vals + (acum(), i))
        con.execute("DELETE FROM item_cerinte WHERE item = ?", (i,))
        con.execute("DELETE FROM variante WHERE item = ?", (i,))
    else:
        con.execute("INSERT INTO itemi (rang, tip, familie, nr_familie, enunt, raspuns, pas_decisiv, stare, generat_de, creat, id) "
                    "VALUES (?,?,?,?,?,?,?,?,?,?,?)", vals + (acum(), i))
    for c in dict.fromkeys(cer):
        con.execute("INSERT INTO item_cerinte (item, cerinta) VALUES (?, ?)", (i, c))
    var = o.get("variante") or []
    if tip == "grila":
        if not isinstance(var, list):
            raise Eroare(f"{unde}: „variante” e o listă de 5 obiecte.")
        for k, v in enumerate(var):
            if not isinstance(v, dict):
                raise Eroare(f"{unde}: varianta {k + 1} nu e un obiect.")
            lit = v.get("litera") or (LITERE[k] if k < len(LITERE) else f"#{k + 1}")
            if lit not in LITERE:
                raise Eroare(f"{unde}: o grilă are exact 5 variante, A–E (varianta {lit} e în plus).")
            cor = v.get("corecta")
            if cor not in (True, False, 0, 1):
                raise Eroare(f"{unde}: varianta {lit}: lipsește verdictul („corecta”: true sau false).")
            just = v.get("justificare")
            if not isinstance(just, str) or not just.strip():
                raise Eroare(f"{unde}: varianta {lit}: lipsește justificarea.")
            pag = v.get("pagina")
            if isinstance(pag, bool) or not isinstance(pag, int):
                raise Eroare(f"{unde}: varianta {lit}: lipsește pagina (pagina tipărită, număr întreg).")
            txt = v.get("text")
            if not isinstance(txt, str) or not txt.strip():
                raise Eroare(f"{unde}: varianta {lit}: lipsește textul.")
            try:
                con.execute("INSERT INTO variante (item, litera, text, corecta, justificare, pagina) VALUES (?,?,?,?,?,?)",
                            (i, lit, txt.strip(), 1 if cor else 0, just.strip(), pag))
            except sqlite3.IntegrityError:
                raise Eroare(f"{unde}: varianta {lit} apare de două ori.")
    elif var:
        raise Eroare(f"{unde}: doar grilele au variante.")
    erori = verifica_item(con, i)
    if erori:
        raise Eroare(f"{unde}: " + "; ".join(erori) + ".")
    revizie_item(con, i, None if not corectare else vechi["revizie"], o.get("motiv"))
    return i


def chei_evaluare_egale(a, b):
    if not isinstance(a, str) or not isinstance(b, str):
        return False

    def forma(cheie):
        continut = decodifica_json(cheie, "Cheia evaluării")
        if isinstance(continut, dict) and isinstance(continut.get("variante"), str):
            # În funcție de versiunea SQLite, vederea poate include lista ca text JSON.
            continut["variante"] = decodifica_json(continut["variante"], "Variantele din cheie")
        # Păstrează ordinea și numărul variantelor, precum și tipurile valorilor (de ex. 1 și true).
        return json.dumps(continut, sort_keys=True)

    try:
        return forma(a) == forma(b)
    except (Eroare, RecursionError):
        return False


def revizie_item(con, i, revizie_veche, motiv=None):
    """Un item nou primește revizia 1. La o corectare, dacă s-a schimbat cheia evaluării (itemi_cheie), item primește
    revizia următoare: id-ul și încercările vechi rămân, starea (verificat o dată, confirmat) pornește de la zero."""
    cheie = con.execute("SELECT cheie FROM itemi_cheie WHERE item = ?", (i,)).fetchone()[0]
    if revizie_veche is None:
        con.execute("INSERT INTO item_revizii (item, revizie, cheie, creat, motiv) VALUES (?, 1, ?, ?, 'revizia inițială')", (i, cheie, acum()))
        return 1
    r = con.execute("SELECT cheie FROM item_revizii WHERE item = ? AND revizie = ?", (i, revizie_veche)).fetchone()
    if r is not None and chei_evaluare_egale(r[0], cheie):
        return revizie_veche
    noua = revizie_veche + 1
    con.execute("INSERT INTO item_revizii (item, revizie, cheie, creat, motiv) VALUES (?, ?, ?, ?, ?)",
                (i, noua, cheie, acum(), motiv or "corectare care schimbă cheia"))
    con.execute("UPDATE itemi SET revizie = ? WHERE id = ?", (noua, i))
    st = con.execute("SELECT * FROM stari WHERE item = ?", (i,)).fetchone()
    if st:
        con.execute("INSERT INTO modificari (moment, tabel, id, inainte, motiv) VALUES (?, 'stari', ?, ?, ?)",
                    (acum(), i, json.dumps(rand_dict(st), ensure_ascii=False), f"revizia {noua}: starea pornește de la zero"))
        con.execute("DELETE FROM stari WHERE item = ?", (i,))
    return noua


def grile_nesigure(con, profil=None, iduri=()):
    """Candidații pentru verificare, grupați după secțiunea cerinței din familie."""
    sql = """SELECT i.id, i.rang, c.sectiune FROM itemi i JOIN cerinte c ON c.id = i.familie
             WHERE i.tip = 'grila' AND i.stare = 'nesigur' AND i.inlocuit_de IS NULL"""
    args = ()
    if profil is not None:
        if not exista(con, "profiluri", profil):
            raise Eroare(f"Profilul {profil} nu există.")
        sql += " AND i.id IN (SELECT item FROM profil_itemi WHERE profil = ?)"
        args = (profil,)
    elif iduri:
        sql += " AND i.id IN (" + ",".join("?" for _ in iduri) + ")"
        args = iduri
    return list(con.execute(sql + " ORDER BY i.familie, i.nr_familie", args))


def versiune_grila(con, i):
    """Forma editorială și referințele care stau la baza unui verdict independent."""
    rand = con.execute("""SELECT id, rang, tip, enunt, familie, nr_familie, revizie, generat_de,
                                 pas_decisiv, stare, inlocuit_de, raspuns FROM itemi WHERE id = ?""", (i,)).fetchone()
    if rand is None or rand["tip"] != "grila":
        raise Eroare(f"{i}: grila nu există.")
    grila = rand_dict(rand)
    grila["variante"] = [rand_dict(r) for r in con.execute(
        "SELECT litera, text, corecta, justificare, pagina FROM variante WHERE item = ? ORDER BY litera", (i,))]
    grila["referinte"] = [rand_dict(r) for r in con.execute("""
        SELECT c.id AS cerinta, c.pagina, c.text, c.exclusa, s.id AS sectiune, s.pagina_de, s.pagina_la,
               s.decalaj_pdf, u.id AS sursa, u.fisier, u.editia
        FROM item_cerinte ic JOIN cerinte c ON c.id = ic.cerinta JOIN sectiuni s ON s.id = c.sectiune
        JOIN surse u ON u.id = s.sursa WHERE ic.item = ? ORDER BY c.id""", (i,))]
    return grila


def amprenta_grilei(grila):
    forma = {k: v for k, v in grila.items() if k not in ("stare", "inlocuit_de")}
    cod = json.dumps(forma, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(cod.encode("utf-8")).hexdigest()


def verifica_amprenta_grilei(con, i, asteptata):
    grila = versiune_grila(con, i)
    if amprenta_grilei(grila) != asteptata:
        raise Eroare(f"{i}: amprenta diferă; pregătește din nou grila.")
    if grila["stare"] != "nesigur" or grila["inlocuit_de"]:
        raise Eroare(f"{i}: grila a ieșit din coada de verificare.")
    return grila


def verifica_de_celalalt(con, i, model, nota=None):
    it = con.execute("SELECT * FROM itemi WHERE id = ?", (i,)).fetchone()
    if not it:
        raise Eroare(f"Itemul {i} nu există.")
    if not model or not model.strip():
        raise Eroare("Spune cine verifică: --de MODEL (Claude sau GPT).")
    if it["stare"] != "nesigur":
        raise Eroare(f"Itemul {i} e „{it['stare']}”; se verifică doar itemii nesiguri.")
    if it["inlocuit_de"]:
        raise Eroare(f"Itemul {i} a fost înlocuit de {it['inlocuit_de']}.")
    if model.strip().lower() == it["generat_de"].strip().lower():
        raise Eroare(f"Itemul {i} l-a generat {it['generat_de']}; îl verifică celălalt model.")
    erori = verifica_item(con, i)
    if erori:
        raise Eroare(f"Itemul {i}: " + "; ".join(erori) + ".")
    jurnal(con, "itemi", i, nota)
    con.execute("UPDATE itemi SET stare = 'verificat', verificat_de = ?, verificat_la = ?, modificat = ? WHERE id = ?",
                (model.strip(), acum(), acum(), i))


def exclude_item(con, i, motiv):
    if not exista(con, "itemi", i):
        raise Eroare(f"Itemul {i} nu există.")
    if not motiv:
        raise Eroare("Excluderea cere un motiv (--motiv).")
    jurnal(con, "itemi", i, motiv)
    con.execute("UPDATE itemi SET stare = 'exclus', motiv = ?, modificat = ? WHERE id = ?", (motiv, acum(), i))


def inlocuieste_item(con, vechi, o):
    v = con.execute("SELECT * FROM itemi WHERE id = ?", (vechi,)).fetchone()
    if not v:
        raise Eroare(f"Itemul {vechi} nu există.")
    if v["inlocuit_de"]:
        raise Eroare(f"Itemul {vechi} a fost deja înlocuit de {v['inlocuit_de']}.")
    if o.get("id") == vechi:
        raise Eroare("Înlocuitorul are alt id; o corectare cu același id se face cu „item corecteaza”.")
    o.setdefault("cerinte", [r[0] for r in con.execute("SELECT cerinta FROM item_cerinte WHERE item = ?", (vechi,))])
    o.setdefault("rang", v["rang"])
    o.setdefault("tip", v["tip"])
    o.setdefault("familie", v["familie"])
    nou = scrie_item(con, o)
    jurnal(con, "itemi", vechi, o.get("motiv") or f"înlocuit de {nou}")
    con.execute("UPDATE itemi SET inlocuit_de = ?, modificat = ? WHERE id = ?", (nou, acum(), vechi))
    return nou


# ----------------------------------------------------------------------------------------------- profiluri
def scrie_profil(con, o, corectare=False):
    unde = f"Profilul {o.get('id', '?')}"
    i = id_valid(o, unde)
    if corectare:
        if not exista(con, "profiluri", i):
            raise Eroare(f"{unde}: nu există; folosește „adauga”.")
        vechi = rand_dict(con.execute("SELECT * FROM profiluri WHERE id = ?", (i,)).fetchone())
        vechi["punctaj"] = json.loads(vechi["punctaj"])
        if "continut" not in o:
            o["continut"] = [rand_dict(r) for r in con.execute("SELECT sursa, sectiune, pagina_de, pagina_la FROM profil_continut WHERE profil = ? ORDER BY ordine", (i,))]
        o = {**vechi, **o}
    elif exista(con, "profiluri", i):
        raise Eroare(f"{unde}: există deja; pentru o schimbare folosește „corecteaza”.")
    nume = text_cerut(o, "nume", unde)
    punctaj = o.get("punctaj", {})
    if not isinstance(punctaj, dict):
        raise Eroare(f"{unde}: „punctaj” e un obiect JSON cu regulile de la simulare (ex.: {{\"mod\": \"tot_sau_nimic\"}}).")
    cont = o.get("continut")
    if not isinstance(cont, list) or not cont:
        raise Eroare(f"{unde}: „continut” e lista surselor (cu secțiunile sau intervalele de pagini).")
    rand = []
    for k, x in enumerate(cont):
        u = f"{unde}, sursa {k + 1}"
        if not isinstance(x, dict):
            raise Eroare(f"{u}: nu e un obiect.")
        sursa = id_valid(x, u, "sursa")
        if not exista(con, "surse", sursa):
            raise Eroare(f"{u}: sursa {sursa} nu există.")
        sec = x.get("sectiune")
        if sec is not None:
            s = con.execute("SELECT sursa FROM sectiuni WHERE id = ?", (sec,)).fetchone()
            if not s:
                raise Eroare(f"{u}: secțiunea {sec} nu există.")
            if s["sursa"] != sursa:
                raise Eroare(f"{u}: secțiunea {sec} nu e din sursa {sursa}.")
        de, la = intreg(x, "pagina_de", u, cerut=False), intreg(x, "pagina_la", u, cerut=False)
        if de is not None and la is not None and de > la:
            raise Eroare(f"{u}: pagina de început ({de}) e după cea de sfârșit ({la}).")
        rand.append((i, sursa, sec, de, la, k))
    if corectare:
        jurnal(con, "profiluri", i, o.get("motiv"))
        con.execute("UPDATE profiluri SET nume = ?, punctaj = ?, modificat = ? WHERE id = ?", (nume, json.dumps(punctaj, ensure_ascii=False), acum(), i))
        con.execute("DELETE FROM profil_continut WHERE profil = ?", (i,))
    else:
        con.execute("INSERT INTO profiluri (id, nume, punctaj, creat) VALUES (?, ?, ?, ?)", (i, nume, json.dumps(punctaj, ensure_ascii=False), acum()))
    con.executemany("INSERT INTO profil_continut (profil, sursa, sectiune, pagina_de, pagina_la, ordine) VALUES (?,?,?,?,?,?)", rand)
    return i


# ----------------------------------------------------------------------------------------------- textul OCR
def scrie_text(con, o):
    unde = f"Textul {o.get('sursa', '?')}, p. {o.get('pagina', '?')}"
    sursa = id_valid(o, unde, "sursa")
    if not exista(con, "surse", sursa):
        raise Eroare(f"{unde}: sursa {sursa} nu există.")
    pag = intreg(o, "pagina", unde)
    txt = text_cerut(o, "text", unde)
    vechi = con.execute("SELECT rowid, text FROM texte WHERE sursa = ? AND pagina = ?", (sursa, pag)).fetchone()
    if vechi:
        con.execute("INSERT INTO modificari (moment, tabel, id, inainte, motiv) VALUES (?, 'texte', ?, ?, ?)",
                    (acum(), f"{sursa}:p{pag}", json.dumps({"text": vechi["text"]}, ensure_ascii=False), o.get("motiv")))
        con.execute("DELETE FROM texte WHERE rowid = ?", (vechi["rowid"],))
    con.execute("INSERT INTO texte (sursa, pagina, text) VALUES (?, ?, ?)", (sursa, pag, normalizeaza_text(txt)))
    con.execute("UPDATE surse SET are_text = 1 WHERE id = ?", (sursa,))
    return f"{sursa}:p{pag}"


def cauta_text(con, cuvinte, sursa=None):
    q = " ".join('"' + w.replace('"', '""') + '"' for w in normalizeaza_text(cuvinte).split())
    if not q:
        raise Eroare("Spune ce caut.")
    sql = ("SELECT t.sursa, t.pagina, snippet(texte, 2, '[', ']', '…', 12) AS fragment FROM texte t WHERE texte MATCH ?"
           + (" AND t.sursa = ?" if sursa else "") + " ORDER BY t.sursa, CAST(t.pagina AS INTEGER) LIMIT 50")
    rez = []
    for r in con.execute(sql, (q, sursa) if sursa else (q,)):
        s = con.execute("SELECT id, titlu FROM sectiuni WHERE sursa = ? AND pagina_de <= ? AND pagina_la >= ? ORDER BY (pagina_la - pagina_de) LIMIT 1",
                        (r["sursa"], r["pagina"], r["pagina"])).fetchone()
        rez.append({"sursa": r["sursa"], "pagina": r["pagina"], "sectiune": s["id"] if s else None, "fragment": r["fragment"]})
    return rez


# ----------------------------------------------------------------------------------------------- verificarea întregii baze
def verifica_tot(con):
    e = []
    for s in con.execute("SELECT s.*, p.pagina_de AS pde, p.pagina_la AS pla, p.sursa AS psursa FROM sectiuni s LEFT JOIN sectiuni p ON p.id = s.parinte"):
        if s["pagina_de"] > s["pagina_la"]:
            e.append(f"secțiunea {s['id']}: paginile {s['pagina_de']}–{s['pagina_la']} sunt inversate")
        if s["parinte"] and (s["pagina_de"] < s["pde"] or s["pagina_la"] > s["pla"]):
            e.append(f"secțiunea {s['id']}: paginile ies din părintele {s['parinte']}")
        if s["parinte"] and s["psursa"] != s["sursa"]:
            e.append(f"secțiunea {s['id']}: părintele e din altă sursă")
    for c in con.execute("SELECT c.id, c.pagina, s.id AS sid, s.pagina_de, s.pagina_la FROM cerinte c JOIN sectiuni s ON s.id = c.sectiune"):
        if not c["pagina_de"] <= c["pagina"] <= c["pagina_la"]:
            e.append(f"cerința {c['id']}: pagina {c['pagina']} e în afara secțiunii {c['sid']}")
    for (cid, tip) in con.execute(f"SELECT id, tip FROM cerinte WHERE tip NOT IN ({','.join('?' * len(TIPURI_CERINTA))})",
                                  TIPURI_CERINTA):
        if _fara_diacritice(tip) in _TIP_CERINTA:   # același tip, scris fără diacritice (baze vechi)
            continue
        e.append(f"cerința {cid}: tipul {tip!r} nu e în lista închisă ({', '.join(TIPURI_CERINTA)})")
    for (i,) in con.execute("SELECT id FROM itemi").fetchall():
        e += [f"itemul {i}: {x}" for x in verifica_item(con, i)]
    for r in con.execute("SELECT i.id, i.revizie, k.cheie, r.cheie AS cheie_rev FROM itemi i JOIN itemi_cheie k ON k.item = i.id "
                         "LEFT JOIN item_revizii r ON r.item = i.id AND r.revizie = i.revizie"):
        if r["cheie_rev"] is None:
            e.append(f"itemul {r['id']}: revizia {r['revizie']} lipsește din item_revizii")
        elif not chei_evaluare_egale(r["cheie_rev"], r["cheie"]):
            e.append(f"itemul {r['id']}: cheia s-a schimbat fără o revizie nouă (corectează itemul cu registru.py)")
    for r in con.execute("SELECT x.id, x.revizie, i.revizie AS curenta FROM incercari x JOIN itemi i ON i.id = x.item WHERE x.revizie > i.revizie"):
        e.append(f"încercarea {r['id']}: revizia {r['revizie']} e după revizia curentă a itemului ({r['curenta']})")
    for r in con.execute("SELECT e.item, e.revizie_item, i.revizie FROM explicatii e JOIN itemi i ON i.id = e.item WHERE e.revizie_item > i.revizie"):
        e.append(f"explicația grilei {r['item']}: revizia {r['revizie_item']} e după revizia curentă a grilei ({r['revizie']})")
    for p in con.execute("SELECT pc.profil, pc.sursa, pc.sectiune, s.sursa AS ssursa FROM profil_continut pc LEFT JOIN sectiuni s ON s.id = pc.sectiune"):
        if p["sectiune"] and p["ssursa"] != p["sursa"]:
            e.append(f"profilul {p['profil']}: secțiunea {p['sectiune']} nu e din sursa {p['sursa']}")
    if con.execute("PRAGMA foreign_key_check").fetchall():
        e.append("legături rupte între tabele (PRAGMA foreign_key_check)")
    return e


# ----------------------------------------------------------------------------------------------- acoperirea
def rezumat(con):
    grile = dict(con.execute("""SELECT stare, COUNT(*) FROM itemi
        WHERE tip = 'grila' AND inlocuit_de IS NULL GROUP BY stare"""))
    cerinte = con.execute("""SELECT COUNT(*) AS total,
        COUNT(r.cerinta) AS acoperite, COALESCE(SUM(r.testata), 0) AS testate,
        COALESCE(SUM(r.confirmata), 0) AS confirmate
        FROM cerinte c LEFT JOIN (
            SELECT cerinta, MAX(testata) AS testata, MAX(confirmata) AS confirmata
            FROM cerinte_ranguri GROUP BY cerinta
        ) r ON r.cerinta = c.id WHERE c.exclusa IS NULL""").fetchone()
    return {"grile": {s: grile.get(s, 0) for s in ("verificat", "nesigur")},
            "cerinte": rand_dict(cerinte)}


def acoperire(con, profil=None):
    if profil and not exista(con, "profiluri", profil):
        raise Eroare(f"Profilul {profil} nu există.")
    if profil:
        cer = {r[0] for r in con.execute("SELECT cerinta FROM profil_cerinte WHERE profil = ?", (profil,))}
    else:
        cer = {r[0] for r in con.execute("SELECT id FROM cerinte WHERE exclusa IS NULL")}
    citite = {r[0] for r in con.execute("SELECT cerinta FROM citiri")}
    rang = {}
    # cu un profil, doar încercările pe itemii eligibili pentru el (aceleași reguli ca la citire și în aplicație)
    for r in (con.execute("SELECT * FROM profil_cerinte_ranguri WHERE profil = ?", (profil,)) if profil
              else con.execute("SELECT * FROM cerinte_ranguri")):
        rang.setdefault(r["cerinta"], {})[r["rang"]] = (r["testata"], r["confirmata"])
    sect = {r["id"]: rand_dict(r) for r in con.execute("SELECT * FROM sectiuni ORDER BY sursa, pagina_de, ordine")}
    cer_sec = {}
    for r in con.execute("SELECT id, sectiune FROM cerinte"):
        if r["id"] in cer:
            for (st,) in con.execute("SELECT stramos FROM sectiuni_stramosi WHERE sectiune = ?", (r["sectiune"],)):
                cer_sec.setdefault(st, set()).add(r["id"])
    out = []
    for sid, s in sect.items():
        cs = cer_sec.get(sid, set())
        if not cs:
            continue
        rd = {}
        for g in RANGURI:
            cu = [c for c in cs if g in rang.get(c, {})]
            if cu:
                rd[g] = {"cu_itemi": len(cu), "testate": sum(1 for c in cu if rang[c][g][0]), "confirmate": sum(1 for c in cu if rang[c][g][1])}
        out.append({"sectiune": sid, "titlu": s["titlu"], "parinte": s["parinte"], "sursa": s["sursa"], "pagini": f"{s['pagina_de']}–{s['pagina_la']}",
                    "cerinte": len(cs), "citite": len(cs & citite), "ranguri": rd})
    return out


# ----------------------------------------------------------------------------------------------- citirile („Am citit”)
def citiri_din(con, sectiune=None):
    """Citirile (cerința, data), cu o secțiune doar cele din ea și din subsecțiunile ei, în ordinea cuprinsului."""
    if sectiune and not exista(con, "sectiuni", sectiune):
        raise Eroare(f"Secțiunea {sectiune} nu există.")
    return [rand_dict(r) for r in con.execute(
        "SELECT ci.cerinta, ci.data FROM citiri ci JOIN cerinte c ON c.id = ci.cerinta JOIN sectiuni s ON s.id = c.sectiune"
        + (" WHERE c.sectiune IN (SELECT sectiune FROM sectiuni_stramosi WHERE stramos = ?)" if sectiune else "")
        + " ORDER BY s.sursa, s.pagina_de, s.ordine, c.pagina, c.ordine, c.id", (sectiune,) if sectiune else ())]


DATA_CITIRE_RE = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d$")


def interval_pagini(text):
    """„DE-LA” (sau o singură pagină) → (de, la); intervalul invers e o eroare."""
    m = re.fullmatch(r"\s*(\d+)\s*(?:[-–]\s*(\d+)\s*)?", str(text or ""))
    if not m:
        raise Eroare(f"--pagini cere DE-LA (ex.: 12-18), nu {json.dumps(text, ensure_ascii=False)}.")
    de, la = int(m.group(1)), int(m.group(2) or m.group(1))
    if de > la:
        raise Eroare(f"Interval de pagini invers: {de}-{la}.")
    return de, la


def data_citire(data):
    """Data citirii, AAAA-LL-ZZTHH:MM:SS (ca în aplicație); implicit acum."""
    if data is None:
        return acum()
    try:
        ok = bool(DATA_CITIRE_RE.match(data)) and _dt.datetime.fromisoformat(data) is not None
    except ValueError:
        ok = False
    if not ok:
        raise Eroare(f"--data cere AAAA-LL-ZZTHH:MM:SS, nu {json.dumps(data, ensure_ascii=False)}.")
    return data


def cerinte_de_marcat(con, sursa, sectiune=None, pagini=None):
    """Cerințele neexcluse ale sursei: din secțiune (cu subsecțiunile ei, ca în aplicație) sau cu pagina în interval."""
    if not sursa or not exista(con, "surse", sursa):
        raise Eroare(f"Sursa {sursa} nu există.")
    if (sectiune is None) == (pagini is None):
        raise Eroare("citiri marcheaza cere fie --sectiune ID, fie --pagini DE-LA.")
    sql = ("SELECT c.id, c.sectiune FROM cerinte c JOIN sectiuni s ON s.id = c.sectiune"
           " WHERE s.sursa = ? AND c.exclusa IS NULL")
    if sectiune is not None:
        r = con.execute("SELECT sursa FROM sectiuni WHERE id = ?", (sectiune,)).fetchone()
        if not r:
            raise Eroare(f"Secțiunea {sectiune} nu există.")
        if r[0] != sursa:
            raise Eroare(f"Secțiunea {sectiune} e din sursa {r[0]}, nu din {sursa}.")
        sql += " AND c.sectiune IN (SELECT sectiune FROM sectiuni_stramosi WHERE stramos = ?)"
        param = (sursa, sectiune)
        unde = f"secțiunea {sectiune}"
    else:
        de, la = pagini
        sql += " AND c.pagina BETWEEN ? AND ?"
        param = (sursa, de, la)
        unde = f"paginile {de}-{la} din {sursa}"
    rs = [rand_dict(r) for r in con.execute(sql + " ORDER BY s.pagina_de, s.ordine, c.pagina, c.ordine, c.id", param)]
    if not rs:
        raise Eroare(f"Nicio cerință (neexclusă) în {unde}. Nu am marcat nimic.")
    return rs


def necitite_pe_sectiuni(con, sectiuni):
    """Pe fiecare secțiune (cu subsecțiunile ei): câte cerințe neexcluse sunt și câte au rămas necitite."""
    out = []
    for s in sectiuni:
        r = con.execute(
            "SELECT COUNT(*), SUM(ci.cerinta IS NULL) FROM cerinte c LEFT JOIN citiri ci ON ci.cerinta = c.id"
            " WHERE c.exclusa IS NULL AND c.sectiune IN (SELECT sectiune FROM sectiuni_stramosi WHERE stramos = ?)",
            (s,)).fetchone()
        t = con.execute("SELECT titlu FROM sectiuni WHERE id = ?", (s,)).fetchone()
        out.append({"sectiune": s, "titlu": t[0] if t else "", "cerinte": r[0], "necitite": r[1] or 0})
    return out


def marcheaza_citiri(con, cerinte, data):
    """Marcajul „Am citit” pe cerințele date; o citire veche rămâne cu data ei. Întoarce (noi, deja)."""
    noi = 0
    for c in cerinte:
        noi += con.execute("INSERT OR IGNORE INTO citiri (cerinta, data) VALUES (?, ?)", (c, data)).rowcount
    return noi, len(cerinte) - noi


def anuleaza_citiri(con, cerinte, motiv=None):
    """Scoate marcajul „Am citit” al cerințelor date; fiecare rând trece întâi în `modificari`. Tot sau nimic."""
    cerinte = list(dict.fromkeys(cerinte))
    if not cerinte:
        raise Eroare("Nicio cerință de anulat.")
    lipsa = [c for c in cerinte if not con.execute("SELECT 1 FROM citiri WHERE cerinta = ?", (c,)).fetchone()]
    if lipsa:
        raise Eroare(f"Nu sunt marcate citite: {', '.join(lipsa)}. Nu am anulat nimic.")
    motiv = motiv or "citire anulată"
    anulate = []
    for c in cerinte:
        r = rand_dict(con.execute("SELECT cerinta, data FROM citiri WHERE cerinta = ?", (c,)).fetchone())
        con.execute("INSERT INTO modificari (moment, tabel, id, inainte, motiv) VALUES (?, 'citiri', ?, ?, ?)",
                    (acum(), c, json.dumps(r, ensure_ascii=False), motiv))
        con.execute("DELETE FROM citiri WHERE cerinta = ?", (c,))
        anulate.append(r)
    return anulate


# ----------------------------------------------------------------------------------------------- explicațiile pentru student
CAMPURI_EXPLICATIE = ("id", "de_ce", "capcana")


def fisiere_explicatii(sursa):
    """Un fișier JSON sau toate fișierele *.json dintr-un dosar, în ordinea numelor."""
    p = Path(sursa).expanduser()
    if p.is_dir():
        f = sorted(p.glob("*.json"))
        if not f:
            raise Eroare(f"Niciun fișier .json în {p}.")
        return f
    if not p.is_file():
        raise Eroare(f"Nu găsesc {sursa} (un fișier .json sau un dosar cu fișiere .json).")
    return [p]


def valideaza_explicatii(con, fisiere):
    """Explicațiile din fișiere, verificate toate înainte de orice scriere: (item, de_ce, capcana)."""
    vazute, out = {}, []
    for f in fisiere:
        for k, o in enumerate(lista_de(citeste_json(str(f)))):
            unde = f"{f.name}, explicația {k + 1}"
            if not isinstance(o, dict):
                raise Eroare(f"{unde}: nu e un obiect {{\"id\", \"de_ce\", \"capcana\"}}.")
            i = id_valid(o, unde)
            unde = f"{f.name}, {i}"
            extra = sorted(set(o) - set(CAMPURI_EXPLICATIE))
            if extra:
                raise Eroare(f"{unde}: câmpuri necunoscute: {', '.join(extra)} (o explicație are doar id, de_ce, capcana).")
            de_ce, capcana = text_cerut(o, "de_ce", unde), text_cerut(o, "capcana", unde)
            if i in vazute:
                raise Eroare(f"{unde}: grila are două explicații (și în {vazute[i]}).")
            it = con.execute("SELECT tip FROM itemi WHERE id = ?", (i,)).fetchone()
            if not it:
                raise Eroare(f"{unde}: grila nu există în registru.")
            if it["tip"] != "grila":
                raise Eroare(f"{unde}: itemul e de tip {it['tip']}; explicațiile sunt pentru grile.")
            vazute[i] = f.name
            out.append((i, de_ce, capcana))
    return out


def importa_explicatii(con, explicatii, scrie=True):
    """Câte explicații sunt noi, schimbate și neschimbate; cu scrie=True le și scrie (forma veche trece în `modificari`).
    Explicația ține revizia grilei de acum. Grila nu se atinge: nici starea, nici revizia, nici `modificat`."""
    n = {"noi": 0, "schimbate": 0, "neschimbate": 0}
    for i, de_ce, capcana in explicatii:
        rev = con.execute("SELECT revizie FROM itemi WHERE id = ?", (i,)).fetchone()[0]
        v = con.execute("SELECT * FROM explicatii WHERE item = ?", (i,)).fetchone()
        if v is None:
            n["noi"] += 1
            if scrie:
                con.execute("INSERT INTO explicatii (item, de_ce, capcana, revizie_item, creat) VALUES (?, ?, ?, ?, ?)", (i, de_ce, capcana, rev, acum()))
        elif (v["de_ce"], v["capcana"]) == (de_ce, capcana):
            n["neschimbate"] += 1
        else:
            n["schimbate"] += 1
            if scrie:
                con.execute("INSERT INTO modificari (moment, tabel, id, inainte, motiv) VALUES (?, 'explicatii', ?, ?, 'explicație schimbată la import')",
                            (acum(), i, json.dumps(rand_dict(v), ensure_ascii=False)))
                con.execute("UPDATE explicatii SET de_ce = ?, capcana = ?, revizie_item = ?, modificat = ? WHERE item = ?", (de_ce, capcana, rev, acum(), i))
    return n


def explicatii_lipsa(con):
    """Grilele verificate (în scor) fără explicație, în ordinea familiilor."""
    return [r[0] for r in con.execute(
        "SELECT i.id FROM itemi i WHERE i.tip = 'grila' AND i.stare = 'verificat' AND i.inlocuit_de IS NULL "
        "AND NOT EXISTS (SELECT 1 FROM explicatii e WHERE e.item = i.id) ORDER BY i.familie, i.nr_familie")]


def avertismente(con):
    """Ce nu e o eroare, dar cere un om: explicațiile scrise pe o revizie mai veche a grilei."""
    return [f"explicația grilei {r['item']} e scrisă pe revizia {r['revizie_item']}, grila e acum la revizia {r['revizie']}: recitește explicația"
            for r in con.execute("SELECT e.item, e.revizie_item, i.revizie FROM explicatii e JOIN itemi i ON i.id = e.item "
                                 "WHERE e.revizie_item < i.revizie ORDER BY e.item")]


# ----------------------------------------------------------------------------------------------- linia de comandă
def citeste_json(fisier):
    try:
        t = sys.stdin.read() if fisier == "-" else Path(fisier).expanduser().read_text(encoding="utf-8")
    except OSError as e:
        raise Eroare(f"Nu pot citi {fisier}: {e}")
    return decodifica_json(t, fisier)


def decodifica_json(t, sursa):
    def obiect(perechi):
        rezultat = {}
        for cheie, valoare in perechi:
            if cheie in rezultat:
                raise Eroare(f"{sursa}: câmpul {cheie!r} apare de două ori în același obiect.")
            rezultat[cheie] = valoare
        return rezultat
    try:
        return json.loads(t, object_pairs_hook=obiect)
    except json.JSONDecodeError as e:
        raise Eroare(f"{sursa} nu e JSON valid: {e}")


def lista_de(x):
    return x if isinstance(x, list) else [x]


SCRIITORI = {"sursa": scrie_sursa, "sectiune": scrie_sectiune, "cerinta": scrie_cerinta, "item": scrie_item, "profil": scrie_profil}
ORDINE_IMPORT = [("surse", scrie_sursa), ("sectiuni", scrie_sectiune), ("cerinte", scrie_cerinta), ("itemi", scrie_item), ("profiluri", scrie_profil)]


def importa(con, doc):
    if not isinstance(doc, dict):
        raise Eroare("La importa, fișierul e un obiect cu listele: surse, sectiuni, cerinte, itemi, profiluri, texte.")
    necunoscute = set(doc) - {k for k, _ in ORDINE_IMPORT} - {"texte"}
    if necunoscute:
        raise Eroare(f"Chei necunoscute în fișier: {', '.join(sorted(necunoscute))}.")
    n = {}
    for k, f in ORDINE_IMPORT:
        for o in lista_de(doc.get(k, [])):
            if not isinstance(o, dict):
                raise Eroare(f"În „{k}” e un element care nu e obiect.")
            f(con, o)
            n[k] = n.get(k, 0) + 1
    for o in lista_de(doc.get("texte", [])):
        scrie_text(con, o)
        n["texte"] = n.get("texte", 0) + 1
    return n


def tipareste_lista(randuri, coloane):
    for r in randuri:
        print(" · ".join(str(r[c]) for c in coloane if r[c] is not None and r[c] != ""))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="registru.py", description="Registrul nou Cognito (Sistem/cognito.db).")
    ap.add_argument("--dosar", help="folderul Cognito")
    ap.add_argument("comanda")
    ap.add_argument("actiune", nargs="?")
    ap.add_argument("argumente", nargs="*")
    ap.add_argument("--sursa")
    ap.add_argument("--sectiune")
    ap.add_argument("--cerinta")
    ap.add_argument("--profil")
    ap.add_argument("--stare")
    ap.add_argument("--de")
    ap.add_argument("--motiv")
    ap.add_argument("--nota")
    ap.add_argument("--pagini", help="DE-LA, pentru citiri marcheaza")
    ap.add_argument("--data", help="AAAA-LL-ZZTHH:MM:SS, pentru citiri marcheaza (implicit: acum)")
    ap.add_argument("--amprenta", help="versiunea așteptată pentru item verifica sau item corecteaza")
    a = ap.parse_args(argv)
    dosar = dosar_cognito(a.dosar)
    cmd, act, rest = a.comanda, a.actiune, a.argumente
    if a.amprenta is not None and (cmd != "item" or act not in ("verifica", "corecteaza")):
        raise Eroare("--amprenta se folosește cu item verifica sau item corecteaza.")

    if cmd == "init":
        print(init(dosar))
        return
    if cmd == "versiune":
        c = cale_baza(dosar)
        v = versiune_baza(conecteaza(c)) if c.is_file() else None
        print(f"script: schema {VERSIUNE}; baza: " + (f"schema {v}" if v is not None else "nu există"))
        return
    if cmd == "importa":
        if not act:
            raise Eroare("importa FIȘIER.json")
        doc = citeste_json(act)
        with Scriere(dosar) as con:
            n = importa(con, doc)
        print("OK: importat " + (", ".join(f"{v} {k}" for k, v in n.items()) or "nimic") + ".")
        return
    if cmd == "verifica":
        con = deschide(dosar)
        for x in avertismente(con):
            print(f"ATENȚIE: {x}")
        e = verifica_tot(con)
        if e:
            raise Eroare(f"{len(e)} probleme:\n  " + "\n  ".join(e))
        n = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("surse", "sectiuni", "cerinte", "itemi", "profiluri", "explicatii")}
        print("OK: baza trece toate verificările (" + ", ".join(f"{v} {k}" for k, v in n.items()) + ").")
        return
    if cmd == "explicatii":
        if act == "importa":
            if len(rest) != 1:
                raise Eroare("explicatii importa FIȘIER.json|DOSAR")
            fisiere = fisiere_explicatii(rest[0])
            con = deschide(dosar)
            n = importa_explicatii(con, valideaza_explicatii(con, fisiere), scrie=False)
            con.close()
            if n["noi"] or n["schimbate"]:   # o rulare fără nimic nou nu scrie și nu face copie
                with Scriere(dosar) as con:
                    n = importa_explicatii(con, valideaza_explicatii(con, fisiere))
            print(f"OK: explicații din {len(fisiere)} {'fișier' if len(fisiere) == 1 else 'fișiere'}: "
                  f"{n['noi']} noi, {n['schimbate']} schimbate, {n['neschimbate']} neschimbate.")
            return
        if act == "lipsa":
            ids = explicatii_lipsa(deschide(dosar))
            for i in ids:
                print(i)
            print(f"{len(ids)} {'grilă verificată' if len(ids) == 1 else 'grile verificate'} fără explicație.")
            return
        raise Eroare("explicatii importa FIȘIER.json|DOSAR · explicatii lipsa")
    if cmd == "rezumat":
        # Conexiunea obișnuită poate deschide și o bază WAL fără fișiere laterale.
        print(json.dumps(rezumat(deschide(dosar)), ensure_ascii=False))
        return
    if cmd == "acoperire":
        con = deschide(dosar)
        for r in acoperire(con, a.profil):
            ind = "  " if r["parinte"] else ""
            rg = "; ".join(f"{g}: testate {x['testate']}, confirmate {x['confirmate']} din {x['cu_itemi']}" for g, x in r["ranguri"].items()) or "fără itemi în scor"
            print(f"{ind}{r['titlu']} (p. {r['pagini']}): {r['cerinte']} cerințe, citite {r['citite']}; {rg}")
        return
    if cmd == "citiri":
        if act == "lista":
            rs = citiri_din(deschide(dosar), a.sectiune)
            for r in rs:
                print(f"{r['cerinta']} · {r['data']}")
            print(f"{len(rs)} {'citire' if len(rs) == 1 else 'citiri'}.")
            return
        if act == "anuleaza":
            if bool(rest) == bool(a.sectiune):
                raise Eroare('citiri anuleaza ID [ID …] [--motiv "…"] sau citiri anuleaza --sectiune ID [--motiv "…"]')
            with Scriere(dosar) as con:
                ids = rest or [r["cerinta"] for r in citiri_din(con, a.sectiune)]
                if not ids:
                    raise Eroare(f"Nicio citire în secțiunea {a.sectiune}.")
                anulate = anuleaza_citiri(con, ids, a.motiv)
            for r in anulate:
                print(f"anulat: {r['cerinta']} (citită la {r['data']})")
            print(f"OK: {len(anulate)} {'citire anulată' if len(anulate) == 1 else 'citiri anulate'} (forma veche în modificari).")
            return
        if act == "marcheaza":
            if rest:
                raise Eroare('citiri marcheaza --sursa ID (--sectiune ID | --pagini DE-LA) [--data …] [--motiv "…"]')
            pagini = interval_pagini(a.pagini) if a.pagini is not None else None
            data = data_citire(a.data)
            con = deschide(dosar)
            cer = cerinte_de_marcat(con, a.sursa, a.sectiune, pagini)
            deja = sum(1 for c in cer if con.execute("SELECT 1 FROM citiri WHERE cerinta = ?", (c["id"],)).fetchone())
            noi = 0
            if deja < len(cer):   # o rulare fără nimic nou nu scrie și nu face copie
                with Scriere(dosar) as con:
                    cer = cerinte_de_marcat(con, a.sursa, a.sectiune, pagini)
                    noi, deja = marcheaza_citiri(con, [c["id"] for c in cer], data)
                con = deschide(dosar)
            sectiuni = [a.sectiune] if a.sectiune else list(dict.fromkeys(c["sectiune"] for c in cer))
            for r in necitite_pe_sectiuni(con, sectiuni):
                print(f"{r['sectiune']} ({r['titlu']}): {r['cerinte'] - r['necitite']} din {r['cerinte']} citite, "
                      f"{r['necitite']} {'necitită' if r['necitite'] == 1 else 'necitite'}")
            print(f"OK: {noi} {'cerință marcată' if noi == 1 else 'cerințe marcate'} citite la {data}"
                  f"{f' ({a.motiv})' if a.motiv and noi else ''}; {deja} erau deja citite (cu data veche).")
            return
        raise Eroare("citiri lista|marcheaza|anuleaza")
    if cmd == "text":
        if act == "adauga":
            if not rest:
                raise Eroare("text adauga FIȘIER.json")
            doc = citeste_json(rest[0])
            with Scriere(dosar) as con:
                ids = [scrie_text(con, o) for o in lista_de(doc)]
            print(f"OK: {len(ids)} pagini de text.")
            return
        if act == "cauta":
            con = deschide(dosar)
            for r in cauta_text(con, " ".join(rest), a.sursa):
                print(f"{r['sursa']}, p. {r['pagina']}" + (f" ({r['sectiune']})" if r["sectiune"] else "") + f": {r['fragment']}")
            return
        raise Eroare("text adauga|cauta")
    if cmd in SCRIITORI:
        f = SCRIITORI[cmd]
        if act in ("adauga", "corecteaza"):
            if not rest:
                raise Eroare(f"{cmd} {act} FIȘIER.json")
            doc = citeste_json(rest[0])
            with Scriere(dosar) as con:
                if a.amprenta is not None:
                    if not isinstance(doc, dict):
                        raise Eroare("item corecteaza --amprenta cere un singur obiect.")
                    verifica_amprenta_grilei(con, id_valid(doc, "Itemul"), a.amprenta)
                ids = [f(con, o, corectare=(act == "corecteaza")) for o in lista_de(doc)]
            print(("OK: adăugat " if act == "adauga" else "OK: corectat ") + ", ".join(ids) + ".")
            return
        con = None
        if act == "lista":
            con = deschide(dosar)
            if cmd == "sursa":
                tipareste_lista(con.execute("SELECT id, autor, an, titlu, fel FROM surse ORDER BY id"), ["id", "autor", "an", "titlu", "fel"])
            elif cmd == "sectiune":
                rs = con.execute("SELECT id, titlu, pagina_de || '–' || pagina_la AS pagini FROM sectiuni" + (" WHERE sursa = ?" if a.sursa else "")
                                 + " ORDER BY sursa, pagina_de, ordine", (a.sursa,) if a.sursa else ())
                tipareste_lista(rs, ["id", "titlu", "pagini"])
            elif cmd == "cerinta":
                rs = con.execute("SELECT id, 'p. ' || pagina AS p, text, CASE WHEN exclusa IS NOT NULL THEN 'exclusă' END AS ex FROM cerinte"
                                 + (" WHERE sectiune IN (SELECT sectiune FROM sectiuni_stramosi WHERE stramos = ?)" if a.sectiune else "")
                                 + " ORDER BY sectiune, pagina, ordine", (a.sectiune,) if a.sectiune else ())
                tipareste_lista(rs, ["id", "p", "text", "ex"])
            elif cmd == "item":
                w, p = [], []
                if a.cerinta:
                    w.append("id IN (SELECT item FROM item_cerinte WHERE cerinta = ?)"); p.append(a.cerinta)
                if a.sectiune:
                    w.append("id IN (SELECT ic.item FROM item_cerinte ic JOIN cerinte c ON c.id = ic.cerinta JOIN sectiuni_stramosi st ON st.sectiune = c.sectiune WHERE st.stramos = ?)"); p.append(a.sectiune)
                if a.profil:
                    w.append("id IN (SELECT item FROM profil_itemi WHERE profil = ?)"); p.append(a.profil)
                if a.stare:
                    w.append("stare = ?"); p.append(a.stare)
                rs = con.execute("SELECT id, rang, tip, stare, CASE WHEN inlocuit_de IS NOT NULL THEN 'înlocuit de ' || inlocuit_de END AS inl, enunt FROM itemi"
                                 + (" WHERE " + " AND ".join(w) if w else "") + " ORDER BY familie, nr_familie", p)
                tipareste_lista(rs, ["id", "rang", "tip", "stare", "inl", "enunt"])
            elif cmd == "profil":
                tipareste_lista(con.execute("SELECT id, nume FROM profiluri ORDER BY id"), ["id", "nume"])
            return
        if act == "arata" and cmd in ("item", "profil"):
            if not rest:
                raise Eroare(f"{cmd} arata ID")
            con = deschide(dosar)
            tabel = "itemi" if cmd == "item" else "profiluri"
            r = con.execute(f"SELECT * FROM {tabel} WHERE id = ?", (rest[0],)).fetchone()
            if not r:
                raise Eroare(f"{rest[0]} nu există.")
            d = rand_dict(r)
            if cmd == "item":
                d["cerinte"] = [x[0] for x in con.execute("SELECT cerinta FROM item_cerinte WHERE item = ?", (rest[0],))]
                d["variante"] = [rand_dict(x) for x in con.execute("SELECT litera, text, corecta, justificare, pagina FROM variante WHERE item = ? ORDER BY litera", (rest[0],))]
                st = con.execute("SELECT * FROM stari WHERE item = ? AND revizie = ?", (rest[0], d["revizie"])).fetchone()
                d["stare_andrei"] = rand_dict(st) if st else None
                d["revizii"] = [rand_dict(x) for x in con.execute("SELECT revizie, creat, motiv FROM item_revizii WHERE item = ? ORDER BY revizie", (rest[0],))]
                ex = con.execute("SELECT de_ce, capcana, revizie_item, creat, modificat FROM explicatii WHERE item = ?", (rest[0],)).fetchone()
                d["explicatie"] = rand_dict(ex) if ex else None
            else:
                d["punctaj"] = json.loads(d["punctaj"])
                d["continut"] = [rand_dict(x) for x in con.execute("SELECT sursa, sectiune, pagina_de, pagina_la FROM profil_continut WHERE profil = ? ORDER BY ordine", (rest[0],))]
                d["cerinte"] = con.execute("SELECT COUNT(*) FROM profil_cerinte WHERE profil = ?", (rest[0],)).fetchone()[0]
                d["itemi"] = con.execute("SELECT COUNT(*) FROM profil_itemi WHERE profil = ?", (rest[0],)).fetchone()[0]
            print(json.dumps(d, ensure_ascii=False, indent=1))
            return
        if cmd == "item" and act == "verifica":
            if not rest:
                raise Eroare("item verifica ID --de MODEL")
            with Scriere(dosar) as con:
                if a.amprenta is not None:
                    verifica_amprenta_grilei(con, rest[0], a.amprenta)
                verifica_de_celalalt(con, rest[0], a.de, a.nota)
            print(f"OK: {rest[0]} verificat de {a.de}; intră în scor.")
            return
        if cmd in ("item", "cerinta") and act == "exclude":
            if not rest:
                raise Eroare(f"{cmd} exclude ID --motiv \"…\"")
            with Scriere(dosar) as con:
                (exclude_item if cmd == "item" else exclude_cerinta)(con, rest[0], a.motiv)
            print(f"OK: {rest[0]} exclus (rămâne în bază, marcat).")
            return
        if cmd == "item" and act == "inlocuieste":
            if len(rest) < 2:
                raise Eroare("item inlocuieste ID FIȘIER.json")
            o = citeste_json(rest[1])
            with Scriere(dosar) as con:
                nou = inlocuieste_item(con, rest[0], o)
            print(f"OK: {rest[0]} înlocuit de {nou} (cel vechi rămâne, marcat).")
            return
        raise Eroare(f"Acțiune necunoscută: {cmd} {act or ''}".strip())
    raise Eroare(f"Comandă necunoscută: {cmd}. Vezi: python3 Sistem/registru.py --help")


if __name__ == "__main__":
    try:
        main()
    except Eroare as e:
        sys.exit("EROARE: " + str(e))
    except sqlite3.OperationalError as e:
        if "locked" in str(e) or "busy" in str(e):
            sys.exit(f"EROARE: baza e ocupată de alt proces de peste {ASTEPTARE_MS // 1000} secunde. Nu am scris nimic; încearcă din nou.")
        sys.exit(f"EROARE: SQLite: {e}")
