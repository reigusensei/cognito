#!/usr/bin/env python3
"""Teste izolate pentru Sistem/pregateste.py. Toate scrierile merg în /tmp."""

import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SISTEM = Path(__file__).resolve().parent
REAL_COGNITO = SISTEM.parent.resolve()
if str(SISTEM) not in sys.path:
    sys.path.insert(0, str(SISTEM))

import apis
import pregateste
import registru


TYTO_PROTO_TEST = """# PROTOCOLUL TYTO v1.31

## 1. Comenzi
- Comenzi de test.

## 2. Rangurile
Rangul îl aleg eu. Nu îl schimbi.

- **D — Nivelul de promovare.** Răspunsul se află într-un singur loc din material.
- **C — Nivelul academic.** Explică mecanismul din curs și leagă două noțiuni.
- **B — Excelența academică.** Stăpânește excepțiile și capcanele de grilă.
- **A — Standardul internațional.** Caz în mai mulți pași.
- **S — Nivelul de cercetare.** Lucrează cu date experimentale.
- **SS — Frontiera cunoașterii.** Propune o ipoteză nouă.

La verificare arăți pasul decisiv și capcanele pe rang:
**D** — valoarea vecină; **C** — cauza și efectul inversate; **B** — generalizarea fără excepție; **A** — pas rupt; **S** — suprainterpretări.

## 3. Grile
- Acest bloc NU trebuie inclus în secțiunea de ranguri din pachet.
"""


