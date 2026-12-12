#!/usr/bin/env python3
"""Firele de discuție ale panoului și MCP. Apelurile la agenți rulează în procese separate de coadă."""

import argparse
from contextlib import ExitStack
from datetime import datetime
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import sys
import threading
import time
import unicodedata
from uuid import uuid4


LIMITA_TEXT = 16 * 1024
TIMP_RASPUNS = 180
TIMP_MCP = 48
DOSAR_FIRE = "Echipa/Discutii/"
NUME_FIR = re.compile(r"\d{8}-\d{6}-[a-z0-9-]{1,60}-[0-9a-f]{12}", re.ASCII)
SESIUNE = re.compile(r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}", re.I)


def codex(radacina, sesiune):
    # Profil doar pentru citire. Modul vechi --sandbox read-only ar permite și citirea din afara Cognito.
    # 12.12 (proba lui Andrei): `-c cheie."cale"=…` păstrează ghilimelele în cheie („filesystem path "\"/Users/…\""
    # must be absolute”), deci căile intră ca tabele TOML în valoare, unde cheile cu ghilimele se citesc corect.
    profil = 'permissions.discutie'
    cale = json.dumps(str(radacina), ensure_ascii=False)
    opt = ["--json", "--ignore-user-config", "--ignore-rules", "--skip-git-repo-check",
           "-c", 'approval_policy="never"', "-c", 'default_permissions="discutie"',
           "-c", f'{profil}.filesystem={{":root"="deny",":minimal"="read",{cale}="read"}}',
           "-c", f'{profil}.network.enabled=false',
           "-c", f'projects={{{cale}={{trust_level="untrusted"}}}}',
           "-c", 'shell_environment_policy.inherit="none"', "-c", 'mcp_servers={}',
           "-c", 'web_search="disabled"', "-c", 'features.apps=false', "-c", 'features.hooks=false',
           "-c", 'features.multi_agent=false']
    return ["codex", "exec", *(["resume", *opt, sesiune] if sesiune else opt), "-"]


def claude(_radacina, sesiune):
    unelte = "Read,Glob,Grep"
    return ["claude", "-p", "--output-format", "stream-json", "--verbose", "--restricted", "--safe-mode",
            "--permission-mode", "dontAsk", "--tools", unelte, "--allowedTools", unelte,
            "--strict-mcp-config", "--disable-slash-commands", "--settings", '{"autoMemoryEnabled":false}',
            *(["--resume", sesiune] if sesiune else [])]


AGENTI = {
    "claude": ("Octopus", claude, "Citește mai întâi Protocoale/Octopus_instructiuni.md. "),
    "codex": ("GPT", codex, ""),
}


def acum():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def nume_fir(text):
    ascii_ = unicodedata.normalize("NFKD", text).encode("ascii", errors="ignore").decode().lower()
    cuvinte = "-".join(re.findall(r"[a-z0-9]+", ascii_)[:7])[:60].strip("-")
    return f"{datetime.now():%Y%m%d-%H%M%S}-{cuvinte or 'discutie'}-{uuid4().hex[:12]}"


def citeste_fir(cale):
    # Un antet JSON pe mesaj delimitează textul exact, inclusiv linii care seamănă cu antetul.
    fd = os.open(cale, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "r", encoding="utf-8", newline="") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            raise ValueError("Firul nu este un fișier obișnuit.")
        fir = json.loads(f.readline())
        mesaje = fir["mesaje"] = []
        for linie in f:
            mesaj = json.loads(linie)
            n = mesaj.pop("caractere")
            mesaj["text"] = f.read(n)
            if len(mesaj["text"]) != n or f.read(1) != "\n":
                raise ValueError("Firul conține un mesaj incomplet.")
            mesaje.append(mesaj)
    return fir


def deschide_lacat(cale):
    return os.fdopen(os.open(cale, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600), "r+b")


def rezultat(asteptat, text, stare, **date):
    return {"tip": "raspuns", "autor": asteptat["agent"], "ora": acum(), "pentru": asteptat["pentru"],
            "id": asteptat["id"], "stare": stare, "text": text, "model": None, "tokeni": None, **date}


