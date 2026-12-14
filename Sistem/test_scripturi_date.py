"""Probele defectelor din revizia scripturilor de date (sarcinile 116 și 117).

Rulează: cd Sistem && python3 -m unittest test_scripturi_date
Totul se face în foldere temporare; nicio probă nu atinge Cognito real.
"""
import argparse
import contextlib
import fcntl
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

AICI = Path(__file__).resolve().parent
sys.path.insert(0, str(AICI))

import apis  # noqa: E402
import harta  # noqa: E402
import importa  # noqa: E402
import pachet_verificare  # noqa: E402
import registru  # noqa: E402
import tyto  # noqa: E402


def scrie_json(cale, valoare):
    cale.parent.mkdir(parents=True, exist_ok=True)
    cale.write_text(json.dumps(valoare, ensure_ascii=False, indent=1), encoding="utf-8")


def dosar_cognito(radacina):
    """Un folder Cognito minim: Harta/Harta_cunoasterii.md și Sistem/."""
    (radacina / "Harta").mkdir(parents=True)
    (radacina / "Harta" / "Harta_cunoasterii.md").write_text("# Harta\n", encoding="utf-8")
    (radacina / "Sistem").mkdir()
    return radacina


@contextlib.contextmanager
def lacat_tinut(sistem):
    """Ține lacătul lui importa.py (flock pe folderul Sistem/), ca un import în curs."""
    fd = os.open(sistem, os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(fd)


class Baza(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="cognito-116-")
        self.tmp = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)


# ------------------------------------------------------------------ defectul 1

class ProbeDosar(Baza):
    """--dosar sau COGNITO_DIR fără Harta: eroare, nu folderul real al scriptului."""

    def setUp(self):
        super().setUp()
        self.real = dosar_cognito(self.tmp / "real")
        for p in AICI.glob("*.py"):
            if not p.name.startswith("test_"):
                shutil.copy(p, self.real / "Sistem" / p.name)
        self.copie = self.tmp / "copie"
        (self.copie / "Sistem").mkdir(parents=True)
        self.acasa = self.tmp / "acasa"
        self.acasa.mkdir()
        self.cwd = self.tmp / "cwd"
        self.cwd.mkdir()

    def ruleaza(self, *argv, env=None):
        mediu = {k: v for k, v in os.environ.items() if k != "COGNITO_DIR"}
        mediu.update({"HOME": str(self.acasa)}, **(env or {}))
        return subprocess.run([sys.executable, *argv], cwd=self.cwd, env=mediu, capture_output=True, text=True, timeout=60)

    def gaseste(self, script, explicit, env=None):
        cod = (f"import sys; sys.path.insert(0, {str(self.real / 'Sistem')!r}); import {script}; "
               f"print('GASIT', {script}.gaseste_dosar({explicit!r}))")
        return self.ruleaza("-c", cod, env=env)

    def test_dosar_dat_fara_harta_opreste_toate_scripturile(self):
        for script in ("apis", "tyto", "harta"):
            with self.subTest(script=script):
                r = self.gaseste(script, str(self.copie))
                self.assertNotEqual(0, r.returncode, r.stdout)
                self.assertNotIn("GASIT", r.stdout)
                self.assertIn("Harta", r.stderr)

    def test_cognito_dir_fara_harta_opreste_toate_scripturile(self):
        for script in ("apis", "tyto", "harta"):
            with self.subTest(script=script):
                r = self.gaseste(script, None, env={"COGNITO_DIR": str(self.copie)})
                self.assertNotEqual(0, r.returncode, r.stdout)
                self.assertNotIn("GASIT", r.stdout)

    def test_dosarul_bun_se_gaseste_in_continuare(self):
        for script in ("apis", "tyto", "harta"):
            with self.subTest(script=script):
                r = self.gaseste(script, str(self.real))
                self.assertEqual(0, r.returncode, r.stderr)
                self.assertIn(f"GASIT {self.real}", r.stdout)
                r = self.gaseste(script, None, env={"COGNITO_DIR": str(self.real)})
                self.assertIn(f"GASIT {self.real}", r.stdout)

    def test_apis_lot_cu_dosar_gresit_nu_scrie_in_folderul_real(self):
        r = self.ruleaza(str(self.real / "Sistem" / "apis.py"), "--dosar", str(self.copie), "lot", "Proba", "--surse", "s")
        self.assertNotEqual(0, r.returncode, r.stdout)
        self.assertFalse((self.real / "Sistem" / "registru_apis.json").exists())
        self.assertFalse((self.copie / "Sistem" / "registru_apis.json").exists())


# ------------------------------------------------------------------ defectul 2

def registru_mic():
    return {"elemente": [], "loturi": {"Proba#1": {"materie": "Proba", "nr": 1}}}


class ProbeScriereJson(Baza):
    def setUp(self):
        super().setUp()
        self.dosar = dosar_cognito(self.tmp / "cognito")
        self.sistem = self.dosar / "Sistem"
        self.reg = self.sistem / "registru_apis.json"
        scrie_json(self.reg, registru_mic())
        self.original = self.reg.read_bytes()
        mic = mock.patch.object(apis, "LACAT_ASTEPTARE_S", 0.2, create=True)
        mic.start()
        self.addCleanup(mic.stop)

    def copie_imposibila(self):
        (self.sistem / ".copii").write_text("nu e folder", encoding="utf-8")

    def test_registru_copie_ratata_opreste_scrierea(self):
        self.copie_imposibila()
        reg = apis.citeste_registru(self.dosar)
        reg["loturi"]["Proba#2"] = {"materie": "Proba", "nr": 2}
        with self.assertRaises(SystemExit) as ex, contextlib.redirect_stdout(io.StringIO()):
            apis.scrie_registru(self.dosar, reg)
        self.assertIn("copi", str(ex.exception))
        self.assertEqual(self.original, self.reg.read_bytes())

    def test_registru_asteapta_lacatul_importului(self):
        reg = apis.citeste_registru(self.dosar)
        reg["loturi"]["Proba#2"] = {"materie": "Proba", "nr": 2}
        with lacat_tinut(self.sistem), self.assertRaises(SystemExit):
            apis.scrie_registru(self.dosar, reg)
        self.assertEqual(self.original, self.reg.read_bytes())
        apis.scrie_registru(self.dosar, reg)   # după import, scrie
        self.assertIn("Proba#2", json.loads(self.reg.read_text(encoding="utf-8"))["loturi"])

    def test_registru_schimbat_intre_citire_si_scriere_nu_e_suprascris(self):
        reg = apis.citeste_registru(self.dosar)
        altul = registru_mic()
        altul["loturi"]["Import#1"] = {"materie": "Import", "nr": 1}
        scrie_json(self.reg, altul)   # importa.py a scris între timp
        reg["loturi"]["Proba#2"] = {"materie": "Proba", "nr": 2}
        with self.assertRaises(SystemExit):
            apis.scrie_registru(self.dosar, reg)
        self.assertIn("Import#1", json.loads(self.reg.read_text(encoding="utf-8"))["loturi"])

    def test_registru_scris_cu_fsync_si_fara_temporar_fix(self):
        (self.sistem / "registru_apis.json.tmp").mkdir()   # temporarul altui proces
        reg = apis.citeste_registru(self.dosar)
        reg["loturi"]["Proba#2"] = {"materie": "Proba", "nr": 2}
        with mock.patch.object(apis.os, "fsync", wraps=os.fsync) as fsync:
            apis.scrie_registru(self.dosar, reg)
        self.assertGreaterEqual(fsync.call_count, 2)   # fișierul și folderul
        self.assertIn("Proba#2", json.loads(self.reg.read_text(encoding="utf-8"))["loturi"])
        self.assertEqual([], [p.name for p in self.sistem.iterdir() if p.name.startswith(".registru_apis")])
        copii = list((self.sistem / ".copii").glob("registru_apis.*.json"))
        self.assertEqual([self.original], [c.read_bytes() for c in copii])

    def test_importa_asteapta_acelasi_lacat_si_spune_de_ce(self):
        import importa
        with lacat_tinut(self.sistem), self.assertRaisesRegex(importa.Eroare, "ocupat"):
            with importa.lacat(self.sistem):
                pass
        with importa.lacat(self.sistem), self.assertRaises(SystemExit):
            apis.scrie_registru(self.dosar, apis.citeste_registru(self.dosar))

    def test_lexic_copie_ratata_opreste_scrierea(self):
        lexic = self.sistem / "lexic.json"
        scrie_json(lexic, {"elemente": {}, "istoric": []})
        inainte = lexic.read_bytes()
        self.copie_imposibila()
        with self.assertRaises(SystemExit), contextlib.redirect_stdout(io.StringIO()):
            tyto.scrie_lexic(self.dosar, {"elemente": {"t:x": {"treapta": 2}}, "istoric": []})
        self.assertEqual(inainte, lexic.read_bytes())

    def test_lexic_scris_cu_fsync(self):
        lexic = self.sistem / "lexic.json"
        scrie_json(lexic, {"elemente": {}, "istoric": []})
        with mock.patch.object(apis.os, "fsync", wraps=os.fsync) as fsync:
            tyto.scrie_lexic(self.dosar, {"elemente": {"t:x": {"treapta": 2}}, "istoric": []})
        self.assertGreaterEqual(fsync.call_count, 2)
        self.assertIn("t:x", json.loads(lexic.read_text(encoding="utf-8"))["elemente"])


