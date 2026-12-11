#!/usr/bin/env python3
"""Proba MCP Cognito (sarcina 55): serverul pornit ca proces, pe o copie (--dosar) în /tmp."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

SERVER = Path(__file__).with_name("mcp_cognito.py")
TABLOU = {
    "actualizat": "2026-12-11T21:00:00+02:00", "pauza": False,
    "de_decis": [{"fel": "reia", "sarcina": "8", "titlu": "Fără scrieri", "text": "`8-x` a eșuat"}],
    "agenti": [{"agent": "claude", "nume": "Claude", "acum": {"stare": "liber"}}],
    "coada": {"stare": "Running", "automat": False, "joburi": []},
    "ultimele_lucrari": [{"sarcina": "6", "pentru_andrei": "Gata, nimic de făcut."}],
}


class ProbeMcp(unittest.TestCase):
    def setUp(self):
        self.dosar = Path(tempfile.mkdtemp(prefix="cognito-mcp-", dir="/tmp")).resolve()
        self.addCleanup(shutil.rmtree, self.dosar, True)
        self.coada = self.dosar / "Echipa/Coada"
        (self.coada / "ciorne").mkdir(parents=True)
        (self.coada / "stare/8").mkdir(parents=True)
        (self.coada / "_comun.md").write_text("Reguli de probă.\n", encoding="utf-8")
        (self.coada / "stare/tablou.json").write_text(json.dumps(TABLOU, ensure_ascii=False), encoding="utf-8")
        (self.coada / "8-x.md").write_text(f"Lucrător: claude\nEfort: high\nDosar: {self.dosar}\n\n# Sarcina 8: X\n\nText.\n",
                                           encoding="utf-8")
        (self.coada / "stare/8/stare.json").write_text(json.dumps(
            {"faza": "esuat", "lucrator": "claude", "inceput": 1797000000.0, "pentru_andrei": "A eșuat; reia-o.",
             "incercari": [{"id": "a", "rezultat": "esec", "tokeni": 12}]}), encoding="utf-8")
        (self.coada / "ciorne/12-o-ciorna.md").write_text(
            f"Lucrător: codex\nEfort: high\nDosar: {self.dosar}\n\n# Sarcina 12: O ciornă\n", encoding="utf-8")
        (self.dosar / "Echipa/Jurnal.md").write_text(
            "# Jurnal\n\n## 2026-12-10 — A → B: unu\nText unu.\n\n## 2026-12-11 — B → A: doi\nText doi.\n",
            encoding="utf-8")
        # Programele din afară, înlocuite: fără Pueue, fără ccusage, fără notificări, fără CodexBar.
        binare = self.dosar / "bin"
        binare.mkdir()
        for nume, sursa in (("pueue", "import sys; print('pueue lipsește în probă', file=sys.stderr); sys.exit(1)"),
                            ("pueued", "import sys; sys.exit(1)"), ("agy", "import sys; sys.exit(1)"),
                            ("ccusage", "print('{}')"), ("osascript", "pass"), ("pgrep", "raise SystemExit(1)")):
            (binare / nume).write_text(f"#!{sys.executable}\n{sursa}\n")
            (binare / nume).chmod(0o700)
        env = dict(os.environ, PATH=f"{binare}:{os.environ['PATH']}", COGNITO_FARA_ANUNT="1",
                   COGNITO_FARA_PANOU="1", COGNITO_CODEXBAR="")
        self.proces = subprocess.Popen([sys.executable, str(SERVER), "--dosar", str(self.dosar)],
                                       stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                       env=env, cwd=self.dosar)
        self.addCleanup(self.opreste)
        self.id = 0

    def opreste(self):
        if self.proces.poll() is None:
            self.proces.stdin.close()
            try:
                self.proces.wait(timeout=60)
            except subprocess.TimeoutExpired:
                self.proces.kill()
                self.proces.wait()
        self.proces.stdout.close()
        self.proces.stderr.close()

    def trimite(self, mesaj):
        self.proces.stdin.write((json.dumps(mesaj) + "\n").encode())
        self.proces.stdin.flush()

    def cere(self, metoda, params=None):
        self.id += 1
        self.trimite({"jsonrpc": "2.0", "id": self.id, "method": metoda, **({"params": params} if params else {})})
        linie = self.proces.stdout.readline()
        self.assertTrue(linie, self.proces.stderr.read().decode() if self.proces.poll() is not None else "fără răspuns")
        raspuns = json.loads(linie)
        self.assertEqual(self.id, raspuns["id"])
        return raspuns

    def unealta(self, _unealta, **argumente):
        r = self.cere("tools/call", {"name": _unealta, "arguments": argumente})["result"]
        text = r["content"][0]["text"]
        return r["isError"], (json.loads(text) if not r["isError"] else text)

    def initializeaza(self, versiune="2025-06-18"):
        r = self.cere("initialize", {"protocolVersion": versiune, "capabilities": {},
                                     "clientInfo": {"name": "proba", "version": "0"}})["result"]
        self.trimite({"jsonrpc": "2.0", "method": "notifications/initialized"})
        return r

    def test_initialize_si_lista(self):
        # Claude Code sondează întâi cu server/discover: refuzul „metodă necunoscută” îl trimite la initialize.
        r = self.cere("server/discover")
        self.assertEqual(-32601, r["error"]["code"])
        r = self.initializeaza()
        self.assertEqual("2025-06-18", r["protocolVersion"])
        self.assertIn("tools", r["capabilities"])
        self.assertEqual("2025-11-25", self.initializeaza("1999-01-01")["protocolVersion"])
        self.assertEqual({}, self.cere("ping")["result"])
        unelte = {u["name"]: u for u in self.cere("tools/list")["result"]["tools"]}
        citiri = {"stare", "sarcina", "jurnal"}
        actiuni = {"porneste_coada", "opreste_coada", "porneste_ciorna", "reia", "reia_dupa_control", "inchide",
                   "sarcina_noua"}
        self.assertEqual(citiri | actiuni, set(unelte))
        for nume, u in unelte.items():
            self.assertEqual(nume in citiri, u["annotations"]["readOnlyHint"], nume)
            self.assertEqual(nume in actiuni, u["description"].startswith("ACȚIUNE"), nume)
            self.assertFalse(u["inputSchema"]["additionalProperties"])
        self.assertEqual(-32602, self.cere("tools/call", {"name": "bash", "arguments": {}})["error"]["code"])
        self.assertEqual(-32601, self.cere("resources/list")["error"]["code"])
        self.trimite({"jsonrpc": "2.0", "id": 99, "method": "tools/call"})      # fără nume: eroare, nu cădere
        self.assertIn("error", json.loads(self.proces.stdout.readline()))
        self.proces.stdin.write(b"nu e json\n")
        self.proces.stdin.flush()
        self.assertEqual(-32700, json.loads(self.proces.stdout.readline())["error"]["code"])

    def test_citiri(self):
        self.initializeaza()
        eroare, stare = self.unealta("stare")
        self.assertFalse(eroare, stare)
        self.assertEqual("8", stare["de_decis"][0]["sarcina"])
        self.assertEqual(["12"], [c["sarcina"] for c in stare["ciorne"]])
        self.assertLess(stare["vechime_secunde"], 30)
        eroare, s = self.unealta("sarcina", numar="8")
        self.assertFalse(eroare, s)
        self.assertEqual(["Lucrător: claude", "Efort: high", f"Dosar: {self.dosar}"], s["antet"])
        self.assertEqual(("coada", "Sarcina 8: X", True), (s["loc"], s["titlu"], s["citibila"]))
        self.assertEqual("A eșuat; reia-o.", s["pentru_andrei"])
        self.assertEqual("esuat", s["stare"]["faza"])
        self.assertTrue(s["stare"]["inceput"].startswith("2026-"))
        self.assertEqual(1, s["stare"]["incercari"]["numar"])
        self.assertEqual("reia", s["de_decis"][0]["fel"])
        self.assertEqual("ciorne", self.unealta("sarcina", numar="12")[1]["loc"])
        self.assertTrue(self.unealta("sarcina", numar="../8")[0])
        self.assertTrue(self.unealta("sarcina", numar="77")[0])
        eroare, j = self.unealta("jurnal", n=1)
        self.assertEqual((2, [{"intrare": 2, "titlu": "2026-12-11 — B → A: doi"}]), (j["din"], j["intrari"]))
        self.assertIn("Text unu.", self.unealta("jurnal", intrare=1)[1]["text"])
        self.assertTrue(self.unealta("jurnal", intrare=3)[0])
        self.assertTrue(self.unealta("jurnal", n="5")[0])
        self.assertTrue(self.unealta("stare", comanda="rm -rf /")[0])            # argument necunoscut: refuzat

    def test_tablou_vechi_se_rescrie(self):
        tablou = self.coada / "stare/tablou.json"
        os.utime(tablou, (time.time() - 3600, time.time() - 3600))
        self.initializeaza()
        eroare, stare = self.unealta("stare")
        self.assertFalse(eroare, stare)
        self.assertLess(stare["vechime_secunde"], 30, stare.get("nota"))       # rescris de `dirijor.py stare`
        self.assertTrue((self.dosar / "Echipa/Stare.md").is_file())

    def test_actiuni_pe_copie(self):
        self.initializeaza()
        eroare, r = self.unealta("porneste_ciorna", sarcina="12")
        self.assertFalse(eroare, r)
        self.assertIn("Ciorna 12 a intrat în coadă", r["text"])
        self.assertTrue((self.coada / "12-o-ciorna.md").is_file())
        self.assertFalse((self.coada / "ciorne/12-o-ciorna.md").exists())
        # Lista fixă a panoului: doar deciziile din tablou, motivul obligatoriu, fără argumente în plus.
        eroare, text = self.unealta("reia", sarcina="12")
        self.assertTrue(eroare)
        self.assertIn("nu așteaptă această decizie", text)
        self.assertTrue(self.unealta("inchide", sarcina="8", motiv="   ")[0])
        self.assertTrue(self.unealta("porneste_ciorna", sarcina="12; rm -rf ~")[0])
        self.assertTrue(self.unealta("porneste_coada", sarcina="8")[0])
        self.assertTrue(self.unealta("porneste_ciorna", sarcina="99")[0])

    def test_sarcina_noua(self):
        self.initializeaza()
        buna = {"numar": "58", "nume": "proba-noua", "antet": {"Lucrător": "claude", "Efort": "high",
                                                                "Depinde de": "8"},
                "titlu": "O probă", "text": "Ce e de făcut.\n"}
        eroare, r = self.unealta("sarcina_noua", **buna)
        self.assertFalse(eroare, r)
        f = self.coada / "ciorne/58-proba-noua.md"
        self.assertEqual("Lucrător: claude\nEfort: high\nDepinde de: 8\n\n# Sarcina 58: O probă\n\nCe e de făcut.\n",
                         f.read_text(encoding="utf-8"))
        self.assertFalse((self.coada / "58-proba-noua.md").exists())             # nu pornește
        self.assertEqual(["ciorne", "stare"], sorted(x.name for x in self.coada.iterdir() if x.is_dir()))
        self.assertEqual({"12-o-ciorna.md", "58-proba-noua.md"}, {x.name for x in (self.coada / "ciorne").iterdir()})
        refuzuri = {
            "nu se poate citi": {"antet": {"Lucrător": "nimeni"}},
            "număr folosit, ciornă": {"numar": "58", "nume": "alta"},
            "număr folosit, coadă": {"numar": "8"},
            "număr folosit, ciornă veche": {"numar": "12"},
            "cale cu ..": {"numar": "59", "nume": "../../Sistem/x"},
            "cale absolută": {"numar": "59", "nume": "/tmp/x"},
            "număr cu cale": {"numar": "59/../60"},
            "câmp necunoscut": {"numar": "59", "antet": {"Lucrător": "claude", "Comandă": "rm"}},
            "fără lucrător": {"numar": "59", "antet": {"Efort": "high"}},
            "antet pe mai multe rânduri": {"numar": "59", "antet": {"Lucrător": "claude\n# Titlu"}},
            "dependență nevalidă": {"numar": "59", "antet": {"Lucrător": "claude", "Depinde de": "../1"}},
            "text gol": {"numar": "59", "text": "  "},
        }
        for caz, schimbari in refuzuri.items():
            eroare, text = self.unealta("sarcina_noua", **{**buna, **schimbari})
            self.assertTrue(eroare, caz)
        self.assertIn("n-ar putea citi", self.unealta("sarcina_noua", **{**buna, "numar": "59",
                                                                          "antet": {"Lucrător": "nimeni"}})[1])
        self.assertEqual("Lucrător: claude\nEfort: high\nDepinde de: 8\n\n# Sarcina 58: O probă\n\nCe e de făcut.\n",
                         f.read_text(encoding="utf-8"))                         # nesuprascrisă
        self.assertEqual({"12-o-ciorna.md", "58-proba-noua.md"}, {x.name for x in (self.coada / "ciorne").iterdir()})
        self.assertFalse((self.dosar / "Sistem").exists())


if __name__ == "__main__":
    unittest.main()
