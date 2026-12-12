#!/usr/bin/env python3
import csv
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from discutie import AGENTI, LIMITA_TEXT, Discutii


TEXT_INTEGRAL = '  <img src=x onerror="alert(1)">\nGhilimele: \' și ". ; rm -rf /\nUltima linie.\r\n  '
COTA = "You've hit your usage limit. Try again at 17:05 UTC."
MARCA = {"claude": "RASPUNS_PRIVAT_OCT_2491", "codex": "RASPUNS_PRIVAT_GPT_4287"}
CLI = r'''
import json, os, sys, time
from pathlib import Path
from uuid import uuid4

agent = Path(sys.argv[0]).name
celalalt = "claude" if agent == "codex" else "codex"
baza = Path(os.environ["PROBA_DISCUTIE"])
prompt = sys.stdin.read()
mesaj = prompt.rsplit("\nMesajul de acum\n", 1)[-1]
args = sys.argv[1:]
resume = "resume" in args or "--resume" in args
raw = {"agent": agent, "prompt": prompt, "argv": args, "cwd": str(Path.cwd()), "resume": resume}
(baza / (str(time.time_ns()) + "-" + uuid4().hex + ".json")).write_text(json.dumps(raw))
assert not any(k.startswith("COGNITO_") for k in os.environ)


def emit(**e):
    print(json.dumps(e), flush=True)


def asteapta(cale):
    termen = time.monotonic() + 8
    while not cale.exists() and time.monotonic() < termen:
        time.sleep(0.01)
    assert cale.exists(), "Agentul pereche nu a pornit la timp."


if "PARALEL" in mesaj:
    (baza / (agent + "-pornit")).touch()
    asteapta(baza / (celalalt + "-pornit"))
if "LENT" in mesaj:
    time.sleep(0.65)
if "EXPIRA" in mesaj:
    time.sleep(10)
if "EȘEC LA RELUARE" in mesaj and resume:
    print("session not found", file=sys.stderr)
    raise SystemExit(1)
if "AVERTISMENT" in mesaj:
    print("WARN stream error: HTTP 429 rate limited, retrying in 2s", file=sys.stderr)
if "COTA" in mesaj:
    if agent == "claude":
        emit(type="result", is_error=True, subtype="error_during_execution", errors=[COTA])
    else:
        emit(type="turn.failed", error={"message": COTA})
    raise SystemExit(1)
if "PRIVAT" in mesaj or "CONTINUĂ" in mesaj or "Citiți-vă unul pe altul" in mesaj:
    if "PRIVAT" in mesaj and agent == "codex":
        asteapta(baza / "cauta-in-timp-ce-gpt-scrie")
    gazduit = any(MARCA[celalalt].encode() in cale.read_bytes()
                  for cale in Path.cwd().rglob("*") if cale.is_file())
    text = MARCA[agent] + (" GĂSIT" if gazduit else " ABSENT")
else:
    text = agent + TEXT_INTEGRAL
sesiune = args[args.index("--resume") + 1] if agent == "claude" and resume else args[-2] if resume else str(uuid4())
if agent == "codex":
    assert args[-1] == "-" and args[0] == "exec" and "approval_policy=\"never\"" in args
    assert any(a.startswith('permissions.discutie.filesystem={":root"="deny",":minimal"="read","/') for a in args)
    emit(type="thread.started", thread_id=sesiune, model="gpt-proba")
    emit(type="item.completed", item={"type": "agent_message", "text": text})
    emit(type="turn.completed", usage={"input_tokens": 30, "cached_input_tokens": 4, "output_tokens": 10})
else:
    assert args[0] == "-p" and "--restricted" in args and "--strict-mcp-config" in args
    assert args[args.index("--tools") + 1] == "Read,Glob,Grep"
    emit(type="system", subtype="init", session_id=sesiune, model="claude-proba")
    emit(type="result", subtype="success", result=text, session_id=sesiune,
         usage={"input_tokens": 20, "cache_read_input_tokens": 5, "output_tokens": 6})
'''


def instaleaza_agenti(binare):
    binare.mkdir(exist_ok=True)
    for agent in AGENTI:
        cale = binare / agent
        cale.write_text(f"#!{sys.executable}\nTEXT_INTEGRAL = {TEXT_INTEGRAL!r}\nCOTA = {COTA!r}\nMARCA = {MARCA!r}\n"
                        + CLI, encoding="utf-8")
        cale.chmod(0o700)


