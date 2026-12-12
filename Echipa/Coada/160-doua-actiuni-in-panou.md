Lucrător: claude
Fel: cod
Efort: high
Dosar: ~/Desktop/Medicina/Cognito
Prioritate: sistem
Depinde de: 158, 159

# Sarcina 160: două acțiuni noi în panou și în MCP — „oprește doar lucrarea asta” și „rotește jurnalul acum”

Citești: din `Echipa/dirijor.py`: `Panou.argumente`, `Panou.actioneaza`, `ACTIUNI_PANOU`, `reia`, `inchide`, `fara_rulare`, `opreste_la_eroare`; din `Echipa/mcp_cognito.py`: `actiune` și uneltele `reia`, `inchide`; `Echipa/panou.html`, lista cozii; raportul sarcinii 158 din `Echipa/Jurnal.md`.

**De ce (Andrei, 12.12, 17:22).** Pe 12.12, o lucrare blocată a ținut locul lui Claude 15 minute; din panou și din MCP se putea doar opri toată coada, iar `reia` și `inchide` răspundeau „rulează acum”. Iar rotirea jurnalului nu se poate porni decât din Terminal.

1. **„Oprește lucrarea”** (panou: buton la fiecare lucrare care rulează, cu confirmare; MCP: unealta `opreste_sarcina`, cu numărul): oprește doar jobul acelei lucrări (procesul ei și copiii lui), fără să atingă restul cozii. Lucrarea ajunge la „De decis” ca oprită de Andrei, cu „poate avea scrieri” după aceleași reguli ca o cădere; dacă ținea banda de date, paza datelor se face înainte ca banda să fie dată altcuiva. Veghea nu se poate opri așa.
2. **„Rotește jurnalul acum”** (panou: un buton, cu confirmare, care arată întâi ce ar muta, din `--proba`; MCP: unealta `roteste_jurnalul`, cu `proba` implicit adevărat): cheamă `roteste-jurnalul` și întoarce textul rezultatului. **O construiești doar dacă raportul sarcinii 158 se încheie cu „e sigur să pornească singură: da”**; altfel faci doar punctul 1 și spui asta în raport.
3. Aceleași paze ca la celelalte acțiuni (lista închisă, codul paginii, originea); uneltele MCP sunt marcate ca acțiuni care cer acordul lui Andrei.

Probele, pe o copie: oprirea unei lucrări false care rulează lasă celelalte joburi neatinse și eliberează banda agentului; oprirea uneia care ține banda de date; `reia` după oprire merge; rotirea de probă nu scrie nimic. Testele vechi trec. Nu atingi datele și nici protocoalele; rândurile pentru Ghid (panoul) le descrii în raport. Lucrezi după `_comun.md`.
