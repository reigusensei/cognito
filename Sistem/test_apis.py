"""Probele acoperirii loturilor din apis.py (`lot --sursa ID --pagini DE-LA`, `lot --nr N`, `loturi`).

Rulează: cd Sistem && python3 -m unittest test_apis
Totul se face în foldere temporare; nicio probă nu atinge Cognito real.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

AICI = Path(__file__).resolve().parent
sys.path.insert(0, str(AICI))

import registru  # noqa: E402

MATERIE = "Genetică medicală"


class ProbeAcoperire(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp(prefix="test_apis_"))
        (self.d / "Harta").mkdir()
        (self.d / "Harta" / "Harta_cunoasterii.md").write_text("# Harta\n", encoding="utf-8")
        (self.d / "Sistem").mkdir()
        registru.init(self.d)
        with registru.Scriere(self.d) as con:
            registru.scrie_sursa(con, {"id": "pascanu2005", "fisier": "T/p.pdf", "titlu": "Aplicații practice",
                                       "autor": "Ionela Pașcanu, Katalin Csép, Claudia Mureșan", "an": 2005, "fel": "facultate"})
        registru._inchide_conexiunile()

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def apis(self, *args):
        r = subprocess.run([sys.executable, str(AICI / "apis.py"), "--dosar", str(self.d), *args],
                           capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def registru_apis(self):
        return json.loads((self.d / "Sistem" / "registru_apis.json").read_text(encoding="utf-8"))

    def scrie_registru_vechi(self):
        """Un registru de dinainte de acoperire: lotul 1 cu un element și doar `surse` text."""
        reg = {"elemente": [{"id": "x1", "element": "haploid", "tip": "termen", "materie": MATERIE,
                             "lot": f"{MATERIE}#1", "ordine": 1, "sens": "cu un singur set de cromozomi"}],
               "loturi": {f"{MATERIE}#1": {"materie": MATERIE, "nr": 1, "data": "2026-12-01",
                                            "creat": "2026-12-01T00:00:00", "surse": "Pașcanu 2005, cap. I",
                                            "presupune": ""}}}
        brut = json.dumps(reg, ensure_ascii=False, indent=1)
        (self.d / "Sistem" / "registru_apis.json").write_text(brut, encoding="utf-8")
        return brut

    def test_lot_nou_cu_acoperire(self):
        cod, out = self.apis("lot", MATERIE, "--surse", "cap. V", "--sursa", "pascanu2005", "--pagini", "51-57",
                             "--sursa", "pascanu2005", "--pagini", "58")
        self.assertEqual(cod, 0, out)
        lot = self.registru_apis()["loturi"][f"{MATERIE}#1"]
        self.assertEqual(lot["acoperire"], [{"sursa": "pascanu2005", "pagina_de": 51, "pagina_la": 57},
                                            {"sursa": "pascanu2005", "pagina_de": 58, "pagina_la": 58}])
        self.assertEqual(lot["surse"], "cap. V")

    def test_lot_nou_fara_acoperire_e_eroare(self):
        cod, out = self.apis("lot", MATERIE, "--surse", "cap. V")
        self.assertNotEqual(cod, 0)
        self.assertIn("EROARE", out)
        self.assertIn("--sursa pascanu2005 --pagini 51-57", out)
        self.assertFalse((self.d / "Sistem" / "registru_apis.json").exists())

    def test_sursa_inexistenta_e_eroare(self):
        cod, out = self.apis("lot", MATERIE, "--sursa", "nuexista", "--pagini", "1-2")
        self.assertNotEqual(cod, 0)
        self.assertIn("nuexista", out)
        self.assertFalse((self.d / "Sistem" / "registru_apis.json").exists())

    def test_pagini_gresite_si_perechi_incomplete(self):
        for args in (["--sursa", "pascanu2005", "--pagini", "57-51"], ["--sursa", "pascanu2005", "--pagini", "p51"],
                     ["--sursa", "pascanu2005"]):
            cod, out = self.apis("lot", MATERIE, *args)
            self.assertNotEqual(cod, 0, args)
            self.assertIn("EROARE", out)

    def test_nr_pe_lot_existent(self):
        self.scrie_registru_vechi()
        elemente = self.registru_apis()["elemente"]
        cod, out = self.apis("lot", MATERIE, "--nr", "1", "--sursa", "pascanu2005", "--pagini", "7-20")
        self.assertEqual(cod, 0, out)
        reg = self.registru_apis()
        self.assertEqual(reg["loturi"][f"{MATERIE}#1"]["acoperire"],
                         [{"sursa": "pascanu2005", "pagina_de": 7, "pagina_la": 20}])
        self.assertEqual(reg["elemente"], elemente)
        self.assertEqual(len(reg["loturi"]), 1)
        cod, out = self.apis("lot", MATERIE, "--nr", "1", "--sursa", "pascanu2005", "--pagini", "7-10")
        self.assertEqual(cod, 0, out)
        self.assertIn("înlocuită", out)
        self.assertEqual(self.registru_apis()["loturi"][f"{MATERIE}#1"]["acoperire"][0]["pagina_la"], 10)
        cod, out = self.apis("lot", MATERIE, "--nr", "5", "--sursa", "pascanu2005", "--pagini", "7")
        self.assertNotEqual(cod, 0)

    def test_reface_pastreaza_acoperirea(self):
        self.scrie_registru_vechi()
        self.apis("lot", MATERIE, "--nr", "1", "--sursa", "pascanu2005", "--pagini", "7-20")
        cod, out = self.apis("lot", MATERIE, "--reface")
        self.assertEqual(cod, 0, out)
        lot = self.registru_apis()["loturi"][f"{MATERIE}#1"]
        self.assertEqual(lot["acoperire"], [{"sursa": "pascanu2005", "pagina_de": 7, "pagina_la": 20}])
        # lotul gol și acoperit se reia fără perechi noi
        cod, out = self.apis("lot", MATERIE)
        self.assertEqual(cod, 0, out)

    def test_loturi_afiseaza_acoperirea(self):
        self.apis("lot", MATERIE, "--surse", "cap. V", "--sursa", "pascanu2005", "--pagini", "51-57",
                  "--sursa", "pascanu2005", "--pagini", "60")
        cod, out = self.apis("loturi")
        self.assertEqual(cod, 0, out)
        self.assertIn("Pașcanu 2005, p. 51–57, 60", out)
        self.assertIn("cap. V", out)

    def test_registru_vechi_se_citeste_neschimbat(self):
        brut = self.scrie_registru_vechi()
        cod, out = self.apis("loturi")
        self.assertEqual(cod, 0, out)
        self.assertIn("lotul 1 (2026-12-01)", out)
        self.assertIn("Pașcanu 2005, cap. I", out)
        self.assertEqual((self.d / "Sistem" / "registru_apis.json").read_text(encoding="utf-8"), brut)


if __name__ == "__main__":
    unittest.main()