class TestPregateste(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="cognito-pregateste-test-", dir="/tmp")
        self.dosar = Path(self._tmp.name).resolve()
        assert not str(self.dosar).startswith(str(REAL_COGNITO)), "folderul de test nu poate fi în Cognito real"
        self.addCleanup(self._tmp.cleanup)

        (self.dosar / "Sistem").mkdir()
        (self.dosar / "Echipa" / "Import").mkdir(parents=True)
        (self.dosar / "Protocoale").mkdir()
        (self.dosar / "Materii" / "Test").mkdir(parents=True)
        (self.dosar / "Texte" / "Sursa 1").mkdir(parents=True)
        (self.dosar / "Lucru" / "proiect").mkdir(parents=True)

        (self.dosar / "Echipa" / "Import" / "FISA.md").write_text(
            "# Importul unui capitol în Cognito\n\nReguli de probă.\n",
            encoding="utf-8",
        )
        (self.dosar / "Protocoale" / "Tyto_v1.31.md").write_text(TYTO_PROTO_TEST, encoding="utf-8")
        (self.dosar / "Materii" / "Test" / "Harta materiei.md").write_text(
            "# Harta materiei\n\n1. Modul de bază\n2. Modul avansat\n",
            encoding="utf-8",
        )

        reg_apis = {
            "loturi": {
                "Test#1": {"materie": "Test", "surse": "Autor Test, Sursa 1, pp. 1–2"}
            },
            "elemente": [
                {
                    "id": "t:cromozom",
                    "tip": "notiune",
                    "element": "cromozom",
                    "materie": "Test",
                    "lot": "Test#1",
                    "sursa": "Sursa 1, p. 1",
                }
            ],
        }
        (self.dosar / "Sistem" / "registru_apis.json").write_text(
            json.dumps(reg_apis, ensure_ascii=False),
            encoding="utf-8",
        )

        # Inițializează SQLite izolat în /tmp prin registru.init
        registru.init(self.dosar)
        con = registru.deschide(self.dosar)
        try:
            acum = "2026-12-10T10:00:00"
            con.execute(
                "INSERT INTO surse (id, fisier, autor, titlu, an, editia, fel, are_text, creat) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                ("s1", "Test/Sursa 1.pdf", "Autor Test", "Sursa 1", 2025, "ed. 1", "facultate", 1, acum),
            )
            con.execute(
                "INSERT INTO surse (id, fisier, autor, titlu, an, editia, fel, are_text, creat) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                ("s2", "Test/Sursa 2.pdf", "Autor Doi", "Sursa 2", 2024, "ed. 1", "facultate", 1, acum),
            )
            sectiuni = [
                ("s1:c1", "s1", None, "Capitolul I. Bazele", 1, 6, 1),
                ("s1:c1:s1", "s1", "s1:c1", "1. Prima secțiune", 1, 2, 2),
                ("s1:c1:s2", "s1", "s1:c1", "2. A doua secțiune", 3, 4, 3),
                ("s1:c1:s3", "s1", "s1:c1", "3. A treia secțiune", 5, 6, 4),
                ("s1:c2", "s1", None, "Capitolul II. Continuare", 7, 8, 5),
                ("s1:c2:s1", "s1", "s1:c2", "1. Secțiunea din C2", 7, 8, 6),
                ("s2:c1", "s2", None, "Capitolul I din S2", 1, 2, 1),
            ]
            for sid, sursa, parinte, titlu, pde, pla, ord_ in sectiuni:
                con.execute(
                    "INSERT INTO sectiuni (id, sursa, parinte, titlu, pagina_de, pagina_la, ordine, creat) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (sid, sursa, parinte, titlu, pde, pla, ord_, acum),
                )
            con.execute(
                "INSERT INTO cerinte (id, sectiune, pagina, text, tip, element, ordine, creat) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                ("s1:c1:s1:01", "s1:c1:s1", 1, "Definește cromozomul.", "definitie", "t:cromozom", 1, acum),
            )
            con.execute(
                "INSERT INTO itemi (id, rang, tip, familie, nr_familie, enunt, pas_decisiv, stare, generat_de, creat) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                ("s1:c1:s1:01:g1", "D", "grila", "s1:c1:s1:01", 1, "Enunț test din bază?", "Pas", "verificat", "GPT", acum),
            )
            con.execute("INSERT INTO item_cerinte (item, cerinta) VALUES (?, ?)", ("s1:c1:s1:01:g1", "s1:c1:s1:01"))
            for idx, lit in enumerate(("A", "B", "C", "D", "E")):
                con.execute(
                    "INSERT INTO variante (item, litera, text, corecta, justificare, pagina) VALUES (?, ?, ?, ?, ?, ?)",
                    ("s1:c1:s1:01:g1", lit, f"Var {lit}", 1 if idx in (0, 2) else 0, f"Just {lit}", 1),
                )
            con.commit()
        finally:
            con.close()

        # Proiect suplimentar în Lucru/ pentru a testa istoricul mixt (bază + Lucru)
        proiect_json = {
            "materie": "Test",
            "sectiuni": [
                {"id": "s1:c1:s2", "sursa": "s1", "parinte": "s1:c1", "titlu": "2. A doua secțiune", "pagina_de": 3, "pagina_la": 4}
            ],
            "lot": {"surse": "Autor Test, Sursa 1, pp. 3–4", "elemente": [
                {"element": "nucleozom", "tip": "notiune", "sens": "Unitate de bază a cromatinei.", "sursa": "Sursa 1, p. 3"}
            ]},
            "cerinte": [
                {"id": "s1:c1:s2:01", "sectiune": "s1:c1:s2", "pagina": 3, "text": "Descrie nucleozomul.", "tip": "definitie"}
            ],
            "grile": [
                {
                    "id": "s1:c1:s2:01:g1",
                    "rang": "C",
                    "cerinte": ["s1:c1:s2:01"],
                    "variante": [
                        {"litera": "A", "corecta": 0},
                        {"litera": "B", "corecta": 1},
                        {"litera": "C", "corecta": 0},
                        {"litera": "D", "corecta": 1},
                        {"litera": "E", "corecta": 0},
                    ],
                }
            ],
        }
        (self.dosar / "Lucru" / "proiect" / "sectiune.json").write_text(
            json.dumps(proiect_json, ensure_ascii=False),
            encoding="utf-8",
        )

        # Pagini OCR 1..12 și Semnalari.tsv (semnalate: 1, 3, 6, 10)
        for p in range(1, 13):
            extra = " Un cromozom este prezent aici." if p in (1, 5, 9) else ""
            (self.dosar / "Texte" / "Sursa 1" / f"p-{p:03d}.txt").write_text(
                f"Text OCR pagina {p}.{extra}\nA doua linie p. {p}.\n",
                encoding="utf-8",
            )
        semnalari = [
            "fișier\tPDF\tlinie\tmotiv\tfragment",
            "p-001.txt\t11\t1\tfigură\tFig. 1",
            "p-003.txt\t13\t0\ttabel\tTabel 1",
            "p-006.txt\t16\t2\tformulă\t2n=46",
            "p-010.txt\t20\t1\texponent\t10^3",
        ]
        (self.dosar / "Texte" / "Sursa 1" / "Semnalari.tsv").write_text(
            "\n".join(semnalari) + "\n",
            encoding="utf-8",
        )

        self.render_calls = []

        def fake_imagine(_scan_self, pdf, numar, destinatie, tipar, *, decupeaza_cotor=False):
            self.render_calls.append((pdf.name, numar, destinatie.name))
            destinatie.write_bytes(b"\x89PNG\r\n\x1a\n")

        p_scan = patch.object(pregateste.Scan, "imagine", autospec=True, side_effect=fake_imagine)
        p_scan.start()
        self.addCleanup(p_scan.stop)

    def ruleaza(self, *argv):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            try:
                cod = pregateste.main(["--dosar", str(self.dosar), *argv])
            except SystemExit as e:
                cod = e.code if isinstance(e.code, int) else 2
        return cod, stdout.getvalue().strip(), stderr.getvalue().strip()

    # ------------------------------------------------- Schimbarea (1)

    def test_pachet_contine_clase_apis_reguli_si_ranguri(self):
        cod, out, err = self.ruleaza("--sursa", "s1", "--capitol", "9-12")
        self.assertEqual(cod, 0, msg=f"out={out} err={err}")
        pachet = (self.dosar / "Lucru" / "s1-p9-12" / "pachet.md").read_text(encoding="utf-8")

        for clasa in apis.CLASE:
            self.assertIn(f"`{clasa}`", pachet)

        self.assertIn("Glosa și definiția Apis", pachet)
        self.assertIn("nu trebuie să conțină numele termenului", pachet)

        self.assertIn("## Criteriile rangurilor (Tyto_v1.31.md §2)", pachet)
        for marker in ("D — Nivelul de promovare", "C — Nivelul academic", "B — Excelența academică",
                       "A — Standardul internațional", "S — Nivelul de cercetare", "SS — Frontiera cunoașterii",
                       "pasul decisiv"):
            self.assertIn(marker, pachet)
        self.assertNotIn("Acest bloc NU trebuie inclus", pachet)

        self.assertIn("Enunțul grilei", pachet)
        for cuvant in ("carte", "autor", "tabel", "figură", "pagină"):
            self.assertIn(cuvant, pachet)

    def test_eroare_cand_lipseste_protocol_tyto(self):
        (self.dosar / "Protocoale" / "Tyto_v1.31.md").unlink()
        cod, _, err = self.ruleaza("--sursa", "s1", "--capitol", "9-12")
        self.assertEqual(cod, 1)
        self.assertIn("Tyto_v1.31.md", err)

    def test_eroare_cand_lipseste_sectiunea_ranguri(self):
        (self.dosar / "Protocoale" / "Tyto_v1.31.md").write_text("# PROTOCOLUL TYTO\n\n## 1. Comenzi\nTest\n", encoding="utf-8")
        cod, _, err = self.ruleaza("--sursa", "s1", "--capitol", "9-12")
        self.assertEqual(cod, 1)
        self.assertIn("2. Rangurile", err)

    # ------------------------------------------------- Schimbarea (2)

    def test_capitol_nou_intreg_prin_sursa_si_interval(self):
        cod, out, err = self.ruleaza("--sursa", "s1", "--capitol", "9-12")
        self.assertEqual(cod, 0, msg=f"out={out} err={err}")
        dosar_p = self.dosar / "Lucru" / "s1-p9-12"
        self.assertTrue(dosar_p.is_dir())

        instr = (dosar_p / "instructiune.md").read_text(encoding="utf-8")
        self.assertIn("`capitol.json`", instr)
        self.assertIn("capitol.json", instr)

        pachet = (dosar_p / "pachet.md").read_text(encoding="utf-8")
        self.assertIn("Pachet de capitol întreg (pp. 9–12)", pachet)
        for p in (9, 10, 11, 12):
            self.assertIn(f"### p. {p}", pachet)
        self.assertNotIn("### p. 8", pachet)
        self.assertEqual([c[1] for c in self.render_calls], [20])
        self.assertTrue((dosar_p / "pagini" / "p-010.png").is_file())

    def test_capitol_existent_prin_id_fara_sursa(self):
        cod, out, err = self.ruleaza("--capitol", "s1:c1")
        self.assertEqual(cod, 0, msg=f"out={out} err={err}")
        dosar_p = self.dosar / "Lucru" / "s1-p1-6"
        self.assertTrue(dosar_p.is_dir())

        instr = (dosar_p / "instructiune.md").read_text(encoding="utf-8")
        self.assertIn("`capitol.json`", instr)

        pachet = (dosar_p / "pachet.md").read_text(encoding="utf-8")
        self.assertIn("# Capitolul I. Bazele · p. 1–6", pachet)
        self.assertIn("## Secțiuni incluse în pachet", pachet)
        self.assertIn("`s1:c1:s1`", pachet)
        self.assertIn("`s1:c1:s2`", pachet)
        self.assertIn("`s1:c1:s3`", pachet)
        # Istoric mixt (bază + Lucru) și distribuția cheilor
        self.assertIn("`t:cromozom`", pachet)
        self.assertIn("`t:nucleozom`", pachet)
        self.assertIn("Grile active cu cheie — 2 (bază 1, proiecte 1)", pachet)
        self.assertEqual([c[1] for c in self.render_calls], [11, 13, 16])

    def test_capitol_respinge_subsectiune_si_lipsa_sursa_si_lipsa_selectie(self):
        cod1, _, err1 = self.ruleaza("--capitol", "s1:c1:s1")
        self.assertEqual(cod1, 1)
        self.assertIn("nu este un capitol", err1)

        cod2, _, err2 = self.ruleaza("--capitol", "9-12")
        self.assertEqual(cod2, 1)
        self.assertIn("--sursa", err2)

        cod3, _, _ = self.ruleaza("--sursa", "s1")
        self.assertNotEqual(cod3, 0)

    def test_mai_multe_sectiuni_contigue_in_toate_sintaxele(self):
        for idx, args in enumerate((
            ("--sectiune", "s1:c1:s1", "s1:c1:s2"),
            ("--sectiune", "s1:c1:s1", "--sectiune", "s1:c1:s2"),
            ("--sectiuni", "s1:c1:s1", "s1:c1:s2"),
            ("--sectiune", "s1:c1:s1,s1:c1:s2"),
        )):
            dosar_p = self.dosar / "Lucru" / "s1-p1-4"
            if dosar_p.exists():
                for child in sorted(dosar_p.rglob("*"), reverse=True):
                    child.unlink() if child.is_file() else child.rmdir()
                dosar_p.rmdir()
            cod, out, err = self.ruleaza(*args)
            self.assertEqual(cod, 0, msg=f"varianta {idx}: out={out} err={err}")
            self.assertTrue(dosar_p.is_dir())
            instr = (dosar_p / "instructiune.md").read_text(encoding="utf-8")
            self.assertIn("`sectiuni.json`", instr)
            pachet = (dosar_p / "pachet.md").read_text(encoding="utf-8")
            self.assertIn("2 secțiuni", pachet)
            self.assertIn("## Secțiuni incluse în pachet", pachet)
            self.assertIn("`s1:c1:s1`", pachet)
            self.assertIn("`s1:c1:s2`", pachet)
            self.assertNotIn("### p. 5", pachet)

    def test_sectiuni_necontigue_omit_paginile_intermediare(self):
        cod, out, err = self.ruleaza("--sectiune", "s1:c1:s1", "s1:c1:s3")
        self.assertEqual(cod, 0, msg=f"out={out} err={err}")
        dosar_p = self.dosar / "Lucru" / "s1-p1-2_5-6"
        self.assertTrue(dosar_p.is_dir())

        instr = (dosar_p / "instructiune.md").read_text(encoding="utf-8")
        self.assertIn("`sectiuni.json`", instr)

        pachet = (dosar_p / "pachet.md").read_text(encoding="utf-8")
        self.assertIn("p. 1–2, 5–6", pachet)
        for p in (1, 2, 5, 6):
            self.assertIn(f"### p. {p}", pachet)
        for p in (3, 4):
            self.assertNotIn(f"### p. {p}", pachet)
        # p. 3 era semnalată în Semnalari.tsv, dar nu e în pachet -> nu trebuie randată
        self.assertEqual([c[1] for c in self.render_calls], [11, 16])
        self.assertFalse((dosar_p / "pagini" / "p-003.png").exists())

    def test_sectiuni_din_capitole_sau_surse_diferite_respinse(self):
        cod1, _, err1 = self.ruleaza("--sectiune", "s1:c1:s1", "s1:c2:s1")
        self.assertEqual(cod1, 1)
        self.assertIn("mai multor capitole", err1)

        cod2, _, err2 = self.ruleaza("--sectiune", "s1:c1:s1", "s2:c1")
        self.assertEqual(cod2, 1)
        self.assertIn("mai multor surse", err2)

    def test_sectiune_cu_capitol_de_la(self):
        cod_bad, _, err_bad = self.ruleaza("--sectiune", "s1:c1:s1", "s1:c1:s2", "--capitol", "1-3")
        self.assertEqual(cod_bad, 1)
        self.assertIn("--capitol", err_bad)

        cod_ok, out_ok, err_ok = self.ruleaza("--sectiune", "s1:c1:s1", "s1:c1:s2", "--capitol", "1-6")
        self.assertEqual(cod_ok, 0, msg=f"out={out_ok} err={err_ok}")
        self.assertTrue((self.dosar / "Lucru" / "s1-p1-4").is_dir())

    def test_compatibilitate_inapoi_pagini_sectiune_si_refuz_suprascriere(self):
        cod1, out1, err1 = self.ruleaza("--sursa", "s1", "--pagini", "9-10", "--capitol", "9-12")
        self.assertEqual(cod1, 0, msg=f"out={out1} err={err1}")
        d1 = self.dosar / "Lucru" / "s1-p9-10"
        self.assertTrue(d1.is_dir())
        self.assertIn("`sectiune.json`", (d1 / "instructiune.md").read_text(encoding="utf-8"))
        self.assertIn("Capitolul cuprinde pp. 9–12.", (d1 / "pachet.md").read_text(encoding="utf-8"))

        # Refuz suprascriere
        cod_dup, _, err_dup = self.ruleaza("--sursa", "s1", "--pagini", "9-10", "--capitol", "9-12")
        self.assertEqual(cod_dup, 1)
        self.assertIn("există deja", err_dup)

        # --pagini necontigue
        cod2, out2, err2 = self.ruleaza("--sursa", "s1", "--pagini", "1-2,5-6", "--capitol", "1-6")
        self.assertEqual(cod2, 0, msg=f"out={out2} err={err2}")
        d2 = self.dosar / "Lucru" / "s1-p1-2_5-6"
        self.assertTrue(d2.is_dir())
        p2 = (d2 / "pachet.md").read_text(encoding="utf-8")
        self.assertIn("### p. 1", p2)
        self.assertIn("### p. 5", p2)
        self.assertNotIn("### p. 3", p2)

        # --sectiune unică
        cod3, out3, err3 = self.ruleaza("--sectiune", "s1:c1:s1")
        self.assertEqual(cod3, 0, msg=f"out={out3} err={err3}")
        d3 = self.dosar / "Lucru" / "s1-p1-2"
        self.assertTrue(d3.is_dir())
        self.assertIn("`sectiune.json`", (d3 / "instructiune.md").read_text(encoding="utf-8"))

        # --sectiune pe un capitol rădăcină
        cod4, out4, err4 = self.ruleaza("--sectiune", "s1:c1")
        self.assertEqual(cod4, 0, msg=f"out={out4} err={err4}")
        d4 = self.dosar / "Lucru" / "s1-p1-6"
        self.assertTrue(d4.is_dir())
        self.assertIn("`capitol.json`", (d4 / "instructiune.md").read_text(encoding="utf-8"))