class Discutii:
    def __init__(self, radacina, timp_raspuns=TIMP_RASPUNS):
        self.radacina = Path(radacina).resolve()
        self.public = self.radacina / DOSAR_FIRE.rstrip("/")
        baza = os.environ.get("COGNITO_DISCUTII_PRIVATE") or Path(os.environ.get("COGNITO_PUNTE") or "~/.cognito") / "discutii"
        cheie = hashlib.sha256(os.fsencode(self.radacina)).hexdigest()[:20]
        self.privat = Path(baza).expanduser().resolve() / cheie
        self.timp_raspuns = timp_raspuns

    def lacat(self):
        if self.privat.resolve().is_relative_to(self.radacina):
            raise ValueError("Spațiul privat al panoului trebuie să fie în afara Cognito.")
        self.privat.mkdir(mode=0o700, parents=True, exist_ok=True)
        st = self.privat.lstat()
        if not stat.S_ISDIR(st.st_mode) or st.st_uid != os.getuid() or st.st_mode & 0o077:
            raise ValueError("Spațiul privat al panoului trebuie să fie accesibil doar proprietarului.")
        from dirijor import lacat
        return lacat(self.privat / "fire.lock")

    def cale(self, nume):
        if not isinstance(nume, str) or not NUME_FIR.fullmatch(nume):
            raise ValueError("Nume de fir nevalid.")
        if self.public.resolve() != self.public:
            raise ValueError("Dosarul firelor trebuie să fie în Cognito, fără legături simbolice.")
        return self.public / (nume + ".txt")

    def incarca(self, nume, andrei=False):
        cale = self.cale(nume)
        try:
            fir = citeste_fir(cale)
        except FileNotFoundError:
            raise ValueError("Firul nu există.") from None
        if andrei and fir["independent"]:
            fir = citeste_fir(self.privat / cale.name)
        return fir

    def scrie(self, fir):
        from dirijor import scrie

        def continut(date):
            antet = {k: v for k, v in date.items() if k != "mesaje"}
            parti = [json.dumps(antet, ensure_ascii=False) + "\n"]
            for mesaj in date["mesaje"]:
                corp = mesaj["text"]
                campuri = {k: v for k, v in mesaj.items() if k != "text"}
                parti.extend((json.dumps({**campuri, "caractere": len(corp)}, ensure_ascii=False), "\n", corp, "\n"))
            return "".join(parti)

        cale = self.cale(fir["fir"])
        self.public.mkdir(exist_ok=True)
        if fir["independent"]:
            scrie(self.privat / cale.name, continut(fir))
            fir = {**fir, "mesaje": [m for m in fir["mesaje"] if not m.get("privat")]}
        public = continut(fir)
        if not cale.exists() or cale.read_bytes() != public.encode("utf-8"):
            scrie(cale, public)

    def verifica_asteptari(self, fir):
        """Un worker întrerupt lasă locul liber. Afișează asta și permite o întrebare nouă."""
        for agent, job in list(fir["asteapta"].items()):
            cale = self.privat / f"{agent}.lock"
            try:
                with cale.open("rb") as f:
                    fcntl.flock(f, fcntl.LOCK_SH | fcntl.LOCK_NB)
            except BlockingIOError:
                with cale.open("rb") as f:
                    if f.read().decode("ascii") == job["id"]:
                        continue
            except FileNotFoundError:
                pass
            del fir["asteapta"][agent]
            fir["mesaje"].append(rezultat(job, "Răspunsul a fost întrerupt. Poți întreba din nou.", "eroare",
                                          privat=fir["independent"]))

    def runda_posibila(self, fir):
        if fir["independent"] or fir["asteapta"]:
            return []
        ultimul = next((m for m in reversed(fir["mesaje"]) if m["tip"] != "raspuns"), None)
        if not ultimul or ultimul["tip"] != "mesaj":
            return []
        raspunsuri = [m for m in fir["mesaje"] if m.get("pentru") == ultimul["id"] and m.get("stare") == "gata"]
        return raspunsuri if len(raspunsuri) >= 2 else []

    def vezi(self, nume=None, andrei=False):
        with self.lacat():
            if nume is None:
                if self.public.resolve() != self.public:
                    raise ValueError("Dosarul firelor trebuie să fie în Cognito, fără legături simbolice.")
                fire = []
                for cale in sorted(self.public.glob("*.txt"), reverse=True):
                    if not NUME_FIR.fullmatch(cale.stem) or not cale.is_file() or cale.is_symlink():
                        continue
                    with cale.open(encoding="utf-8") as f:
                        date = json.loads(f.readline())
                    fire.append({k: date[k] for k in ("fir", "titlu", "ora", "independent")})
                return {"fire": fire, "agenti": {k: v[0] for k, v in AGENTI.items()}}
            fir = self.incarca(nume, andrei)
            self.verifica_asteptari(fir)
            fir["poate_runda"] = bool(self.runda_posibila(fir))
            fir["mesaje"] = [{k: v for k, v in m.items() if k not in ("sesiune", "privat", "epoca")}
                             for m in fir["mesaje"] if andrei or not m.get("privat")]
            return {k: v for k, v in fir.items() if k != "epoca"}

    def arata(self, nume):
        with self.lacat():
            fir = self.incarca(nume, andrei=True)
            self.verifica_asteptari(fir)
            if fir["asteapta"]:
                raise BlockingIOError("Arată răspunsurile după ce termină toți agenții.")
            if fir["independent"]:
                fir.update(independent=False, epoca=None)
                for mesaj in fir["mesaje"]:
                    mesaj.pop("privat", None)
                self.scrie(fir)
                (self.privat / self.cale(nume).name).unlink(missing_ok=True)
            return {"fir": nume}

    def trimite(self, text=None, agenti=None, nume=None, independent=False, autor="Andrei", runda=False):
        if not runda:
            if not isinstance(text, str) or not text.strip():
                raise ValueError("Scrie un mesaj.")
            if len(text.encode("utf-8")) > LIMITA_TEXT:
                raise ValueError("Mesajul are peste 16 KB.")
            if not isinstance(agenti, list) or not agenti or any(not isinstance(a, str) or a not in AGENTI for a in agenti):
                raise ValueError("Alege cel puțin un agent cunoscut.")
            if type(independent) is not bool:
                raise ValueError("Modul independent trebuie bifat sau debifat.")
        with self.lacat(), ExitStack() as lacate:
            if nume is None and not runda:
                fir = {"fir": nume_fir(text), "titlu": " ".join(text.split())[:100], "ora": acum(),
                       "independent": False, "epoca": None, "mesaje": [], "asteapta": {}}
            else:
                fir = self.incarca(nume, andrei=True)
                if fir["independent"] and autor != "Andrei":
                    raise ValueError("Firul este independent. Andrei poate continua din panou.")
                self.verifica_asteptari(fir)
                if fir["asteapta"]:
                    raise BlockingIOError("Așteaptă răspunsurile la mesajul anterior din acest fir.")
            if independent and not fir["independent"]:
                fir.update(independent=True, epoca=uuid4().hex)
            if runda:
                surse = self.runda_posibila(fir)
                if not surse:
                    raise ValueError("Runda cere cel puțin două răspunsuri la ultimul mesaj și un fir deschis.")
                agenti = [m["autor"] for m in surse]
                text = "Citiți-vă unul pe altul. Răspundeți fiecare o singură dată."
            destinatii = {}
            for agent in dict.fromkeys(agenti):
                f = lacate.enter_context(deschide_lacat(self.privat / f"{agent}.lock"))
                try:
                    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    raise BlockingIOError(f"{AGENTI[agent][0]} răspunde deja într-o discuție. Încearcă după aceea.") from None
                destinatii[agent] = f
            id_ = uuid4().hex
            mesaj = {"tip": "runda" if runda else "mesaj", "id": id_, "autor": autor,
                     "ora": acum(), "agenti": list(destinatii), "text": text}
            if runda:
                mesaj["surse"] = [m["id"] for m in surse]
            fir["mesaje"].append(mesaj)
            for agent, f in destinatii.items():
                job = {"agent": agent, "id": uuid4().hex, "pentru": id_}
                f.seek(0)
                f.truncate()
                f.write(job["id"].encode("ascii"))
                f.flush()
                fir["asteapta"][agent] = job
            self.scrie(fir)
            for agent, f in destinatii.items():
                job = fir["asteapta"][agent]
                try:
                    proces = subprocess.Popen([sys.executable, __file__, "--dosar", str(self.radacina),
                                               "--timp", str(self.timp_raspuns), "--lacat", str(f.fileno()),
                                               fir["fir"], agent, job["id"]],
                                              stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                              stderr=subprocess.DEVNULL, start_new_session=True, pass_fds=(f.fileno(),))
                except OSError:
                    fir["mesaje"].append(rezultat(job, "Procesul pentru răspuns nu a putut porni.", "eroare",
                                                  privat=fir["independent"]))
                    del fir["asteapta"][agent]
                else:
                    threading.Thread(target=proces.wait, daemon=True).start()
            self.scrie(fir)
            return {"fir": fir["fir"], "mesaj": id_}

    def intreaba(self, agent, text, fir=None, autor="Asistent (MCP)"):
        termen = time.monotonic() + TIMP_MCP
        cerere = self.trimite(text, [agent], fir, autor=autor)
        while True:
            vedere = self.vezi(cerere["fir"])
            for mesaj in reversed(vedere["mesaje"]):
                if mesaj.get("pentru") == cerere["mesaj"]:
                    return {"fir": cerere["fir"], **mesaj}
            ramas = termen - time.monotonic()
            if ramas <= 0:
                return {"fir": cerere["fir"], "stare": "asteapta", "text": "Încă scrie."}
            time.sleep(min(0.25, ramas))


