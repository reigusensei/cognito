#!/usr/bin/env python3
"""Proba punții MCP pentru Claude Desktop (sarcina 60): puntea ca proces, cu HOME de probă și fără voie să atingă
dosarul Cognito de probă sau Echipa/ (paza: un audit hook care refuză orice deschidere de acolo), panoul de probă
servind apelurile cu codul din mcp_cognito.py.

Unde sandboxul refuză ascultarea pe un socket (EPERM), proba cap-la-cap se sare, iar legătura punte–panou trece
printr-un socketpair, cu aceeași cerere și același server."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

ECHIPA = Path(__file__).resolve().parent
sys.path.insert(0, str(ECHIPA))
import dirijor  # noqa: E402
import mcp_cognito  # noqa: E402

PYTHON = "/usr/bin/python3" if Path("/usr/bin/python3").exists() else sys.executable
PAZA = """import os, runpy, sys
interzise = tuple(p for p in sys.argv[1].split(os.pathsep) if p)
def paza(ev, args):
    if ev in ("open", "os.listdir", "os.scandir", "os.chdir", "os.mkdir", "os.rename", "os.remove", "socket.connect"):
        for a in args:
            if isinstance(a, tuple):
                a = a[0] if a else None
            if isinstance(a, (str, bytes, os.PathLike)):
                cale = os.path.abspath(os.fsdecode(a))
                if any(cale == p or cale.startswith(p + os.sep) for p in interzise):
                    sys.stderr.write("ACCES INTERZIS: %s %s\\n" % (ev, cale))
                    sys.stderr.flush()
                    raise PermissionError(1, "Operation not permitted", cale)
