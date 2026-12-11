Lucrător: claude
Efort: high
Dosar: ~/Desktop/Medicina/Cognito

# Sarcina 43: coada pornește Claude Code cu unelte, iar „Tyto deschis” nu mai dă alarme false

**Se rulează din terminal (Claude Code), nu din coadă:** coada încă nu poate porni sarcini de cod. De aceea stă în `Coada/ciorne/`.

Citești: din `Echipa/dirijor.py`, `cli`, `tyto_deschis` și locul unde o sarcină cu text liber devine „produs” și „publicat”; `Echipa/Coada/stare/39/` (logul și `rezultat.md`); `Echipa/Coada/stare/40/stare.json`; `Echipa/Coada/_comun.md`.

**De ce.** Proba din 11.12, 17:25, cu sarcinile 39–41 puse de Octopus în coadă:
- 39 (cod, `Lucrător: claude`) a pornit cu `claude -p --permission-mode dontAsk`, fără unelte permise. Sesiunea n-a avut Bash și Edit, n-a lucrat nimic și a consumat 224 k tokeni. Dirijorul a notat-o „publicat”.
- 40 s-a oprit cu „Tyto este deschis (pgrep -f Tyto nou: cod 0; 71233 pgrep -l -f Tyto nou)”: `pgrep` s-a găsit pe sine.
- Verificarea „Tyto deschis” se face înaintea oricărei sarcini, deci cât studiază Andrei nu pornește nimic, nici munca la cod.

1. **Unelte pentru sarcinile cu text liber ale lui `claude`:** Bash în sandbox, Read, Edit, Write, Glob, Grep, fără întrebări. Apelurile fără unelte (verificarea, producția) rămân cum sunt. Sandbox-ul trebuie să lase scrierea acolo unde lucrează o sarcină de cod: `../Tyto-nou`, un worktree alături de `Cognito/`, `~/.tyto-build`, și să găsească Node în `~/.local/node`. Proba se face pe nevoile reale ale sarcinii 39 (worktree, o editare în `../Tyto-nou/nou.html`, un test Node, `./construieste-nou.sh --fara-instalare`), pe copii, nu cu un fișier în `/tmp`. Dacă sandbox-ul nu poate fi deschis atât cât trebuie, spui în raport ce rămâne de lipit în terminal și de ce.
2. **O sarcină nelucrată nu e „publicat”.** `_comun.md` cere ca ultimă linie a răspunsului `REZULTAT: făcut` sau `REZULTAT: nefăcut — motivul`. La „nefăcut” sau fără această linie, sarcina ajunge în `Stare.md`, la „De decis de Andrei”, iar sarcinile care depind de ea nu pornesc.
3. **`tyto_deschis` nu se mai găsește pe sine:** cauți aplicația după numele exact al procesului sau scoți din rezultat propriul `pgrep`. Pui în test rezultatul de azi.
4. **Verificarea „Tyto deschis” rămâne doar înaintea scrierilor în `Sistem/`:** aplicarea unei producții, promovarea după verificare și sarcinile care își declară scrierile în antet (alegi numele câmpului și îl pui în `ciorne/40-date-corecturi-c11-si-explicatii.md`). Sarcinile de cod pornesc și cu Tyto deschis.
5. **La sfârșit,** cu testele trecute și schimbările pe `main`: muți `ciorne/40-…md` și `ciorne/41-…md` în `Coada/` și rulezi `python3 Echipa/dirijor.py reia 39` (cu `--forteaza` dacă îl cere; 39 n-a scris nimic). Aștepți până vezi în logul sarcinii 39 primele apeluri cu unelte, apoi scrii raportul.

**Ce nu intră:** alt orchestrator, schimbări în verificare sau în producție.

Toate testele vechi trec (`test_dirijor`, `test_predare`); adaugi teste pentru punctele 1–4, cu lucrători simulați. Raportul în jurnal, după `_comun.md`.
