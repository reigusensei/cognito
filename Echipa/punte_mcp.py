#!/usr/bin/env python3
"""Puntea MCP Cognito pentru Claude Desktop (sarcina 60), doar cu biblioteca standard (merge și cu Python 3.9).

Claude Desktop pornește serverele MCP fără dreptul aplicației la folderele protejate de macOS (Desktop, Documents),
așa că nu poate rula `Echipa/mcp_cognito.py` din Desktop. Puntea stă în ~/.cognito/ (copia o pune și o ține la zi
panoul dirijorului, la pornire) și nu citește nimic din Desktop: răspunde singură la `initialize` și `tools/list`
(lista uneltelor, din `unelte.json`, scrisă tot de panou) și trimite fiecare apel de unealtă panoului, prin socketul
Unix `mcp.sock` din același folder (drepturi doar pentru utilizator), cu codul din `cod` (0600). Panoul îl execută cu
codul lui `mcp_cognito.py` și întoarce rezultatul. Dacă panoul nu rulează, apelul întoarce un mesaj clar.

    /usr/bin/python3 ~/.cognito/punte_mcp.py          # serverul MCP prin stdio (îl pornește Claude Desktop)
    /usr/bin/python3 ~/.cognito/punte_mcp.py --leaga  # o dată: intrarea `cognito` din Claude Desktop trece pe punte
"""
import errno
import json
import os
import socket
import sys
import tempfile
import threading

DOSAR = os.path.dirname(os.path.abspath(__file__))
SOCKET = os.path.join(DOSAR, "mcp.sock")
COD = os.path.join(DOSAR, "cod")
UNELTE = os.path.join(DOSAR, "unelte.json")
VERSIUNI = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
OPRITA = "Coada e oprită; pornește-o din panou sau din Terminal (`python3 Echipa/dirijor.py panou`)."
TIMP_LEGATURA = 10                 # secunde pentru conectare și trimiterea cererii
TIMP_APEL = 1000                   # o acțiune a panoului poate dura până la 900 s
LIMITA_RASPUNS = 8 * 1024 * 1024
CONFIG_DESKTOP = "~/Library/Application Support/Claude/claude_desktop_config.json"
# Sarcina 66: aceleași limite ca în mcp_cognito.py; puntea nu importă nimic din Cognito, deci le are pe ale ei.
LIMITA_MESAJ = 4 * 1024 * 1024
ADANCIME_MAXIMA = 32


def problema_json(valoare):
    """None dacă mesajul decodat se poate trata; altfel motivul (imbricare prea adâncă, surogat Unicode izolat)."""
    stiva = [(valoare, 1)]
    while stiva:
        v, adancime = stiva.pop()
        if adancime > ADANCIME_MAXIMA:
            return "imbricare mai adâncă de %d" % ADANCIME_MAXIMA
        if isinstance(v, dict):
            stiva.extend((x, adancime + 1) for x in v.values())
            stiva.extend((k, adancime) for k in v)
        elif isinstance(v, list):
            stiva.extend((x, adancime + 1) for x in v)
        elif isinstance(v, str):
            try:
                v.encode("utf-8")
            except UnicodeEncodeError:
                return "text cu surogat Unicode izolat"
    return None


def id_valid(id_):
    return id_ is None or isinstance(id_, str) or (isinstance(id_, (int, float)) and not isinstance(id_, bool))


def linii_limitate(intrare, limita=LIMITA_MESAJ):
    """Liniile intrării; o linie mai lungă decât limita se sare întreagă și apare ca None."""
    while True:
        linie = intrare.readline(limita + 1)
        if not linie:
            return
        if len(linie) > limita and not linie.endswith(b"\n"):
            while True:
                rest = intrare.readline(limita + 1)
                if not rest or rest.endswith(b"\n"):
                    break
            yield None
            continue
        yield linie


def citeste_unelte():
    """Ce a scris panoul la instalare; fără fișier, puntea pornește tot, cu lista goală."""
    try:
        with open(UNELTE, encoding="utf-8") as f:
            date = json.load(f)
    except (OSError, ValueError):
        date = {}
    return date if isinstance(date, dict) else {}


def text_eroare(text):
    return {"content": [{"type": "text", "text": text}], "isError": True}


def socket_nou():
    return socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)