# ------------------------------------------------------------------ banca (defectele 2 și 4)

class BazaBanca(Baza):
    def setUp(self):
        super().setUp()
        self.dosar = dosar_cognito(self.tmp / "cognito")
        self.sistem = self.dosar / "Sistem"
        scrie_json(self.sistem / "registru_apis.json", {"elemente": [
            {"id": "t:satelit", "element": "satelit", "tip": "termen", "sens": "s", "materie": "Alfa"}], "loturi": {}})
        for m in ("Alfa", "Beta"):
            h = self.dosar / "Materii" / m / "Harta materiei.md"
            h.parent.mkdir(parents=True)
            h.write_text("1. Unu\n2. Doi\n3. Trei\n", encoding="utf-8")
        self.date = self.sistem / "date.json"
        scrie_json(self.date, {"versiune": 1, "banci": [
            {"materie": "Alfa", "nume": "Alfa – date", "module": {"1": "Unu", "2": "Doi"}, "itemi": [
                self.item("alfa-1-01", "1", "Câți sateliți are cromozomul 13", "doi"),
                {"id": "alfa-2-01", "modul": "2", "ref": "alfa-1-01"}]},
            {"materie": "Beta", "nume": "Beta – date", "module": {"1": "Unu"}, "itemi": [
                {"id": "beta-1-01", "modul": "1", "ref": "alfa-1-01"}]}]})
        self.original = self.date.read_bytes()
        mic = mock.patch.object(apis, "LACAT_ASTEPTARE_S", 0.2, create=True)
        mic.start()
        self.addCleanup(mic.stop)

    @staticmethod
    def item(id_, modul, intrebare, raspuns):
        return {"id": id_, "modul": modul, "tip": "valoare", "leg": "t:satelit", "intrebare": intrebare,
                "raspuns": raspuns, "variante": ["unu", "trei", "patru"], "sursa": "carte, p. 1"}

    def banca(self, intrare, inlocuieste=None, actiune="adauga"):
        f = self.tmp / "intrare.json"
        scrie_json(f, intrare)
        args = argparse.Namespace(fisier=str(f), actiune=actiune, inlocuieste=inlocuieste)
        iesire = io.StringIO()
        with contextlib.redirect_stdout(iesire):
            tyto.cmd_banca(self.dosar, args)
        return iesire.getvalue()


class ProbeBancaScriere(BazaBanca):
    def intrare(self):
        return {"materie": "Alfa", "module": {"3": "Trei"}, "itemi": [
            self.item("alfa-3-01", "3", "Lungimea totală a genomului haploid", "trei miliarde")]}

    def test_banca_copie_ratata_opreste_scrierea(self):
        (self.sistem / ".copii").write_text("nu e folder", encoding="utf-8")
        with self.assertRaises(SystemExit):
            self.banca(self.intrare())
        self.assertEqual(self.original, self.date.read_bytes())

    def test_banca_asteapta_lacatul_importului(self):
        with lacat_tinut(self.sistem), self.assertRaises(SystemExit):
            self.banca(self.intrare())
        self.assertEqual(self.original, self.date.read_bytes())
        self.banca(self.intrare())
        self.assertIn("alfa-3-01", self.date.read_text(encoding="utf-8"))

    def test_banca_scrisa_cu_fsync_si_fara_temporar_fix(self):
        (self.sistem / "date.json.tmp").mkdir()
        with mock.patch.object(apis.os, "fsync", wraps=os.fsync) as fsync:
            self.banca(self.intrare())
        self.assertGreaterEqual(fsync.call_count, 2)
        self.assertIn("alfa-3-01", self.date.read_text(encoding="utf-8"))


# ------------------------------------------------------------------ defectul 4

class ProbeBancaRef(BazaBanca):
    def test_inlocuieste_nu_rupe_ref_din_alt_modul(self):
        nou = {"materie": "Alfa", "module": {"1": "Unu"}, "itemi": [
            self.item("alfa-1-02", "1", "Câți sateliți are cromozomul 14", "doi")]}
        with self.assertRaises(SystemExit):
            self.banca(nou, inlocuieste="1")
        self.assertEqual(self.original, self.date.read_bytes())

    def test_inlocuieste_nu_rupe_ref_din_alta_materie(self):
        date = json.loads(self.original)
        date["banci"][0]["itemi"].pop()   # fără ref în Alfa: rămâne doar cel din Beta
        scrie_json(self.date, date)
        inainte = self.date.read_bytes()
        nou = {"materie": "Alfa", "module": {"1": "Unu"}, "itemi": [
            self.item("alfa-1-02", "1", "Câți sateliți are cromozomul 14", "doi")]}
        with self.assertRaises(SystemExit):
            self.banca(nou, inlocuieste="1")
        self.assertEqual(inainte, self.date.read_bytes())

    def test_inlocuieste_care_pastreaza_id_ul_trece(self):
        nou = {"materie": "Alfa", "module": {"1": "Unu"}, "itemi": [
            self.item("alfa-1-01", "1", "Câți sateliți are cromozomul 13 (refăcut)", "doi")]}
        self.banca(nou, inlocuieste="1")
        self.assertIn("refăcut", self.date.read_text(encoding="utf-8"))

    def test_ref_nou_spre_alt_ref_e_respins(self):
        nou = {"materie": "Alfa", "module": {"3": "Trei"}, "itemi": [
            {"id": "alfa-3-01", "modul": "3", "ref": "alfa-2-01"}]}
        with self.assertRaises(SystemExit):
            self.banca(nou)
        self.assertEqual(self.original, self.date.read_bytes())

    def verifica(self, itemi):
        return tyto.verifica_banca({"materie": "Alfa", "nume": "Alfa – date", "module": {"1": "Unu"}, "itemi": itemi})[0]

    def test_verifica_banca_ref_spre_sine(self):
        self.assertTrue(self.verifica([{"id": "x", "modul": "1", "ref": "x"}]))

    def test_verifica_banca_ref_cu_id_dublat(self):
        canonic = self.item("alfa-1-09", "1", "Câți sateliți are cromozomul 15", "doi")
        self.assertTrue(self.verifica([canonic, {"id": "alfa-1-09", "modul": "1", "ref": "alfa-1-01"}]))
        self.assertTrue(self.verifica([{"id": "y", "modul": "1", "ref": "alfa-1-01"},
                                       {"id": "y", "modul": "1", "ref": "alfa-1-01"}]))

    def test_verifica_banca_ref_fara_id(self):
        self.assertTrue(self.verifica([{"modul": "1", "ref": "alfa-1-01"}]))

    def test_verifica_banca_ref_inlantuit_in_aceeasi_intrare(self):
        self.assertTrue(self.verifica([{"id": "a", "modul": "1", "ref": "alfa-1-01"},
                                       {"id": "b", "modul": "1", "ref": "a"}]))

    def test_verifica_banca_ref_bun_trece(self):
        self.assertEqual([], self.verifica([{"id": "alfa-1-05", "modul": "1", "ref": "alfa-1-01"}]))


# ------------------------------------------------------------------ defectul 3