sys.addaudithook(paza)
sys.argv = sys.argv[2:]
runpy.run_path(sys.argv[0], run_name="__main__")
"""


def poate_asculta(dosar):
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        s.bind(str(dosar / "proba.sock"))
        return True
    except PermissionError:
        return False
    finally:
        s.close()
        (dosar / "proba.sock").unlink(missing_ok=True)


class ProbePunte(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="cognito-punte-", dir="/tmp")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.dosar = self.tmp / "Cognito"
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.coada = self.dosar / "Echipa/Coada"
        (self.coada / "ciorne").mkdir(parents=True)
        (self.coada / "stare").mkdir()
        (self.coada / "_comun.md").write_text("Reguli de probă.\n", encoding="utf-8")
        (self.coada / "stare/tablou.json").write_text(json.dumps({
            "actualizat": "2026-12-11T21:00:00+02:00", "pauza": False,
            "de_decis": [{"fel": "reia", "sarcina": "8", "titlu": "Fără scrieri", "text": "`8-x` a eșuat"}],
            "coada": {"stare": "Running", "automat": False, "joburi": []}}), encoding="utf-8")
        (self.coada / "8-x.md").write_text(
            f"Lucrător: claude\nEfort: high\nDosar: {self.dosar}\n\n# Sarcina 8: X\n\nText.\n", encoding="utf-8")
        (self.coada / "ciorne/12-o-ciorna.md").write_text(
            f"Lucrător: codex\nEfort: high\nDosar: {self.dosar}\n\n# Sarcina 12: O ciornă\n", encoding="utf-8")
        (self.dosar / "Echipa/Jurnal.md").write_text("# Jurnal\n\n## 2026-12-11 — A → B: unu\nText unu.\n",
                                                     encoding="utf-8")
        binare = self.tmp / "bin"
        binare.mkdir()
        for nume, sursa in (("pueue", "import sys; print('pueue lipsește în probă', file=sys.stderr); sys.exit(1)"),
                            ("pueued", "import sys; sys.exit(1)"), ("agy", "import sys; sys.exit(1)"),
                            ("ccusage", "print('{}')"), ("osascript", "pass"), ("pgrep", "raise SystemExit(1)")):
            (binare / nume).write_text(f"#!{sys.executable}\n{sursa}\n")
            (binare / nume).chmod(0o700)
        # Sarcina 69: HOME de probă pe toată proba și fără COGNITO_PUNTE moștenit, ca nimic să nu ajungă în
        # ~/.cognito/ real, nici dintr-o scăpare.
        mediu = patch.dict(os.environ, {"PATH": f"{binare}:{os.environ['PATH']}", "COGNITO_FARA_ANUNT": "1",
                                        "COGNITO_FARA_PANOU": "1", "COGNITO_CODEXBAR": "", "HOME": str(self.home)})
        mediu.start()
        self.addCleanup(mediu.stop)
        os.environ.pop("COGNITO_PUNTE", None)
        # Copia de probă a punții stă în afara HOME de probă: un ~/.cognito/ apărut acolo ar fi o scăpare.
        self.punte = mcp_cognito.instaleaza_punte(self.tmp / "punte")
        self.addCleanup(lambda: self.assertFalse((self.home / ".cognito").exists(), "proba a atins ~/.cognito/"))
        self.d = dirijor.Dirijor(self.dosar)
        self.panou = dirijor.Panou(self.d, "cod-pagina", 0)
        reimprospatare = patch.object(dirijor.Panou, "reimprospateaza")
        reimprospatare.start()
        self.addCleanup(reimprospatare.stop)
        self.paza = self.tmp / "paza.py"
        self.paza.write_text(PAZA, encoding="utf-8")

    # --- puntea ca proces --------------------------------------------------------------------
    def porneste_puntea(self, *argumente):
        interzise = os.pathsep.join((str(self.dosar), str(ECHIPA), str(ECHIPA.parent)))
        p = subprocess.Popen([PYTHON, "-I", str(self.paza), interzise, str(self.punte / "punte_mcp.py"),
                              *argumente], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             cwd=self.home, env={"HOME": str(self.home), "PATH": "/usr/bin:/bin"})

        def opreste():
            p.stdin.close()
            if p.poll() is None:
                try:
                    p.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait()
            p.stdout.close()
            err = p.stderr.read().decode()
            p.stderr.close()
            self.assertNotIn("ACCES INTERZIS", err)
        self.addCleanup(opreste)
        p.id_ = 0
        return p

    def cere(self, p, metoda, params=None):
        p.id_ += 1
        p.stdin.write((json.dumps({"jsonrpc": "2.0", "id": p.id_, "method": metoda,
                                   **({"params": params} if params is not None else {})}) + "\n").encode())
        p.stdin.flush()
        linie = p.stdout.readline()
        self.assertTrue(linie, p.stderr.read().decode() if p.poll() is not None else "fără răspuns")
        r = json.loads(linie)
        self.assertEqual(p.id_, r["id"])
        return r

    def unealta(self, p, nume, **argumente):
        r = self.cere(p, "tools/call", {"name": nume, "arguments": argumente})["result"]
        return r["isError"], r["content"][0]["text"]

    def test_instalarea(self):
        self.assertEqual(0o700, stat.S_IMODE(self.punte.stat().st_mode))
        for nume in ("punte_mcp.py", "unelte.json", "cod"):
            self.assertEqual(0o600, stat.S_IMODE((self.punte / nume).stat().st_mode), nume)
        self.assertEqual((ECHIPA / "punte_mcp.py").read_bytes(), (self.punte / "punte_mcp.py").read_bytes())
        self.assertEqual(mcp_cognito.UNELTE, json.loads((self.punte / "unelte.json").read_text())["tools"])
        cod = (self.punte / "cod").read_text()
        (self.punte / "punte_mcp.py").write_text("# veche\n")
        os.chmod(self.punte, 0o755)
        mcp_cognito.instaleaza_punte(self.punte)
        self.assertEqual((ECHIPA / "punte_mcp.py").read_bytes(), (self.punte / "punte_mcp.py").read_bytes())
        self.assertEqual(cod, (self.punte / "cod").read_text())                 # codul rămâne
        self.assertEqual(0o700, stat.S_IMODE(self.punte.stat().st_mode))
        (self.tmp / "legatura").symlink_to(self.tmp / "altundeva", target_is_directory=True)
        (self.tmp / "altundeva").mkdir()
        with self.assertRaises(OSError):
            mcp_cognito.instaleaza_punte(self.tmp / "legatura")
        self.assertEqual([], list((self.tmp / "altundeva").iterdir()))
        self.assertFalse((self.home / "Library").exists())                     # configurația Claude neatinsă

    def test_puntea_fara_panou(self):
        p = self.porneste_puntea()
        self.assertEqual(-32601, self.cere(p, "server/discover")["error"]["code"])
        r = self.cere(p, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                        "clientInfo": {"name": "proba", "version": "0"}})["result"]
        self.assertEqual(("2025-06-18", "cognito"), (r["protocolVersion"], r["serverInfo"]["name"]))
        self.assertEqual(mcp_cognito.INSTRUCTIUNI, r["instructions"])
        self.assertEqual("2025-11-25", self.cere(p, "initialize", {"protocolVersion": "1999"})["result"]
                         ["protocolVersion"])
        self.assertEqual({}, self.cere(p, "ping")["result"])
        self.assertEqual(mcp_cognito.UNELTE, self.cere(p, "tools/list")["result"]["tools"])
        eroare, text = self.unealta(p, "stare")
        self.assertTrue(eroare)
        self.assertTrue(text.startswith("Coada e oprită; pornește-o din panou sau din Terminal"), text)
        self.assertEqual(-32602, self.cere(p, "tools/call", {"name": "bash", "arguments": {}})["error"]["code"])
        p.stdin.write(b"nu e json\n")
        p.stdin.flush()
        self.assertEqual(-32700, json.loads(p.stdout.readline())["error"]["code"])
        # Fără lista uneltelor și fără cod (panoul n-a pornit niciodată): puntea tot răspunde.
        (self.punte / "unelte.json").unlink()
        (self.punte / "cod").unlink()
        self.assertEqual("2025-06-18", self.cere(p, "initialize", {"protocolVersion": "2025-06-18"})["result"]
                         ["protocolVersion"])
        self.assertEqual([], self.cere(p, "tools/list")["result"]["tools"])
        self.assertTrue(self.unealta(p, "stare")[1].startswith("Coada e oprită"))

    def test_puntea_mesaje_stricate(self):
        """Sarcina 66: aceleași intrări stricate ca la mcp_cognito.py; puntea răspunde cu eroare și continuă."""
        p = self.porneste_puntea()
        adanc = 1
        for _ in range(40):
            adanc = [adanc]
        for caz, (date, cod, id_) in {
                "name listă": (b'{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":["stare"]}}',
                               -32602, 5),
                "id cu surogat izolat": (b'{"jsonrpc":"2.0","id":"\\ud800","method":"ping"}', -32600, None),
                "id obiect": (b'{"jsonrpc":"2.0","id":{"a":1},"method":"ping"}', -32600, None),
                "imbricare peste interpretor": (b"[" * 200000 + b"]" * 200000, -32700, None),
                "imbricare peste limită": (json.dumps({"jsonrpc": "2.0", "id": 8, "method": "ping",
                                                       "params": {"x": adanc}}).encode(), -32600, None),
                "mesaj prea mare": (b'{"x":"' + b"a" * (5 * 1024 * 1024) + b'"}', -32600, None)}.items():
            p.stdin.write(date + b"\n")
            p.stdin.flush()
            r = json.loads(p.stdout.readline())
            self.assertEqual((cod, id_), (r["error"]["code"], r.get("id")), caz)
            self.assertEqual({}, self.cere(p, "ping")["result"], caz)
        self.assertIsNone(p.poll())

    def test_panoul_cereri_stricate(self):
        """Sarcina 66: și partea panoului a punții (ServerPunte) refuză curat cererile stricate."""
        server = self.server_punte()
        cod = (self.punte / "cod").read_text().strip()
        self.assertEqual({"eroare": "Cod lipsă sau greșit."}, self.trimite_brut(server, b"[" * 200000 + b"\n"))
        self.assertEqual({"eroare": "Cerere nevalidă."}, self.trimite_brut(
            server, json.dumps({"cod": cod, "unealta": "jurnal", "argumente": {"\ud800": 1}}).encode() + b"\n"))
        self.assertEqual({"eroare": "Unealtă necunoscută: ['jurnal']."}, self.trimite_brut(
            server, json.dumps({"cod": cod, "unealta": ["jurnal"], "argumente": {}}).encode() + b"\n"))
        r = self.trimite_brut(server, json.dumps({"cod": cod, "unealta": "sarcina_noua", "argumente": {
            "numar": "59", "nume": "x", "antet": {"Lucrător": "claude", "Dosar": ".."}, "titlu": "t",
            "text": "t"}}).encode() + b"\n")
        self.assertTrue(r["rezultat"]["isError"])
        self.assertIn("doar dosarul Cognito", r["rezultat"]["content"][0]["text"])
        self.assertEqual(["12-o-ciorna.md"], [x.name for x in (self.coada / "ciorne").iterdir()])
        self.assertIsNone(self.panou.ultima)

    # --- legătura punte–panou, fără ascultare (socketpair) ----------------------------------
    def server_punte(self):
        cognito = mcp_cognito.Cognito(self.dosar, self.panou)
        self.assertIs(self.panou, cognito.panou)                              # același lacăt ca pagina
        server = mcp_cognito.ServerPunte(self.punte / "mcp.sock", cognito, self.punte / "cod", leaga=False)
        self.addCleanup(server.server_close)
        return server

    def trimite_brut(self, server, date):
        client, capat = socket.socketpair()
        # Ca serverul adevărat (shutdown_request): după răspuns, capătul lui se închide.
        fir = threading.Thread(target=lambda: (server.finish_request(capat, ""), capat.close()))
        fir.start()
        # Sarcina 69: fără excepții înghițite. Și la cererea prea mare, serverul citește restul înainte să
        # închidă, deci scrierea se termină și răspunsul vine fără ECONNRESET (pe Linux, un socket Unix închis
        # cu date necitite îi dă clientului ECONNRESET după răspuns).
        client.sendall(date)
        client.shutdown(socket.SHUT_WR)
        raspuns = b""
        while True:
            bucata = client.recv(65536)
            if not bucata:
                break
            raspuns += bucata
        fir.join()
        client.close()
        return json.loads(raspuns)

    def modul_punte(self):
        spec = importlib.util.spec_from_file_location("punte_proba", self.punte / "punte_mcp.py")
        modul = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modul)
        return modul

    def test_legatura_prin_socketpair(self):
        server = self.server_punte()
        punte = self.modul_punte()
        self.assertEqual(str(self.punte / "mcp.sock"), punte.SOCKET)

        class Client:
            def __init__(self, *a, **k):
                self.s, capat = socket.socketpair()
                threading.Thread(target=lambda: (server.finish_request(capat, ""), capat.close())).start()

            def connect(self, adresa):
                assert adresa == punte.SOCKET

            def __getattr__(self, nume):
                return getattr(self.s, nume)

        with patch.object(punte, "socket_nou", Client):
            r = punte.apel_panou("stare", {"reimprospateaza": False})
            self.assertFalse(r["isError"], r)
            self.assertEqual("8", json.loads(r["content"][0]["text"])["de_decis"][0]["sarcina"])
            r = punte.apel_panou("jurnal", {"n": 1})
            self.assertIn("unu", r["content"][0]["text"])
            r = punte.apel_panou("porneste_ciorna", {"sarcina": "12"})            # acțiune, prin panou
            self.assertFalse(r["isError"], r)
            self.assertIn("Ciorna 12 a intrat în coadă", json.loads(r["content"][0]["text"])["text"])
            self.assertTrue((self.coada / "12-o-ciorna.md").is_file())
            self.assertEqual("ciorna", self.panou.ultima["actiune"])
            # Paza panoului rămâne aceeași.
            r = punte.apel_panou("reia", {"sarcina": "12"})
            self.assertTrue(r["isError"])
            self.assertIn("nu așteaptă această decizie", r["content"][0]["text"])
            self.assertTrue(punte.apel_panou("porneste_coada", {"sarcina": "8"})["isError"])
            self.assertTrue(punte.apel_panou("stare", {"comanda": "rm -rf /"})["isError"])
            r = punte.apel_panou("sarcina_noua", {"numar": "59", "nume": "../../Sistem/x", "antet": {"Lucrător": "x"},
                                                  "titlu": "t", "text": "t"})
            self.assertTrue(r["isError"])
            self.assertFalse((self.coada / "ciorne/59-x.md").exists())
            r = punte.apel_panou("bash", {})
            self.assertTrue(r["isError"])
            self.assertIn("Unealtă necunoscută", r["content"][0]["text"])
            # Cod greșit în punte: panoul refuză, nu execută.
            (self.tmp / "cod-gresit").write_text("x" * 43)
            with patch.object(punte, "COD", str(self.tmp / "cod-gresit")):
                r = punte.apel_panou("opreste_coada", {})
            self.assertTrue(r["isError"])
            self.assertIn("Cod lipsă sau greșit", r["content"][0]["text"])
        self.assertEqual("ciorna", self.panou.ultima["actiune"])                # opreste_coada n-a rulat

    def test_refuzuri_fara_cod(self):
        server = self.server_punte()
        cod = (self.punte / "cod").read_text().strip()
        actiune = {"unealta": "opreste_coada", "argumente": {}}
        for caz, cerere in (("fără cod", actiune), ("cod greșit", {**actiune, "cod": cod[:-1] + "!"}),
                            ("cod gol", {**actiune, "cod": ""}), ("cod nu e text", {**actiune, "cod": [cod]})):
            self.assertEqual({"eroare": "Cod lipsă sau greșit."},
                             self.trimite_brut(server, json.dumps(cerere).encode() + b"\n"), caz)
        self.assertEqual({"eroare": "Cod lipsă sau greșit."}, self.trimite_brut(server, b"nu e json\n"))
        mare = json.dumps({"cod": cod, "unealta": "jurnal", "argumente": {"x": "a" * (2 * 1024 * 1024)}})
        self.assertEqual({"eroare": "Cerere prea mare."}, self.trimite_brut(server, mare.encode() + b"\n"))
        (self.punte / "cod").unlink()                                          # fără fișier: nimic nu trece
        self.assertEqual({"eroare": "Cod lipsă sau greșit."},
                         self.trimite_brut(server, json.dumps({**actiune, "cod": ""}).encode() + b"\n"))
        self.assertIsNone(self.panou.ultima)
        (self.punte / "cod").write_text(cod + "\n")
        r = self.trimite_brut(server, json.dumps({"cod": cod, "unealta": "jurnal", "argumente": {"n": 1}}).encode()
                              + b"\n")
        self.assertFalse(r["rezultat"]["isError"], r)

    # --- legarea lui Claude Desktop -----------------------------------------------------------
    def test_leaga(self):
        config = self.home / "Library/Application Support/Claude/claude_desktop_config.json"
        config.parent.mkdir(parents=True)
        vechi = {"globalShortcut": "Alt+Space",
                 "mcpServers": {"altul": {"command": "node", "args": ["x.js"]},
                                "cognito": {"command": "/usr/bin/python3", "args": ["/Users/x/Desktop/mcp.py"],
                                            "env": {"PATH": "/usr/bin"}}}}
        config.write_text(json.dumps(vechi), encoding="utf-8")
        config.chmod(0o644)
        p = self.porneste_puntea("--leaga")
        self.assertEqual(0, p.wait(timeout=30), p.stderr.read().decode())
        nou = json.loads(config.read_text(encoding="utf-8"))
        self.assertEqual({"command": PYTHON if PYTHON == "/usr/bin/python3" else nou["mcpServers"]["cognito"]
                          ["command"], "args": [str(self.punte / "punte_mcp.py")]}, nou["mcpServers"]["cognito"])
        self.assertEqual(vechi["mcpServers"]["altul"], nou["mcpServers"]["altul"])
        self.assertEqual("Alt+Space", nou["globalShortcut"])
        self.assertEqual(vechi, json.loads(Path(f"{config}.inainte-de-punte").read_text()))
        self.assertEqual(0o644, stat.S_IMODE(config.stat().st_mode))
        config.write_text("{ stricat")
        p = self.porneste_puntea("--leaga")
        self.assertEqual(1, p.wait(timeout=30))
        self.assertEqual("{ stricat", config.read_text())
        config.unlink()
        p = self.porneste_puntea("--leaga")
        self.assertEqual(0, p.wait(timeout=30))
        self.assertEqual(["cognito"], list(json.loads(config.read_text())["mcpServers"]))

    # --- panoul: puntea doar pentru Cognito-ul adevărat sau la cerere -------------------------
    def test_panoul_de_proba_nu_atinge_cognito_real(self):
        with patch.dict(os.environ, {"HOME": str(self.tmp / "alt-home")}):
            os.environ.pop("COGNITO_PUNTE", None)
            self.assertIsNone(self.d.porneste_punte(self.panou))
        self.assertFalse((self.tmp / "alt-home").exists())

    def test_dosarul_puntii_se_citeste_la_fiecare_pornire(self):
        """Sarcina 69: COGNITO_PUNTE și HOME se citesc la apel, nu la importul modulului (altfel proba cap-la-cap
        asculta în ~/.cognito/ real, iar pe Linux citea drepturile socketului ei rămas: 755)."""
        self.assertEqual(self.home / ".cognito", mcp_cognito.dosar_punte_implicit())   # HOME de acum
        with patch.dict(os.environ, {"COGNITO_PUNTE": str(self.tmp / "alta-punte")}):
            self.assertEqual(self.tmp / "alta-punte", mcp_cognito.dosar_punte_implicit())
            self.assertEqual(self.tmp / "alta-punte", mcp_cognito.instaleaza_punte())
        self.assertFalse((self.home / ".cognito").exists())

    def test_cererea_prea_mare_primeste_raspunsul_intreg(self):
        """Sarcina 69: și prin clientul punții, o cerere peste limită primește „Cerere prea mare.”, nu o
        legătură ruptă."""
        server = self.server_punte()
        punte = self.modul_punte()

        class Client:
            def __init__(self, *a, **k):
                self.s, capat = socket.socketpair()
                threading.Thread(target=lambda: (server.finish_request(capat, ""), capat.close())).start()

            def connect(self, adresa):
                pass

            def __getattr__(self, nume):
                return getattr(self.s, nume)

        with patch.object(punte, "socket_nou", Client):
            r = punte.apel_panou("jurnal", {"x": "a" * (2 * 1024 * 1024)})
        self.assertTrue(r["isError"])
        self.assertIn("Cerere prea mare", r["content"][0]["text"])

    def test_semnatura_panoului_urmareste_puntea(self):
        self.assertEqual(3, len(dirijor.FISIERE_PANOU))
        self.assertIn(ECHIPA / "punte_mcp.py", dirijor.FISIERE_PANOU)
        self.assertIn(ECHIPA / "mcp_cognito.py", dirijor.FISIERE_PANOU)

    # --- cap la cap, cu socketul real (sărită unde sandboxul refuză ascultarea) ---------------
    def test_cap_la_cap(self):
        if not poate_asculta(self.tmp):
            self.skipTest("sandboxul refuză ascultarea pe un socket Unix (EPERM)")
        cale = self.punte / "mcp.sock"
        ramas = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)              # socket rămas de la un panou oprit
        ramas.bind(str(cale))
        ramas.close()
        vechi = os.umask(0)                                                    # drepturile nu depind de umask
        try:
            with patch.dict(os.environ, {"COGNITO_PUNTE": str(self.punte)}):
                opreste = self.d.porneste_punte(self.panou)
        finally:
            os.umask(vechi)
        self.assertIsNotNone(opreste)
        self.assertTrue(stat.S_ISSOCK(os.lstat(cale).st_mode))
        self.assertEqual(0o600, stat.S_IMODE(os.lstat(cale).st_mode))
        self.assertFalse((self.home / ".cognito").exists())
        with self.assertRaises(OSError):                                       # al doilea panou nu-l fură
            mcp_cognito.porneste_punte(self.panou, self.punte)
        p, q = self.porneste_puntea(), self.porneste_puntea()                  # două instanțe deodată
        self.assertEqual(mcp_cognito.UNELTE, self.cere(p, "tools/list")["result"]["tools"])
        eroare, text = self.unealta(p, "stare", reimprospateaza=False)
        self.assertFalse(eroare, text)
        self.assertFalse(self.unealta(q, "jurnal", n=1)[0])
        eroare, text = self.unealta(q, "porneste_ciorna", sarcina="12")
        self.assertFalse(eroare, text)
        self.assertTrue((self.coada / "12-o-ciorna.md").is_file())
        opreste()
        self.assertFalse(cale.exists())
        eroare, text = self.unealta(p, "stare")
        self.assertTrue(eroare)
        self.assertTrue(text.startswith("Coada e oprită"), text)


if __name__ == "__main__":
    unittest.main()
