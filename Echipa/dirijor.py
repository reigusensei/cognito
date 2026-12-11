#!/usr/bin/env python3
"""Coadă Cognito peste Pueue. Starea locală păstrează încercările și publicarea."""
import argparse
from collections import Counter
from contextlib import contextmanager
import csv
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import fcntl
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import time
from uuid import uuid4


SCRIPT = Path(__file__).resolve()
COGNITO = SCRIPT.parent.parent
NUMAR = re.compile(r"[0-9]+[a-z]?")
LIMITA = re.compile(
    r"usage limit|rate.limit(?:ed| exceeded)?|quota (?:has been )?exceeded|"
    r"try again at|hit your limit|(?:HTTP |status(?: code)? )429\b", re.I
)
ORA = re.compile(r"(?:try again at|resets? (?:at )?)[ \t]*(\d{1,2}):(\d{2})\s*(am|pm)?\s*(utc|gmt)?\b", re.I)
COLOANE_VECHI = "data\tsarcina\tlucrator\tefort\ttokeni\tminute"
CAMPI_CONSUM = ("intrare_fara_cache", "cache", "iesire", "rationament")
COLOANE = "\t".join((COLOANE_VECHI, *CAMPI_CONSUM, "rezultat", "incercare"))
RELUA = ("Continuă sarcina din această sesiune după expirarea limitei. "
         "Verifică rezultatele și importurile deja făcute înainte de orice scriere. "
         "Finalizează raportul cerut o singură dată.")
VERDICTE = "verdicte.json"
CHEIE = re.compile(r"A?B?C?D?E?")
IMAGINE = re.compile(r"!\[[^\]\n]*\]\(\s*(?:<([^>\n]+)>|([^\s)]+))")
PROMPT_VERIFICARE = f"""Citește pachet.md și imaginile indicate în el, din dosarul de lucru.
Limitează citirea la fișierele indicate pentru etapa curentă din acest dosar.
Păstrează ID-urile și amprentele. Scrie numai în {VERDICTE}. Folosește instrumentele
de citire și editare a fișierelor, fără comenzi de terminal ori scripturi.
La final, confirmă pe scurt că ai scris {VERDICTE}.
"""
PROMPT_CHEI = f"""Etapa 1 — rezolvă toate grilele din sursă și completează numai câmpurile
cheia_din_sursa din {VERDICTE}. Folosește litere în ordine alfabetică, de exemplu AC,
sau "" dacă sursa nu susține nicio variantă. Urmează pasul 1 din pachet.md.
"""
PROMPT_COMPARA = f"""Etapa 2 — citește propunere.json și urmează pașii 2 și 3 din pachet.md.
Utilizează cheile deja fixate în {VERDICTE}. Lasă câmpurile cheia_din_sursa neschimbate.
"""


def comanda(*args, **kw):
    return subprocess.run(args, text=True, capture_output=True, timeout=30, **kw)


def ora_sursa():
    return datetime.now().astimezone().strftime("%H:%M:%S %z")


def obiect(text):
    try:
        rezultat = json.loads(text)
    except ValueError:
        return {}
    return rezultat if isinstance(rezultat, dict) else {}


def obiect_fara_dubluri(perechi):
    rezultat = {}
    for cheie, valoare in perechi:
        if cheie in rezultat:
            raise ValueError(f"Câmp duplicat în verdicte: {cheie!r}")
        rezultat[cheie] = valoare
    return rezultat


def scrie(cale, continut):
    temporar = cale.with_name(f".{cale.name}.{uuid4().hex}.tmp")
    with temporar.open("x", encoding="utf-8") as f:
        f.write(continut)
        f.flush()
        os.fsync(f.fileno())
    # Păstrează fișierele existente în caz de întrerupere în timpul scrierii.
    temporar.replace(cale)


