Efort: high
Dosar: ~/Desktop/Medicina/Cognito

# Sarcina 4: pachetul de producție pe secțiuni

**Scopul:** un capitol nou se produce pe secțiuni, dintr-un pachet făcut de script, fără explorare, fără protocoale întregi și fără zeci de imagini.

Citești: `Echipa/Propunere_eficienta_2026-12-10.md` §4 (pașii 1–3), `Echipa/Import/FISA.md`, `Texte/Pascanu 2005/README.md` și `python3 Sistem/importa.py --help`.

Faci `Sistem/pregateste.py` (exemplu: `--sursa [id] --pagini 51-57`, sau o secțiune), care scrie `Lucru/[sursa]-p[de]-[la]/` cu:
- `instructiune.md`: cinci rânduri pentru producător (citește pachetul, scrie un singur JSON, rulează `importa.py --proba` până trece, nu aplica, oprește-te);
- `pachet.md`:
  - regulile din FISA;
  - textul paginilor;
  - semnalările OCR ale acelor pagini, cu lista paginilor de verificat pe scan;
  - ID-urile Apis existente care apar în text (normalizat);
  - modulele materiei și ID-urile surselor și secțiunilor existente;
  - termenii, cerințele și distribuția cheilor din secțiunile deja lucrate ale aceluiași capitol (din bază și din JSON-urile din `Lucru/`), ca să nu apară dubluri și cheile să rămână echilibrate pe capitol;
- `pagini/`: imagini doar pentru paginile semnalate, la rezoluție moderată.

**Proba:** pachetul pentru **prima secțiune a capitolului V** din Pașcanu (capitolul are p. 51–57; limitele secțiunii le iei din cuprins sau din text). Nu produci JSON-ul: asta e sarcina 4b, măsurată separat. **În raport:** mărimea pachetului (tokeni estimați) și numărul de imagini.