def apel_panou(nume, argumente):
    """Rezultatul `tools/call` pentru o unealtă, de la panou; orice eșec al legăturii devine un rezultat cu isError."""
    try:
        with open(COD, encoding="utf-8") as f:
            cod = f.read().strip()
    except OSError:
        return text_eroare(OPRITA)
    cerere = json.dumps({"cod": cod, "unealta": nume, "argumente": argumente}, ensure_ascii=False) + "\n"
    s = socket_nou()
    try:
        s.settimeout(TIMP_LEGATURA)
        try:
            s.connect(SOCKET)
        except OSError as e:
            if e.errno in (errno.ENOENT, errno.ECONNREFUSED):
                return text_eroare(OPRITA)
            return text_eroare(f"{OPRITA} Puntea nu ajunge la panou: {e.strerror or e}.")
        try:
            s.sendall(cerere.encode("utf-8"))
            s.shutdown(socket.SHUT_WR)
            s.settimeout(TIMP_APEL)
            bucati, marime = [], 0
            while True:
                bucata = s.recv(65536)
                if not bucata:
                    break
                marime += len(bucata)
                if marime > LIMITA_RASPUNS:
                    return text_eroare("Răspunsul panoului e prea mare.")
                bucati.append(bucata)
        except socket.timeout:
            return text_eroare(f"Panoul n-a răspuns în {TIMP_APEL // 60} minute; acțiunea poate rula încă. "
                               "Verifică cu unealta stare.")
        except OSError as e:
            return text_eroare(f"Legătura cu panoul s-a rupt: {e.strerror or e}. Verifică cu unealta stare.")
    finally:
        s.close()
    try:
        raspuns = json.loads(b"".join(bucati).decode("utf-8"))
    except ValueError:
        raspuns = None
    if isinstance(raspuns, dict) and isinstance(raspuns.get("rezultat"), dict):
        return raspuns["rezultat"]
    if isinstance(raspuns, dict) and isinstance(raspuns.get("eroare"), str):
        return text_eroare(f"Panoul a refuzat cererea: {raspuns['eroare']}")
    return text_eroare("Panoul a întors un răspuns nevalid (poate se repornește); încearcă din nou.")


