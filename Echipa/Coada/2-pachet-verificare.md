Efort: high
Dosar: ~/Desktop/Medicina/Cognito

# Sarcina 2: verificarea grilelor prin pachete

**Scopul:** grilele nesigure se verifică ieftin de un alt model. Un script pregătește tot ce trebuie, modelul doar judecă, iar un script aplică verdictele.

Citești: `Echipa/Propunere_eficienta_2026-12-10.md` §4 (pașii 4–5), ultimele două intrări GPT din `Echipa/Jurnal.md` (partea despre verificare), `Protocoale/Tyto_v1.31.md` §3, `python3 Sistem/registru.py --help` și `Texte/Pascanu 2005/README.md`.

Faci `Sistem/pachet_verificare.py`:
1. **`pregateste`** (filtru: profil sau ID-uri, starea `nesigur`, `--numar N`) face `Lucru/verificare-[data]-[n]/` cu:
   - `pachet.md`, pentru verificator: instrucțiunea scurtă și, pentru fiecare grilă, ID-ul, amprenta versiunii, enunțul și variantele **fără verdicte**, textul paginilor citate (din `Texte/`) și semnalările OCR pentru acele pagini. Imaginea paginii se face doar unde semnalările arată cifre, formule sau figuri folosite de grilă.
   - `propunere.json`, cu cheile, justificările și pasul decisiv. Verificatorul îl deschide abia după ce a stabilit singur cheia din sursă (verificarea oarbă).
   - `verdicte.json`, gol, cu formatul: `cheia_din_sursa` întâi, apoi `verdict` (ok / corectura / respinsa), `motiv`, `pagina` și, la corectură, variantele corectate.
   - Verificările mecanice, ca semnale (nu blochează): pagina există, justificarea se regăsește aproximativ pe pagină (parafrazarea rămâne validă), formatul.
2. **`aplica verdicte.json`:** verifică amprenta (grila n-a fost schimbată între timp) și aplică `ok` prin `registru.py item verifica`. Corecturile le aplică prin comanda de revizie din `registru.py`, dacă există; altfel le listează în raport. `--proba` arată ce s-ar aplica, fără să scrie.

**Proba:** pachetul pentru 12 din cele 61 de grile nesigure din capitolul I (`genetica-c1-pascanu`), alese pe ranguri și secțiuni diferite. Aplicarea o testezi doar pe o copie, cu un `verdicte.json` inventat. **Pe datele reale nu aplici nimic.**

**În raport:** mărimea pachetului în tokeni estimați (caractere / 4) și câte semnale mecanice au apărut.
