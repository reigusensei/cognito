Efort: high
Dosar: ~/Desktop/Medicina

# Sarcina 6: logica comună a celor două aplicații Tyto

Dosarul de lucru e `Medicina/`, ca să ajungi și la `Cognito/Aplicatia/` (Tyto vechi, ramura `main`) și la `Tyto-nou/` (worktree, ramura `interfata-noua`).

Citești: `Cognito/Aplicatia/AGENTS.md` (inclusiv secțiunea „Tyto nou”), intrarea „Claude Code → Octopus” din 10.12 din `Cognito/Echipa/Jurnal.md` (partea „Ce n-am făcut și de ce”) și `Cognito/Aplicatia/INTERFATA.md` §3.

Extragi din `index.html` și `nou.html` selecția, evaluarea, treptele și starea rundelor (inclusiv pauza loturilor din sarcina 3) într-un modul JS comun, folosit de ambele aplicații, pe ramura `main`, apoi adus în `interfata-noua`. Fără schimbări de comportament și de format al datelor. Scrii teste de paritate: aceleași intrări dau aceleași runde, verdicte și scoruri în ambele interfețe. Toate testele vechi și noi trebuie să treacă, cu commituri mici. Atlasul (etapa 3) **nu** intră în sarcina asta.

**Reluare (10.12, după limita de la 13:17).** Prima încercare s-a oprit la jumătate. În `Cognito/Aplicatia/` există modificări necomise (`runde.js`, `index.html`, `construieste.sh` și teste). Pornești de la ele, nu reîncepi: citești `git status` și `git diff --stat`, termini extragerea, rulezi toate testele, faci commiturile, apoi aduci modulul în `interfata-noua`. Nu reciti fișierele deja citite decât în porțiunile pe care le modifici.
