import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from apis_local import citeste_pagini, extrage, index_registru, interval


class ProbeApisLocal(unittest.TestCase):
    def test_fragmentul_pagina_dublurile_si_registrul(self):
        fragment = "Monosomie X și cromozom X."
        candidat = {"termen": "Monosomie X", "tip": "notiune", "pagina": 51, "fragment": fragment}
        with TemporaryDirectory() as director:
            cale = Path(director) / "registru.json"
            original = json.dumps({"elemente": [
                {"element": "monosomie X", "tip": "termen"},
                {"element": "cromozomul X", "nume_lexic": "cromozom X", "tip": "notiune"},
            ]})
            cale.write_text(original, encoding="utf-8")
            cunoscute = index_registru(cale)
            (Path(director) / "p-051.txt").write_text(fragment.replace("și ", "și\n"), encoding="utf-8")
            texte = citeste_pagini(Path(director), interval("51"))
            propuneri = [{**candidat, "termen": "monosomie X"}, candidat, {**candidat, "pagina": 5},
                         {**candidat, "fragment": fragment.replace("și", "sau")},
                         {**candidat, "termen": "omozom"},
                         {**candidat, "termen": "cromozom X"}]
            with patch("apis_local.cere", return_value=(propuneri, 5, 7)):
                raport = extrage(texte, cunoscute, 8192)
            self.assertEqual(original, cale.read_text(encoding="utf-8"))
        self.assertEqual(2, len(raport["candidati"]))
        self.assertEqual([["monosomie X"], ["cromozomul X"]],
                         [r["potriviri_registru"] for r in raport["candidati"]])
        self.assertEqual(4, len(raport["respinse"]))
        self.assertEqual((5, 7), (raport["tokeni_intrare"], raport["tokeni_iesire"]))
        self.assertEqual("Monosomie X", raport["candidati"][0]["aparitii"][0]["termen"])

    def test_o_aparitie_pe_fiecare_pagina(self):
        candidat = {"termen": "Turner", "tip": "notiune", "pagina": 1, "fragment": "Sindrom Turner."}
        with patch("apis_local.cere", side_effect=[([candidat], 5, 7), ([{**candidat, "pagina": 2}], 4, 6)]):
            raport = extrage({1: "Sindrom Turner.", 2: "Sindrom Turner."}, {}, 8192)
        self.assertEqual([1, 2], [r["pagina"] for r in raport["candidati"][0]["aparitii"]])
        self.assertEqual((9, 13), (raport["tokeni_intrare"], raport["tokeni_iesire"]))

    def test_147_reia_numai_paginile_fara_rezultat(self):
        texte = {1: "Un text.", 2: "Al doilea text.", 3: "Al treilea text."}
        with TemporaryDirectory() as dosar:
            reluare = Path(dosar) / "pagini"
            with patch("apis_local.cere", side_effect=[([], 5, 7), ValueError("incomplet"), ([], 6, 8)]):
                raport = extrage(texte, {}, 8192, reluare)
            self.assertEqual(raport["erori"], ["Pagina 2: incomplet"])
            self.assertEqual(sorted(x.name for x in reluare.iterdir()), ["p-001.json", "p-003.json"])
            with patch("apis_local.cere", return_value=([], 2, 3)) as cere:
                raport = extrage(texte, {}, 8192, reluare)
                cere.assert_called_once_with(2, texte[2], 8192)
            self.assertEqual(raport["erori"], [])
            self.assertEqual([p["pagina"] for p in raport["pagini"]], [1, 2, 3])
            self.assertEqual(raport["tokeni_intrare"], 13)
            self.assertEqual(raport["tokeni_incercare"], {"input_tokens": 2, "output_tokens": 3})
            with patch("apis_local.cere", return_value=([], 3, 4)) as cere:
                extrage({**texte, 3: "Alt text OCR."}, {}, 8192, reluare)
                cere.assert_called_once_with(3, "Alt text OCR.", 8192)

    def test_eroarea_indica_pagina(self):
        with patch("apis_local.cere", side_effect=ValueError("incomplet")):
            with self.assertRaisesRegex(ValueError, "Pagina 51: incomplet"):
                extrage({51: "Un text."}, {}, 8192)


if __name__ == "__main__":
    unittest.main()
