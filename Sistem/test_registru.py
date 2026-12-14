"""Probele comenzilor din registru.py (Sistem/cognito.db).

Rulează: cd Sistem && python3 -m unittest test_registru
Totul se face în foldere temporare; nicio probă nu atinge Cognito real.
"""
import contextlib
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

AICI = Path(__file__).resolve().parent
sys.path.insert(0, str(AICI))

import registru  # noqa: E402


def baza_cu_cuprins(dosar):
    """Sursa s1: capitolul s1:c1 (p. 1–10) cu subsecțiunile s1:c1:a (p. 1–5) și s1:c1:b (p. 6–10); sursa s2 cu s2:c1.
    Cerințe: a:01 (p. 2), a:02 (p. 4), b:01 (p. 7), b:02 (p. 9, exclusă), s2:c1:01 (p. 3)."""
    (dosar / "Sistem").mkdir(parents=True, exist_ok=True)
    registru.init(dosar)
    with registru.Scriere(dosar) as con:
        for s in ("s1", "s2"):
            registru.scrie_sursa(con, {"id": s, "fisier": f"T/{s}.pdf", "autor": "A", "titlu": s, "fel": "facultate"})
        registru.scrie_sectiune(con, {"id": "s1:c1", "sursa": "s1", "titlu": "C1", "pagina_de": 1, "pagina_la": 10})
        registru.scrie_sectiune(con, {"id": "s1:c1:a", "sursa": "s1", "parinte": "s1:c1", "titlu": "A", "pagina_de": 1, "pagina_la": 5})
        registru.scrie_sectiune(con, {"id": "s1:c1:b", "sursa": "s1", "parinte": "s1:c1", "titlu": "B", "pagina_de": 6, "pagina_la": 10})
        registru.scrie_sectiune(con, {"id": "s2:c1", "sursa": "s2", "titlu": "D1", "pagina_de": 1, "pagina_la": 10})
        for i, sec, pag in (("s1:c1:a:01", "s1:c1:a", 2), ("s1:c1:a:02", "s1:c1:a", 4), ("s1:c1:b:01", "s1:c1:b", 7),
                            ("s1:c1:b:02", "s1:c1:b", 9), ("s2:c1:01", "s2:c1", 3)):
            registru.scrie_cerinta(con, {"id": i, "sectiune": sec, "pagina": pag, "text": f"Cerința {i}.", "tip": "definitie"})
        registru.exclude_cerinta(con, "s1:c1:b:02", "proba")
    registru._inchide_conexiunile()