class Punte:
    def __init__(self, intrare, iesire):
        self.intrare = intrare
        self.iesire = iesire
        self.scriere = threading.Lock()

    def trimite(self, mesaj):
        try:
            date = (json.dumps(mesaj, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
        except UnicodeEncodeError:
            date = (json.dumps(mesaj, ensure_ascii=True, separators=(",", ":")) + "\n").encode("ascii")
        with self.scriere:
            self.iesire.write(date)
            self.iesire.flush()

    @staticmethod
    def eroare(id_, cod, mesaj):
        return {"jsonrpc": "2.0", "id": id_, "error": {"code": cod, "message": mesaj}}

    def raspuns(self, mesaj):
        """Același protocol ca Server.raspuns din mcp_cognito.py; doar tools/call pleacă la panou."""
        if not isinstance(mesaj, dict) or mesaj.get("jsonrpc") != "2.0" or not isinstance(mesaj.get("method"), str):
            if isinstance(mesaj, dict) and "method" not in mesaj and ("result" in mesaj or "error" in mesaj):
                return None
            id_ = mesaj.get("id") if isinstance(mesaj, dict) else None
            return self.eroare(id_ if id_valid(id_) else None, -32600, "Cerere nevalidă.")
        if "id" not in mesaj:
            return None
        id_, metoda, params = mesaj["id"], mesaj["method"], mesaj.get("params") or {}
        if not id_valid(id_):
            return self.eroare(None, -32600, "id trebuie să fie șir, număr sau null.")
        if not isinstance(params, dict):
            return self.eroare(id_, -32602, "params trebuie să fie un obiect.")
        info = citeste_unelte()
        if metoda == "initialize":
            versiuni = info.get("versiuni") or list(VERSIUNI)
            cerut = params.get("protocolVersion")
            rezultat = {"protocolVersion": cerut if cerut in versiuni else versiuni[0],
                        "capabilities": {"tools": {"listChanged": False}},
                        "serverInfo": info.get("serverInfo") or {"name": "cognito", "title": "MCP Cognito",
                                                                 "version": "1.0"}}
            if info.get("instructions"):
                rezultat["instructions"] = info["instructions"]
        elif metoda == "ping":
            rezultat = {}
        elif metoda == "tools/list":
            rezultat = {"tools": info.get("tools") or []}
        elif metoda == "tools/call":
            nume = params.get("name")
            cunoscute = {u.get("name") for u in info.get("tools") or [] if isinstance(u, dict)}
            if not isinstance(nume, str) or (cunoscute and nume not in cunoscute):
                return self.eroare(id_, -32602, f"Unealtă necunoscută: {str(nume)[:100]!r}.")
            argumente = params.get("arguments")
            rezultat = apel_panou(nume, {} if argumente is None else argumente)
        else:
            return self.eroare(id_, -32601, f"Metodă necunoscută: {metoda}.")
        return {"jsonrpc": "2.0", "id": id_, "result": rezultat}

    def raspuns_sigur(self, mesaj):
        try:
            return self.raspuns(mesaj)
        except Exception as e:
            id_ = mesaj.get("id") if isinstance(mesaj, dict) else None
            return self.eroare(id_ if id_valid(id_) and problema_json(id_) is None else None, -32603,
                               "Eroare internă: %s." % type(e).__name__)

    def trateaza(self, mesaj):
        if isinstance(mesaj, list):
            raspunsuri = [r for r in map(self.raspuns_sigur, mesaj) if r is not None] if mesaj else \
                [self.eroare(None, -32600, "Lot gol.")]
            if raspunsuri:
                self.trimite(raspunsuri)
            return
        r = self.raspuns_sigur(mesaj)
        if r is not None:
            self.trimite(r)

    def ruleaza(self):
        fire = []
        for linie in linii_limitate(self.intrare):
            if linie is None:
                self.trimite(self.eroare(None, -32600, "Mesaj prea mare (peste %d octeți)." % LIMITA_MESAJ))
                continue
            if not linie.strip():
                continue
            try:
                mesaj = json.loads(linie)
            except (ValueError, RecursionError):
                self.trimite(self.eroare(None, -32700, "JSON nevalid."))
                continue
            motiv = problema_json(mesaj)
            if motiv:
                self.trimite(self.eroare(None, -32600, "Cerere nevalidă: %s." % motiv))
                continue
            if isinstance(mesaj, dict) and mesaj.get("method") == "tools/call":
                fir = threading.Thread(target=self.trateaza, args=(mesaj,))
                fir.start()
                fire.append(fir)
                fire = [f for f in fire if f.is_alive()]
            else:
                self.trateaza(mesaj)
        for fir in fire:
            fir.join()


def leaga():
    """Intrarea `cognito` din claude_desktop_config.json trece pe punte; restul fișierului rămâne cum e.
    Copia de dinainte: claude_desktop_config.json.inainte-de-punte."""
    cale = os.path.expanduser(CONFIG_DESKTOP)
    date, vechi = {}, None
    if os.path.exists(cale):
        with open(cale, "rb") as f:
            vechi = f.read()
        try:
            date = json.loads(vechi.decode("utf-8")) if vechi.strip() else {}
        except ValueError as e:
            print(f"{cale} nu e JSON valid ({e}); nu schimb nimic.", file=sys.stderr)
            return 1
    if not isinstance(date, dict) or not isinstance(date.setdefault("mcpServers", {}), dict):
        print(f"{cale} nu are forma așteptată (mcpServers trebuie să fie un obiect); nu schimb nimic.", file=sys.stderr)
        return 1
    python = "/usr/bin/python3" if os.path.exists("/usr/bin/python3") else sys.executable
    date["mcpServers"]["cognito"] = {"command": python, "args": [os.path.join(DOSAR, "punte_mcp.py")]}
    os.makedirs(os.path.dirname(cale), exist_ok=True)
    mod = 0o600
    if vechi is not None:
        mod = os.stat(cale).st_mode & 0o777
        with open(cale + ".inainte-de-punte", "wb") as f:
            f.write(vechi)
    fd, temporar = tempfile.mkstemp(prefix=".claude_desktop_config.", dir=os.path.dirname(cale))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(date, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.chmod(temporar, mod)
        os.replace(temporar, cale)
    except BaseException:
        os.unlink(temporar)
        raise
    print(f"Gata: „cognito” din Claude Desktop pornește acum puntea ({os.path.join(DOSAR, 'punte_mcp.py')})."
          + (f" Copia de dinainte: {cale}.inainte-de-punte." if vechi is not None else "")
          + " Închide Claude Desktop de tot (⌘Q) și deschide-l din nou.")
    return 0


def main():
    if sys.argv[1:] == ["--leaga"]:
        return leaga()
    if sys.argv[1:]:
        print(__doc__, file=sys.stderr)
        return 2
    Punte(sys.stdin.buffer, sys.stdout.buffer).ruleaza()
    return 0


if __name__ == "__main__":
    sys.exit(main())