class ProbeCompleteazaAltSens(unittest.TestCase):
    def registru(self):
        baza = {"tip": "termen", "sens": "s", "glosa": "g", "definitie": "d", "clasa": apis.CLASE[0], "categorie": "c"}
        return {"loturi": {}, "elemente": [
            {**baza, "id": "t:nucleu", "element": "nucleu", "materie": "Genetică", "glosa": "organit cu ADN",
             "definitie": "compartimentul celulei care conține cromozomii"},
            {**baza, "id": "t:nucleu#neurologie", "element": "nucleu", "materie": "Neurologie", "alt_sens": True,
             "glosa": "grup de neuroni", "definitie": "grupare de corpi neuronali în sistemul nervos central"}]}

    def completeaza(self, reg, d):
        with contextlib.redirect_stdout(io.StringIO()):
            apis.completeaza_fise(reg, d)
        return {e["id"]: e for e in reg["elemente"]}

    def test_fisa_fara_id_in_materia_cu_alt_sens_scrie_varianta_ei(self):
        reg = self.registru()
        e = self.completeaza(reg, {"materie": "Neurologie", "fise": [
            {"element": "nucleu", "tip": "termen", "glosa": "grup de neuroni din SNC"}]})
        self.assertEqual("organit cu ADN", e["t:nucleu"]["glosa"])
        self.assertEqual("grup de neuroni din SNC", e["t:nucleu#neurologie"]["glosa"])

    def test_fisa_fara_id_in_materia_originala_scrie_originalul(self):
        reg = self.registru()
        e = self.completeaza(reg, {"materie": "Genetică", "fise": [
            {"element": "nucleu", "tip": "termen", "glosa": "organit cu ADN și cromatină"}]})
        self.assertEqual("organit cu ADN și cromatină", e["t:nucleu"]["glosa"])
        self.assertEqual("grup de neuroni", e["t:nucleu#neurologie"]["glosa"])

    def test_fisa_fara_id_si_fara_materie_e_respinsa(self):
        reg = self.registru()
        with self.assertRaises(SystemExit), contextlib.redirect_stdout(io.StringIO()):
            apis.completeaza_fise(reg, {"fise": [{"element": "nucleu", "tip": "termen", "glosa": "altceva"}]})
        e = {x["id"]: x for x in reg["elemente"]}
        self.assertEqual("organit cu ADN", e["t:nucleu"]["glosa"])

    def test_fisa_cu_id_explicit_ramane_neschimbata(self):
        reg = self.registru()
        e = self.completeaza(reg, {"materie": "Neurologie", "fise": [{"id": "t:nucleu", "glosa": "organit cu cromatină"}]})
        self.assertEqual("organit cu cromatină", e["t:nucleu"]["glosa"])

    def test_fara_alt_sens_merge_ca_inainte(self):
        reg = self.registru()
        reg["elemente"].pop()
        e = self.completeaza(reg, {"fise": [{"element": "nucleu", "tip": "termen", "glosa": "organit cu cromatină"}]})
        self.assertEqual("organit cu cromatină", e["t:nucleu"]["glosa"])


# ================================================================== sarcina 117 (defectele 5–12)

def baza_de_proba(dosar, grile=3):
    """O bază SQLite mică în dosar/Sistem: două surse, un capitol cu o secțiune, o cerință și grile nesigure."""
    (dosar / "Sistem").mkdir(parents=True, exist_ok=True)
    registru.init(dosar)
    with registru.Scriere(dosar) as con:
        for s in ("s1", "s2"):
            registru.scrie_sursa(con, {"id": s, "fisier": f"T/{s}.pdf", "autor": "A", "titlu": s, "fel": "facultate"})
        registru.scrie_sectiune(con, {"id": "s1:c1", "sursa": "s1", "titlu": "C1", "pagina_de": 1, "pagina_la": 10})
        registru.scrie_sectiune(con, {"id": "s1:c1:s1", "sursa": "s1", "parinte": "s1:c1", "titlu": "S1",
                                      "pagina_de": 1, "pagina_la": 5})
        registru.scrie_cerinta(con, {"id": "s1:c1:s1:01", "sectiune": "s1:c1:s1", "pagina": 2, "text": "Definește satelitul.",
                                     "tip": "definitie", "element": "t:satelit"})
        for n in range(1, grile + 1):
            registru.scrie_item(con, {
                "id": f"s1:c1:s1:01:g{n}", "rang": "D", "tip": "grila", "cerinte": ["s1:c1:s1:01"],
                "enunt": f"Enunțul {n}?", "pas_decisiv": "pasul", "generat_de": "claude-opus",
                "variante": [{"litera": L, "text": f"Varianta {L}{n}", "corecta": L in "AC", "justificare": f"j{L}",
                              "pagina": 2} for L in "ABCDE"]})
    registru._inchide_conexiunile()
    return dosar


def fara_fisiere_laterale(dosar):
    """Baza ca după o restaurare sau o copiere curată: modul WAL, dar fără -wal și -shm."""
    registru._inchide_conexiunile()
    c = registru.cale_baza(dosar)
    con = registru.sqlite3.connect(str(c))
    con.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    con.close()
    for sufix in ("-wal", "-shm"):
        Path(str(c) + sufix).unlink(missing_ok=True)
    assert registru.sqlite3.connect(str(c)).execute("PRAGMA journal_mode").fetchone()[0] == "wal"


# ------------------------------------------------------------------ defectul 5

class ProbeUnireBanca(unittest.TestCase):
    def item(self, id_, leg, materie_q="Câte perechi de cromozomi are omul"):
        return {"id": id_, "modul": "1", "tip": "valoare", "leg": leg, "intrebare": materie_q, "raspuns": "23",
                "variante": ["22", "24", "46"], "context": "c", "sursa": "carte, p. 1"}

    def test_alt_termen_din_alta_materie_nu_se_contopeste(self):
        exist = [self.item("alfa-1-01", "t:cromozom")]
        nou = self.item("beta-1-01", "t:cariotip")
        noi, unite, conflicte, posibile = tyto.uneste_itemii_bancii(
            {"materie": "Beta", "itemi": [nou]}, exist, {"alfa-1-01": "Alfa"})
        self.assertEqual(0, unite)
        self.assertNotIn("ref", noi[0])
        self.assertEqual("t:cariotip", noi[0]["leg"])
        self.assertTrue(any("alfa-1-01" in p for p in posibile), posibile)

    def test_acelasi_termen_se_contopeste_ca_inainte(self):
        exist = [self.item("alfa-1-01", "t:cromozom")]
        noi, unite, _, _ = tyto.uneste_itemii_bancii(
            {"materie": "Beta", "itemi": [self.item("beta-1-01", "t:cromozom")]}, exist, {"alfa-1-01": "Alfa"})
        self.assertEqual(1, unite)
        self.assertEqual({"id": "beta-1-01", "modul": "1", "ref": "alfa-1-01"}, noi[0])

    def test_144_omonimul_cu_alt_leg_nu_ascunde_itemul_cu_acelasi_leg(self):
        """Sarcina 144: căutarea nu se mai oprește la primul item cu aceeași întrebare, dar alt `leg`."""
        exist = [self.item("alfa-1-01", "t:cariotip"), self.item("gama-1-01", "t:cromozom")]
        noi, unite, conflicte, posibile = tyto.uneste_itemii_bancii(
            {"materie": "Beta", "itemi": [self.item("beta-1-01", "t:cromozom")]}, exist,
            {"alfa-1-01": "Alfa", "gama-1-01": "Gama"})
        self.assertEqual(1, unite)
        self.assertEqual({"id": "beta-1-01", "modul": "1", "ref": "gama-1-01"}, noi[0])
        self.assertEqual([], conflicte)
        self.assertEqual([], posibile)                         # unit: avertismentul despre omonim nu mai are rost


# ------------------------------------------------------------------ defectul 6

