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


# ------------------------------------------------------------ Apis v1.37: categoriile și densitatea (§2, §7)

import contextlib  # noqa: E402
import io  # noqa: E402

import apis  # noqa: E402


class ProbeCategoriiSiDensitate(unittest.TestCase):
    """Apis §7: categoria e un fel de lucru (nu disciplină, materie, clasă, generic), cu cel puțin trei membri.
    Apis §2: peste ~3 elemente pe pagină e avertisment, nu eroare."""

    def element(self, nume, **x):
        return {"id": f"t:{nume}", "element": nume, "tip": "termen", "materie": MATERIE, "lot": f"{MATERIE}#1",
                "ordine": 1, "sens": "s", "glosa": "glosa " + nume[::-1], "definitie": "definiția " + nume[::-1], "clasa": apis.CLASE[0], **x}

    def registru(self, *elemente):
        return {"loturi": {f"{MATERIE}#1": {"materie": MATERIE, "nr": 1, "data": "2026-12-01", "creat": "", "surse": "",
                                            "acoperire": [{"sursa": "pascanu2005", "pagina_de": 7, "pagina_la": 8}]}},
                "elemente": list(elemente)}

    def test_categorie_invalida(self):
        for cat, motiv in (("Citogenetică", "disciplin"), ("genetică formală", "disciplin"), ("Genetică medicală", "materiei"),
                           ("structură", "clase"), ("proces", "generic"), ("Diagnostic prenatal", "majusculă")):
            self.assertIn(motiv, apis.categorie_invalida(cat, [MATERIE]) or "", cat)
        for cat in ("etapă a profazei I", "anomalie numerică", "enzimă de reparare a ADN-ului", "ADN repetat în tandem", ""):
            self.assertIsNone(apis.categorie_invalida(cat, [MATERIE]), cat)

    def test_completeaza_refuza_categoria_disciplina(self):
        reg = self.registru(self.element("haploid"))
        with contextlib.redirect_stdout(io.StringIO()) as out, self.assertRaises(SystemExit):
            apis.completeaza_fise(reg, {"materie": MATERIE, "fise": [{"id": "t:haploid", "categorie": "Citogenetică"}]})
        self.assertIn("nu ce e", out.getvalue())

    def test_completeaza_avertizeaza_categoria_mica(self):
        reg = self.registru(self.element("haploid"), self.element("diploid"),
                            *[self.element(f"x{i}", categorie="număr de cromozomi") for i in range(3)])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            apis.completeaza_fise(reg, {"materie": MATERIE, "fise": [{"id": "t:haploid", "categorie": "set de cromozomi"}]})
        text = out.getvalue()
        self.assertIn("„set de cromozomi” are 1 element", text)
        self.assertIn("„număr de cromozomi” (3)", text)

    def test_adauga_avertizeaza_densitatea(self):
        reg = self.registru()
        bucata = {"materie": MATERIE, "elemente": [{"element": f"termen{i}", "tip": "notiune", "sens": f"sensul {i}",
                                                     "sursa": "Pascanu 2005, p. 7"} for i in range(5)]}
        with contextlib.redirect_stdout(io.StringIO()) as out:
            apis.adauga_elemente(reg, bucata, doar_verifica=True)
        self.assertIn("densitate mare: 5 elemente pe 1 pagini", out.getvalue())
        bucata["elemente"] = bucata["elemente"][:2]
        with contextlib.redirect_stdout(io.StringIO()) as out:
            apis.adauga_elemente(reg, bucata, doar_verifica=True)
        self.assertNotIn("densitate mare", out.getvalue())

    def test_adauga_refuza_categoria_generica(self):
        reg = self.registru()
        bucata = {"materie": MATERIE, "elemente": [{"element": "haploid", "tip": "termen", "sens": "s", "categorie": "proces",
                                                     "sursa": "Pascanu 2005, p. 7"}]}
        with contextlib.redirect_stdout(io.StringIO()) as out, self.assertRaises(SystemExit):
            apis.adauga_elemente(reg, bucata, doar_verifica=True)
        self.assertIn("generic", out.getvalue())

    def test_pagini_din_sursa(self):
        self.assertEqual(apis.pagini_din_sursa("Bănescu 2015, pp. 22–23 (PDF 28–29) · x"), {22, 23})
        self.assertEqual(apis.pagini_din_sursa("Pașcanu 2005, p. 97, 111"), {97, 111})
        self.assertEqual(apis.pagini_din_sursa("fără pagină"), set())