class ProbeDiscutie(unittest.TestCase):
    def setUp(self):
        temporar = tempfile.TemporaryDirectory(prefix="cognito-discutie-", dir="/tmp")
        self.addCleanup(temporar.cleanup)
        baza = Path(temporar.name).resolve()
        self.dosar = baza / "Cognito"
        (self.dosar / "Echipa").mkdir(parents=True)
        self.proba = baza / "proba"
        self.proba.mkdir()
        binare = baza / "bin"
        instaleaza_agenti(binare)
        mediu = patch.dict(os.environ, PATH=f"{binare}:{os.environ['PATH']}", PROBA_DISCUTIE=str(self.proba),
                           COGNITO_DISCUTII_PRIVATE=str(baza / "privat"))
        mediu.start()
        self.addCleanup(mediu.stop)
        self.dis = Discutii(self.dosar, timp_raspuns=15)

    def apeluri(self):
        return [json.loads(c.read_text()) for c in sorted(self.proba.glob("*.json"))]

    def asteapta(self, conditie):
        termen = time.monotonic() + 12
        while time.monotonic() < termen:
            if conditie():
                return
            time.sleep(0.025)
        self.fail("Discuția nu a ajuns la starea așteptată.")

    def termina(self, fir):
        self.asteapta(lambda: not self.dis.vezi(fir, andrei=True)["asteapta"])
        return self.dis.vezi(fir, andrei=True)

    def raspunsuri(self, fir):
        return [m for m in self.termina(fir)["mesaje"] if m["tip"] == "raspuns"]

    def test_paralel_integral_runda_si_consum(self):
        intrebare = "PARALEL " + TEXT_INTEGRAL
        fir = self.dis.trimite(intrebare, ["claude", "codex"])["fir"]
        raspunsuri = {m["autor"]: m for m in self.raspunsuri(fir)}
        for agent, m in raspunsuri.items():
            self.assertEqual(m["text"], agent + TEXT_INTEGRAL)
            self.assertEqual(m["model"], {"claude": "claude-proba", "codex": "gpt-proba"}[agent])
            self.assertEqual(m["tokeni"], {"claude": 31, "codex": 40}[agent])
        for apel in self.apeluri():
            self.assertEqual(apel["cwd"], str(self.dosar))
            self.assertIn(intrebare, apel["prompt"])
            self.assertTrue(all(intrebare not in a for a in apel["argv"]))
        self.assertIn(intrebare.encode(), self.dis.cale(fir).read_bytes())
        self.assertTrue(self.termina(fir)["poate_runda"])
        self.dis.trimite(nume=fir, runda=True)
        self.assertEqual(len(self.raspunsuri(fir)), 4)
        for apel in self.apeluri()[2:]:
            pereche = "codex" if apel["agent"] == "claude" else "claude"
            self.assertIn(raspunsuri[pereche]["text"], apel["prompt"].split("Răspunsurile integrale")[1])
        with self.assertRaisesRegex(ValueError, "Runda cere"):
            self.dis.trimite(nume=fir, runda=True)
        with (self.dosar / "Echipa/Consum.tsv").open() as f:
            consum = list(csv.DictReader(f, delimiter="\t"))
        self.assertEqual(len(consum), 4)
        self.assertEqual({r["sarcina"] for r in consum}, {fir})

    def test_reia_apoi_porneste_din_nou_cu_firul(self):
        fir = self.dis.trimite("Mesajul inițial", ["codex"])["fir"]
        self.termina(fir)
        self.dis.trimite("Al doilea mesaj", ["codex"], fir)
        self.termina(fir)
        self.dis.trimite("EȘEC LA RELUARE", ["codex"], fir)
        r = self.raspunsuri(fir)
        self.assertEqual([x["resume"] for x in self.apeluri()], [False, True, True, False])
        for text in ("Mesajul inițial", "Al doilea mesaj", r[0]["text"], "EȘEC LA RELUARE"):
            self.assertIn(text, self.apeluri()[-1]["prompt"])

    def test_independent_pe_doua_mesaje_si_apoi_dezvaluire(self):
        fir = self.dis.trimite("PRIVAT", list(AGENTI), independent=True)["fir"]
        self.asteapta(lambda: any(m["tip"] == "raspuns" for m in self.dis.vezi(fir, andrei=True)["mesaje"]))
        self.assertIn("codex", self.dis.vezi(fir, andrei=True)["asteapta"])
        self.assertEqual(len(self.dis.vezi(fir)["mesaje"]), 1)
        with self.assertRaises(BlockingIOError):
            self.dis.arata(fir)
        (self.proba / "cauta-in-timp-ce-gpt-scrie").touch()
        self.assertEqual([m["text"] for m in self.raspunsuri(fir)],
                         [MARCA["claude"] + " ABSENT", MARCA["codex"] + " ABSENT"])
        self.assertFalse(self.dis.vezi(fir, andrei=True)["poate_runda"])
        with self.assertRaises(ValueError):
            self.dis.trimite(nume=fir, runda=True)
        self.dis.trimite("CONTINUĂ", list(AGENTI), fir)
        raspunsuri = self.raspunsuri(fir)
        self.assertEqual({m["text"].split()[-1] for m in raspunsuri}, {"ABSENT"})
        self.assertEqual(len(self.dis.vezi(fir)["mesaje"]), 2)
        for apel in self.apeluri()[2:]:
            celalalt = "codex" if apel["agent"] == "claude" else "claude"
            self.assertNotIn(MARCA[celalalt], apel["prompt"])
            self.assertTrue(apel["resume"])
        self.dis.arata(fir)
        self.assertFalse(self.dis.vezi(fir)["independent"])
        self.assertEqual(len(self.dis.vezi(fir)["mesaje"]), 6)
        self.assertTrue(self.dis.vezi(fir, andrei=True)["poate_runda"])
        self.dis.trimite(nume=fir, runda=True)
        self.assertEqual({m["text"].split()[-1] for m in self.raspunsuri(fir)[-2:]}, {"GĂSIT"})

    def test_timp_limita_cota_si_lacat(self):
        self.dis.timp_raspuns = 1.5
        fir = self.dis.trimite("EXPIRA", ["claude"])["fir"]
        with self.assertRaisesRegex(BlockingIOError, "răspunde deja"):
            Discutii(self.dosar).trimite("Altă discuție", ["claude"])
        alta = self.dis.trimite("COTA", ["codex"])["fir"]
        self.assertEqual(self.raspunsuri(alta)[0]["text"], COTA)
        r = self.raspunsuri(fir)[0]
        self.assertEqual(r["stare"], "expirat")
        self.assertIn("Timpul de răspuns a expirat", r["text"])
        self.dis.trimite("COTA", ["claude"], fir)
        self.assertEqual(self.raspunsuri(fir)[-1]["text"], COTA)

    def test_avertismentul_429_nu_inlocuieste_raspunsul_bun(self):
        # Sarcina 149: un răspuns terminat bine rămâne răspunsul, chiar cu o linie de tip 429 în stderr.
        fir = self.dis.trimite("AVERTISMENT", list(AGENTI))["fir"]
        for m in self.raspunsuri(fir):
            self.assertEqual((m["stare"], m["text"]), ("gata", m["autor"] + TEXT_INTEGRAL))

    def test_nume_cale_si_limite(self):
        fir = self.dis.trimite("../ /\t\x00 😺 Întrebare / #1", ["codex"])["fir"]
        self.termina(fir)
        self.assertRegex(fir, r"^\d{8}-\d{6}-intrebare-1-[a-f0-9]+$")
        self.assertEqual(self.dis.cale(fir).parent, self.dosar / "Echipa/Discutii")
        with self.assertRaisesRegex(ValueError, "Nume de fir"):
            self.dis.vezi("../../Jurnal.md")
        with self.assertRaisesRegex(ValueError, "16 KB"):
            self.dis.trimite("ă" * (LIMITA_TEXT // 2 + 1), ["codex"])
        self.dis.trimite("ă" * (LIMITA_TEXT // 2), ["codex"], fir)
        self.termina(fir)
        self.assertEqual([f["fir"] for f in self.dis.vezi()["fire"]], [fir])


if __name__ == "__main__":
    unittest.main()