class ProbeAplicaVerdicte(Baza):
    def setUp(self):
        super().setUp()
        self.dosar = baza_de_proba(self.tmp / "cognito")
        con = registru.deschide(self.dosar)
        self.ids = [f"s1:c1:s1:01:g{n}" for n in (1, 2, 3)]
        verdicte = {i: {"verdict": "ok", "cheia_din_sursa": "AC", "motiv": "susținută", "pagina": 2,
                        "amprenta": registru.amprenta_grilei(registru.versiune_grila(con, i))} for i in self.ids}
        con.close()
        self.verdicte = self.tmp / "verdicte.json"
        scrie_json(self.verdicte, verdicte)

    def aplica(self):
        a = argparse.Namespace(de="gpt-5", verdicte=self.verdicte, proba=False)
        iesire = io.StringIO()
        with contextlib.redirect_stdout(iesire):
            cod = pachet_verificare.aplica(self.dosar, a)
        registru._inchide_conexiunile()
        return cod, iesire.getvalue()

    def stari(self):
        con = registru.sqlite3.connect(str(registru.cale_baza(self.dosar)))
        try:
            return dict(con.execute("SELECT id, stare FROM itemi"))
        finally:
            con.close()

    def test_o_scriere_picata_la_mijloc_nu_lasa_lotul_pe_jumatate(self):
        con = registru.sqlite3.connect(str(registru.cale_baza(self.dosar)))
        con.execute("CREATE TRIGGER oprire BEFORE UPDATE OF stare ON itemi WHEN NEW.id = 's1:c1:s1:01:g2' "
                    "BEGIN SELECT RAISE(ABORT, 'oprire de probă'); END")
        con.commit()
        con.close()
        cod, iesire = self.aplica()
        self.assertEqual(1, cod)
        self.assertEqual({"nesigur"}, set(self.stari().values()), iesire)
        self.assertNotRegex(iesire, r"(?m)^OK ")
        for i in self.ids:
            self.assertRegex(iesire, rf"(?m)^REFUZAT {i}: ")
        # reluarea, după ce cauza a dispărut, aplică tot lotul, fără refuzuri amestecate
        con = registru.sqlite3.connect(str(registru.cale_baza(self.dosar)))
        con.execute("DROP TRIGGER oprire")
        con.commit()
        con.close()
        cod, iesire = self.aplica()
        self.assertEqual(0, cod, iesire)
        self.assertEqual({"verificat"}, set(self.stari().values()))
        self.assertEqual(3, len(re.findall(r"(?m)^OK ", iesire)))

    def test_lotul_face_o_singura_copie(self):
        inainte = set((self.dosar / "Sistem" / ".copii").glob("cognito-*.db"))
        cod, iesire = self.aplica()
        self.assertEqual(0, cod, iesire)
        self.assertEqual(1, len(set((self.dosar / "Sistem" / ".copii").glob("cognito-*.db")) - inainte))

    def test_un_verdict_refuzat_la_verificare_nu_opreste_celelalte(self):
        v = json.loads(self.verdicte.read_text(encoding="utf-8"))
        v[self.ids[1]]["amprenta"] = "0" * 64
        scrie_json(self.verdicte, v)
        cod, iesire = self.aplica()
        self.assertEqual(1, cod)
        self.assertRegex(iesire, rf"(?m)^REFUZAT {self.ids[1]}: .*amprenta")
        st = self.stari()
        self.assertEqual(["verificat", "nesigur", "verificat"], [st[i] for i in self.ids])


# ------------------------------------------------------------------ defectul 7

class ProbeDoarCitire(Baza):
    def setUp(self):
        super().setUp()
        self.dosar = baza_de_proba(self.tmp / "cognito", grile=1)
        fara_fisiere_laterale(self.dosar)

    def test_baza_wal_fara_fisiere_laterale_se_deschide_doar_pentru_citire(self):
        con = registru.deschide(self.dosar, doar_citire=True)
        try:
            self.assertEqual(1, con.execute("SELECT COUNT(*) FROM itemi").fetchone()[0])
            with self.assertRaises(registru.sqlite3.Error):
                con.execute("DELETE FROM itemi")
        finally:
            con.close()
        self.assertEqual(1, registru.sqlite3.connect(str(registru.cale_baza(self.dosar))).execute(
            "SELECT COUNT(*) FROM itemi").fetchone()[0])

    def test_copia_pentru_comparatie_merge_pe_baza_restaurata(self):
        tinta = pachet_verificare.copie_baza(self.dosar, self.tmp / "copie")
        con = registru.deschide(tinta, doar_citire=True)
        try:
            self.assertEqual(1, con.execute("SELECT COUNT(*) FROM itemi").fetchone()[0])
        finally:
            con.close()


# ------------------------------------------------------------------ defectul 8

HARTA_GOALA = "# Harta\n\n# JURNAL DE ACTUALIZĂRI\n"
BLOC = "### 2026-12-12 — Tyto — Alfa — proba\nGREȘIT | satelit | confundat cu centromerul\n"


class ProbeHartaAdauga(Baza):
    def setUp(self):
        super().setUp()
        self.dosar = dosar_cognito(self.tmp / "cognito")
        self.harta = self.dosar / "Harta" / "Harta_cunoasterii.md"
        self.harta.write_text(HARTA_GOALA, encoding="utf-8")
        self.bloc = self.tmp / "bloc.md"
        self.bloc.write_text(BLOC, encoding="utf-8")
        mic = mock.patch.object(apis, "LACAT_ASTEPTARE_S", 0.2)
        mic.start()
        self.addCleanup(mic.stop)

    def adauga(self):
        with contextlib.redirect_stdout(io.StringIO()):
            harta.cmd_adauga(argparse.Namespace(fisier=str(self.bloc), doar_verifica=False), self.dosar)

    def test_adauga_face_copie_si_scrie_atomic(self):
        with mock.patch.object(apis.os, "fsync", wraps=os.fsync) as fsync:
            self.adauga()
        self.assertIn("GREȘIT | satelit", self.harta.read_text(encoding="utf-8"))
        self.assertGreaterEqual(fsync.call_count, 4)   # harta și harta consolidată: fișierul și folderul
        copii = list((self.dosar / "Harta" / ".copii").glob("Harta_cunoasterii.*.md"))
        self.assertEqual([HARTA_GOALA], [c.read_text(encoding="utf-8") for c in copii])

    def test_adauga_asteapta_lacatul_comun(self):
        with lacat_tinut(self.dosar / "Sistem"), self.assertRaises(SystemExit):
            self.adauga()
        self.assertEqual(HARTA_GOALA, self.harta.read_text(encoding="utf-8"))

    def test_harta_schimbata_intre_citire_si_scriere_nu_e_suprascrisa(self):
        construieste = harta.construieste

        def intre_timp(dosar, *a, **k):
            r = construieste(dosar, *a, **k)
            if intre_timp.prima:   # alt chat scrie în hartă după ce am citit-o
                intre_timp.prima = False
                self.harta.write_text(HARTA_GOALA + "\n### 2026-12-11 — Corvus — Beta — alt chat\nPROGRES | modulul 1\n",
                                      encoding="utf-8")
            return r
        intre_timp.prima = True
        with mock.patch.object(harta, "construieste", side_effect=intre_timp), self.assertRaises(SystemExit), \
                contextlib.redirect_stdout(io.StringIO()):
            harta.cmd_adauga(argparse.Namespace(fisier=str(self.bloc), doar_verifica=False), self.dosar)
        self.assertIn("alt chat", self.harta.read_text(encoding="utf-8"))
        self.assertNotIn("satelit", self.harta.read_text(encoding="utf-8"))

    def test_probleme_noi_dupa_scriere_refac_harta(self):
        construieste = harta.construieste
        apeluri = []

        def cu_problema(dosar, *a, **k):
            r = construieste(dosar, *a, **k)
            apeluri.append(1)
            return r[:4] + (r[4] + ["[bloc] problemă apărută după scriere"],) if len(apeluri) > 1 else r
        with mock.patch.object(harta, "construieste", side_effect=cu_problema), self.assertRaises(SystemExit), \
                contextlib.redirect_stdout(io.StringIO()):
            harta.cmd_adauga(argparse.Namespace(fisier=str(self.bloc), doar_verifica=False), self.dosar)
        self.assertEqual(HARTA_GOALA, self.harta.read_text(encoding="utf-8"))


class CeasFix:
    """Înlocuiește modulul datetime din tyto.py: două salvări în aceeași secundă."""
    class datetime:
        @staticmethod
        def now():
            import datetime as d
            return d.datetime(2026, 12, 12, 10, 0, 0)
    date = __import__("datetime").date


