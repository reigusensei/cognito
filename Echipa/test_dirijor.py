#!/usr/bin/env python3
"""Probe izolate pentru dirijor. Toate scrierile merg în /tmp."""
import csv
from datetime import datetime
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from dirijor import COLOANE_VECHI, Dirijor, SCRIPT, VERDICTE, aplica_corectie, reluare_la

LUCRATOR = r"""
import json, os, sys, time
from pathlib import Path

def emit(**event):
    print(json.dumps(event), flush=True)

mode = os.environ["COGNITO_PROBA"]
calls = Path("apeluri")
worker = Path(sys.argv[0]).name
args = sys.argv[1:]
verificare = "--json-schema" in args or "--output-schema" in args
intrare = sys.stdin.read() if verificare and args[-1] != "Răspunsul" else ""
with calls.open("a") as f:
    f.write(json.dumps(args) + "\n")
limited = mode in ("ora", "fara_ora") and len(calls.read_text().splitlines()) == 1
if mode == "lent":
    # Fereastra de lucru a fiecărui apel, ca probele benzilor să vadă ce a rulat deodată.
    inceput = time.time()
    time.sleep(1.5)
    with open("ferestre", "a") as f:
        f.write(json.dumps([worker, inceput, time.time()]) + "\n")
if not verificare and mode == "esec":
    sys.exit(1)
if not verificare and mode == "esec_scrie":
    Path("Lucru").mkdir(exist_ok=True)
    Path("Lucru/jumatate.md").write_text("scris")
    sys.exit(1)
if not verificare and mode == "scrie_date":
    Path("Sistem/.copii").mkdir(parents=True, exist_ok=True)
    Path("Sistem/.copii/cognito-2026-01-01T00-00-00-000000.db").write_text("starea dinainte")
    Path("Sistem/cognito.db").write_text("stricată")
if verificare:
    apel = len(calls.read_text().splitlines())
    imagini = []
    if worker == "claude":
        schema = json.loads(args[args.index("--json-schema") + 1])
    else:
        optiune = "--json-schema" if worker == "agy" else "--output-schema"
        schema = json.loads(Path(args[args.index(optiune) + 1]).read_text())
    import re
    # API-ul refuză cheile de schemă cu alte caractere (400 la Claude).
    assert all(re.fullmatch(r"[a-zA-Z0-9_.-]{1,64}", k) for k in schema["properties"]), schema["properties"]
    cheie = next(iter(schema["properties"]))
    if worker == "agy":
        assert args[0] == "-p=" and "--mode" in args and args[args.index("--mode") + 1] == "plan"
        assert "write_file(**)" in args[args.index("--settings") + 1]
        assert Path(args[args.index("--json-schema") + 1]).is_file()
        prompt = json.loads(intrare)["message"]["content"]
        sesiune = args[args.index("--conversation") + 1] if "--conversation" in args else None
    elif worker == "claude":
        assert args[args.index("--tools") + 1] == ""
        json.loads(args[args.index("--json-schema") + 1])
        blocuri = json.loads(intrare)["message"]["content"]
        prompt = blocuri[0]["text"]
        imagini = [b for b in blocuri if b["type"] == "image"]
        sesiune = args[args.index("--resume") + 1] if "--resume" in args else None
    else:
        assert "read-only" in " ".join(args)
        sesiune = args[args.index(args[-2])] if "resume" in args else None
        prompt = args[-1] if sesiune else intrare
        imagini = [args[i + 1] for i, x in enumerate(args) if x == "-i"]
    Path(f"prompt-{apel}.txt").write_text(prompt)
    corectie = prompt.startswith("Răspunsul anterior")
    if corectie:
        assert sesiune and "## Pachetul" not in prompt
        faza_chei = Path("etapa").read_text() == "1"
    else:
        assert sesiune is None and "## Pachetul" in prompt
        assert "p069.png" in prompt and Path("p069.png").is_file()
        assert str(Path.cwd().resolve()) not in prompt
        if worker != "agy":
            assert len(imagini) == 1
        faza_chei = "Etapa 1" in prompt
        assert Path("propunere.json").exists() != faza_chei
        assert ("## Propunerea" in prompt) != faza_chei
        Path("etapa").write_text("1" if faza_chei else "2")
    if faza_chei:
        doc = {cheie: {"cheia_din_sursa": "AC"}}
    else:
        assert f'"{cheie}": "AC"' in prompt or corectie
        doc = {cheie: {"verdict": "ok", "motiv": "Probă", "pagina": 69, "variante_corectate": None}}
        if mode == "schimba_cheia":
            doc[cheie]["cheia_din_sursa"] = "AB"
        if mode == "corectura":
            doc[cheie].update(verdict="corectura", variante_corectate=[
                {"litera": "B", "text": "Nou", "corecta": True, "justificare": "Sursa", "pagina": 69}])
    text = json.dumps(doc)
    structurat = doc
    if mode == "json_rau" and apel == 1:
        text, structurat = "nu e JSON", None
    refuz = []
    if (mode == "refuz" and apel == 1) or (mode == "refuz_comparatie" and apel == 2):
        refuz = [{"action": "read_file"}]
    if mode == "gol" or (mode == "gol_comparatie" and not faza_chei):
        text, structurat = "  ", None
    uz = {"input_tokens": 30, "cache_read_tokens": 20, "output_tokens": 10,
          "thinking_tokens": 3, "total_tokens": 40}
    if mode == "partial":
        emit(event="step_update", step_update={"step_index": 1, "state": "DONE", "usage": uz})
        sys.exit(1)
    if worker == "agy":
        emit(event="step_update", step_update={"step_index": 1, "state": "DONE", "usage": uz})
        emit(event="result", result={"conversation_id": "sesiune-agy", "status": "SUCCESS",
                                     "response": text, "structured_output": structurat,
                                     "usage": uz, "denied_actions": refuz})
    elif worker == "claude":
        emit(type="assistant", session_id="sesiune-claude",
             message={"id": f"m{apel}", "usage": {"input_tokens": 30, "output_tokens": 10}})
        emit(type="result", subtype="success", is_error=False, session_id="sesiune-claude", result=text,
             structured_output=structurat, usage={"input_tokens": 30, "output_tokens": 10})
    else:
        emit(type="thread.started", thread_id="sesiune-codex")
        emit(type="item.completed", item={"type": "agent_message", "text": text})
        emit(type="turn.completed", usage={"input_tokens": 30, "output_tokens": 10})
elif worker == "codex":
    emit(type="thread.started", thread_id="sesiune-codex")
    if limited:
        reason = "Usage limit; try again at 23:59" if mode == "ora" else "Usage limit"
        emit(type="turn.failed", error={"message": reason}, usage={"input_tokens": 2, "output_tokens": 0})
        sys.exit(1)
    emit(type="item.completed", item={"type": "agent_message", "text": "Rezultat Codex\nREZULTAT: făcut"})
    emit(type="turn.completed", usage={"input_tokens": 10, "cached_input_tokens": 3,
                                      "output_tokens": 5, "reasoning_output_tokens": 2})
elif worker == "claude":
    emit(type="result", subtype="success", is_error=False, session_id="sesiune-claude",
         result={"nefacut": "Nu am lucrat.\n\n**REZULTAT: nefăcut — fără Bash**", "fara_linie": "Am terminat."}.get(
             mode, "Rezultat Claude\nREZULTAT: făcut"), usage={"input_tokens": 10, "output_tokens": 5,
                                         "cache_read_input_tokens": 2})
else:
    emit(event="result", result={"conversation_id": "sesiune-agy", "status": "SUCCESS",
                                 "response": "Rezultat agy\nREZULTAT: făcut", "usage": {"total_tokens": 13}})
if mode == "oprire":
    Path("rezultat-produs").touch()
    time.sleep(60)
"""