@contextmanager
def lacat(cale):
    with cale.open("a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def tyto_deschis():
    for argumente in (("-x", "Tyto"), ("-f", "Tyto nou")):
        cod = subprocess.run(["pgrep", "-q", *argumente]).returncode
        if cod != 1:
            return True
    return False


def reluare_la(text, acum):
    m = ORA.search(text)
    if m:
        h, minut = map(int, m.group(1, 2))
        ampm, zona = (x.lower() if x else None for x in m.group(3, 4))
        if minut < 60 and (1 <= h <= 12 if ampm else h < 24):
            h = h if not ampm else h % 12 + (12 if ampm == "pm" else 0)
            local = datetime.fromtimestamp(acum, timezone.utc if zona else None)
            reluare = local.replace(hour=h, minute=minut, second=0, microsecond=0)
            if reluare <= local:
                reluare += timedelta(days=1)
            return reluare.timestamp()
    return acum + 30 * 60


@dataclass
class Sarcina:
    nr: str
    fisier: Path
    lucrator: str
    efort: str
    dosar: Path
    depinde: list
    tip: str = ""
    profil: str = ""
    numar: str = ""
    text_ocr: str = ""
    pagini: str = ""

    def cli(self, prompt, sesiune):
        if self.lucrator == "ollama":
            return [sys.executable, "-B", str(self.dosar / "Sistem/local/apis_local.py"),
                    "--text-ocr", self.text_ocr, "--pagini", self.pagini,
                    "--registru", str(self.dosar / "Sistem/registru_apis.json")]
        if self.lucrator == "codex":
            opt = ["--json", "--skip-git-repo-check", "-c", 'approval_policy="never"',
                   "-c", f'model_reasoning_effort="{self.efort}"']
            if sesiune:
                return ["codex", "exec", "--sandbox", "workspace-write", "-C", str(self.dosar),
                        "resume", *opt, sesiune, RELUA]
            return ["codex", "exec", "--sandbox", "workspace-write", "-C", str(self.dosar), *opt, prompt]
        if self.lucrator == "claude":
            opt = ["claude", "-p", "--output-format", "stream-json", "--verbose",
                   "--permission-mode", "dontAsk", "--effort", self.efort, "--settings",
                   '{"sandbox":{"enabled":true,"allowUnsandboxedCommands":false}}']
            return opt + (["--resume", sesiune, RELUA] if sesiune else [prompt])
        verificare = self.tip == "verificare"
        mod = "accept-edits" if verificare else "auto"
        opt = ["--output-format", "stream-json", "--mode", mod, "--sandbox", "--effort", self.efort]
        if verificare:
            opt += ["--model", f"gemini-4-neon-{self.efort}"]
            if sesiune:
                opt += ["--conversation", sesiune]
            return ["agy", "-p", prompt, *opt]
        return ["agy", "-p", *opt] + (["--conversation", sesiune, RELUA] if sesiune else [prompt])


def consum_tokeni(uz, lucrator):
    """Separă câmpurile care se suprapun în rapoartele native ale CLI-urilor."""
    intrare = uz.get("input_tokens")
    cache = uz.get("cache_read_input_tokens" if lucrator == "claude" else
                   "cached_input_tokens" if lucrator == "codex" else "cache_read_tokens")
    iesire = uz.get("output_tokens")
    rationament = uz.get("reasoning_output_tokens" if lucrator == "codex" else "thinking_tokens")
    if lucrator == "codex" and intrare is not None and cache is not None:
        intrare = max(0, intrare - cache)
    if lucrator == "claude" and intrare is not None:
        intrare += uz.get("cache_creation_input_tokens", 0)
    total = uz.get("total_tokens")
    if intrare is not None and iesire is not None:
        total = intrare + (cache or 0) + iesire
    if iesire is not None and rationament is not None:
        iesire = max(0, iesire - rationament)
    return {"tokeni": total, **dict(zip(CAMPI_CONSUM, (intrare, cache, iesire, rationament)))}


def citeste_log(cale, lucrator):
    """Evenimentul terminal al CLI certifică rezultatul, inclusiv după întrerupere."""
    date = {"sesiune": None, "rezultat": None, "limita": "", "sfarsit": False,
            "citire_esuata": False, **consum_tokeni({}, lucrator)}
    mesaj = ""
    usage_final = {}
    usage_partial = {}
    if not cale.exists():
        return date
    with cale.open(encoding="utf-8", errors="replace") as f:
        for linie in f:
            e = obiect(linie)
            tip = e.get("type")
            eroare = ""
            uz = None
            if lucrator == "ollama":
                if {"model", "pagini", "candidati", "respinse"} <= e.keys():
                    date.update(rezultat=linie.strip(), sfarsit=True)
                    uz = {"input_tokens": e.get("tokeni_intrare"), "output_tokens": e.get("tokeni_iesire")}
                elif linie.strip():
                    date["diagnostic"] = linie.strip()
            elif lucrator == "codex" and tip:
                if tip == "thread.started":
                    date["sesiune"] = e.get("thread_id")
                item = e.get("item")
                if tip == "item.completed" and isinstance(item, dict) and item.get("type") == "agent_message":
                    mesaj = item.get("text", "")
                if tip == "turn.completed":
                    date.update(rezultat=mesaj or None, sfarsit=True)
                if tip in ("error", "turn.failed"):
                    eroare = e.get("error", e.get("message", ""))
                if tip in ("turn.completed", "turn.failed", "error"):
                    uz = e.get("usage")
            elif lucrator == "claude" and tip:
                date["sesiune"] = e.get("session_id") or date["sesiune"]
                if e.get("error"):
                    eroare = e.get("message") or e["error"]
                if tip == "result":
                    date["sfarsit"] = True
                    uz = e.get("usage")
                    if e.get("is_error") or e.get("subtype") != "success":
                        eroare = e.get("errors") or e.get("result") or eroare
                    else:
                        date["rezultat"] = e.get("result") or None
                elif tip == "assistant":
                    m = e.get("message")
                    if isinstance(m, dict) and m.get("id") and isinstance(m.get("usage"), dict):
                        usage_partial[m["id"]] = m["usage"]
            elif lucrator == "agy" and e.get("event"):
                if e["event"] == "init":
                    date["sesiune"] = e.get("conversation_id")
                if e["event"] == "step_update" and isinstance(e.get("step_update"), dict):
                    pas = e["step_update"]
                    instrument = pas.get("tool_name")
                    if not instrument and isinstance(pas.get("tool_info"), dict):
                        instrument = pas["tool_info"].get("name")
                    if pas.get("state") == "ERROR" and instrument == "read_file":
                        date["citire_esuata"] = True
                    if (pas.get("state") == "DONE" and isinstance(pas.get("usage"), dict)
                            and type(pas.get("step_index")) is int):
                        usage_partial[pas["step_index"]] = pas["usage"]
                if e["event"] == "result" and isinstance(e.get("result"), dict):
                    e = e["result"]
                    date["sesiune"] = e.get("conversation_id") or date["sesiune"]
                    date["sfarsit"] = True
                    uz = e.get("usage")
                    refuzuri = e.get("denied_actions")
                    if isinstance(refuzuri, list) and any(
                        (actiune.get("action") if isinstance(actiune, dict) else actiune) == "read_file"
                        for actiune in refuzuri
                    ):
                        date["citire_esuata"] = True
                    if e.get("status") == "SUCCESS":
                        date.update(rezultat=e.get("response") or None, succes=True)
                    else:
                        eroare = e.get("error") or ""
            elif not e:
                eroare = linie
            if isinstance(uz, dict):
                usage_final.update({k: v for k, v in uz.items() if type(v) is int and v >= 0})
            diagnostic = str(eroare)
            if LIMITA.search(diagnostic) and (not date["limita"] or ORA.search(diagnostic)):
                date["limita"] = diagnostic
    partial = Counter()
    for uz in usage_partial.values():
        partial.update({k: v for k, v in uz.items() if type(v) is int and v >= 0})
    date.update(consum_tokeni({**partial, **usage_final}, lucrator))
    return date


def tokeni_ccusage(lucrator, incercari):
    surse = ("antigravity", "gemini") if lucrator == "agy" else (lucrator,)
    zi = datetime.fromtimestamp(incercari[0]["inceput"]).strftime("%Y%m%d")
    sesiuni = {x["sesiune"] for x in incercari if x["sesiune"]}
    gasite = {}
    for sursa in surse if sesiuni else ():
        try:
            r = comanda("ccusage", sursa, "session", "--json", "--offline", "--since", zi)
        except (OSError, subprocess.TimeoutExpired):
            continue
        if r.returncode == 0:
            for rand in obiect(r.stdout).get("sessions", []):
                sid, total = rand.get("sessionId"), rand.get("totalTokens")
                if sid in sesiuni and isinstance(total, int) and total > 0:
                    gasite.setdefault(sid, total)
        if sesiuni <= gasite.keys():
            break
    valori = list(gasite.values())
    valori += [x["tokeni"] for x in incercari if x["sesiune"] not in gasite]
    cunoscute = [valoare for valoare in valori if valoare is not None]
    return sum(cunoscute) if cunoscute else "?"


def imagini_pachet(pachet):
    pachet = pachet.resolve()
    markdown = (pachet / "pachet.md").read_text(encoding="utf-8")
    imagini = []
    for link in IMAGINE.finditer(markdown):
        referinta = Path(link[1] or link[2])
        cale = (pachet / referinta).resolve()
        if referinta.is_absolute() or ".." in referinta.parts or pachet not in cale.parents or not cale.is_file():
            raise ValueError(f"Imagine citată indisponibilă în pachet: {referinta}")
        if referinta not in imagini:
            imagini.append(referinta)
    return imagini


def citeste_verdicte(pachet, sablon, fixe=None):
    cale = pachet / VERDICTE
    if cale.is_symlink() or not cale.is_file():
        raise ValueError(f"{cale} trebuie să fie un fișier din pachet.")
    verdicte = json.loads(cale.read_text(encoding="utf-8"), object_pairs_hook=obiect_fara_dubluri)
    if not isinstance(verdicte, dict) or verdicte.keys() != sablon.keys() or any(
        not isinstance(rand, dict)
        or rand.get("amprenta") != sablon[id_]["amprenta"]
        or not isinstance(rand.get("cheia_din_sursa"), str)
        or not CHEIE.fullmatch(rand["cheia_din_sursa"])
        for id_, rand in verdicte.items()
    ):
        raise ValueError(f"{cale} are ID-uri, amprente sau chei incomplete ori nevalide.")
    if fixe is not None and any(
        rand["cheia_din_sursa"] != fixe[id_]
        or rand.get("verdict") not in ("ok", "corectura", "respinsa")
        or not isinstance(rand.get("motiv"), str) or not rand["motiv"].strip()
        or type(rand.get("pagina")) is not int or rand["pagina"] < 1
        for id_, rand in verdicte.items()
    ):
        raise ValueError(f"{cale} are chei modificate ori verdicte incomplete sau nevalide.")
    return verdicte


class Dirijor:
    def __init__(self, radacina):
        self.radacina = radacina
        self.echipa = radacina / "Echipa"
        self.coada = self.echipa / "Coada"
        self.stari = self.coada / "stare"
        self.config = self.stari / "pueue.yml"
        self.cli = [sys.executable, str(SCRIPT), "--dosar", str(radacina)]

    def pueue(self, *args):
        rezultat = comanda("pueue", "--color", "never", "-c", str(self.config), *args)
        if rezultat.returncode:
            raise RuntimeError(rezultat.stderr.strip() or rezultat.stdout.strip() or "Pueue indisponibil.")
        return rezultat.stdout

    def porneste_daemon(self):
        if not self.config.exists():
            callback = shlex.join(self.cli + ["_stare"])
            scrie(self.config, "shared:\n"
                  f"  pueue_directory: {json.dumps(str(self.stari / 'pueue'))}\n"
                  f"  unix_socket_path: {json.dumps(str(self.stari / 'p.sock'))}\n"
                  f"daemon:\n  callback: {json.dumps(callback)}\n")
        try:
            return json.loads(self.pueue("status", "--json"))
        except RuntimeError:
            with (self.stari / "pueue.log").open("a") as log:
                subprocess.run(["pueued", "-c", str(self.config), "-d"], check=True,
                               stdout=log, stderr=log, timeout=10)
        for _ in range(25):
            try:
                return json.loads(self.pueue("status", "--json"))
            except RuntimeError:
                time.sleep(0.2)
        raise RuntimeError(f"Pueue nu a pornit. Vezi {self.stari / 'pueue.log'}.")

    def sarcina(self, nr):
        if not NUMAR.fullmatch(nr):
            raise ValueError(f"Număr de sarcină nevalid: {nr}")
        fisiere = list(self.coada.glob(f"{nr}-*.md"))
        if len(fisiere) != 1:
            raise ValueError(f"Sarcina {nr} trebuie să aibă un singur fișier în Coada/.")
        f = fisiere[0]
        antet = {}
        with f.open(encoding="utf-8") as intrare:
            for linie in intrare:
                if linie.lstrip().startswith("#"):
                    break
                camp, _, valoare = linie.partition(":")
                if camp in ("Lucrător", "Efort", "Dosar", "Depinde de", "Tip", "Profil", "Număr",
                            "Text OCR", "Pagini"):
                    antet[camp] = valoare.strip()
        tip = antet.get("Tip", "")
        profil = antet.get("Profil", "")
        numar = antet.get("Număr", "")
        lucrator = antet.get("Lucrător") or {"verificare": "agy", "apis-local": "ollama"}.get(tip, "codex")
        efort = antet.get("Efort") or "medium"
        if lucrator not in ("codex", "claude", "agy", "ollama") or not re.fullmatch(r"[a-z]+", efort):
            raise ValueError(f"Lucrător sau efort nevalid în {f.name}.")
        text_ocr, pagini = antet.get("Text OCR", ""), antet.get("Pagini", "")
        if tip == "apis-local" and (lucrator != "ollama" or not text_ocr or not pagini):
            raise ValueError(f"Apis local cere Ollama, Text OCR și Pagini în {f.name}.")
        if lucrator == "ollama" and tip != "apis-local":
            raise ValueError(f"Ollama se folosește pentru Tip: apis-local în {f.name}.")
        if tip == "verificare":
            if lucrator != "agy" or efort not in ("low", "medium", "high", "xhigh"):
                raise ValueError(f"Verificarea cere agy și efort low, medium, high sau xhigh în {f.name}.")
            if not profil:
                raise ValueError(f"Verificarea cere câmpul Profil în {f.name}.")
            if numar and not re.fullmatch(r"[1-9][0-9]*", numar):
                raise ValueError(f"Număr trebuie să fie un întreg pozitiv în {f.name}.")
        dosar = Path(antet.get("Dosar") or self.radacina).expanduser()
        if not dosar.is_absolute():
            dosar = self.radacina / dosar
        depinde = re.split(r"[,\s]+", antet.get("Depinde de", "").strip())
        return Sarcina(nr, f, lucrator, efort, dosar, list(dict.fromkeys(filter(None, depinde))),
                       tip, profil, numar, text_ocr, pagini)

    def pregateste_verificare(self, s):
        rezultat = comanda(sys.executable, str(s.dosar / "Sistem/pachet_verificare.py"),
                           "pregateste", "--dosar", str(s.dosar), f"--profil={s.profil}",
                           "--fara-propunere",
                           *(["--numar", s.numar] if s.numar else []), cwd=s.dosar)
        if rezultat.returncode:
            raise RuntimeError(rezultat.stderr.strip() or rezultat.stdout.strip() or "Pregătirea a eșuat.")
        prima_linie = rezultat.stdout.partition("\n")[0].strip()
        pachet = Path(prima_linie)
        if (not pachet.is_absolute() or pachet.resolve().parent != (s.dosar / "Lucru").resolve()
                or not all((pachet / f).is_file() for f in ("pachet.md", VERDICTE))
                or (pachet / "propunere.json").exists()):
            raise RuntimeError(f"Pregătirea nu a întors un dosar de pachet valid: {prima_linie!r}")
        return pachet

    def pregateste_etapa(self, s, stare):
        if "pachet" not in stare:
            pachet = self.pregateste_verificare(s)
            stare["pachet"] = str(pachet)
            stare["sablon_verdicte"] = obiect((pachet / VERDICTE).read_text(encoding="utf-8"))
        pachet = Path(stare["pachet"])
        sablon = stare.get("sablon_verdicte")
        if not sablon:
            raise ValueError(f"{pachet}: lipsește șablonul verificării în două etape.")
        imagini = imagini_pachet(pachet)
        chei = stare.get("chei_fixate")
        cale_propunere = pachet / "propunere.json"
        if chei is None and (cale_propunere.exists() or cale_propunere.is_symlink()):
            raise ValueError(f"{pachet}: propunerea a devenit vizibilă înainte de fixarea cheilor.")
        verdicte = {i: {**v, "cheia_din_sursa": chei[i]} for i, v in sablon.items()} if chei else sablon
        scrie(pachet / VERDICTE, json.dumps(verdicte, ensure_ascii=False, indent=2) + "\n")
        if chei is not None:
            r = comanda(sys.executable, str(s.dosar / "Sistem/pachet_verificare.py"),
                        "dezvaluie", "--dosar", str(s.dosar), str(pachet), cwd=s.dosar)
            if r.returncode:
                raise RuntimeError(r.stderr.strip() or r.stdout.strip() or "Dezvăluirea a eșuat.")
            doc = obiect(r.stdout)
            grile = doc.get("grile")
            if not isinstance(grile, dict) or grile.keys() != sablon.keys():
                raise ValueError(f"{pachet}: propunerea nu corespunde șablonului.")
            scrie(cale_propunere, json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
        etapa = PROMPT_CHEI if chei is None else PROMPT_COMPARA
        prompt = PROMPT_VERIFICARE + "\n" + etapa + "\nFolosește căile relative la directorul curent.\n"
        if imagini:
            prompt += "Fișierele imaginilor din directorul curent:\n" + "\n".join(f"- {cale}" for cale in imagini) + "\n"
        return pachet, prompt

    def marcaj(self, nr):
        return self.stari / nr / "stare.json"

    def citeste_stare(self, nr):
        f = self.marcaj(nr)
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}

    def salveaza(self, nr, stare):
        scrie(self.marcaj(nr), json.dumps(stare, ensure_ascii=False, indent=2) + "\n")

    def verifica_pauza(self):
        if (self.echipa / "PAUZA").is_file():
            raise RuntimeError("Producția Cognito este în pauză. Vezi Echipa/PAUZA.")

    def adauga(self, numere):
        self.verifica_pauza()
        if tyto_deschis():
            raise RuntimeError("Închide Tyto și Tyto nou înainte de adăugare.")
        plan = {}

        def include(nr, cale):
            if not NUMAR.fullmatch(nr):
                raise ValueError(f"Număr de sarcină nevalid: {nr}")
            if nr in cale:
                raise ValueError("Dependență circulară: " + " → ".join([*cale, nr]))
            if nr in plan or self.citeste_stare(nr).get("faza") == "publicat":
                return
            s = self.sarcina(nr)
            for dep in s.depinde:
                include(dep, [*cale, nr])
            plan[nr] = s

        self.stari.mkdir(mode=0o700, parents=True, exist_ok=True)
        with lacat(self.stari / "coada.lock"):
            self.verifica_pauza()
            for nr in numere:
                include(nr, [])
            if not plan:
                print("Sarcinile au deja rezultat publicat.")
                return
            status = self.porneste_daemon()
            if "default" not in status["groups"]:
                self.pueue("group", "add", "default")
            self.pueue("parallel", "1")
            active = {j["label"]: str(j["id"]) for j in status["tasks"].values()
                      if j.get("label") and "Done" not in j["status"]}
            ids = {}
            for nr, s in plan.items():
                if s.fisier.stem in active:
                    ids[nr] = active[s.fisier.stem]
                    continue
                dupa = [ids[dep] for dep in s.depinde if dep in ids]
                opt = ["--after", *dupa] if dupa else []
                job = shlex.join(["exec", *self.cli, "_ruleaza", nr])
                ids[nr] = self.pueue("add", "--print-task-id", "--label", s.fisier.stem,
                                     "--working-directory", str(self.radacina), *opt, "--", job).strip()
                if not ids[nr].isdigit():
                    raise RuntimeError(f"Pueue nu a întors un ID pentru {s.fisier.stem}: {ids[nr]}")
                print(f"{s.fisier.stem} → Pueue #{ids[nr]}")
            self.pueue("start")
            self.stare()

    def inregistreaza_consum(self, s, incercari, consum_vechi=None):
        randuri = []
        for incercare in incercari:
            if "id" not in incercare:
                continue
            data = datetime.fromtimestamp(incercare["inceput"]).strftime("%Y-%m-%d %H:%M")
            valori = (data, s.fisier.stem, s.lucrator, s.efort, incercare["tokeni"],
                      round(incercare["durata"] / 60, 3),
                      *(incercare.get(camp) for camp in CAMPI_CONSUM),
                      incercare["rezultat"], incercare["id"])
            randuri.append("\t".join("?" if v is None else str(v) for v in valori))
        if consum_vechi:
            randuri.append(consum_vechi)
        if not randuri:
            return
        with lacat(self.stari / "consum.lock"):
            tsv = self.echipa / "Consum.tsv"
            continut = tsv.read_text(encoding="utf-8") if tsv.exists() else ""
            antet, *existente = continut.splitlines() or [COLOANE]
            if antet not in (COLOANE, COLOANE_VECHI):
                raise ValueError(f"Antet necunoscut în {tsv}.")
            latime = len(COLOANE.split("\t"))
            existente = [r + "\t" * (latime - len(r.split("\t"))) for r in existente if r]
            id_uri = {r.split("\t")[-1] for r in existente}
            for rand in randuri:
                campuri = rand.split("\t")
                if len(campuri) == latime:
                    if campuri[-1] in id_uri:
                        continue
                    id_uri.add(campuri[-1])
                else:
                    rand += "\t" * (latime - len(campuri))
                    if rand in existente:
                        continue
                existente.append(rand)
            actualizat = "\n".join([COLOANE, *existente]) + "\n"
            if actualizat != continut:
                scrie(tsv, actualizat)

    def publica(self, s, stare):
        dosar = self.marcaj(s.nr).parent
        continut = stare["rezultat"].rstrip() + "\n"
        rezultate = {"rezultat.md": continut}
        if s.tip == "apis-local":
            raport = json.loads(continut)
            fara_potrivire = sum(not c["potriviri_registru"] for c in raport["candidati"])
            rezultate = {
                "candidati.json": json.dumps(raport, ensure_ascii=False, indent=2) + "\n",
                "rezultat.md": (
                    f"Apis local — {len(raport['pagini'])} pagini în {raport['secunde']} s.\n\n"
                    f"{len(raport['candidati'])} candidați distincți după validarea OCR, "
                    f"dintre care {fara_potrivire} fără potrivire exactă în registru.\n"
                    "Propunerile și respingerile sunt în [candidati.json](candidati.json).\n"
                ),
            }
        for nume, text in rezultate.items():
            cale = dosar / nume
            if not cale.exists():
                scrie(cale, text)
            elif cale.read_text(encoding="utf-8") != text:
                raise RuntimeError(f"Rezultatul existent diferă de marcaj: {cale}")
        incercari = stare["incercari"]
        if incercari and not any("id" in incercare for incercare in incercari) and "consum" not in stare:
            tokeni = tokeni_ccusage(stare["lucrator"], incercari)
            minute = int(sum(x["durata"] for x in incercari) // 60)
            data = datetime.fromtimestamp(stare["terminat"]).strftime("%Y-%m-%d %H:%M")
            stare["consum"] = "\t".join(map(str, (data, s.fisier.stem, stare["lucrator"],
                                                 stare["efort"], tokeni, minute)))
            self.salveaza(s.nr, stare)
        self.inregistreaza_consum(s, incercari, stare.get("consum"))
        stare["faza"] = "publicat"
        stare.pop("rezultat")
        stare.pop("motiv", None)
        stare.pop("reluare", None)
        self.salveaza(s.nr, stare)
        print(f"Rezultat publicat: {dosar / 'rezultat.md'}")
        return 0

    def ruleaza(self, nr):
        self.verifica_pauza()
        s = self.sarcina(nr)
        dosar = self.marcaj(nr).parent
        dosar.mkdir(mode=0o700, parents=True, exist_ok=True)
        with lacat(dosar / "lucru.lock"):
            stare = self.citeste_stare(nr)
            self.inregistreaza_consum(s, stare.get("incercari", ()))
            faza = stare.get("faza")
            if faza == "publicat":
                return 0
            if faza == "produs":
                return self.publica(s, stare)
            if faza == "neconfirmat":
                print("Încercarea anterioară poate avea scrieri. Verifică jurnalul înainte de o nouă rulare.")
                return 1
            if any(self.citeste_stare(dep).get("faza") != "publicat" for dep in s.depinde):
                print("Dependență fără rezultat publicat.")
                return 1
            if stare.get("incercari") and (stare["lucrator"], stare["efort"]) != (s.lucrator, s.efort):
                raise ValueError("Lucrătorul și efortul s-au schimbat după începerea sarcinii.")
            verificare = [s.profil, s.numar, str(s.dosar)] if s.tip == "verificare" else None
            apis_local = [s.text_ocr, s.pagini, str(s.dosar)] if s.tip == "apis-local" else None
            if (stare.get("incercari") or faza == "in_lucru") and stare.get("verificare") != verificare:
                raise ValueError("Tipul sau setările verificării s-au schimbat după pornire.")
            if (stare.get("incercari") or faza == "in_lucru") and stare.get("apis_local") != apis_local:
                raise ValueError("Textul sau paginile Apis local s-au schimbat după pornire.")
            stare.setdefault("incercari", [])
            stare.update(lucrator=s.lucrator, efort=s.efort)
            if verificare:
                stare["verificare"] = verificare
            elif apis_local:
                stare["apis_local"] = apis_local
                prompt = ""
            else:
                prompt = (self.coada / "_comun.md").read_text(encoding="utf-8") + "\n\n"
                prompt += s.fisier.read_text(encoding="utf-8")
            while True:
                cod = None
                if stare.get("faza") != "in_lucru":
                    if not shutil.which(s.lucrator):
                        stare.update(faza="cli_lipsa", motiv=f"CLI lipsă: {s.lucrator}")
                        self.salveaza(nr, stare)
                        print(stare["motiv"])
                        return 127
                    while (ramas := stare.get("reluare", 0) - time.time()) > 0:
                        self.verifica_pauza()
                        time.sleep(min(60, ramas))
                    self.verifica_pauza()
                    if tyto_deschis():
                        stare.update(faza="tyto_deschis", motiv="Tyto este deschis.")
                        self.salveaza(nr, stare)
                        print(stare["motiv"])
                        return 75
                    if not s.dosar.is_dir():
                        raise ValueError(f"Dosarul sarcinii lipsește: {s.dosar}")
                    dosar_cli = s.dosar
                    if verificare:
                        try:
                            dosar_cli, prompt = self.pregateste_etapa(s, stare)
                        except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as e:
                            stare.update(faza="neconfirmat", motiv=f"Pregătirea verificării a eșuat: {e}")
                            self.salveaza(nr, stare)
                            print(stare["motiv"])
                            return 1
                    with lacat(self.echipa / "modele.lock"):
                        self.verifica_pauza()
                        stare.update(faza="in_lucru", inceput=time.time(), log=f"{uuid4().hex}.log")
                        self.salveaza(nr, stare)
                        with (dosar / stare["log"]).open("x") as log:
                            try:
                                r = subprocess.run(s.cli(prompt, None if verificare else stare.get("sesiune")),
                                                   cwd=dosar_cli, stdin=subprocess.DEVNULL,
                                                   stdout=log, stderr=subprocess.STDOUT)
                                cod = r.returncode
                            except OSError as e:
                                print(f"Pornirea CLI a eșuat: {e}", file=log, flush=True)
                            os.fsync(log.fileno())
                log = dosar / stare["log"]
                citit = citeste_log(log, s.lucrator)
                sfarsit = log.stat().st_mtime if log.exists() else time.time()
                motiv = citit.get("diagnostic") or f"Fără rezultat terminal (cod CLI: {cod})."
                sesiune = citit["sesiune"] or (None if verificare else stare.get("sesiune"))
                if verificare:
                    rezultat, motiv = self.rezultat_etapa(stare, citit, cod, motiv)
                else:
                    rezultat = "produs" if citit["rezultat"] else "limita" if citit["limita"] else "neconfirmat"
                incercare = {"id": log.stem, "inceput": stare["inceput"], "sesiune": sesiune,
                             "durata": max(0, sfarsit - stare["inceput"]), "rezultat": rezultat,
                             **{k: citit[k] for k in ("tokeni", *CAMPI_CONSUM)}}
                if rezultat in ("reluare_verificare", "neconfirmat"):
                    incercare["motiv"] = motiv
                stare["incercari"].append(incercare)
                stare.update(faza=rezultat)
                if rezultat == "produs":
                    stare.update(rezultat=citit["rezultat"], terminat=sfarsit)
                elif rezultat == "limita":
                    reluare = reluare_la(citit["limita"], sfarsit)
                    stare.update(reluare=reluare, sesiune=sesiune)
                elif rezultat == "reluare_verificare":
                    stare.update(reluare_verificare=True, motiv=motiv)
                elif rezultat == "neconfirmat":
                    stare["motiv"] = motiv
                self.salveaza(nr, stare)
                self.inregistreaza_consum(s, [incercare])
                if rezultat == "produs":
                    return self.publica(s, stare)
                if rezultat == "limita":
                    print(f"Limită la {s.fisier.stem}. Reiau la {datetime.fromtimestamp(reluare):%d.%m %H:%M}.",
                          flush=True)
                    self.stare()
                elif rezultat == "reluare_verificare":
                    print(f"{motiv} Reiau o singură dată. Vezi {log}", flush=True)
                elif rezultat == "neconfirmat":
                    print(f"{motiv} Vezi {log}")
                    return 1

    def rezultat_etapa(self, stare, citit, cod, motiv):
        sablon = stare.get("sablon_verdicte")
        if not sablon:
            return "neconfirmat", "Verificarea a pornit înainte de introducerea celor două etape."
        raspuns = citit["rezultat"]
        raspuns = raspuns.strip() if isinstance(raspuns, str) else ""
        if citit["citire_esuata"]:
            motiv = "Gemini a raportat o citire eșuată."
        elif citit["limita"]:
            return "limita", ""
        elif not raspuns and (citit.get("succes") or cod == 0):
            motiv = "Gemini a dat un răspuns gol."
        elif not citit.get("succes"):
            return "neconfirmat", motiv
        else:
            pachet = Path(stare["pachet"])
            fixe = stare.get("chei_fixate")
            try:
                if fixe is None and (pachet / "propunere.json").exists():
                    raise ValueError("propunerea a devenit vizibilă în etapa de rezolvare din sursă.")
                verdicte = citeste_verdicte(pachet, sablon, fixe)
            except (OSError, ValueError, KeyError) as e:
                return "neconfirmat", f"Verdictele Gemini nu pot fi confirmate: {e}"
            if fixe is None:
                stare["chei_fixate"] = {i: v["cheia_din_sursa"] for i, v in verdicte.items()}
                return "chei_fixate", ""
            citit["rezultat"] = f"{raspuns}\n\nVerdicte pentru controlul lui Octopus — `{pachet / VERDICTE}`"
            return "produs", ""
        return ("neconfirmat" if stare.get("reluare_verificare") else "reluare_verificare"), motiv

    def stare(self):
        with lacat(self.stari / "stare.lock"):
            cale = self.echipa / "Stare.md"
            scrie(cale, self.rezumat())
        return cale

    def rezumat_predari(self):
        etichete = {"blocat": "blocată", "revizie_contestata": "contestată",
                    "gata_de_decizie": "gata pentru decizia lui Andrei", "in_lucru": "în lucru",
                    "asteapta_verificari": "așteaptă verdicte", "asteapta": "în așteptare",
                    "la_andrei": "ajunsă la Andrei",
                    "depasita": "depășită"}
        try:
            rezultat = comanda(sys.executable, "-B", str(SCRIPT.with_name("predare.py")),
                               "--dosar", str(self.radacina), "lista", check=True)
            predari = json.loads(rezultat.stdout)
            ordine = sorted(predari, key=lambda x: list(etichete).index(x["stare"]))
            randuri = []
            for fisa in ordine[:3]:
                stare = etichete[fisa["stare"]]
                subiect = " ".join(fisa["subiect"].split())
                la = f" · la {fisa['la']}" if fisa["la"] and fisa["la"] != "andrei" and fisa["stare"] != "depasita" else ""
                legatura = fisa.get("legatura")
                sarcina = (f" · sarcina {legatura['sarcina']}, revizia {legatura['revizie_material']}"
                           if legatura else "")
                progres = (f" · {fisa['verificari_primite']}/{fisa['verificari_necesare']}"
                           if "verificari_primite" in fisa else "")
                randuri.append(f"  - `{fisa['id']}` {subiect}{sarcina}{progres} · {stare}{la}.")
        except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
            return [f"- Predări ({ora_sursa()}) — situație indisponibilă."]
        if not ordine:
            return [f"- Predări ({ora_sursa()}) — nicio fișă."]
        if len(ordine) > 3:
            randuri.append(f"  - Alte fișe — {len(ordine) - 3}.")
        numar = len(ordine)
        substantiv = "fișă" if numar == 1 else "fișe"
        return [f"- Predări ({ora_sursa()}) — {numar} {substantiv}.", *randuri]

    def rezumat(self):
        acum = datetime.now()
        randuri = ["# Stare Cognito", "", f"Actualizată la {acum:%d.%m.%Y %H:%M}.", ""]
        if (self.echipa / "PAUZA").is_file():
            randuri += ["**Producția Cognito este în pauză.** Vezi `Echipa/PAUZA`.", ""]
        try:
            r = comanda(sys.executable, str(self.radacina / "Sistem/registru.py"),
                        "--dosar", str(self.radacina), "rezumat", check=True)
            ora_sqlite = ora_sursa()
            reg = json.loads(r.stdout)
            g, c = reg["grile"], reg["cerinte"]
            randuri += [f"- Grile (SQLite, {ora_sqlite}) — {g['verificat']} verificate, {g['nesigur']} nesigure.",
                        f"- Cerințe — {c['acoperite']}/{c['total']} cu itemi verificați, "
                        f"{c['testate']} testate, {c['confirmate']} confirmate."]
        except (subprocess.SubprocessError, ValueError, OSError, KeyError):
            randuri.append(f"- Registru (SQLite, {ora_sursa()}) — rezumat indisponibil.")
        try:
            r = comanda(sys.executable, str(self.radacina / "Sistem/apis.py"),
                        "--dosar", str(self.radacina), "loturi", check=True)
            ora_tyto = ora_sursa()
            materie = ""
            loturi = {}
            for linie in r.stdout.splitlines():
                if not linie.startswith(" "):
                    materie = linie
                    continue
                campuri = linie.strip().split(" — ")
                if len(campuri) >= 2:
                    loturi.setdefault(campuri[1], []).append(f"{materie} #{campuri[0].split()[1]}")
            descriere = [f"{st} ({len(ls)}) " + ", ".join(ls[:4]) + (" și altele" if len(ls) > 4 else "")
                         for st, ls in loturi.items()]
            titlu = f"- Loturi Apis (Tyto, {ora_tyto})"
            randuri.append(titlu if descriere else titlu + " — niciun lot.")
            randuri.extend(f"  - {r}." for r in descriere)
        except (subprocess.SubprocessError, OSError, IndexError):
            randuri.append(f"- Loturi Apis (Tyto, {ora_sursa()}) — indisponibile.")
        randuri += self.rezumat_predari()
        try:
            try:
                date = json.loads(self.pueue("status", "--json"))
                ora_pueue = ora_sursa()
            except (RuntimeError, subprocess.SubprocessError, OSError):
                instantaneu = self.stari / "pueue" / "state.json"
                date = json.loads(instantaneu.read_text(encoding="utf-8"))
                moment = datetime.fromtimestamp(instantaneu.stat().st_mtime).astimezone()
                ora_pueue = f"stare salvată la {moment:%d.%m.%Y %H:%M:%S %z}"
            grup = date["groups"].get("default", {})
            joburi = sorted(date["tasks"].values(), key=lambda j: j["id"])
            coada = {}
            for j in joburi:
                nume = j.get("label")
                if not nume:
                    continue
                status = j["status"]
                faza = next(iter(status)) if isinstance(status, dict) else status
                if faza == "Done":
                    rezultat = status["Done"]["result"]
                    faza = str(rezultat)
                s = self.citeste_stare(nume.split("-", 1)[0])
                if s.get("faza") == "limita" and faza in ("Running", "Paused"):
                    faza = "limită, reia la " + datetime.fromtimestamp(s["reluare"]).strftime("%d.%m %H:%M")
                elif s.get("faza") in ("neconfirmat", "tyto_deschis", "cli_lipsa") and "Done" in status:
                    faza = s["motiv"]
                coada[nume] = (j["id"], faza)
            randuri += ["", f"## Coada Pueue ({grup.get('status', 'indisponibilă')}, {ora_pueue})", ""]
            ordine = sorted(coada.items(), key=lambda x: (x[1][1] == "Success", -x[1][0]))
            randuri += [f"- #{id_} {nume} — {faza}" for nume, (id_, faza) in ordine[:8]]
            if len(ordine) > 8:
                randuri.append(f"- Alte sarcini afișate în Pueue — {len(ordine) - 8}.")
            if not ordine:
                randuri.append("- Coada este goală.")
        except (RuntimeError, subprocess.SubprocessError, OSError, ValueError, KeyError) as e:
            motiv = "- Daemon indisponibil."
            if "Operation not permitted" in str(e) or isinstance(e, PermissionError):
                motiv = "- Acces refuzat la socketul Pueue."
            randuri += ["", f"## Coada Pueue ({ora_sursa()})", "", motiv]
        tsv = self.echipa / "Consum.tsv"
        tokeni = Counter()
        necunoscut = total = 0
        if tsv.exists():
            prag = acum.date() - timedelta(days=6)
            with tsv.open(encoding="utf-8") as f:
                for r in csv.DictReader(f, delimiter="\t"):
                    try:
                        zi = datetime.fromisoformat(r["data"]).date()
                    except (ValueError, TypeError, KeyError):
                        continue
                    if prag <= zi <= acum.date():
                        total += 1
                        if (r.get("tokeni") or "").isdigit():
                            tokeni[r["lucrator"]] += int(r["tokeni"])
                        else:
                            necunoscut += 1
        pe_lucrator = ", ".join(f"{n} {v}" for n, v in sorted(tokeni.items()))
        suma = f"{sum(tokeni.values())} tokeni în {total} {'rulare' if total == 1 else 'rulări'}"
        if pe_lucrator:
            suma += f" ({pe_lucrator})"
        if necunoscut:
            suma += f", {necunoscut} fără număr de tokeni"
        return "\n".join([*randuri, "", f"**Consum coadă, ultimele 7 zile** — {suma}.", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dosar", type=Path, default=COGNITO)
    parser.add_argument("comanda", choices=("adauga", "stare", "opreste", "_ruleaza", "_stare"),
                        metavar="{adauga,stare,opreste}")
    parser.add_argument("numere", nargs="*")
    a = parser.parse_args()
    d = Dirijor(a.dosar.expanduser().resolve())
    try:
        if a.comanda == "adauga" and a.numere:
            d.adauga(a.numere)
        elif a.comanda == "_ruleaza" and len(a.numere) == 1 and NUMAR.fullmatch(a.numere[0]):
            return d.ruleaza(a.numere[0])
        elif a.comanda in ("stare", "_stare", "opreste") and not a.numere:
            d.stari.mkdir(mode=0o700, parents=True, exist_ok=True)
            if a.comanda == "opreste":
                with lacat(d.stari / "coada.lock"):
                    print(d.pueue("pause").strip())
            cale = d.stare()
            if a.comanda == "stare":
                print(cale.read_text(encoding="utf-8"), end="")
        else:
            parser.error("adauga cere cel puțin un număr de sarcină.")
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as e:
        print(f"Dirijor: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