class ProbeChei(Baza):
    def setUp(self):
        super().setUp()
        self.dosar = dosar_cognito(self.tmp / "cognito")
        self.chei = self.dosar / "Sistem" / "chei"
        self.chei.mkdir()
        scrie_json(self.dosar / "Sistem" / "lexic.json", {"elemente": {}, "istoric": []})

    def cheie_grile(self):
        cale = self.chei / "grile.json"
        scrie_json(cale, {"mod": "grile", "grile": [{"nr": 1, "corecte": ["A"], "explicatii": {L: L for L in "ABCDE"}}]})
        return cale

    def test_corecteaza_scrie_cheia_atomic_cu_copie(self):
        cale = self.cheie_grile()
        inainte = cale.read_text(encoding="utf-8")
        with mock.patch.object(apis.os, "fsync", wraps=os.fsync) as fsync, contextlib.redirect_stdout(io.StringIO()):
            tyto.cmd_corecteaza(self.dosar, argparse.Namespace(cheie=str(cale), raspunsuri="1A"))
        self.assertGreaterEqual(fsync.call_count, 2)
        self.assertEqual(1, len(json.loads(cale.read_text(encoding="utf-8"))["incercari"]))
        self.assertEqual([inainte], [c.read_text(encoding="utf-8") for c in (self.chei / ".copii").glob("grile.*.json")])

    def test_contest_scrie_cheia_atomic(self):
        cale = self.cheie_grile()
        with mock.patch.object(apis.os, "fsync", wraps=os.fsync) as fsync, contextlib.redirect_stdout(io.StringIO()):
            tyto.cmd_contest(self.dosar, argparse.Namespace(cheie=str(cale), nr=1, litere="B", motiv="sursa"))
        self.assertGreaterEqual(fsync.call_count, 2)
        self.assertEqual(["B"], json.loads(cale.read_text(encoding="utf-8"))["grile"][0]["corecte"])

    def test_doua_salvari_in_aceeasi_secunda_nu_se_suprascriu(self):
        f = self.tmp / "cheie.json"
        for n in (1, 2):
            scrie_json(f, {"mod": "oracol", "rang": "B", "materie": "Alfa", "nr": n})
            with mock.patch.object(tyto, "verifica_cheie", return_value=([], [])), \
                    mock.patch.object(tyto, "verifica_trepte", return_value=([], [])), \
                    mock.patch.object(tyto, "_dt", CeasFix), contextlib.redirect_stdout(io.StringIO()):
                tyto.cmd_salveaza(self.dosar, argparse.Namespace(fisier=str(f)))
        salvate = sorted(json.loads(p.read_text(encoding="utf-8"))["nr"] for p in self.chei.glob("*.json"))
        self.assertEqual([1, 2], salvate)

    def cheie_lexic(self, termeni=("satelit", "centromer")):
        cale = self.chei / "lexic.json"
        scrie_json(cale, {"mod": "lexic", "mod_lexic": "definitii", "materie": "Alfa", "rang": "C",
                          "itemi": [{"nr": n, "id": f"t:{t}", "termen": t, "treapta": 1} for n, t in enumerate(termeni, 1)]})
        return cale

    def rezultat(self, cale, evaluare, inlocuieste=False):
        with contextlib.redirect_stdout(io.StringIO()):
            tyto.cmd_rezultat(self.dosar, argparse.Namespace(cheie=str(cale), evaluare=evaluare, inlocuieste=inlocuieste))

    def lexic(self):
        return json.loads((self.dosar / "Sistem" / "lexic.json").read_text(encoding="utf-8"))

    def test_rezultat_cu_lexicul_nescris_nu_marcheaza_cheia(self):
        cale = self.cheie_lexic()
        inainte = cale.read_bytes()
        with mock.patch.object(tyto, "scrie_lexic", side_effect=SystemExit("EROARE: disc plin")), \
                self.assertRaises(SystemExit):
            self.rezultat(cale, "1 da, 2 nu")
        self.assertEqual(inainte, cale.read_bytes())
        self.rezultat(cale, "1 da, 2 nu")   # după ce cauza a dispărut, merge fără --inlocuieste
        self.assertEqual(2, self.lexic()["elemente"]["t:satelit"]["treapta"])

    def test_inlocuieste_nu_sterge_progresul_facut_intre_timp(self):
        cale = self.cheie_lexic()
        self.rezultat(cale, "1 da, 2 nu")
        lex = self.lexic()
        lex["elemente"]["t:satelit"].update(treapta=3, ultima="2099-01-01T00:00:00")   # runda din aplicație
        scrie_json(self.dosar / "Sistem" / "lexic.json", lex)
        with self.assertRaises(SystemExit):
            self.rezultat(cale, "1 nu, 2 nu", inlocuieste=True)
        self.assertEqual(3, self.lexic()["elemente"]["t:satelit"]["treapta"])

    def test_inlocuieste_fara_progres_nou_merge_ca_inainte(self):
        cale = self.cheie_lexic()
        self.rezultat(cale, "1 da, 2 nu")
        self.rezultat(cale, "1 nu, 2 nu", inlocuieste=True)
        self.assertEqual(1, self.lexic()["elemente"]["t:satelit"]["treapta"])
        self.assertEqual(1, len(self.lexic()["istoric"]))

    def test_termen_repetat_in_cheie_pastreaza_starea_dinainte(self):
        cale = self.cheie_lexic(("satelit", "satelit"))
        self.rezultat(cale, "1 da, 2 da")
        inainte = json.loads(cale.read_text(encoding="utf-8"))["rezultate"][-1]["inainte"]
        self.assertEqual({"t:satelit": None}, inainte)
        self.rezultat(cale, "1 nu, 2 nu", inlocuieste=True)
        self.assertEqual(1, self.lexic()["elemente"]["t:satelit"]["treapta"])


# ------------------------------------------------------------------ defectul 9

class ProbeRegistru(Baza):
    def setUp(self):
        super().setUp()
        self.dosar = baza_de_proba(self.tmp / "cognito", grile=1)

    def test_sectiune_corecteaza_nu_muta_parintele_in_alta_sursa(self):
        with self.assertRaisesRegex(registru.Eroare, "s1:c1:s1"):
            with registru.Scriere(self.dosar) as con:
                registru.scrie_sectiune(con, {"id": "s1:c1", "sursa": "s2"}, corectare=True)
        self.assertEqual([], registru.verifica_tot(registru.deschide(self.dosar)))

    def test_sectiune_corecteaza_nu_rupe_profilul(self):
        con = registru.sqlite3.connect(str(registru.cale_baza(self.dosar)))
        con.execute("INSERT INTO profiluri (id, nume, punctaj, creat) VALUES ('p', 'P', '{}', 'azi')")
        con.execute("INSERT INTO profil_continut (profil, sursa, sectiune, ordine) VALUES ('p', 's1', 's1:c1:s1', 1)")
        con.commit()
        con.close()
        with registru.Scriere(self.dosar) as con:   # frunza, fără părinte: altfel o oprește verificarea părintelui
            con.execute("UPDATE sectiuni SET parinte = NULL WHERE id = 's1:c1:s1'")
        with self.assertRaisesRegex(registru.Eroare, "profil"):
            with registru.Scriere(self.dosar) as con:
                registru.scrie_sectiune(con, {"id": "s1:c1:s1", "sursa": "s2"}, corectare=True)

    def test_copie_ratata_nu_ramane_si_nu_scoate_copii_bune(self):
        copii = self.dosar / "Sistem" / ".copii"
        for f in copii.glob("cognito-*.db"):
            f.unlink()
        for n in range(registru.COPII_PASTRATE):
            (copii / f"cognito-2000-01-01T00-00-{n:02d}-000000.db").write_bytes(b"copie buna")

        class Rupta:
            def backup(self, dst):
                raise registru.sqlite3.OperationalError("disk I/O error")

            def close(self):
                pass
        with mock.patch.object(registru, "conecteaza", return_value=Rupta()), self.assertRaises(Exception):
            registru.copie_de_siguranta(self.dosar)
        self.assertEqual([], [f.name for f in copii.iterdir() if f.stat().st_size == 0 or not f.name.startswith("cognito-2000")])
        registru.copie_de_siguranta(self.dosar)
        bune = [f for f in copii.glob("cognito-*.db") if f.stat().st_size > 0]
        self.assertEqual(registru.COPII_PASTRATE, len(bune))
        self.assertEqual(registru.COPII_PASTRATE, len(list(copii.glob("cognito-*.db"))))

    def test_rollback_fara_tranzactie_nu_ascunde_eroarea(self):
        with self.assertRaisesRegex(registru.Eroare, "eroarea adevărată"):
            with registru.Scriere(self.dosar) as con:
                con.execute("ROLLBACK")   # ca după o eroare care anulează singură tranzacția
                raise registru.Eroare("eroarea adevărată")

    def test_citeste_json_refuza_chei_dublate(self):
        f = self.tmp / "dublat.json"
        f.write_text('{"id": "x", "de_ce": "unu", "de_ce": "doi"}', encoding="utf-8")
        with self.assertRaisesRegex(registru.Eroare, "de_ce"):
            registru.citeste_json(str(f))


# ------------------------------------------------------------------ defectul 10