def pregateste(fir, job):
    agent = job["agent"]
    nume, _, instructiuni = AGENTI[agent]
    inceput = (f"Ești {nume}, într-o discuție de lucru la sistem cu Andrei. " + instructiuni +
               "Urmează AGENTS.md, felul 3, în limitele unei consultări doar pentru citire. "
               "Citește starea existentă din Echipa/Stare.md, fără să rulezi stare sau alte comenzi care o modifică. "
               "Nu schimba niciun fișier și nu porni coada. Andrei citește răspunsul întreg. "
               "Răspunde în română, scurt și pe înțelesul lui. Ce trebuie trecut în plan sau pus în coadă "
               "spune ca propunere în răspuns.\n")
    if fir["independent"]:
        inceput += "Răspunzi independent. Nu căuta răspunsul celuilalt agent.\n"
    istoric = []
    for mesaj in fir["mesaje"]:
        if mesaj["id"] == job["pentru"]:
            curent = mesaj
            break
        if fir["independent"] and mesaj["tip"] == "raspuns" and mesaj["autor"] != agent:
            continue
        istoric.append(mesaj)
    sesiune, ultimul = None, None
    for i, mesaj in reversed(list(enumerate(istoric))):
        if (mesaj["autor"] == agent and mesaj.get("sesiune")
                and (not fir["independent"] or mesaj.get("epoca") == fir["epoca"])):
            sesiune, ultimul = mesaj["sesiune"], i
            break

    def text_mesaje(mesaje):
        return "\n\n".join(f"{AGENTI[m['autor']][0] if m['autor'] in AGENTI else m['autor']} ({m['ora']})\n"
                           + m["text"] for m in mesaje)

    cerere = "\nMesajul de acum\n" + text_mesaje([curent])
    if curent["tip"] == "runda":
        surse = set(curent["surse"])
        ceilalti = [m for m in istoric if m["id"] in surse and m["autor"] != agent]
        cerere += "\n\nRăspunsurile integrale ale celorlalți la ultimul mesaj\n" + text_mesaje(ceilalti)
        istoric = [m for m in istoric if m not in ceilalti]
        return sesiune, inceput + "\nIstoricul firului\n" + text_mesaje(istoric) + "\n" + cerere, inceput + cerere

    def prompt(mesaje):
        context = "\nIstoricul firului\n" + text_mesaje(mesaje) + "\n" if mesaje else ""
        return inceput + context + cerere

    nou = istoric
    if ultimul is not None and istoric[ultimul].get("epoca") == fir["epoca"]:
        nou = istoric[ultimul + 1:]
    return sesiune, prompt(istoric), prompt(nou)


