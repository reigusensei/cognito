Efort: high
Dosar: ~/Desktop/Medicina/Cognito

# Sarcina 5: dirijorul, din unelte existente

**Principiul:** nu scriem ce există deja. Folosim `pueue` pentru coadă și reluare și `ccusage` pentru consum. Scriem doar ce le lipsește: așteptarea la limita furnizorului, rezultatul publicat o singură dată și `Stare.md`.

Citești: intrările din 10.12 din `Echipa/Jurnal.md` despre dirijor și reutilizare (GPT, Gemini), `Echipa/Coada/ruleaza.sh` și antetul fișierelor din `Echipa/Coada/`. Verifici că `pueue` și `ccusage` sunt instalate (`pueue --version`, `ccusage --version`). Dacă lipsesc, te oprești și scrii în raport comanda de instalare. Nu instalezi nimic.

Faci `Echipa/dirijor.py` (subțire), care înlocuiește `ruleaza.sh`:
- **`adauga N…`** pune sarcinile din `Echipa/Coada/` în `pueue`, cu un singur loc de execuție (`pueue parallel 1`), respectând `Depinde de:`. Antetul sarcinii: `Lucrător:` (codex implicit / claude / agy), `Efort:`, `Dosar:`. Nu pornește dacă Tyto e deschis. Setările sandboxului rămân cele din `ruleaza.sh`.
- **Limita:** la „usage limit” / „try again at HH:MM”, jobul așteaptă până atunci; fără oră, reîncearcă din 30 în 30 de minute. La reluare, un rezultat deja produs nu se refolosește și nu se importă de două ori (marcaj de stare per sarcină în `Echipa/Coada/stare/`).
- **Consumul** îl iei din `ccusage` (Codex, Claude Code, Gemini/agy, cu `--json`) și îl atașezi sarcinii în `Echipa/Consum.tsv`, cu același format ca acum. Dacă `ccusage` nu acoperă un lucrător, folosești tokenii raportați de CLI.
- **`Echipa/Stare.md`**, generat după fiecare sarcină, de cel mult o pagină:
  - grilele verificate și nesigure, cerințele acoperite (din `registru.py`);
  - loturile (din `apis.py loturi`);
  - coada (din `pueue status`);
  - consumul pe 7 zile.
- **Adaptoarele:** `codex exec` (ca în `ruleaza.sh`), `claude -p` și `agy` în modul neinteractiv (https://antigravity.google/docs/cli/headless/). Dacă un CLI lipsește, sarcina e marcată și coada merge mai departe.

Testezi cu lucrători falși: succesul, limita cu oră, limita fără oră și oprirea după ce rezultatul a fost produs. Nu rulezi sarcini reale. **În raport:** comenzile pentru Andrei (cel mult trei: adăugare, stare, oprire) și schimbarea necesară în Nucleu §3 („Echipa”), ca asistenții să citească `Stare.md` la pornire.