class ProbeCompletareRepetata(unittest.TestCase):
    def registru(self):
        return {"loturi": {"Alfa#1": {"materie": "Alfa", "nr": 1}}, "elemente": [
            {"id": "t:satelit", "element": "satelit", "tip": "termen", "sens": "capăt de cromozom", "materie": "Alfa",
             "lot": "Alfa#1", "ordine": 1, "sursa": "c, p. 1"}]}

    def completeaza(self, reg):
        with contextlib.redirect_stdout(io.StringIO()):
            apis.lot_nou(reg, "Alfa", "carte nouă", None)
            apis.adauga_elemente(reg, {"materie": "Alfa", "elemente": [
                {"element": "satelit", "tip": "termen", "sens": "apare la acrocentrici", "completare": True}]})

    def test_aceeasi_completare_in_lotul_urmator_nu_se_dubleaza(self):
        reg = self.registru()
        self.completeaza(reg)
        with self.assertRaises(SystemExit):
            self.completeaza(reg)
        e = reg["elemente"][0]
        self.assertEqual(1, e["sens"].count("apare la acrocentrici"))
        self.assertEqual(1, len(e["aparitii"]))

    def test_completare_noua_merge_ca_inainte(self):
        reg = self.registru()
        self.completeaza(reg)
        with contextlib.redirect_stdout(io.StringIO()):
            apis.lot_nou(reg, "Alfa", "a treia carte", None)
            apis.adauga_elemente(reg, {"materie": "Alfa", "elemente": [
                {"element": "satelit", "tip": "termen", "sens": "conține ADNr", "completare": True}]})
        self.assertEqual(2, len(reg["elemente"][0]["aparitii"]))


class ProbeCaseteRepetate(BazaBanca):
    def test_caseta_trimisa_din_nou_nu_se_dubleaza(self):
        date = json.loads(self.original)
        date["banci"][0]["casete"] = {"1": "A\n\nB"}
        reg = apis.citeste_registru(self.dosar)
        importa.pregateste_date(self.dosar, reg, date, "Alfa", {"casete": {"1": "A"}})
        self.assertEqual("A\n\nB", date["banci"][0]["casete"]["1"])
        importa.pregateste_date(self.dosar, reg, date, "Alfa", {"casete": {"1": "C"}})
        self.assertEqual("A\n\nB\n\nC", date["banci"][0]["casete"]["1"])


class ProbeRefaceLot(BazaBanca):
    def setUp(self):
        super().setUp()
        self.reg = {"loturi": {"Alfa#1": {"materie": "Alfa", "nr": 1}}, "elemente": [
            {"id": "t:satelit", "element": "satelit", "tip": "termen", "sens": "s", "materie": "Alfa", "lot": "Alfa#1"},
            {"id": "t:centromer", "element": "centromer", "tip": "termen", "sens": "s", "materie": "Alfa", "lot": "Alfa#1"}]}
        self.salvate = []

    def reface(self):
        with contextlib.redirect_stdout(io.StringIO()):
            apis.lot_nou(self.reg, "Alfa", None, None, refacere=self.dosar, salveaza=self.salvate.append)

    def test_reface_refuza_elementele_legate_din_banca(self):
        with self.assertRaises(SystemExit) as ex:
            self.reface()
        self.assertIn("t:satelit", str(ex.exception))
        self.assertEqual([], self.salvate)
        self.assertEqual(2, len(self.reg["elemente"]))

    def test_reface_refuza_elementele_cerute_in_registru(self):
        scrie_json(self.date, {"versiune": 1, "banci": []})
        baza_de_proba(self.dosar, grile=1)   # cerința s1:c1:s1:01 are element t:satelit
        fara_fisiere_laterale(self.dosar)
        with self.assertRaises(SystemExit) as ex:
            self.reface()
        self.assertIn("s1:c1:s1:01", str(ex.exception))
        self.assertEqual([], self.salvate)

    def test_reface_fara_legaturi_merge_ca_inainte(self):
        scrie_json(self.date, {"versiune": 1, "banci": []})
        self.reface()
        self.assertEqual([], self.reg["elemente"])
        self.assertEqual(1, len(self.salvate))


# ------------------------------------------------------------------ defectul 11

class ProbeMaterii(unittest.TestCase):
    def registru(self):
        return {"loturi": {"Microbiologie#1": {"materie": "Microbiologie", "nr": 1}}, "elemente": [
            {"id": "t:bacil", "element": "bacil", "tip": "termen", "sens": "s", "materie": "Microbiologie",
             "lot": "Microbiologie#1", "categorie": "Forme", "clasa": apis.CLASE[0]}]}

    def test_materia_nu_se_potriveste_in_interiorul_cuvantului(self):
        for modul in (apis, tyto):
            with self.subTest(modul=modul.__name__):
                self.assertIsNone(modul.potriveste_materie(self.registru(), "Biologie"))
                self.assertEqual("Microbiologie", modul.potriveste_materie(self.registru(), "microbiologie"))

    def test_cuvant_intreg_se_potriveste_in_continuare(self):
        reg = self.registru()
        reg["loturi"]["Biologie celulară#1"] = {"materie": "Biologie celulară", "nr": 1}
        self.assertEqual("Biologie celulară", apis.potriveste_materie(reg, "Biologie"))

    def test_lot_pentru_biologie_nu_e_refuzat_din_cauza_microbiologiei(self):
        reg = self.registru()
        with contextlib.redirect_stdout(io.StringIO()):
            lot = apis.lot_nou(reg, "Biologie", "carte", None)
        self.assertEqual("Biologie", lot["materie"])

    def test_categorii_pe_materie_nu_prind_alta_materie(self):
        with self.assertRaises(SystemExit):   # „Biologie” nu există: nu se ating categoriile „Microbiologiei”
            apis._cu_categorie(self.registru(), "Biologie")
        self.assertEqual(1, len(apis._cu_categorie(self.registru(), "Microbiologie")))


# ------------------------------------------------------------------ defectul 12

def stare_harta(text):
    blocuri, erori = harta.citeste_blocuri(text)
    assert not erori, erori
    st = harta.Stare()
    probleme = []
    for b in blocuri:
        probleme += b.erori + st.aplica(b)
    return st, probleme


class ProbeHartaOmonime(unittest.TestCase):
    def test_rezolvat_intr_o_materie_nu_inchide_punctul_slab_din_alta(self):
        st, probleme = stare_harta(
            "### 2026-12-01 — Tyto — Neurologie — nuclei\nGREȘIT | nucleu | cu ganglionul\n"
            "### 2026-12-02 — Tyto — Genetică — celula\nGREȘIT | nucleu | cu nucleolul\n"
            "### 2026-12-03 — Tyto — Genetică — celula\nREZOLVAT | nucleu\n")
        self.assertEqual([], probleme)
        self.assertIn("nucleu", harta.text_slabe(st, "Neurologie"))
        self.assertIn("ganglionul", harta.text_slabe(st, "Neurologie"))
        self.assertNotIn("nucleu", harta.text_slabe(st, "Genetică"))

    def test_rezolvat_doar_in_alta_materie_e_eroare(self):
        blocuri, _ = harta.citeste_blocuri(
            "### 2026-12-01 — Tyto — Neurologie — nuclei\nGREȘIT | nucleu | cu ganglionul\n"
            "### 2026-12-03 — Tyto — Genetică — celula\nREZOLVAT | nucleu\n")
        st = harta.Stare()
        st.aplica(blocuri[0])
        erori = st.aplica(blocuri[1], strict=True)
        self.assertTrue(any("Neurologie" in e for e in erori), erori)

    def test_concepte_omonime_din_domenii_diferite_raman_separate(self):
        st, probleme = stare_harta(
            "### 2026-12-01 — Corvus — Genetică — celula\nDOMENIU NOU | Celula\n"
            "CONCEPT | Celula | Nucleul | [✓] | STANDARD | ține cromozomii\n"
            "### 2026-12-02 — Corvus — Neurologie — trunchiul\nDOMENIU NOU | Sistemul nervos\n"
            "CONCEPT | Sistemul nervos | Nucleul | [✗] | STANDARD | grup de neuroni | nu știu care\n")
        self.assertEqual([], probleme)
        self.assertEqual({("Celula", "[✓]"), ("Sistemul nervos", "[✗]")},
                         {(c["domeniu"], c["stare"]) for c in st.concepte.values()})

    def test_acelasi_concept_in_acelasi_domeniu_se_actualizeaza(self):
        st, _ = stare_harta(
            "### 2026-12-01 — Corvus — Genetică — celula\nDOMENIU NOU | Celula\n"
            "CONCEPT | Celula | Nucleul | [~] | STANDARD | ține cromozomii | lipsește membrana\n"
            "### 2026-12-02 — Corvus — Biologie — celula\nCONCEPT | Celula | nucleul | [✓] | STANDARD | ține cromozomii\n")
        self.assertEqual(1, len(st.concepte))
        c = next(iter(st.concepte.values()))
        self.assertEqual(("[✓]", {"Genetică", "Biologie"}), (c["stare"], c["materii"]))


