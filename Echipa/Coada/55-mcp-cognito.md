Lucrător: claude
Efort: high
Dosar: ~/Desktop/Medicina/Cognito
Prioritate: sistem
Depinde de: 57

# Sarcina 55: MCP Cognito — coada văzută și condusă ca unelte, din orice asistent

Citești: din `Echipa/dirijor.py`, acțiunile panoului (lista fixă de comenzi, din sarcina 47) și scrierea lui `tablou.json`; `Echipa/Coada/_comun.md`; antetul a două sarcini din `Echipa/Coada/` ca model. Dacă la sfârșitul acestui fișier există secțiunea „Observațiile celui de-al doilea cititor”, ții cont de ele unde nu contrazic sarcina și spui în raport ce ai făcut cu fiecare.

**De ce.** Octopus lucrează din chat, într-o mașină separată: vede fișierele, dar nu poate rula `dirijor.py` pe Mac. De aceea Andrei a lipit azi comenzi în Terminal. Panoul i-a dat lui Andrei butoane; MCP Cognito le dă asistenților aceleași acțiuni, ca unelte.

1. **Serverul:** `Echipa/mcp_cognito.py`, MCP prin stdio, scris doar cu biblioteca standard Python (fără pachete de instalat). Verifici versiunea de protocol pe care o cer Claude Desktop și Claude Code instalate pe acest Mac și o scrii în raport.
2. **Unelte de citit:** `stare` (ce e în `tablou.json`: agenții, cotele, coada, ce așteaptă decizia lui Andrei, ultimele lucrări), `sarcina` (antetul, starea și rândul pentru Andrei ale unei sarcini), `jurnal` (titlurile ultimelor N intrări și, la cerere, o intrare întreagă).
3. **Unelte de acțiune**, aceleași ca butoanele panoului și prin aceeași listă fixă de comenzi: pornește coada, oprește coada, pornește o ciornă, reia, reia după control, închide cu motiv. În plus `sarcina_noua`: scrie o ciornă în `Echipa/Coada/ciorne/` din antet și text, doar dacă dirijorul o poate citi ca sarcină; nu o pornește.
4. **Paza:** nicio unealtă nu rulează comenzi libere și nu scrie în afara `Echipa/Coada/ciorne/`. Uneltele de acțiune sunt marcate ca atare în descriere, ca aplicația să ceară acordul lui Andrei la fiecare apel.
5. **Legarea:** scrii în raport, gata de copiat, blocul de configurare pentru Claude Desktop și comanda pentru Claude Code (`claude mcp add …`). Nu modifici tu configurările din afara folderului.
6. **RTK:** Andrei a instalat azi RTK (`rtk init -g`). La sfârșit rulezi `rtk gain` și pui cifrele în raport; spui dacă vreo comandă rescrisă de RTK ți-a ascuns ceva de care aveai nevoie.

**Ce nu intră:** alt orchestrator, unelte care ating `Sistem/`, schimbări în panou.

Teste: o probă care pornește serverul ca proces, face `initialize`, `tools/list` și `tools/call` pentru `stare` și pentru o acțiune pe o copie (`--dosar`), și verifică refuzul unei ciorne care nu se poate citi. Testele vechi trec. Lucrezi într-un worktree și aduci schimbările pe `main` după `_comun.md`. Raportul în jurnal.
