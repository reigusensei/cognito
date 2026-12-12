Lucrător: codex
Fel: verificare-cod
Efort: medium
Doar citire: da
Dosar: ~/Desktop/Medicina/Cognito
Prioritate: sistem
Depinde de: 160

# Sarcina 173: verificarea de la alt furnizor a lucrărilor 160 (oprirea unei lucrări, arhivarea la cerere, MCP doar citire) și 159 (lucrările „doar citire”, așteptarea)

Excepție de la regulile comune: modifici doar `Echipa/Jurnal.md` (raportul); nu repari nimic.

Citești: `Echipa/Coada/160-doua-actiuni-in-panou.md` și `159-verificarile-in-afara-benzii-de-date.md`; rapoartele lor din `Echipa/Jurnal.md`; `git show` pe commiturile lor; din `Echipa/dirijor.py`, `Echipa/mcp_cognito.py` și `Echipa/panou.html`, părțile schimbate de ele; din `Echipa/De_facut.md`, la „Mărunte de sistem”, rândurile din 12.12, 18:14–18:20.

**De ce.** Amândouă sunt cod scris de Claude care schimbă cine are voie să facă ce: 160 oprește lucrări, pornește arhivarea jurnalului și restrânge acțiunile MCP la Octopus (regula „Pornirile” din `Protocoale/Sistem_echipa.md`); 159 lasă lucrările „doar citire” să ruleze în afara benzii de date. Le verifică alt furnizor înainte ca Andrei să se bazeze pe ele.

**Ce verifici**, cu probe pe o copie (`--dosar` în `/tmp`), nu din citit:
1. **Oprirea unei lucrări (160):** oprește doar jobul numit, cu procesele lui copil; celelalte joburi și veghea rămân neatinse; lucrarea ajunge la „De decis”; dacă ținea banda de date, paza datelor se face înainte ca banda să fie dată altcuiva; `reia` merge după oprire. Cauți un caz în care oprirea lasă un proces orfan sau banda ținută.
2. **Arhivarea la cerere (160):** veghea nu rotește niciodată singură, nici după o rotire de mână reușită; rotirea refuză când rulează o lucrare și când jurnalul s-a schimbat în ultimele 2 minute; fișierele din `jurnal-vechi/` nu se șterg înaintea recuperării; `--proba` nu scrie nimic.
3. **MCP „doar citire” (160):** în acest mod serverul nu oferă uneltele de acțiune și le refuză și când sunt chemate direct, pe nume, inclusiv cele noi; spui exact ce legături au rămas cu acces întreg și dacă pașii lăsați pentru Andrei sau pentru `--leaga` sunt compleți. Cauți o cale prin care un client „doar citire” ajunge totuși la o acțiune (alt nume de unealtă, puntea, panoul).
4. **„Doar citire: da” (159):** o lucrare cu acest câmp care atinge `Sistem/`, `Harta/`, `Materii/` sau alt fișier nepermis nu se publică; una care nu atinge nimic rulează cât banda de date e ținută de alta; o scriere făcută de altă lucrare în bandă nu e pusă în seama ei, iar una făcută de ea în afara benzii e prinsă. Cauți un caz în care o scriere în date trece neobservată.
5. **Așteptarea (159):** motivele afișate sunt cele adevărate. Reproduci defectul din `De_facut.md` (lucrare care scrie în date, cu agentul ocupat, afișată cu „Tyto deschis”) și spui dacă mai sunt și alte motive puse greșit.
6. Suita `test_dirijor.py`, `test_mcp_cognito.py` și `test_punte_mcp.py`.

Raportul în jurnal, pe puncte, cu „dovedit / infirmat / neverificat”; la 160, un rând final: „se poate folosi: da / nu, din cauza …”. Lucrezi după `_comun.md`.