class ProbePartiOmonime(unittest.TestCase):
    def test_partea_omonima_se_leaga_de_materia_termenului(self):
        reg = [
            {"id": "p:dis- (dys-)", "element": "dis- (dys-)", "tip": "parte", "materie": "Farmacologie", "sens": "dificil"},
            {"id": "p:dis-", "element": "dis-", "tip": "parte", "materie": "Genetică medicală", "sens": "separat"},
            {"id": "t:disjunctie", "element": "disjuncție", "tip": "termen", "materie": "Genetică medicală",
             "descompunere": "dis- „separat” + junct- „unit” → separare"},
            {"id": "t:dispepsie", "element": "dispepsie", "tip": "termen", "materie": "Farmacologie",
             "descompunere": "dis- „dificil” + peps- „digestie” → digestie dificilă"},
        ]
        forme = tyto.index_forme(reg)
        self.assertIn("p:dis-", tyto.parti_termen(reg[2], forme))
        self.assertNotIn("p:dis- (dys-)", tyto.parti_termen(reg[2], forme))
        self.assertIn("p:dis- (dys-)", tyto.parti_termen(reg[3], forme))


# ================================================================== sarcina 133 (curățenia datelor din Pașcanu)

class ProbeTipCerinta(Baza):
    def setUp(self):
        super().setUp()
        self.dosar = baza_de_proba(self.tmp / "cognito", grile=1)

    def cerinta(self, tip, i="s1:c1:s1:02"):
        with registru.Scriere(self.dosar) as con:
            registru.scrie_cerinta(con, {"id": i, "sectiune": "s1:c1:s1", "pagina": 3, "text": "T.", "tip": tip})

    def test_tipul_din_afara_listei_e_refuzat(self):
        for tip in ("memorare", "aplicație", "intelegere", "", None):
            with self.subTest(tip=tip), self.assertRaisesRegex(registru.Eroare, "lista|unul dintre"):
                self.cerinta(tip)
        con = registru.deschide(self.dosar)
        self.assertIsNone(con.execute("SELECT 1 FROM cerinte WHERE id = 's1:c1:s1:02'").fetchone())

    def test_forma_fara_diacritice_se_aduce_la_lista(self):
        self.cerinta("Comparatie")
        con = registru.deschide(self.dosar)
        self.assertEqual("comparație", con.execute("SELECT tip FROM cerinte WHERE id = 's1:c1:s1:02'").fetchone()[0])
        self.assertEqual("definiție", con.execute("SELECT tip FROM cerinte WHERE id = 's1:c1:s1:01'").fetchone()[0])

    def test_corectarea_tipului_lasa_istoric_si_verifica_trece(self):
        con = registru.sqlite3.connect(str(registru.cale_baza(self.dosar)))
        con.execute("UPDATE cerinte SET tip = 'memorare' WHERE id = 's1:c1:s1:01'")   # o cerință veche, dinainte de listă
        con.commit()
        con.close()
        self.assertTrue(any("memorare" in e for e in registru.verifica_tot(registru.deschide(self.dosar))))
        with registru.Scriere(self.dosar) as con:
            registru.scrie_cerinta(con, {"id": "s1:c1:s1:01", "tip": "listă", "motiv": "lista închisă"}, corectare=True)
        con = registru.deschide(self.dosar)
        self.assertEqual([], registru.verifica_tot(con))
        vechi = json.loads(con.execute("SELECT inainte FROM modificari WHERE tabel = 'cerinte' AND id = 's1:c1:s1:01'").fetchone()[0])
        self.assertEqual("memorare", vechi["tip"])

    def test_importa_refuza_tipul_din_afara_listei(self):
        doc = {"cerinte": [{"id": "s1:c1:s1:03", "sectiune": "s1:c1:s1", "pagina": 3, "text": "T.", "tip": "cunoastere"}]}
        with self.assertRaisesRegex(registru.Eroare, "cunoastere"):
            with registru.Scriere(self.dosar) as con:
                registru.importa(con, doc)

    def test_pachetul_pregatit_spune_lista(self):
        import pregateste
        reguli = pregateste.reguli_suplimentare()
        self.assertTrue(all(f"`{t}`" in reguli for t in registru.TIPURI_CERINTA))

    def test_proiectul_cu_tip_gresit_apare_in_observatii(self):
        scrie_json(self.tmp / "cognito" / "Lucru" / "p" / "capitol.json", {
            "materie": "M", "sectiuni": [{"id": "s1:c1:s1", "sursa": "s1", "pagina_de": 1, "pagina_la": 5}],
            "cerinte": [{"id": "s1:c1:s1:09", "sectiune": "s1:c1:s1", "pagina": 2, "text": "T.", "tip": "memorie"}]})
        import pregateste
        proiecte, avertismente = pregateste.citeste_proiecte(self.tmp / "cognito")
        self.assertEqual(1, len(proiecte))   # proiectul rămâne în istoric
        self.assertTrue(any("memorie" in a and "refuză" in a for a in avertismente))


class ProbeTexteCarte(Baza):
    def setUp(self):
        super().setUp()
        self.dosar = baza_de_proba(self.tmp / "cognito", grile=1)
        with registru.Scriere(self.dosar) as con:
            registru.scrie_sectiune(con, {"id": "s1:c11", "sursa": "s1", "titlu": "C11", "pagina_de": 130, "pagina_la": 148})

    def test_paginile_adaugate_se_gasesc_fara_dubluri(self):
        pagini = self.tmp / "texte.json"
        scrie_json(pagini, [{"sursa": "s1", "pagina": p, "text": f"Pagina {p}: Thermus aquaticus ş ţ."} for p in (130, 131)])
        for _ in range(2):   # a doua rulare înlocuiește, nu dublează
            with registru.Scriere(self.dosar) as con:
                for o in json.loads(pagini.read_text(encoding="utf-8")):
                    registru.scrie_text(con, o)
        con = registru.deschide(self.dosar)
        self.assertEqual(2, con.execute("SELECT COUNT(*) FROM texte WHERE sursa = 's1'").fetchone()[0])
        rez = registru.cauta_text(con, "thermus", "s1")
        self.assertEqual([130, 131], [r["pagina"] for r in rez])
        self.assertEqual({"s1:c11"}, {r["sectiune"] for r in rez})
        self.assertEqual([], registru.verifica_tot(con))


class ProbeSectiuniDinCuprins(Baza):
    """Sarcina 265: o carte intră în registru cu cuprinsul, apoi producția trimite aceleași secțiuni."""
    def setUp(self):
        super().setUp()
        self.dosar = baza_de_proba(self.tmp / "cognito", grile=1)

    def test_sectiunea_identica_ramane_cea_din_registru(self):
        sectiuni = [{"id": "s1:c1", "sursa": "s1", "titlu": "C1", "pagina_de": 1, "pagina_la": 10},
                    {"id": "s1:c1:s1", "sursa": "s1", "parinte": "s1:c1", "titlu": "Alt titlu", "pagina_de": 1, "pagina_la": 5},
                    {"id": "s1:c1:s2", "sursa": "s1", "parinte": "s1:c1", "titlu": "S2", "pagina_de": 6, "pagina_la": 10}]
        with registru.Scriere(self.dosar) as con:
            iesire = io.StringIO()
            with contextlib.redirect_stdout(iesire):
                noi = importa.sectiuni_de_scris(con, sectiuni)
            self.assertEqual(["s1:c1:s2"], [s["id"] for s in noi])
            registru.importa(con, {"sectiuni": noi})
        self.assertIn("s1:c1:s1 rămâne cu titlul din registru („S1”)", iesire.getvalue())
        con = registru.deschide(self.dosar)
        self.assertEqual("S1", con.execute("SELECT titlu FROM sectiuni WHERE id = 's1:c1:s1'").fetchone()[0])
        self.assertEqual([], registru.verifica_tot(con))

    def test_paginile_sau_parintele_diferite_opresc_importul(self):
        for schimbare in ({"pagina_la": 6}, {"parinte": None}, {"sursa": "s2"}):
            s = {"id": "s1:c1:s1", "sursa": "s1", "parinte": "s1:c1", "titlu": "S1", "pagina_de": 1, "pagina_la": 5, **schimbare}
            with self.subTest(schimbare=schimbare):
                with self.assertRaisesRegex(registru.Eroare, "s1:c1:s1 există în registru cu " + next(iter(schimbare))):
                    with registru.Scriere(self.dosar) as con:
                        importa.sectiuni_de_scris(con, [s])

    def test_pachetul_cere_aceleasi_valori(self):
        import pregateste
        self.assertIn("Secțiunile din registru", pregateste.reguli_suplimentare())


# ------------------------------------------------------------------ sarcina 304

