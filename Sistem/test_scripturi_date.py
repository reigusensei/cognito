"""Probele defectelor grave din revizia scripturilor de date (sarcina 116).

Rulează: cd Sistem && python3 -m unittest test_scripturi_date
Totul se face în foldere temporare; nicio probă nu atinge Cognito real.
"""
import argparse
import contextlib
import fcntl
import io
import json
import os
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


if __name__ == "__main__":
    unittest.main()