class ProbeDirijor(unittest.TestCase):
    def setUp(self):
        self.dosar = Path(tempfile.mkdtemp(prefix="cognito-dirijor-", dir="/tmp"))
        self.d = Dirijor(self.dosar)
        self.d.coada.mkdir(parents=True)
        self.d.stari.mkdir()
        (self.d.coada / "_comun.md").write_text("Reguli de probă.\n")
        binare = self.dosar / "bin"
        binare.mkdir()
        for worker in ("codex", "claude", "agy"):
            self.executabil(binare / worker, LUCRATOR)
        self.executabil(binare / "pgrep", "raise SystemExit(1)\n")
        self.executabil(binare / "ccusage", """import json, sys
assert '--json' in sys.argv and 'session' in sys.argv
sessions = [{"sessionId": "sesiune-codex", "totalTokens": 42},
            {"sessionId": "alta-sesiune", "totalTokens": 9000}] if sys.argv[1] == "codex" else []
print(json.dumps({"sessions": sessions}))
""")
        env = patch.dict(os.environ, {"PATH": f"{binare}:{os.environ['PATH']}", "COGNITO_PROBA": "succes"})
        env.start()
        self.addCleanup(env.stop)

    def executabil(self, cale, sursa):
        cale.write_text(f"#!{sys.executable}\n" + sursa)
        cale.chmod(0o700)

    def sarcina(self, nr="1", worker="codex", dupa="", extra=""):
        (self.d.coada / f"{nr}-proba.md").write_text(
            f"Lucrător: {worker}\nEfort: high\nDosar: {self.dosar}\nDepinde de: {dupa}\n{extra}\n# Probă\n"
        )

    def apeluri(self):
        return [json.loads(x) for x in (self.dosar / "apeluri").read_text().splitlines()]

    def consum(self):
        return (self.d.echipa / "Consum.tsv").read_text().splitlines()

    def randuri_consum(self):
        return list(csv.DictReader(self.consum(), delimiter="\t"))

    def test_apis_local_publica_candidati_o_singura_data_si_respecta_pauza(self):
        dosar = self.dosar / "Sistem/local"
        dosar.mkdir(parents=True)
        self.executabil(self.dosar / "bin/ollama", "raise SystemExit(99)\n")
        (dosar / "apis_local.py").write_text("""
import json, sys
from pathlib import Path
assert sys.argv[1:5] == ['--text-ocr', 'Texte cu spații', '--pagini', '51-57']
assert Path(sys.argv[-1]).read_text() == 'copie'
with Path('apeluri').open('a') as f:
    f.write(json.dumps(sys.argv[1:]) + '\\n')
print(json.dumps(dict(model='apis-local-v2:latest', pagini=[{'pagina': 51}],
                      secunde=0.25, tokeni_intrare=7, tokeni_iesire=5,
                      candidati=[{'potriviri_registru': []}], respinse=[])))
""", encoding="utf-8")
        registru = dosar.parent / "registru_apis.json"
        registru.write_text("copie", encoding="utf-8")
        (self.d.coada / "8-apis-local.md").write_text(
            "Tip: apis-local\nText OCR: Texte cu spații\nPagini: 51-57\n\n# Probă\n",
            encoding="utf-8",
        )
        pauza = self.d.echipa / "PAUZA"
        pauza.touch()
        with self.assertRaisesRegex(RuntimeError, "pauză"):
            self.d.ruleaza("8")
        pauza.unlink()
        self.assertEqual(self.d.ruleaza("8"), 0)
        self.assertEqual(self.d.ruleaza("8"), 0)
        self.assertEqual("publicat", self.d.citeste_stare("8")["faza"])
        self.assertEqual("12", self.randuri_consum()[0]["tokeni"])
        self.assertEqual(1, len(self.apeluri()))
        self.assertEqual("copie", registru.read_text(encoding="utf-8"))
        rezultat = self.d.marcaj("8").parent / "candidati.json"
        self.assertEqual("apis-local-v2:latest", json.loads(rezultat.read_text())["model"])

    def test_succes_si_consum_pe_incercare(self):
        tsv = self.d.echipa / "Consum.tsv"
        vechi = "2026-01-01 17:00\t0-vechi\tcodex\thigh\t900\t6"
        tsv.write_text(COLOANE_VECHI + "\n" + vechi + "\n")
        for nr, cli, asteptat in (("1", "codex", "15"), ("2", "claude", "17"), ("3", "agy", "13")):
            with self.subTest(cli=cli):
                self.sarcina(nr, cli)
                self.assertEqual(self.d.ruleaza(nr), 0)
                self.assertEqual(self.d.ruleaza(nr), 0)
                self.assertEqual(self.d.citeste_stare(nr)["faza"], "publicat")
                self.assertEqual(self.randuri_consum()[-1]["tokeni"], asteptat)
                self.assertEqual(self.randuri_consum()[-1]["rezultat"], "produs")
        self.assertEqual(self.consum()[1], vechi + "\t" * 8)
        codex = self.randuri_consum()[1]
        self.assertEqual([codex[k] for k in ("intrare_fara_cache", "cache", "iesire", "rationament")],
                         ["7", "3", "3", "2"])
        self.assertEqual(len(self.apeluri()), 3)
        self.assertIn("workspace-write", self.apeluri()[0])
        self.assertIn('approval_policy="never"', self.apeluri()[0])
        self.assertIn("dontAsk", self.apeluri()[1])
        self.assertIn("--sandbox", self.apeluri()[2])

    def proba_limita(self, mod, text_limita):
        self.sarcina()
        os.environ["COGNITO_PROBA"] = mod
        ceas = time.time()
        asteptat = None

        def somn(secunde):
            nonlocal ceas, asteptat
            stare = self.d.citeste_stare("1")
            if asteptat is None:
                prima = self.d.marcaj("1").parent / stare["log"]
                asteptat = reluare_la(text_limita, prima.stat().st_mtime)
                self.assertEqual(stare["reluare"], asteptat)
                self.assertEqual(len(self.apeluri()), 1)
            ceas = min(asteptat, ceas + secunde)
            self.assertLessEqual(secunde, 60)

        with patch("dirijor.time", SimpleNamespace(time=lambda: ceas, sleep=somn)), \
                patch.object(self.d, "stare"):
            self.assertEqual(self.d.ruleaza("1"), 0)
        self.assertIsNotNone(asteptat)
        self.assertEqual(len(self.apeluri()), 2)
        self.assertIn("resume", self.apeluri()[1])
        self.assertIn("sesiune-codex", self.apeluri()[1])
        self.assertEqual([r["rezultat"] for r in self.randuri_consum()], ["limita", "produs"])
        self.assertEqual([r["tokeni"] for r in self.randuri_consum()], ["2", "15"])

    def test_limita_cu_ora(self):
        self.proba_limita("ora", "Try again at 23:59")
        acum = datetime(2026, 12, 10, 23, 50).timestamp()
        self.assertEqual(datetime.fromtimestamp(reluare_la("Try again at 00:17", acum)),
                         datetime(2026, 12, 11, 0, 17))

    def test_limita_fara_ora(self):
        self.proba_limita("fara_ora", "Usage limit")
        self.assertEqual(reluare_la("Usage limit", 100), 1900)

    def test_oprire_dupa_evenimentul_final(self):
        self.sarcina()
        comanda = [sys.executable, str(SCRIPT), "--dosar", str(self.dosar), "_ruleaza", "1"]
        env = {**os.environ, "COGNITO_PROBA": "oprire"}
        proc = subprocess.Popen(comanda, env=env, start_new_session=True)
        try:
            termen = time.monotonic() + 10
            while not (self.dosar / "rezultat-produs").exists():
                self.assertIsNone(proc.poll())
                self.assertLess(time.monotonic(), termen)
                time.sleep(0.01)
            self.assertEqual(self.d.citeste_stare("1")["faza"], "in_lucru")
        finally:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait(timeout=5)
        self.assertEqual(self.d.ruleaza("1"), 0)
        self.assertEqual(len(self.apeluri()), 1)
        self.assertEqual(len(self.consum()), 2)
        f = self.d.marcaj("1").parent / "rezultat.md"
        self.assertEqual(f.read_text(), "Rezultat Codex\nREZULTAT: făcut\n")

        # Și o întrerupere între scrierea TSV și marcajul final poate fi reluată.
        stare = self.d.citeste_stare("1")
        stare.update(faza="produs", rezultat="Rezultat Codex\nREZULTAT: făcut")
        self.d.salveaza("1", stare)
        inainte = f.stat().st_mtime_ns
        self.assertEqual(self.d.ruleaza("1"), 0)
        self.assertEqual(len(self.apeluri()), 1)
        self.assertEqual(len(self.consum()), 2)
        self.assertEqual(f.stat().st_mtime_ns, inainte)

    def test_dependente_pueue_si_tyto(self):
        self.sarcina("1", dupa="2, 3")
        self.sarcina("2", dupa="3")
        self.sarcina("3", extra="Scrie în Sistem: da\n")
        comenzi = []

        def pueue(*args):
            comenzi.append(args)
            return str(len(comenzi)) if args[0] == "add" else ""

        with patch.object(self.d, "porneste_daemon", return_value={"groups": {"default": {}}, "tasks": {}}), \
                patch.object(self.d, "pueue", side_effect=pueue), patch.object(self.d, "stare"):
            self.d.adauga(["1"])
        # Fiecare bandă (și grupul vechi) are câte o sarcină odată; banda de lucru, un grup pe agent.
        for grup in ("default", "date", "lucru-claude", "lucru-codex", "lucru-agy", "lucru-ollama"):
            self.assertIn(("parallel", "1", "--group", grup), comenzi)
        id3, id2, _ = (str(comenzi.index(c) + 1) for c in comenzi if c[0] == "add" and "--label" in c)
        trei, doi, unu = (c for c in comenzi if c[0] == "add" and "--label" in c)
        self.assertNotIn("--after", trei)
        self.assertEqual(trei[trei.index("--group") + 1], "date")                  # 3 scrie în Sistem/
        self.assertEqual(doi[doi.index("--group") + 1], "lucru-codex")
        self.assertEqual(doi[doi.index("--after") + 1:-2], (id3,))
        self.assertEqual(unu[unu.index("--after") + 1:-2], (id2, id3))
        self.assertEqual(comenzi[-1], ("start", "--all"))
        with patch("dirijor.tyto_deschis", return_value=True):
            with self.assertRaisesRegex(RuntimeError, "Tyto"):
                self.d.adauga(["3"])
            self.assertEqual(self.d.ruleaza("3"), 75)
        with patch("dirijor.shutil.which", return_value=None):
            self.assertEqual(self.d.ruleaza("3"), 127)
        self.assertEqual(self.d.citeste_stare("3")["faza"], "cli_lipsa")

    def test_claude_cu_text_liber_are_unelte_fara_intrebari(self):
        self.sarcina("1", "claude")
        self.assertEqual(self.d.ruleaza("1"), 0)
        argv = self.apeluri()[0]
        self.assertEqual(argv[argv.index("--permission-mode") + 1], "dontAsk")
        self.assertEqual(argv[argv.index("--allowedTools") + 1], "Bash,Read,Edit,Write,Glob,Grep")
        self.assertEqual(argv[argv.index("--add-dir") + 1:argv.index("--add-dir") + 3], [str(self.dosar.parent), "/tmp"])
        setari = json.loads(argv[argv.index("--settings") + 1])["sandbox"]
        self.assertEqual((setari["enabled"], setari["allowUnsandboxedCommands"]), (True, False))
        scrieri = setari["filesystem"]["allowWrite"]
        self.assertEqual(scrieri[:3], [str(self.dosar.parent), "/tmp", "/private/tmp"])
        for x in ("~/.tyto-build", "~/.tyto-nou-build"):
            self.assertIn(str(Path(x).expanduser()), scrieri)

    def test_mediul_lucratorului_are_node_si_arhiva_electron(self):
        from dirijor import mediu_lucrator
        acasa = self.dosar / "acasa"
        for nume, timp in (("vechi", 1), ("nou", 2)):
            arhiva = acasa / f"Library/Caches/electron/{nume}/electron-v45.6.2-darwin-arm64.zip"
            arhiva.parent.mkdir(parents=True)
            arhiva.write_bytes(b"zip")
            os.utime(arhiva, (timp, timp))
        with patch.dict(os.environ, {"HOME": str(acasa)}):
            os.environ.pop("TYTO_ELECTRON_ZIP_DIR", None)
            mediu = mediu_lucrator()
        self.assertTrue(mediu["PATH"].startswith(str(Path("~/.local/node/bin").expanduser())))
        self.assertEqual(mediu["TYTO_ELECTRON_ZIP_DIR"], str(acasa / "Library/Caches/electron/nou"))

    def test_nefacut_sau_fara_linie_nu_se_publica_si_opreste_dependentele(self):
        for mod, motiv in (("nefacut", "Lucrătorul raportează: nefăcut — fără Bash."),
                           ("fara_linie", "nu se încheie cu „REZULTAT: făcut”")):
            with self.subTest(mod=mod):
                self.setUp()
                os.environ["COGNITO_PROBA"] = mod
                self.sarcina("1", "claude")
                self.sarcina("2", "claude", dupa="1")
                self.assertEqual(self.d.ruleaza("1"), 1)
                stare = self.d.citeste_stare("1")
                self.assertEqual(stare["faza"], "neconfirmat")
                self.assertIn(motiv, stare["motiv"])
                self.assertTrue(stare["fara_scrieri"])
                self.assertFalse((self.d.marcaj("1").parent / "rezultat.md").exists())
                self.assertEqual(len(list(self.d.marcaj("1").parent.glob("raspuns-*.md"))), 1)
                self.assertIn("`1-proba` a eșuat fără scrieri", "\n".join(self.d.de_decis()))
                self.assertEqual(self.d.ruleaza("2"), 1)
                self.assertEqual(self.d.planifica(automat=False), [])
                self.assertEqual(len(self.apeluri()), 1)

    def test_reia_forteaza_redeschide_o_publicare_fara_rezultat_facut(self):
        self.sarcina("1", "claude")
        dosar = self.d.marcaj("1").parent
        self.d.salveaza("1", {"faza": "publicat", "lucrator": "claude", "efort": "high", "log": "vechi.log",
                              "terminat": 1, "incercari": [{"id": "vechi", "sesiune": "s"}]})
        (dosar / "rezultat.md").write_text("I didn't do task 39.\n")
        with self.assertRaisesRegex(ValueError, "publicat"):
            self.d.reia("1")
        with patch.object(self.d, "adauga") as adauga:
            self.d.reia("1", forteaza=True)
        adauga.assert_called_once_with(["1"])
        stare = self.d.citeste_stare("1")
        self.assertNotIn("faza", stare)
        self.assertNotIn("sesiune", stare)
        self.assertEqual(stare["incercari_anterioare"], [{"id": "vechi", "sesiune": "s"}])
        self.assertEqual((dosar / "rezultat-vechi.md").read_text(), "I didn't do task 39.\n")
        self.assertEqual(self.d.ruleaza("1"), 0)
        self.assertEqual(self.d.citeste_stare("1")["faza"], "publicat")
        # O publicare cu „REZULTAT: făcut” nu se redeschide.
        with self.assertRaisesRegex(ValueError, "publicat"):
            self.d.reia("1", forteaza=True)

    def test_tyto_deschis_nu_se_gaseste_pe_sine(self):
        from dirijor import tyto_deschis
        import dirijor
        # Rezultatul din 11.12 (sarcina 40): un pgrep paralel, nu aplicația.
        self.executabil(self.dosar / "bin/pgrep", """import sys
with open(%r, "a") as f:
    f.write(" ".join(sys.argv[1:]) + "\\n")
print("71233 pgrep -l -f Tyto nou")
""" % str(self.dosar / "pgrep.txt"))
        self.assertFalse(tyto_deschis())
        self.assertEqual((self.dosar / "pgrep.txt").read_text().splitlines(), ["-l -x Tyto", "-l -x Tyto nou"])
        # Cu pgrep-ul real: un proces numit exact „Tyto nou” e găsit, cât timp rulează.
        aplicatie = self.dosar / "Tyto nou"
        aplicatie.symlink_to("/bin/sleep")        # o copie a binarului de sistem nu pornește
        with patch.dict(os.environ, {"PATH": os.environ["PATH"].split(":", 1)[1]}):
            proc = subprocess.Popen([str(aplicatie), "30"])
            time.sleep(0.3)
            try:
                self.assertTrue(tyto_deschis())
                self.assertIn("pgrep -x Tyto nou: cod 0", dirijor.TYTO_DETALIU)
            finally:
                proc.kill()
                proc.wait()
            self.assertFalse(tyto_deschis())

    def test_tyto_deschis_opreste_doar_scrierile_in_sistem(self):
        self.sarcina("1", "claude")
        self.sarcina("2", "claude", extra="Scrie în Sistem: da\n")
        with patch("dirijor.tyto_deschis", return_value=True):
            self.assertEqual(self.d.ruleaza("1"), 0)
            self.assertEqual(self.d.ruleaza("2"), 75)
            self.assertEqual(self.d.citeste_stare("2")["faza"], "tyto_deschis")
            (self.d.stari / "automat").touch()
            with patch.object(self.d, "adauga") as adauga:
                self.assertEqual(self.d.planifica(), [])
                adauga.assert_not_called()
            self.sarcina("3", "claude")
            with patch.object(self.d, "adauga") as adauga:
                self.assertEqual(self.d.planifica(), ["3"])
            with self.assertRaisesRegex(RuntimeError, "sarcinile 2 scriu"):
                self.d.adauga(["2"])
        (self.d.coada / "4-proba.md").write_text("Scrie în Sistem: poate\n\n# Probă\n")
        with self.assertRaises(ValueError):
            self.d.sarcina("4")

    def test_stare(self):
        sistem = self.dosar / "Sistem"
        sistem.mkdir()
        registru = json.dumps({"grile": {"verificat": 3, "nesigur": 5},
                               "cerinte": {"acoperite": 2, "total": 4, "testate": 1, "confirmate": 0}})
        (sistem / "registru.py").write_text(f"print({registru!r})\n")
        shutil.copy(SCRIPT.parent.parent / "Sistem/apis.py", sistem)
        (self.dosar / "Harta").mkdir()
        (self.dosar / "Harta/Harta_cunoasterii.md").touch()
        loturi = {f"Genetică#{nr}": {"nr": nr, "materie": "Genetică", "data": "2026-12-10"} for nr in range(1, 5)}
        (sistem / "registru_apis.json").write_text(json.dumps(
            {"loturi": loturi, "elemente": [{"lot": i} for i in loturi]}))
        (sistem / "lexic.json").write_text(json.dumps({
            "tyto_app": {"stari_loturi": {"Genetică#1": "activ", "Genetică#2": "pauza", "Genetică#4": "activ"}}
        }))
        self.sarcina()
        self.assertEqual(self.d.ruleaza("1"), 0)
        date = {"groups": {"default": {"status": "Running"}}, "tasks": {
            "1": {"id": 1, "label": "1-proba", "status": {"Done": {"result": "Success"}}},
            **{str(i): {"id": i, "label": f"{i}-proba", "status": {"Queued": {}}} for i in range(2, 20)},
        }}
        with patch.object(self.d, "pueue", return_value=json.dumps(date)):
            pagina = self.d.stare().read_text()
        for fragment in ("3 verificate, 5 nesigure", "2/4 cu itemi verificați",
                         "în pauză (1) Genetică #2", "deschis (2) Genetică #1, Genetică #4",
                         "în așteptare (1) Genetică #3", "19-proba — Queued",
                         "alte sarcini", "15 tokeni în 1 rulare"):
            self.assertIn(fragment.lower(), pagina.lower())
        for sursa in ("SQLite", "Tyto", "Coada Pueue"):
            self.assertRegex(pagina, rf"{sursa}[^\n]*\d{{2}}:\d{{2}}:\d{{2}}")
        self.assertLessEqual(len(pagina.splitlines()), 25)

    def test_stare_afiseaza_predarile_din_propriile_fise(self):
        dosar = self.d.echipa / "Predari"
        dosar.mkdir()
        fisa = {"id": "123456abcdef", "subiect": "Revizia pilot",
                "traseu": ["gemini", "andrei"], "evenimente": [{"stare": "blocat"}]}
        cale = dosar / "123456abcdef.json"
        initial = json.dumps(fisa)
        cale.write_text(initial, encoding="utf-8")
        (self.d.echipa / "PAUZA").touch()
        with patch.object(self.d, "pueue", return_value='{"groups": {}, "tasks": {}}'):
            pagina = self.d.stare().read_text(encoding="utf-8")
        self.assertIn("Producția Cognito este în pauză", pagina)
        self.assertIn("`123456abcdef` Revizia pilot · blocată · la gemini.", pagina)
        self.assertIn("Coada Pueue", pagina)
        self.assertEqual(initial, cale.read_text(encoding="utf-8"))

    def pachet_verificare(self, mod, *, imagine=True, worker="agy", cheie="AC", semnale=(), aplica="OK", id_="id",
                          antet=""):
        os.environ["COGNITO_PROBA"] = mod
        self.sarcina(worker=worker)
        sarcina = self.d.coada / "1-proba.md"
        sarcina.write_text("Tip: verificare\nProfil: proba\n" + antet + sarcina.read_text())
        pachet = self.dosar / "Lucru/pachet"
        pachet.mkdir(parents=True)
        (pachet / "pachet.md").write_text(f"Grila {id_}.\n\n![Scanul paginii 69](p069.png)\n")
        if imagine:
            (pachet / "p069.png").write_bytes(b"\x89PNG proba")
        (pachet / VERDICTE).write_text(json.dumps({id_: {"amprenta": "123", "cheia_din_sursa": None,
                                                          "verdict": None, "motiv": None, "pagina": None}}))
        sistem = self.dosar / "Sistem"
        sistem.mkdir()
        propunere = {"grile": {id_: {"cheie": cheie, "semnale": list(semnale)}}, "semnale_mecanice": []}
        (sistem / "pachet_verificare.py").write_text(f"""import json, sys
from pathlib import Path
pachet = Path({str(pachet)!r})
if sys.argv[1] == "pregateste":
    assert "--fara-propunere" in sys.argv
    verificator = next(a for a in sys.argv if a.startswith("--verificator="))
    if {mod!r} == "acelasi_furnizor":
        sys.exit("EROARE: verificatorul are același furnizor ca producătorul: id (GPT)")
    print(pachet)
elif sys.argv[1] == "dezvaluie":
    verdicte = json.loads((pachet / {VERDICTE!r}).read_text())
    assert verdicte[{id_!r}]["cheia_din_sursa"] == "AC"
    stare = json.loads(Path("Echipa/Coada/stare/1/stare.json").read_text())
    assert stare["chei_fixate"] == {{{id_!r}: "AC"}}
    print(json.dumps({propunere!r}))
else:
    lot = json.loads(Path(sys.argv[sys.argv.index("--dosar") + 2]).read_text())
    with (pachet / "aplicat").open("a") as f:
        f.write(json.dumps([sys.argv[1:], lot]) + "\\n")
    for i in lot:
        print("OK " + i + ": verificare ok" if {aplica!r} == "OK" else "REFUZAT " + i + ": registrul refuză grila")
""")
        return pachet

    def aplicari(self, pachet):
        cale = pachet / "aplicat"
        return [json.loads(x) for x in cale.read_text().splitlines()] if cale.exists() else []

    def rezultat(self):
        return (self.d.marcaj("1").parent / "rezultat.md").read_text()

    def test_verificare_un_apel_pe_etapa_si_promovare_automata(self):
        for worker, model in (("agy", "Gemini Neon"), ("claude", "Claude Opus"), ("codex", "GPT (Codex)")):
            with self.subTest(worker=worker):
                if worker != "agy":
                    self.setUp()
                pachet = self.pachet_verificare("succes", worker=worker)
                self.assertEqual(self.d.ruleaza("1"), 0)
                self.assertEqual(self.d.citeste_stare("1")["faza"], "publicat")
                self.assertEqual(len((pachet / "apeluri").read_text().splitlines()), 2)
                verdicte = json.loads((pachet / VERDICTE).read_text())
                self.assertEqual(verdicte["id"], {"amprenta": "123", "cheia_din_sursa": "AC", "verdict": "ok",
                                                  "motiv": "Probă", "pagina": 69})
                (argv, lot), = self.aplicari(pachet)
                self.assertIn(f"--de={model}", argv)
                self.assertEqual(lot, {"id": verdicte["id"]})
                self.assertIn("1 promovate automat, 0 de arbitrat", self.rezultat())
                randuri = self.randuri_consum()
                self.assertEqual([r["rezultat"] for r in randuri], ["chei_fixate", "produs"])
                self.assertEqual([r["apeluri"] for r in randuri], ["1", "1"])
                self.assertEqual(randuri[0]["tokeni_pe_apel"], randuri[0]["tokeni"])

    def test_semnalul_ocr_nu_opreste_promovarea_dar_intra_la_sondat(self):
        self.pachet_verificare(mod="succes", semnale=["p, p. 69 · OCR · semnalare OCR"])
        self.assertEqual(self.d.ruleaza("1"), 0)
        self.assertIn("1 promovate automat, 0 de arbitrat", self.rezultat())
        self.assertIn("## De sondat pe scan (promovate cu semnal OCR)\n\n- `id`", self.rezultat())

    def test_cheie_diferita_semnal_sau_corectura_raman_de_arbitrat(self):
        cazuri = ((dict(mod="succes", cheie="AB"), "cheia oarbă AC ≠ cheia propunerii AB"),
                  (dict(mod="succes", semnale=["id · format · lipsește pas_decisiv"]), "semnale: id · format"),
                  (dict(mod="corectura"), "verdict corectura: Probă"),
                  (dict(mod="succes", semnale=["id, B, p. 69 · justificare · potrivire slabă", "fără categorie"]),
                   "semnale: fără categorie"),
                  (dict(mod="succes", aplica="REFUZAT"), "aplicarea a refuzat: registrul refuză grila"))
        for i, (opt, motiv) in enumerate(cazuri):
            with self.subTest(motiv=motiv):
                if i:
                    self.setUp()
                pachet = self.pachet_verificare(**opt)
                self.assertEqual(self.d.ruleaza("1"), 0)
                self.assertIn("0 promovate automat, 1 de arbitrat", self.rezultat())
                self.assertIn(f"- `id` — {motiv}", self.rezultat())
                self.assertEqual(len(self.aplicari(pachet)), 1 if "aplica" in opt else 0)

    def test_promovarea_asteapta_tyto_inchis(self):
        pachet = self.pachet_verificare("succes")
        with patch("dirijor.tyto_deschis", return_value=True):
            self.assertEqual(self.d.ruleaza("1"), 75)
        self.assertEqual(self.d.citeste_stare("1")["faza"], "produs")
        self.assertEqual(self.aplicari(pachet), [])
        self.assertEqual(self.d.ruleaza("1"), 0)
        self.assertEqual(len(self.aplicari(pachet)), 1)
        self.assertEqual(len((pachet / "apeluri").read_text().splitlines()), 2)

    def test_promovarea_pornita_nu_se_repeta(self):
        pachet = self.pachet_verificare("succes")
        with patch.object(self.d, "promoveaza", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                self.d.ruleaza("1")
        self.assertEqual(self.d.citeste_stare("1")["faza"], "produs")
        self.assertEqual(self.d.ruleaza("1"), 0)
        self.assertEqual(self.aplicari(pachet), [])
        self.assertIn("nu s-a confirmat", self.rezultat())

    def test_acelasi_furnizor_refuza_sarcina(self):
        pachet = self.pachet_verificare("acelasi_furnizor")
        self.assertEqual(self.d.ruleaza("1"), 1)
        self.assertIn("același furnizor", self.d.citeste_stare("1")["motiv"])
        self.assertFalse((pachet / "apeluri").exists())

    def test_verificatorul_si_furnizorii(self):
        sys.path.insert(0, str(SCRIPT.parent.parent / "Sistem"))
        import pachet_verificare as pv
        for nume, furnizor in (("GPT", "openai"), ("Claude", "anthropic"), ("Gemini Neon", "google"),
                               ("GPT (Codex)", "openai"), ("Claude Opus", "anthropic"), ("Altul", None)):
            self.assertEqual(pv.furnizor(nume), furnizor)
        for producator, verificator in (("GPT", "GPT (Codex)"), ("Claude", "Claude Opus"), ("Necunoscut", "Gemini Neon")):
            with self.assertRaises(pv.registru.Eroare):
                pv.refuza_acelasi_furnizor({"generat_de": producator}, verificator)
        pv.refuza_acelasi_furnizor({"generat_de": "GPT"}, "Gemini Neon")
        sarcina = self.d.coada / "1-proba.md"
        for worker in ("agy", "claude", "codex"):
            sarcina.write_text(f"Tip: verificare\nProfil: p\nLucrător: {worker}\n\n# Probă\n")
            self.assertEqual(self.d.sarcina("1").lucrator, worker)
        sarcina.write_text("Tip: verificare\nProfil: p\nLucrător: ollama\n\n# Probă\n")
        with self.assertRaises(ValueError):
            self.d.sarcina("1")

    def test_json_nevalid_retrimis_o_data_doar_cu_erorile(self):
        pachet = self.pachet_verificare("json_rau")
        self.assertEqual(self.d.ruleaza("1"), 0)
        apeluri = [json.loads(x) for x in (pachet / "apeluri").read_text().splitlines()]
        self.assertEqual(len(apeluri), 3)
        self.assertEqual(apeluri[1][apeluri[1].index("--conversation") + 1], "sesiune-agy")
        corectie = (pachet / "prompt-2.txt").read_text()
        self.assertIn("nu este JSON valid", corectie)
        self.assertLess(len(corectie), 300)
        self.assertEqual([r["rezultat"] for r in self.randuri_consum()],
                         ["reluare_verificare", "chei_fixate", "produs"])

    def proba_refuz(self, mod, rezultate):
        pachet = self.pachet_verificare(mod)
        self.assertEqual(self.d.ruleaza("1"), 0)
        self.assertEqual(self.d.citeste_stare("1")["faza"], "publicat")
        self.assertEqual(len((pachet / "apeluri").read_text().splitlines()), 3)
        self.assertEqual([r["rezultat"] for r in self.randuri_consum()], rezultate)
        self.assertEqual(self.randuri_consum()[0]["iesire"], "7")
        self.assertEqual(self.randuri_consum()[0]["tokeni"], "60")

    def test_reia_refuzul_in_etapa_cheilor(self):
        self.proba_refuz("refuz", ["reluare_verificare", "chei_fixate", "produs"])

    def test_reia_refuzul_in_etapa_comparatiei(self):
        self.proba_refuz("refuz_comparatie", ["chei_fixate", "reluare_verificare", "produs"])

    def test_raspuns_gol_de_doua_ori(self):
        pachet = self.pachet_verificare("gol")
        self.assertEqual(self.d.ruleaza("1"), 1)
        self.assertEqual(self.d.ruleaza("1"), 1)
        self.assertEqual(len((pachet / "apeluri").read_text().splitlines()), 2)
        self.assertEqual(self.d.citeste_stare("1")["faza"], "neconfirmat")
        self.assertEqual([r["rezultat"] for r in self.randuri_consum()], ["reluare_verificare", "neconfirmat"])
        self.assertFalse((pachet / "propunere.json").exists())

    def test_cmp_nu_poate_schimba_cheia(self):
        pachet = self.pachet_verificare("schimba_cheia")
        self.assertEqual(self.d.ruleaza("1"), 1)
        stare = self.d.citeste_stare("1")
        self.assertIn("câmpuri nepermise", stare["motiv"])
        self.assertEqual(stare["chei_fixate"], {"id": "AC"})
        self.assertEqual(self.aplicari(pachet), [])

    def test_imagine_lipsa_opreste_inainte_de_cli(self):
        pachet = self.pachet_verificare("succes", imagine=False)
        self.assertEqual(self.d.ruleaza("1"), 1)
        self.assertIn("p069.png", self.d.citeste_stare("1")["motiv"])
        self.assertFalse((pachet / "apeluri").exists())

    def test_consum_partial_fara_eveniment_terminal(self):
        self.pachet_verificare("partial")
        self.assertEqual(self.d.ruleaza("1"), 1)
        rand, = self.randuri_consum()
        self.assertEqual((rand["rezultat"], rand["cache"], rand["rationament"]), ("neconfirmat", "20", "3"))

    # --- Sarcina 30 ---------------------------------------------------------------------------
    def test_id_cu_doua_puncte_are_cheie_sigura_in_schema(self):
        id_ = "pascanu2005:c3:g011"
        pachet = self.pachet_verificare("succes", worker="claude", id_=id_)
        self.assertEqual(self.d.ruleaza("1"), 0)
        self.assertEqual(self.d.citeste_stare("1")["faza"], "publicat")
        verdicte = json.loads((pachet / VERDICTE).read_text())
        self.assertEqual(list(verdicte), [id_])
        self.assertEqual(verdicte[id_]["verdict"], "ok")
        self.assertEqual(self.d.citeste_stare("1")["chei_fixate"], {id_: "AC"})
        self.assertIn("g1 = pascanu2005:c3:g011", (pachet / "prompt-1.txt").read_text())
        (_, lot), = self.aplicari(pachet)
        self.assertEqual(list(lot), [id_])

    def test_chei_schema(self):
        from dirijor import chei_schema
        self.assertEqual(chei_schema(["a:1", "g1", "b-2", "c:3"]), {"a:1": "g2", "g1": "g1", "b-2": "b-2", "c:3": "g3"})

    def pueue_simulat(self, tasks=None, grupuri=("default",)):
        comenzi = []

        def pueue(*args):
            comenzi.append(args)
            if args[0] == "add":
                return str(100 + len(comenzi))
            if args[:2] == ("status", "--json"):
                return json.dumps({"groups": {g: {"status": "Running"} for g in grupuri}, "tasks": tasks or {}})
            return ""
        return comenzi, pueue

    def test_porneste_fara_numere_in_ordine_si_cu_dependente(self):
        self.sarcina("3")
        self.sarcina("10", dupa="12")
        self.sarcina("12")
        self.sarcina("2b")
        self.sarcina("5")                   # publicată
        self.sarcina("7")                   # oprită cu scrieri posibile
        self.sarcina("8", dupa="7")         # depinde de una oprită
        self.d.salveaza("5", {"faza": "publicat"})
        self.d.salveaza("7", {"faza": "neconfirmat", "motiv": "x"})
        comenzi, pueue = self.pueue_simulat()
        with patch.object(self.d, "porneste_daemon", return_value={"groups": {"default": {}}, "tasks": {}}), \
                patch.object(self.d, "pueue", side_effect=pueue), patch.object(self.d, "stare"):
            self.d.porneste()
        adaugate = [c[c.index("--label") + 1] for c in comenzi if c[0] == "add" and "--label" in c]
        self.assertEqual(adaugate, ["2b-proba", "3-proba", "12-proba", "10-proba", "veghe"])
        dupa12 = next(c for c in comenzi if c[0] == "add" and "10-proba" in c)
        id12 = str(100 + 1 + comenzi.index(next(c for c in comenzi if c[0] == "add" and "12-proba" in c)))
        self.assertEqual(dupa12[dupa12.index("--after") + 1], id12)
        self.assertIn(("start", "--all"), comenzi)
        self.assertTrue((self.d.stari / "automat").exists())

        # O sarcină nouă e luată la sfârșitul celei curente (callback) doar în modul automat, fără „start”.
        self.sarcina("13")
        comenzi.clear()
        activi = {str(i): {"id": i, "label": e, "status": {"Queued": {}}}
                  for i, e in enumerate(["2b-proba", "3-proba", "12-proba", "10-proba"])}
        with patch.object(self.d, "porneste_daemon", return_value={"groups": {"default": {}}, "tasks": activi}), \
                patch.object(self.d, "pueue", side_effect=pueue), patch.object(self.d, "stare"):
            self.assertEqual(self.d.planifica(), ["2b", "3", "10", "12", "13"])
        adaugate = [c[c.index("--label") + 1] for c in comenzi if c[0] == "add"]
        self.assertEqual(adaugate, ["13-proba"])
        self.assertFalse([c for c in comenzi if c[0] == "start"])
        (self.d.stari / "automat").unlink()
        self.assertEqual(self.d.planifica(), [])

    def test_limita_unui_agent_nu_opreste_ceilalti(self):
        os.environ["COGNITO_PROBA"] = "ora"
        self.sarcina("1", "codex")
        self.sarcina("2", "codex")
        self.sarcina("3", "claude")
        with patch.object(self.d, "stare"):
            self.assertEqual(self.d.ruleaza("1", amana=True), 0)   # limită: eliberează locul
        self.assertEqual(self.d.citeste_stare("1")["faza"], "limita")
        self.assertIn("codex", self.d.limite())
        self.assertEqual(self.d.ruleaza("2", amana=True), 0)        # același agent: amânată, fără apel
        self.assertEqual(len(self.apeluri()), 1)
        self.assertIn("codex la limită", self.d.citeste_stare("2")["amanare"])
        self.assertEqual(self.d.ruleaza("3", amana=True), 0)        # alt agent: merge
        self.assertEqual(self.d.citeste_stare("3")["faza"], "publicat")
        (self.d.stari / "automat").touch()
        with patch.object(self.d, "adauga") as adauga:
            self.d.planifica()
        adauga.assert_not_called()                                 # 1 și 2 așteaptă ora de reluare
        self.assertIn("la limită până la", "\n".join(self.d.tablou_agenti()))

    def test_verificatorul_la_limita_e_inlocuit_de_alt_furnizor(self):
        pachet = self.pachet_verificare("succes", worker="claude", antet="Producător: agy\n")
        self.d.noteaza_limita("claude", time.time() + 3600, "0")
        self.assertEqual(self.d.ruleaza("1", amana=True), 0)
        stare = self.d.citeste_stare("1")
        self.assertEqual((stare["faza"], stare["lucrator"], stare["inlocuit"]["numit"]), ("publicat", "codex", "claude"))
        (argv, _), = self.aplicari(pachet)
        self.assertIn("--de=GPT (Codex)", argv)
        # Fără producător cunoscut, sarcina așteaptă verificatorul numit.
        self.setUp()
        self.pachet_verificare("succes", worker="claude")
        self.d.noteaza_limita("claude", time.time() + 3600, "0")
        self.assertEqual(self.d.ruleaza("1", amana=True), 0)
        self.assertEqual(self.d.citeste_stare("1")["faza"], "limita")
        self.assertFalse((self.dosar / "apeluri").exists())

    def test_esec_fara_scrieri_se_reia_iar_cel_cu_scrieri_ramane_oprit(self):
        self.sarcina("1", "codex")
        os.environ["COGNITO_PROBA"] = "esec"
        self.assertEqual(self.d.ruleaza("1", amana=True), 1)
        stare = self.d.citeste_stare("1")
        self.assertEqual((stare["faza"], stare["fara_scrieri"]), ("neconfirmat", True))
        self.assertIn("reia 1`", "\n".join(self.d.de_decis()))
        with patch.object(self.d, "adauga") as adauga:
            self.d.reia("1")
        adauga.assert_called_once_with(["1"])
        self.assertNotIn("faza", self.d.citeste_stare("1"))
        os.environ["COGNITO_PROBA"] = "succes"
        self.assertEqual(self.d.ruleaza("1", amana=True), 0)
        self.assertEqual(self.d.citeste_stare("1")["faza"], "publicat")

        self.sarcina("2", "codex")
        os.environ["COGNITO_PROBA"] = "esec_scrie"
        self.assertEqual(self.d.ruleaza("2", amana=True), 1)
        stare = self.d.citeste_stare("2")
        self.assertFalse(stare["fara_scrieri"])
        self.assertIn("jumatate.md", stare["motiv"])
        self.assertIn("`2-proba` e oprită și poate avea scrieri", "\n".join(self.d.de_decis()))
        with self.assertRaisesRegex(RuntimeError, "poate avea scrieri"), patch.object(self.d, "adauga"):
            self.d.reia("2")
        with patch.object(self.d, "adauga"):
            self.d.reia("2", forteaza=True)
        stare = self.d.citeste_stare("2")
        self.assertNotIn("faza", stare)
        self.assertEqual(len(stare["incercari"]), 1)             # istoria rămâne; sesiunea, dacă există, continuă
        with patch.object(self.d, "stare"):
            self.d.inchide("2", "verificat de Octopus")
        self.assertEqual(self.d.citeste_stare("2")["faza"], "publicat")

    def test_paza_datelor_opreste_coada(self):
        sistem = self.dosar / "Sistem"
        (sistem / ".copii").mkdir(parents=True)
        (sistem / ".copii/cognito-2025-12-31T00-00-00-000000.db").write_text("veche")
        (sistem / "cognito.db").write_text("bună")
        (sistem / "registru.py").write_text("import sys, pathlib\n"
                                           "d = pathlib.Path(sys.argv[sys.argv.index('--dosar') + 1])\n"
                                           "if (d / 'Sistem/cognito.db').read_text() != 'bună':\n"
                                           "    sys.exit('EROARE: 1 probleme:\\n  itemul x e stricat')\n"
                                           "print('OK: baza trece')\n")
        self.sarcina("1", "codex")
        self.sarcina("2", "codex")
        self.assertEqual(self.d.ruleaza("1", amana=True), 0)
        self.assertFalse((self.d.echipa / "PAUZA").exists())      # nimic scris în date: fără verificare
        os.environ["COGNITO_PROBA"] = "scrie_date"
        comenzi, pueue = self.pueue_simulat()
        with patch.object(self.d, "pueue", side_effect=pueue), patch.object(self.d, "stare"):
            self.assertEqual(self.d.ruleaza("2", amana=True), 0)
        self.assertIn(("pause", "--all"), comenzi)                 # toate benzile
        pauza = (self.d.echipa / "PAUZA").read_text()
        self.assertIn("cognito-2026-01-01T00-00-00-000000.db", pauza)
        self.assertIn("itemul x e stricat", pauza)
        self.assertEqual((sistem / "cognito.db").read_text(), "stricată")       # nu restaurează
        self.assertIn("Datele au picat verificarea", "\n".join(self.d.de_decis()))
        self.sarcina("3")
        with self.assertRaisesRegex(RuntimeError, "pauză"):
            self.d.porneste()
        self.assertEqual(self.d.planifica(automat=False), [])

    def test_tabloul_agentilor(self):
        self.sarcina("1", "claude")
        self.assertEqual(self.d.ruleaza("1"), 0)
        self.d.salveaza("2", {"faza": "in_lucru", "lucrator": "agy", "inceput": time.time()})
        (self.d.coada / "2-lunga.md").write_text("Lucrător: agy\n\n# Probă\n")
        tablou = "\n".join(self.d.tablou_agenti())
        self.assertIn("| Claude | liber | `1-proba` · publicat", tablou)
        self.assertIn("| Gemini/agy | lucrează la `2-lunga`", tablou)
        self.assertIn("| Model local | liber | — | 0 · 0 (doar coada) | locală, fără cotă |", tablou)
        self.assertIn("17 · 17 (doar coada)", tablou)

    # --- Două benzi (sarcina 44) -----------------------------------------------------------------
    def jobul(self, nr, banda):
        """Un job ca din Pueue, într-un proces separat: `_ruleaza N --banda …`."""
        return subprocess.Popen([sys.executable, str(SCRIPT), "--dosar", str(self.dosar), "_ruleaza", nr,
                                 "--banda", banda], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def ferestre(self):
        return [json.loads(x) for x in (self.dosar / "ferestre").read_text().splitlines()]

    def tine_lacat(self, cale, secunde=60):
        """Alt proces ține lacătul (o sarcină care lucrează), până la sfârșitul probei."""
        proc = subprocess.Popen([sys.executable, "-c", "import fcntl, sys, time\nf = open(sys.argv[1], 'a')\n"
                                 "fcntl.flock(f, fcntl.LOCK_EX)\nprint('ținut', flush=True)\n"
                                 "time.sleep(float(sys.argv[2]))", str(cale), str(secunde)],
                                stdout=subprocess.PIPE, text=True)
        self.addCleanup(lambda: (proc.kill(), proc.wait(), proc.stdout.close()))
        self.assertEqual(proc.stdout.readline().strip(), "ținut")
        return proc

    @staticmethod
    def se_suprapun(a, b):
        return a[1] < b[2] and b[1] < a[2]

    def test_doua_sarcini_de_lucru_in_paralel_pe_agenti_diferiti(self):
        os.environ["COGNITO_PROBA"] = "lent"
        self.sarcina("1", "codex")
        self.sarcina("2", "claude")
        self.sarcina("3", "codex")                      # același agent ca 1: așteaptă după el
        joburi = [self.jobul(nr, "lucru") for nr in ("1", "2", "3")]
        self.assertEqual([j.wait(timeout=60) for j in joburi], [0, 0, 0])
        for nr in ("1", "2", "3"):
            self.assertEqual(self.d.citeste_stare(nr)["faza"], "publicat")
        f = self.ferestre()
        codex = [x for x in f if x[0] == "codex"]
        claude, = [x for x in f if x[0] == "claude"]
        self.assertEqual(len(codex), 2)
        self.assertTrue(any(self.se_suprapun(claude, x) for x in codex), f)     # agenți diferiți: deodată
        self.assertFalse(self.se_suprapun(*codex), f)                           # același agent: pe rând
        self.assertEqual(self.d.citeste_stare("2")["banda"], "lucru")

    def test_doua_scrieri_puse_la_rand(self):
        os.environ["COGNITO_PROBA"] = "lent"
        self.sarcina("1", "codex", extra="Scrie în Sistem: da\n")
        self.sarcina("2", "claude", extra="Scrie în Sistem: da\n")
        joburi = [self.jobul(nr, "date") for nr in ("1", "2")]
        self.assertEqual([j.wait(timeout=60) for j in joburi], [0, 0])
        a, b = self.ferestre()
        self.assertNotEqual(a[0], b[0])
        self.assertFalse(self.se_suprapun(a, b), (a, b))   # agenți diferiți, dar banda de date are una odată
        self.assertEqual({self.d.citeste_stare(nr)["banda"] for nr in ("1", "2")}, {"date"})
        self.assertFalse((self.d.stari / "banda_date.json").exists())

    def test_pasul_de_scriere_al_verificarii_trece_prin_banda_de_date(self):
        pachet = self.pachet_verificare("succes")
        self.d.banda_curenta = "date"                      # jobul de scriere înaintea lucrului: nimic de scris
        self.assertEqual(self.d.ruleaza("1", amana=True), 0)
        self.assertFalse((pachet / "apeluri").exists())
        self.d.banda_curenta = "lucru"
        self.assertEqual(self.d.ruleaza("1", amana=True), 0)
        self.assertEqual(self.d.citeste_stare("1")["faza"], "produs")          # lucrul gata, fără promovare
        self.assertEqual(self.aplicari(pachet), [])
        # Cât ține altă sarcină banda de date, promovarea așteaptă la rând.
        tinut = self.tine_lacat(self.d.stari / "date.lock", 1.5)
        inceput = time.monotonic()
        self.d.banda_curenta = "date"
        self.assertEqual(self.d.ruleaza("1", amana=True), 0)
        self.assertGreater(time.monotonic() - inceput, 1)
        self.assertEqual(tinut.wait(timeout=5), 0)
        self.assertEqual(self.d.citeste_stare("1")["faza"], "publicat")
        self.assertEqual(len(self.aplicari(pachet)), 1)
        self.assertEqual(len((pachet / "apeluri").read_text().splitlines()), 2)

    def test_adauga_pune_lucrul_in_grupul_agentului_si_scrierea_in_banda_de_date(self):
        self.sarcina("1", "agy", extra="Tip: verificare\nProfil: proba\n")
        self.sarcina("2", "claude", dupa="1")
        self.d.salveaza("3", {"faza": "produs"})
        self.sarcina("3", "claude", extra="Tip: verificare\nProfil: proba\n")
        comenzi, pueue = self.pueue_simulat()
        with patch.object(self.d, "porneste_daemon", return_value={"groups": {}, "tasks": {}}), \
                patch.object(self.d, "pueue", side_effect=pueue), patch.object(self.d, "stare"):
            self.d.adauga(["2", "3"])
        joburi = {c[c.index("--label") + 1]: c for c in comenzi if c[0] == "add"}
        self.assertEqual(list(joburi), ["1-proba", "1-proba · scriere", "2-proba", "3-proba · scriere"])
        grup = {e: c[c.index("--group") + 1] for e, c in joburi.items()}
        self.assertEqual(grup, {"1-proba": "lucru-agy", "1-proba · scriere": "date",
                                "2-proba": "lucru-claude", "3-proba · scriere": "date"})
        id_ = {e: str(101 + comenzi.index(c)) for e, c in joburi.items()}
        self.assertEqual(joburi["1-proba · scriere"][-1].split()[-3:], ["1", "--banda", "date"])
        self.assertEqual(joburi["1-proba · scriere"][joburi["1-proba · scriere"].index("--after") + 1],
                         id_["1-proba"])
        # Sarcina 2 așteaptă publicarea lui 1, adică pasul ei de scriere, nu doar lucrul.
        self.assertEqual(joburi["2-proba"][joburi["2-proba"].index("--after") + 1], id_["1-proba · scriere"])
        self.assertNotIn("--after", joburi["3-proba · scriere"])           # 3 e „produs”: doar scrierea

    def test_prioritatea_sistem_porneste_inainte_in_banda_ei(self):
        self.sarcina("1", "codex")
        self.sarcina("2", "codex")
        self.sarcina("5", "claude", dupa="2", extra="Prioritate: sistem\n")
        self.sarcina("7", "codex", extra="Prioritate: sistem\nScrie în Sistem: da\n")
        (self.d.stari / "automat").touch()
        comenzi, pueue = self.pueue_simulat()
        with patch.object(self.d, "porneste_daemon", return_value={"groups": {}, "tasks": {}}), \
                patch.object(self.d, "pueue", side_effect=pueue), patch.object(self.d, "stare"):
            self.assertEqual(self.d.planifica(), ["5", "7", "1", "2"])
        joburi = {c[c.index("--label") + 1]: c for c in comenzi if c[0] == "add"}
        self.assertEqual(list(joburi), ["2-proba", "5-proba", "7-proba", "1-proba"])
        prioritare = [e for e, c in joburi.items() if "--priority" in c]
        self.assertEqual(prioritare, ["2-proba", "5-proba", "7-proba"])         # și 2, de care depinde 5
        self.assertEqual(joburi["7-proba"][joburi["7-proba"].index("--group") + 1], "date")
        self.assertEqual(joburi["5-proba"][joburi["5-proba"].index("--priority") + 1], "1")
        (self.d.coada / "9-proba.md").write_text("Prioritate: urgentă\n\n# Probă\n")
        with self.assertRaisesRegex(ValueError, "Prioritate"):
            self.d.sarcina("9")

    def test_sarcina_de_date_asteapta_tyto_fara_sa_opreasca_banda_de_lucru(self):
        self.sarcina("1", "claude", extra="Scrie în Sistem: da\n")
        self.sarcina("2", "codex", dupa="1")                    # depinde de cea care așteaptă
        self.sarcina("3", "codex")
        self.sarcina("4", "agy", extra="Tip: verificare\nProfil: proba\n")
        self.d.salveaza("4", {"faza": "produs"})                # gata de promovat: așteaptă și ea
        (self.d.stari / "automat").touch()
        with patch("dirijor.tyto_deschis", return_value=True):
            with patch.object(self.d, "adauga") as adauga:
                self.assertEqual(self.d.planifica(), ["3"])
            adauga.assert_called_once_with(["3"], porneste=False)
            self.assertEqual(self.d.ruleaza("1", amana=True), 75)
            self.assertEqual(self.d.citeste_stare("1")["faza"], "tyto_deschis")
            # Cât o sarcină ține banda de date, banda de lucru merge mai departe.
            self.tine_lacat(self.d.stari / "date.lock")
            self.d.banda_curenta = "lucru"
            inceput = time.monotonic()
            self.assertEqual(self.d.ruleaza("3", amana=True), 0)
            self.assertLess(time.monotonic() - inceput, 10)
        self.assertEqual(self.d.citeste_stare("3")["faza"], "publicat")
        self.assertEqual(len(self.apeluri()), 1)                # doar 3 a chemat un agent
        with patch("dirijor.tyto_deschis", return_value=False), patch.object(self.d, "adauga") as adauga:
            self.assertEqual(self.d.planifica(), ["1", "2", "4"])

    def test_sarcina_de_date_nu_tine_banda_cat_agentul_ei_lucreaza(self):
        self.sarcina("1", "claude", extra="Scrie în Sistem: da\n")
        self.tine_lacat(self.d.stari / "agent-claude.lock")     # Claude lucrează la altă sarcină
        self.d.banda_curenta = "date"
        inceput = time.monotonic()
        self.assertEqual(self.d.ruleaza("1", amana=True), 0)
        self.assertLess(time.monotonic() - inceput, 10)
        self.assertIn("claude lucrează la altă sarcină", self.d.citeste_stare("1")["amanare"])
        self.assertFalse((self.dosar / "apeluri").exists())
        self.assertIsNone(self.d.ocupant_date())                # banda de date eliberată
        (self.d.stari / "automat").touch()
        with patch.object(self.d, "adauga") as adauga:
            self.assertEqual(self.d.planifica(), [])
        adauga.assert_not_called()

    def test_tabloul_arata_banda(self):
        self.d.salveaza("2", {"faza": "in_lucru", "lucrator": "claude", "inceput": time.time(), "banda": "date"})
        self.d.salveaza("3", {"faza": "in_lucru", "lucrator": "codex", "inceput": time.time(), "banda": "lucru"})
        (self.d.coada / "2-cod.md").write_text("Lucrător: claude\n\n# Probă\n")
        (self.d.coada / "3-alta.md").write_text("Lucrător: codex\n\n# Probă\n")
        tablou = "\n".join(self.d.tablou_agenti())
        self.assertIn("| Claude | lucrează la `2-cod`, în banda de date", tablou)
        self.assertIn("| GPT/Codex | lucrează la `3-alta`, în banda de lucru", tablou)
        self.assertIn("Banda de date: liberă.", tablou)
        (self.d.stari / "banda_date.json").write_text(json.dumps(
            {"sarcina": "4-verificare", "pas": "promovare", "inceput": time.time()}))
        self.assertIn("Banda de date: liberă.", "\n".join(self.d.tablou_agenti()))   # nimeni nu ține lacătul
        self.tine_lacat(self.d.stari / "date.lock")
        self.assertIn("Banda de date: `4-verificare` · promovare (de la", "\n".join(self.d.tablou_agenti()))


PRODUCATOR = r"""
import json, os, sys
from pathlib import Path

def emit(**event):
    print(json.dumps(event), flush=True)

mod = os.environ["COGNITO_PROBA"]
worker = Path(sys.argv[0]).name
args = sys.argv[1:]
intrare = json.loads(sys.stdin.read())
if worker == "agy":
    assert args[0] == "-p=" and args[args.index("--mode") + 1] == "plan"
    assert args[args.index("--model") + 1] == "gemini-4-neon-high"
    assert "write_file(**)" in args[args.index("--settings") + 1]
    schema = json.loads(Path(args[args.index("--json-schema") + 1]).read_text())
    prompt, imagini = intrare["message"]["content"], []
    sesiune = args[args.index("--conversation") + 1] if "--conversation" in args else None
else:
    assert args[args.index("--tools") + 1] == ""
    schema = json.loads(args[args.index("--json-schema") + 1])
    blocuri = intrare["message"]["content"]
    prompt, imagini = blocuri[0]["text"], [b for b in blocuri if b["type"] == "image"]
    sesiune = args[args.index("--resume") + 1] if "--resume" in args else None
apeluri = Path("apeluri")
with apeluri.open("a") as f:
    f.write(json.dumps({"args": args, "sesiune": sesiune, "imagini": len(imagini)}) + "\n")
n = len(apeluri.read_text().splitlines())
Path(f"prompt-{n}.txt").write_text(prompt)
cerute = schema["required"]
sectiuni = [{"id": "src:c1", "sursa": "src", "titlu": "Capitolul 1", "pagina_de": 1, "pagina_la": 2},
            {"id": "src:c1:s1", "sursa": "src", "parinte": "src:c1", "titlu": "1. Prima", "pagina_de": 1,
             "pagina_la": 1}]
lot = {"surse": "Sursa, p. 1", "elemente": [{"element": "genă", "tip": "termen", "sens": "Unitate.",
                                             "sursa": "Sursa, p. 1"}]}
var = [{"text": f"V{i}", "corecta": i == 1, "justificare": "J", "pagina": 1} for i in range(1, 6)]
grile = [{"id": "g1", "rang": "C", "cerinte": ["src:c1:1"], "enunt": "E?", "pas_decisiv": "slab",
          "variante": var, "generat_de": "altcineva"}]
cerinte = [{"id": "src:c1:1", "sectiune": "src:c1:s1", "pagina": 1, "text": "T", "tip": "aplicare"}]
date = {"itemi": [{"id": "d1", "modul": "1", "tip": "valoare", "intrebare": "Î?", "raspuns": "R",
                   "variante": ["a", "b", "c"], "leg": "t:gena", "context": "C", "sursa": "Sursa, p. 1"}]}
if "elimina" in schema["properties"]:
    assert sesiune and "## Pachetul" not in prompt and "EROARE" not in prompt
    assert "Grila g1: pas_decisiv slab." in prompt and "Avertisment de redactare" in prompt
    assert "- elementul 1 („genă”): tip greșit" in prompt
    doc = {"grile": [{**grile[0], "pas_decisiv": "corectat"}]}
elif sesiune:
    assert prompt.startswith("Răspunsul anterior") and "## Pachetul" not in prompt
    doc = {"materie": "Genetică", "sectiuni": sectiuni, "lot": lot, "cerinte": cerinte, "grile": grile, "date": date}
elif "materie" in cerute:
    assert "## Pachetul" in prompt and "TEXTUL PACHETULUI" in prompt
    assert "## Instrucțiunea pachetului" in prompt and "Notă: păstrează ce scrie cartea." in prompt
    assert "pagini/p-001.png" in prompt
    doc = {"materie": "Genetică", "sectiuni": sectiuni, "lot": lot}
    if "grile" in cerute:
        doc.update(cerinte=cerinte, grile=grile, date=date)
elif "grile" in cerute:
    assert '"src:c1:s1"' in prompt and "partea 2 din 3" in prompt
    doc = {"cerinte": cerinte, "grile": grile}
else:
    assert '"g1"' in prompt and "partea 3 din 3" in prompt
    doc = {"date": date}
text = json.dumps(doc)
if mod == "json_rau" and n == 1:
    text, doc = "nu e JSON", None
uz = {"input_tokens": 100, "cache_read_tokens": 50, "output_tokens": 20, "thinking_tokens": 5}
if worker == "agy":
    emit(event="step_update", step_update={"step_index": 1, "state": "DONE", "usage": uz})
    emit(event="result", result={"conversation_id": f"sesiune-{n}", "status": "SUCCESS", "response": text,
                                 "structured_output": doc, "usage": uz})
else:
    emit(type="assistant", session_id=f"sesiune-{n}", message={"id": f"m{n}", "usage": {"input_tokens": 100,
                                                                                         "output_tokens": 20}})
    emit(type="result", subtype="success", is_error=False, session_id=f"sesiune-{n}", result=text,
         structured_output=doc, usage={"input_tokens": 100, "output_tokens": 20})
"""

PREGATESTE = r"""
import sys
from pathlib import Path
a = sys.argv[1:]
assert a[a.index("--sursa") + 1] == "src" and a[a.index("--capitol") + 1] == "1-2"
dosar = Path(a[a.index("--dosar") + 1])
pachet = dosar / "Lucru/src-p1-2"
if pachet.exists():
    sys.exit(f"EROARE: Pachetul există deja în {pachet}.")
(pachet / "pagini").mkdir(parents=True)
(pachet / "pagini/p-001.png").write_bytes(b"\x89PNG proba")
(pachet / "pachet.md").write_text("# TEXTUL PACHETULUI\n\n- [p. 1 (PDF 3)](pagini/p-001.png)\n")
(pachet / "instructiune.md").write_text("1. Citește pachet.md.\n")
print("Lucru/src-p1-2 · ~10 tokeni text (caractere / 4) · 1 imagini")
"""

IMPORTA = r"""
import json, os, sys
from pathlib import Path
a = sys.argv[1:]
d = json.loads(Path(a[-1]).read_text())
assert all(g["generat_de"] == os.environ["PRODUCATOR_ASTEPTAT"] for g in d["grile"])
assert d["profil"] == {"id": "src-c1-profil", "nume": "Capitolul 1",
                       "continut": [{"sursa": "src", "sectiune": "src:c1"}]}, d["profil"]
mod = os.environ["COGNITO_PROBA"]
rau = mod == "proba_mereu_rea" or (mod == "proba_rea" and d["grile"][0]["pas_decisiv"] != "corectat")
if "--proba" in a:
    with open(os.environ["PROBE"], "a") as f:
        f.write("proba\n")
    print("Avertisment de redactare: grila g1: variantele corecte sunt lungi")
    if rau:
        print("EROARE: elementul 1 („genă”): tip greșit")
        print("EROARE: Grila g1: pas_decisiv slab.", file=sys.stderr)
        sys.exit(1)
    print("Probă reușită. Nu am scris în dosar. Grile 1.")
else:
    with open(os.environ["PROBE"], "a") as f:
        f.write("aplicat\n")
    print("Import aplicat. Grile 1.")
"""


class ProbeProductie(unittest.TestCase):
    executabil = ProbeDirijor.executabil
    consum = ProbeDirijor.consum
    randuri_consum = ProbeDirijor.randuri_consum

    def setUp(self):
        ProbeDirijor.setUp(self)
        for worker in ("claude", "agy"):
            self.executabil(self.dosar / "bin" / worker, PRODUCATOR)
        sistem = self.dosar / "Sistem"
        sistem.mkdir()
        (sistem / "pregateste.py").write_text(PREGATESTE)
        (sistem / "importa.py").write_text(IMPORTA)
        self.probe = self.dosar / "probe.txt"
        env = patch.dict(os.environ, {"PROBE": str(self.probe), "PRODUCATOR_ASTEPTAT": "Gemini"})
        env.start()
        self.addCleanup(env.stop)

    def productie(self, worker="agy", parti="Părți: una\n"):
        os.environ["PRODUCATOR_ASTEPTAT"] = {"agy": "Gemini", "claude": "Claude"}[worker]
        (self.d.coada / "1-productie.md").write_text(
            f"Tip: productie\nLucrător: {worker}\nEfort: high\nDosar: {self.dosar}\nSursa: src\nPagini: 1-2\n"
            f"Profil: src-c1-profil\n{parti}\n# Producția capitolului 1\n\nNotă: păstrează ce scrie cartea.\n")
        return self.dosar / "Lucru/src-p1-2"

    def apeluri_pachet(self, pachet):
        return [json.loads(x) for x in (pachet / "apeluri").read_text().splitlines()]

    def test_un_apel_proba_si_aplicare(self):
        pachet = self.productie()
        self.assertEqual(self.d.ruleaza("1"), 0)
        self.assertEqual(self.d.citeste_stare("1")["faza"], "publicat")
        self.assertEqual(len(self.apeluri_pachet(pachet)), 1)
        self.assertEqual(self.probe.read_text(), "proba\naplicat\n")
        capitol = json.loads((pachet / "capitol.json").read_text())
        self.assertEqual(capitol["grile"][0]["generat_de"], "Gemini")
        rezultat = (self.d.marcaj("1").parent / "rezultat.md").read_text()
        self.assertIn("Import aplicat. Grile 1.", rezultat)
        self.assertIn("Avertismente de redactare (1)", rezultat)
        self.assertIn("apeluri la model 1; tokeni 170: intrare nouă 100, cache 50, ieșire 15, raționament 5", rezultat)
        self.assertEqual([r["rezultat"] for r in self.randuri_consum()], ["produs"])
        self.assertEqual(self.d.ruleaza("1"), 0)
        self.assertEqual(self.probe.read_text(), "proba\naplicat\n")

    def test_trei_parti_cu_claude_si_scanuri_atasate(self):
        pachet = self.productie("claude", "Părți: feluri\n")
        self.assertEqual(self.d.ruleaza("1"), 0)
        apeluri = self.apeluri_pachet(pachet)
        self.assertEqual([a["imagini"] for a in apeluri], [1, 1, 1])
        self.assertEqual([r["rezultat"] for r in self.randuri_consum()], ["parte_gata", "parte_gata", "produs"])
        capitol = json.loads((pachet / "capitol.json").read_text())
        self.assertEqual(set(capitol), {"materie", "sectiuni", "lot", "cerinte", "grile", "date", "profil"})
        self.assertEqual(capitol["grile"][0]["generat_de"], "Claude")

    def test_eroarea_probei_retrimisa_doar_cu_lista(self):
        os.environ["COGNITO_PROBA"] = "proba_rea"
        pachet = self.productie()
        self.assertEqual(self.d.ruleaza("1"), 0)
        apeluri = self.apeluri_pachet(pachet)
        self.assertEqual([a["sesiune"] for a in apeluri], [None, "sesiune-1"])
        self.assertLess(len((pachet / "prompt-2.txt").read_text()), 1200)
        self.assertEqual(json.loads((pachet / "capitol.json").read_text())["grile"][0]["pas_decisiv"], "corectat")
        self.assertEqual(self.probe.read_text(), "proba\nproba\naplicat\n")
        self.assertEqual([r["rezultat"] for r in self.randuri_consum()], ["reluare_productie", "produs"])

    def test_proba_refuzata_de_trei_ori_nu_aplica(self):
        os.environ["COGNITO_PROBA"] = "proba_mereu_rea"
        pachet = self.productie()
        self.assertEqual(self.d.ruleaza("1"), 1)
        stare = self.d.citeste_stare("1")
        self.assertEqual(stare["faza"], "neconfirmat")
        self.assertTrue(stare["fara_scrieri"])
        self.assertIn("după 2 corecturi", stare["motiv"])
        self.assertEqual(len(self.apeluri_pachet(pachet)), 3)
        self.assertNotIn("aplicat", self.probe.read_text())
        # Reluarea pornește din nou, cu același pachet.
        os.environ["COGNITO_PROBA"] = "succes"
        with patch.object(self.d, "adauga"):
            self.d.reia("1")
        self.assertEqual(self.d.ruleaza("1"), 0)
        self.assertEqual(len(self.apeluri_pachet(pachet)), 4)
        self.assertTrue(self.probe.read_text().endswith("aplicat\n"))

    def test_json_nevalid_retrimis_o_data(self):
        os.environ["COGNITO_PROBA"] = "json_rau"
        pachet = self.productie()
        self.assertEqual(self.d.ruleaza("1"), 0)
        self.assertEqual(len(self.apeluri_pachet(pachet)), 2)
        self.assertIn("nu este JSON valid", (pachet / "prompt-2.txt").read_text())

    def test_tyto_deschis_amana_aplicarea_fara_apel_nou(self):
        pachet = self.productie()
        with patch.object(self.d, "aplica_productia", wraps=self.d.aplica_productia) as aplica, \
                patch("dirijor.tyto_deschis", side_effect=[True]):
            self.assertEqual(self.d.ruleaza("1"), 75)
            aplica.assert_not_called()
        self.assertEqual(self.d.citeste_stare("1")["faza"], "produs")
        self.assertEqual(self.d.ruleaza("1"), 0)
        self.assertEqual(len(self.apeluri_pachet(pachet)), 1)
        self.assertEqual(self.probe.read_text(), "proba\naplicat\n")

    def test_antetul_productiei(self):
        f = self.d.coada / "1-productie.md"
        for antet in ("Lucrător: codex\nSursa: src\nPagini: 1-2\nProfil: p\n",
                      "Lucrător: agy\nPagini: 1-2\nProfil: p\n",
                      "Lucrător: agy\nSursa: src\nPagini: 1-2\nProfil: p\nPărți: toate\n"):
            f.write_text("Tip: productie\n" + antet + "\n# Probă\n")
            with self.assertRaises(ValueError):
                self.d.sarcina("1")
        f.write_text("Tip: productie\nLucrător: agy\nSursa: src\nPagini: 1-2\nProfil: p\n\n# Probă\n")
        self.assertEqual(self.d.sarcina("1").impartire, "feluri")

    def test_consumul_agy_reluat_e_suma_pasilor(self):
        from dirijor import citeste_log
        log = self.dosar / "reluat.log"
        uz = lambda i, c, o, r: {"input_tokens": i, "cache_read_tokens": c, "output_tokens": o, "thinking_tokens": r}
        log.write_text("\n".join(json.dumps(e) for e in (
            {"event": "step_update", "step_update": {"step_index": 21, "state": "DONE", "usage": uz(6, 150, 10, 4)}},
            {"event": "result", "result": {"conversation_id": "c", "status": "SUCCESS", "response": "{}",
                                           "usage": uz(300, 200, 20, 8)}})) + "\n")
        citit = citeste_log(log, "agy")
        self.assertEqual((citit["intrare_fara_cache"], citit["cache"], citit["iesire"], citit["rationament"]),
                         (6, 150, 6, 4))

    def test_aplica_corectie(self):
        doc = {"materie": "M", "sectiuni": [{"id": "s"}], "grile": [{"id": "a", "x": 1}, {"id": "b"}],
               "lot": {"surse": "S", "elemente": [{"element": "e1", "sens": "vechi"}, {"element": "e2"}]},
               "date": {"itemi": [{"id": "d1"}, {"id": "d2"}]}}
        cor = {"grile": [{"id": "a", "x": 2}, {"id": "c"}], "elimina": ["b", "e2", "d2"],
               "lot": {"elemente": [{"element": "e1", "sens": "nou"}]}}
        rez = aplica_corectie(doc, cor)
        self.assertEqual(rez["grile"], [{"id": "a", "x": 2}, {"id": "c"}])
        self.assertEqual(rez["lot"], {"surse": "S", "elemente": [{"element": "e1", "sens": "nou"}]})
        self.assertEqual(rez["date"]["itemi"], [{"id": "d1"}])
        self.assertEqual(rez["sectiuni"], [{"id": "s"}])
        self.assertNotIn("surse", rez)


if __name__ == "__main__":
    unittest.main()