def mediu_agent(radacina):
    mediu = {k: v for k, v in os.environ.items() if not k.startswith("COGNITO_") and k != "CLAUDECODE"}
    for cheie, implicit in (("CODEX_HOME", "~/.codex"), ("CLAUDE_CONFIG_DIR", "~/.claude")):
        cale = Path(mediu.get(cheie) or implicit).expanduser().resolve()
        if cale.is_relative_to(radacina):
            raise ValueError("Sesiunile agenților trebuie păstrate în afara Cognito.")
    return mediu


def model_codex(mediu, sesiune):
    """În fluxul JSONL al Codex modelul poate lipsi. Atunci îl luăm din sesiunea aceleiași ture."""
    if not sesiune or not SESIUNE.fullmatch(sesiune):
        return None
    baza = Path(mediu.get("CODEX_HOME") or "~/.codex").expanduser() / "sessions"
    for cale in baza.glob(f"*/*/*/*-{sesiune}.jsonl"):
        model = None
        try:
            with cale.open(encoding="utf-8", errors="replace") as f:
                for linie in f:
                    if '"turn_context"' not in linie:
                        continue
                    eveniment = json.loads(linie)
                    if eveniment.get("type") == "turn_context":
                        model = eveniment.get("payload", {}).get("model") or model
        except (OSError, ValueError):
            continue
        return model
    return None