class ProbeLinter(unittest.TestCase):
    """Linterul redactării din importa.py (sarcina 36): avertizează, nu oprește importul."""

    def grila(self, enunt, variante):
        return {"id": "g", "enunt": enunt, "variante": [{"text": t, "corecta": c} for t, c in variante]}

    def test_grila_curata_nu_are_avertismente(self):
        import importa
        g = self.grila("Un pacient are un cariotip 47,XXY. Ce afirmații sunt corecte?",
                       [("Are un cromozom X suplimentar", True), ("Are fenotip masculin", True),
                        ("Are cariotip feminin", False), ("Are o trisomie autozomală", False),
                        ("Are doi cromozomi Y", False)])
        self.assertEqual(importa.avertismente_grila(g), [])

    def test_cele_patru_indicii(self):
        import importa
        g = self.grila("Conform tabelului 3, care dintre afirmații nu sunt corecte?",
                       [("Apare întotdeauna la băieți", False), ("Se transmite doar matern", False),
                        ("Variantă corectă explicată pe larg, cu detaliile mecanismului", True),
                        ("Scurtă", False), ("Altă scurtă", False)])
        a = " | ".join(importa.avertismente_grila(g))
        for indiciu in ("trimite la sursă („tabelului", "negație („nu sunt", "absolute doar în variantele greșite (A, B)",
                        "mai lungi"):
            self.assertIn(indiciu, a)

    def test_nu_din_scenariu_si_un_singur_absolut_trec(self):
        import importa
        g = self.grila("Fragmentul nu are centromer. Ce se întâmplă după telofază?",
                       [("Formează un micronucleu", True), ("Se pierde doar uneori", False),
                        ("Rămâne în nucleu", False), ("Se replică", False), ("Se atașează fusului", False)])
        self.assertEqual(importa.avertismente_grila(g), [])