class ProbeCitiriMarcheaza(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        baza_cu_cuprins(self.tmp)
        self.copii_initiale = self.copii()   # copia făcută de scrierea pregătitoare

    def tearDown(self):
        registru._inchide_conexiunile()

    def ruleaza(self, *arg):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            registru.main(["--dosar", str(self.tmp), "citiri", "marcheaza", *arg])
        registru._inchide_conexiunile()
        return out.getvalue()

    def citiri(self):
        con = registru.deschide(self.tmp)
        r = dict(con.execute("SELECT cerinta, data FROM citiri").fetchall())
        registru._inchide_conexiunile()
        return r

    def modificari(self):
        con = registru.deschide(self.tmp)
        n = con.execute("SELECT COUNT(*) FROM modificari WHERE tabel = 'citiri'").fetchone()[0]
        registru._inchide_conexiunile()
        return n

    def copii(self):
        return sorted((self.tmp / "Sistem" / ".copii").glob("cognito-*.db"))

    def copii_noi(self):
        return [c for c in self.copii() if c not in self.copii_initiale]

    def test_pe_sectiune_cu_subsectiunile_fara_cele_excluse(self):
        out = self.ruleaza("--sursa", "s1", "--sectiune", "s1:c1", "--data", "2026-12-14T10:00:00", "--motiv", "sesiunea Corvus")
        self.assertEqual(self.citiri(), {c: "2026-12-14T10:00:00" for c in ("s1:c1:a:01", "s1:c1:a:02", "s1:c1:b:01")})
        self.assertIn("OK: 3 cerințe marcate citite la 2026-12-14T10:00:00 (sesiunea Corvus); 0 erau deja citite", out)
        self.assertIn("s1:c1 (C1): 3 din 3 citite, 0 necitite", out)
        self.assertEqual(len(self.copii_noi()), 1)   # copia de siguranță dinaintea scrierii
        self.assertEqual(self.modificari(), 0)   # ca în aplicație: o citire nouă nu are formă veche

    def test_pe_pagini_si_citirile_vechi_raman_cu_data_lor(self):
        self.ruleaza("--sursa", "s1", "--sectiune", "s1:c1:a", "--data", "2026-12-01T08:00:00")
        out = self.ruleaza("--sursa", "s1", "--pagini", "4-7", "--data", "2026-12-14T10:00:00")
        self.assertEqual(self.citiri(), {"s1:c1:a:01": "2026-12-01T08:00:00", "s1:c1:a:02": "2026-12-01T08:00:00",
                                         "s1:c1:b:01": "2026-12-14T10:00:00"})
        self.assertIn("OK: 1 cerință marcată citite la 2026-12-14T10:00:00; 1 erau deja citite", out)
        self.assertIn("s1:c1:a (A): 2 din 2 citite, 0 necitite", out)
        self.assertIn("s1:c1:b (B): 1 din 1 citite, 0 necitite", out)
        self.assertNotIn("s2:c1", self.citiri())   # pagina 3 din altă sursă nu intră

    def test_o_singura_pagina_si_necitite_ramase(self):
        out = self.ruleaza("--sursa", "s1", "--pagini", "2")
        self.assertEqual(list(self.citiri()), ["s1:c1:a:01"])
        self.assertIn("s1:c1:a (A): 1 din 2 citite, 1 necitită", out)
        self.assertRegex(self.citiri()["s1:c1:a:01"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d$")   # data implicită: acum

    def test_a_doua_rulare_nu_schimba_nimic(self):
        self.ruleaza("--sursa", "s1", "--sectiune", "s1:c1", "--data", "2026-12-14T10:00:00")
        inainte, copii = self.citiri(), self.copii()
        out = self.ruleaza("--sursa", "s1", "--sectiune", "s1:c1", "--data", "2026-12-15T10:00:00")
        self.assertEqual(self.citiri(), inainte)
        self.assertEqual(self.copii(), copii)    # fără scriere, fără copie nouă
        self.assertIn("OK: 0 cerințe marcate citite la 2026-12-15T10:00:00; 3 erau deja citite", out)

    def test_erorile_nu_scriu(self):
        for arg, mesaj in (
            (("--sursa", "nu-exista", "--sectiune", "s1:c1"), "Sursa nu-exista nu există"),
            (("--sursa", "s2", "--sectiune", "s1:c1"), "e din sursa s1, nu din s2"),
            (("--sursa", "s1", "--sectiune", "s1:c9"), "Secțiunea s1:c9 nu există"),
            (("--sursa", "s1", "--pagini", "9-4"), "Interval de pagini invers"),
            (("--sursa", "s1", "--pagini", "a-b"), "--pagini cere DE-LA"),
            (("--sursa", "s1"), "fie --sectiune ID, fie --pagini"),
            (("--sursa", "s1", "--sectiune", "s1:c1", "--pagini", "1-3"), "fie --sectiune ID, fie --pagini"),
            (("--sursa", "s1", "--pagini", "9"), "Nicio cerință (neexclusă)"),
            (("--sursa", "s1", "--pagini", "1-3", "--data", "14.12.2026"), "--data cere"),
            (("--sursa", "s1", "--pagini", "1-3", "--data", "2026-13-40T10:00:00"), "--data cere"),
        ):
            with self.subTest(arg=arg):
                with self.assertRaises(registru.Eroare) as e:
                    self.ruleaza(*arg)
                self.assertIn(mesaj, str(e.exception))
                registru._inchide_conexiunile()
        self.assertEqual(self.citiri(), {})
        self.assertEqual(self.copii_noi(), [])


if __name__ == "__main__":
    unittest.main()