def apeleaza_agent(radacina, agent, prompt, sesiune, timp):
    from dirijor import LIMITA, MODEL_VALID, citeste_log

    _, comanda, _ = AGENTI[agent]
    mediu = mediu_agent(radacina)
    proces = subprocess.Popen(comanda(radacina, sesiune), cwd=radacina, env=mediu, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    expirat = False
    try:
        iesire, erori = proces.communicate(prompt.encode("utf-8"), timeout=timp)
    except subprocess.TimeoutExpired:
        expirat = True
        try:
            os.killpg(proces.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        iesire, erori = proces.communicate()
    citit = citeste_log(io.StringIO(iesire.decode("utf-8", errors="replace")), agent)
    erori = erori.decode("utf-8", errors="replace")
    citit["limita"] = citit["limita"] or next((l for l in erori.splitlines() if LIMITA.search(l)), "")
    if not citit["model"] and agent == "codex":
        model = model_codex(mediu, citit["sesiune"] or sesiune)
        if isinstance(model, str) and MODEL_VALID.fullmatch(model):
            citit["model"] = model
    # Un răspuns terminat bine rămâne răspunsul, chiar dacă pe drum a apărut un avertisment de tip 429 (sarcina 149).
    if (not expirat and proces.returncode == 0 and isinstance(citit["rezultat"], str)
            and citit["rezultat"].strip()):
        return "gata", citit["rezultat"], citit
    if citit["limita"]:
        return "cota", citit["limita"], citit
    if expirat:
        return "expirat", "Timpul de răspuns a expirat. Poți întreba din nou.", citit
    return "eroare", citit.get("diagnostic") or erori.strip() or "Agentul s-a oprit fără răspuns.", citit


def raspunde(dis, nume, agent, cerut, lacat_agent):
    from dirijor import Dirijor

    with dis.lacat():
        fir = dis.incarca(nume, andrei=True)
        job = fir["asteapta"].get(agent)
        if not job or job["id"] != cerut:
            return
    sesiune, prompt, prompt_reluare = pregateste(fir, job)
    termen = time.monotonic() + dis.timp_raspuns
    incercari = []
    try:
        for reluare in ([sesiune, None] if sesiune else [None]):
            inceput, tura = time.time(), time.monotonic()
            ramas = termen - tura
            if ramas <= 0:
                stare, text = "expirat", "Timpul de răspuns a expirat. Poți întreba din nou."
                break
            intrebare = prompt_reluare if reluare else prompt
            stare, text, citit = apeleaza_agent(dis.radacina, agent, intrebare, reluare, ramas)
            incercari.append({**citit, "id": uuid4().hex, "inceput": inceput,
                              "durata": time.monotonic() - tura, "rezultat": stare})
            if stare != "eroare":
                break
    except (OSError, ValueError) as e:
        stare, text = "eroare", f"{AGENTI[agent][0]} nu a putut răspunde. {e.strerror if isinstance(e, OSError) else e}"
    consum = incercari[-1] if incercari else {}
    sesiune = (consum.get("sesiune") or reluare) if stare == "gata" else None
    mesaj = rezultat(job, text, stare, model=consum.get("model"), tokeni=consum.get("tokeni"),
                     sesiune=sesiune if isinstance(sesiune, str) and SESIUNE.fullmatch(sesiune) else None,
                     epoca=fir["epoca"], privat=fir["independent"])
    try:
        Dirijor(dis.radacina).inregistreaza_consum_pentru(nume, agent, None, incercari)
    except (OSError, ValueError) as e:
        mesaj["nota"] = f"Consumul nu a putut fi înregistrat. {e}"
    with dis.lacat():
        fir = dis.incarca(nume, andrei=True)
        fir["mesaje"].append(mesaj)
        del fir["asteapta"][agent]
        dis.scrie(fir)
        fcntl.flock(lacat_agent, fcntl.LOCK_UN)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dosar", required=True, type=Path)
    parser.add_argument("--timp", required=True, type=float)
    parser.add_argument("--lacat", required=True, type=int)
    parser.add_argument("fir")
    parser.add_argument("agent", choices=AGENTI)
    parser.add_argument("lucru")
    args = parser.parse_args()
    raspunde(Discutii(args.dosar, args.timp), args.fir, args.agent, args.lucru, args.lacat)