class ProbePachetVerificare(unittest.TestCase):
    """`pachet_verificare.py pregateste` (sarcina 70, revizia lui Gemini, defectul 10)."""

    def test_formatul_se_verifica_pe_fiecare_grila(self):
        import pachet_verificare as pv
        candidati = [{"id": f"g{n}", "sectiune": f"s{n}", "rang": "C"} for n in (1, 2, 3)]
        verificate = []

        def verifica_item(con, i):
            verificate.append(i)
            return [f"defect {i}"]

        def versiune(con, i):
            return {"id": i, "generat_de": "claude-opus"}

        with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
            dosar = Path(tmp)
            for verificator in (None, "gpt-5"):
                verificate.clear()
                a = argparse_ns(profil="p", id_uri=None, numar=None, fara_propunere=False, verificator=verificator)
                with patch.object(pv.registru, "deschide", return_value=_Con()), \
                        patch.object(pv.registru, "grile_nesigure", return_value=candidati), \
                        patch.object(pv.registru, "versiune_grila", side_effect=versiune), \
                        patch.object(pv.registru, "amprenta_grilei", return_value="x"), \
                        patch.object(pv.registru, "verifica_item", side_effect=verifica_item), \
                        patch.object(pv, "incarca_pagini", return_value={}), \
                        patch.object(pv, "scrie_pachet"), \
                        patch.object(pv, "propunere", side_effect=lambda g, p, s: {"semnale_mecanice": s}), \
                        patch.object(pv, "json_scrie") as scrie, \
                        patch.object(pv.Path, "read_text", return_value=""), \
                        contextlib.redirect_stdout(io.StringIO()):
                    pv.pregateste(dosar, a)
                with self.subTest(verificator=verificator):
                    self.assertEqual(sorted(verificate), ["g1", "g2", "g3"])
                    self.assertEqual(sorted(scrie.call_args[0][1]["semnale_mecanice"]),
                                     [f"g{n} · format · defect g{n}" for n in (1, 2, 3)])


class _Con:
    def execute(self, *a):
        return None

    def close(self):
        pass


def argparse_ns(**kw):
    import argparse
    return argparse.Namespace(**kw)


if __name__ == "__main__":
    unittest.main()