class ProbeLotRenumerotat(Baza):
    """Două copii pornite din același registru deschid fiecare un lot nou al aceleiași materii."""

    APIS = "registru_apis.json"

    def setUp(self):
        super().setUp()
        import import_copie
        self.import_copie = import_copie
        self.tmp = self.tmp.resolve()
        self.dosar = dosar_cognito(self.tmp / "Cognito")
        (self.dosar / "Harta" / apis.NUME_HARTA).write_text("# Harta\n", encoding="utf-8")
        subprocess.run([sys.executable, "-B", str(AICI / "registru.py"), "--dosar", str(self.dosar), "init"],
                       check=True, capture_output=True)
        lot = apis.lot_id("Probă", 1)
        scrie_json(self.dosar / "Sistem" / self.APIS, {
            "elemente": [{"id": "t:vechi", "element": "Vechi", "tip": "termen", "materie": "Probă", "sens": "Probă",
                          "lot": lot, "ordine": 1}],
            "loturi": {lot: {"materie": "Probă", "nr": 1, "surse": "Cartea, p. 1", "presupune": ""}}})

    def lucrare(self, nume, termeni, surse="Cartea, p. 2", aparitie=False, completare=None):
        baza, lucru = self.tmp / f"baza-{nume}", self.tmp / f"lucru-{nume}"
        lucru.mkdir()
        self.import_copie.instantaneu(self.dosar, baza, lucru, [self.APIS])
        reg = importa.citeste(lucru / self.APIS)
        with contextlib.redirect_stdout(io.StringIO()):
            detalii = apis.lot_nou(reg, "Probă", surse, "")
        lot = apis.lot_id("Probă", detalii["nr"])
        for i, t in enumerate(termeni, 1):
            reg["elemente"].append({"id": f"t:{t}", "element": t, "tip": "termen", "materie": "Probă", "sens": "Probă",
                                    "lot": lot, "ordine": i})
        if aparitie:
            vechi = next(e for e in reg["elemente"] if e["id"] == "t:vechi")
            vechi["aparitii"] = [{"lot": lot, "ordine": len(termeni) + 1, "sursa": surse}]
        if completare:
            with contextlib.redirect_stdout(io.StringIO()):
                apis.adauga_elemente(reg, {"materie": "Probă", "elemente": [
                    {"element": "Vechi", "tip": "termen", "sens": completare, "completare": True, "sursa": surse}]})
        apis.ordoneaza_registru(reg)
        importa.scrie_atomic(lucru / self.APIS, importa.codifica(reg))
        doc = self.import_copie.diferente_fisiere(baza, lucru, nume * 32, [self.APIS])
        cale = self.tmp / f"diferenta-{nume}.json"
        cale.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
        return cale

    def importa(self, cale):
        iesire = io.StringIO()
        with contextlib.redirect_stdout(iesire):
            self.assertTrue(self.import_copie.importa(self.dosar, cale))
        return iesire.getvalue()

    def verifica(self):
        r = subprocess.run([sys.executable, "-B", str(AICI / "apis.py"), "--dosar", str(self.dosar), "verifica"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Glosele trec controlul.", r.stdout)
        return importa.citeste(self.dosar / "Sistem" / self.APIS)

    def test_a_doua_copie_primeste_numarul_urmator(self):
        a, b = self.lucrare("a", ["alfa"]), self.lucrare("b", ["beta", "gama"], surse="Cartea, p. 3", aparitie=True)
        self.assertEqual(self.importa(a), "")
        raport = self.importa(b)
        self.assertIn("lotul Probă#2 din copie a devenit Probă#3", raport)
        reg = self.verifica()
        self.assertEqual(sorted(reg["loturi"]), ["Probă#1", "Probă#2", "Probă#3"])
        self.assertEqual(reg["loturi"]["Probă#3"]["nr"], 3)
        self.assertEqual(reg["loturi"]["Probă#3"]["surse"], "Cartea, p. 3")
        dupa_id = {e["id"]: e for e in reg["elemente"]}
        self.assertEqual(dupa_id["t:alfa"]["lot"], "Probă#2")
        self.assertEqual((dupa_id["t:beta"]["lot"], dupa_id["t:gama"]["lot"]), ("Probă#3", "Probă#3"))
        self.assertEqual([e["id"] for e in reg["elemente"]], ["t:vechi", "t:alfa", "t:beta", "t:gama"])
        # Apariția adăugată termenului vechi de a doua copie indică lotul renumerotat.
        self.assertEqual([x["lot"] for x in dupa_id["t:vechi"]["aparitii"]], ["Probă#3"])

    def apis(self, *argumente):
        return subprocess.run([sys.executable, "-B", str(AICI / "apis.py"), "--dosar", str(self.dosar), *argumente],
                              capture_output=True, text=True)

    def test_eticheta_completarii_urmeaza_lotul_renumerotat(self):
        # Proba lui Codex la 305: a doua copie, cu același număr de lot, aduce o completare.
        a = self.lucrare("a", ["alfa"])
        b = self.lucrare("b", ["beta"], surse="Cartea, p. 3", completare="detaliu din a doua copie")
        self.importa(a)
        self.assertIn("lotul Probă#2 din copie a devenit Probă#3", self.importa(b))
        vechi = next(e for e in self.verifica()["elemente"] if e["id"] == "t:vechi")
        self.assertEqual([(x["lot"], x["adaos"]) for x in vechi["aparitii"]],
                         [("Probă#3", " [lotul 3] detaliu din a doua copie")])
        self.assertEqual(vechi["sens"], "Probă [lotul 3] detaliu din a doua copie")
        r = self.apis("fise", "Probă", "--lot", "3")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("[lotul 3] detaliu din a doua copie", r.stdout)
        self.assertNotIn("lotul 2]", r.stdout)

    def test_verifica_prinde_eticheta_veche(self):
        lot = apis.lot_id("Probă", 3)
        reg = importa.citeste(self.dosar / "Sistem" / self.APIS)
        reg["loturi"][lot] = {"materie": "Probă", "nr": 3, "surse": "Cartea, p. 3", "presupune": ""}
        vechi = reg["elemente"][0]
        vechi["sens"] = "Probă [lotul 2] detaliu"
        vechi["aparitii"] = [{"lot": lot, "ordine": 2, "adaos": " [lotul 2] detaliu"}]
        importa.scrie_atomic(self.dosar / "Sistem" / self.APIS, importa.codifica(reg))
        r = self.apis("verifica")
        self.assertIn("eticheta greșită", r.stdout)
        self.assertIn("sensul are eticheta „[lotul 2]”", r.stdout)
        self.assertNotIn("Glosele trec controlul.", r.stdout)
        # Altă materie: eticheta poartă și numele ei.
        self.assertEqual(apis.adaos_lot("Chimie", lot, "x"), " [Probă, lotul 3] x")
        e = {"materie": "Chimie", "sens": "s [Probă, lotul 2] x", "nota": "[Probă, lotul 2] x",
             "aparitii": [{"lot": "Probă#2", "adaos": " [Probă, lotul 2] x"}]}
        apis.reeticheteaza(e, {"Probă#2": lot})
        self.assertEqual((e["sens"], e["aparitii"][0]["adaos"]), ("s [Probă, lotul 3] x", " [Probă, lotul 3] x"))
        self.assertEqual(apis.controale_etichete([{**e, "id": "t:x", "element": "x"}]), [])

    def test_aparitiile_din_ambele_copii(self):
        a, b = self.lucrare("a", ["alfa"], aparitie=True), self.lucrare("b", ["beta"], aparitie=True)
        self.importa(a)
        # Ambele copii adaugă o apariție aceluiași termen vechi: rămâne conflict, ca înainte.
        with self.assertRaisesRegex(registru.Eroare, "Conflict"), contextlib.redirect_stdout(io.StringIO()):
            self.import_copie.importa(self.dosar, b)
        self.assertEqual(sorted(importa.citeste(self.dosar / "Sistem" / self.APIS)["loturi"]), ["Probă#1", "Probă#2"])

    def test_lotul_identic_nu_se_dubleaza(self):
        a, b = self.lucrare("a", ["alfa"], aparitie=True), self.lucrare("b", ["alfa"], aparitie=True)
        self.importa(a)
        inainte = (self.dosar / "Sistem" / self.APIS).read_bytes()
        self.assertIn("era deja importat", self.importa(b))
        self.verifica()
        self.assertEqual((self.dosar / "Sistem" / self.APIS).read_bytes(), inainte)
        self.assertFalse(self.import_copie.importa(self.dosar, b))


if __name__ == "__main__":
    unittest.main()
