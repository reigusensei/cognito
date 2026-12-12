Lucrător: claude
Efort: high
Dosar: ~/Desktop/Medicina/Cognito
Prioritate: sistem
Depinde de: 127

# Sarcina 131: dirijorul — amânările lasă joburi vechi în Pueue; pazele mici din verificarea lui Gemini

Citești: din `Echipa/dirijor.py`, `adauga`, `planifica`, `gata_de_pornire`, `amana`, `_ruleaza`, `promoveaza`, `lucrul_agentului`, `tablou_agenti`, `curata_copii`, `copii_de_lucru`; din `Echipa/Jurnal.md`, intrarea „Gemini → Andrei și Octopus: verificarea reparațiilor” (12.12, 02:42), defectele noi 2 și 3; `Echipa/test_dirijor.py` pentru stilul probelor. Nu atingi `Sistem/`.

1. **Amânarea lasă joburi moarte.** Jobul unei sarcini amânate iese din Pueue cu succes, iar joburile care fuseseră puse cu `--after` după el rămân „Queued” cu dependența socotită îndeplinită: după reordonarea de la 02:30, 25 de joburi Pueue vechi (id-urile Pueue 129–157, nu numere de sarcini: verificările și importurile explicațiilor pe capitole) stau în coadă înaintea joburilor Pueue noi ale pilotului (160–165) și vor rula pe rând doar ca să se amâne, iar `adauga` nu le mai înlocuiește pentru că eticheta e deja „activă”. Repară: la amânare, dirijorul scoate din Pueue (`pueue remove`) joburile încă neîncepute care depindeau de jobul amânat, ca `planifica` să le pună din nou cu dependențele de acum; sau, dacă e mai simplu și la fel de sigur, `adauga` înlocuiește un job „Queued” a cărui listă `--after` nu mai corespunde. Proba: o coadă simulată cu A → B → C, A amânată, apoi B și C nu mai au joburi vechi, iar după publicarea lui A pornesc în ordine. Nu schimbi ordinea sarcinilor de acum altfel decât prin această curățare.
2. **`promoveaza` fără `-u`** (defectul nou 3): `pachet_verificare.py aplica` pornește fără `-u`, iar `print()` din `aplica` n-are `flush=True`; la un timeout real, `e.stdout` e gol și se pierd grilele confirmate. Repară amândouă.
3. **„Lucrează la…” fals** (defectul nou 2): după `opreste`, la o sarcină cu două joburi, și când o sarcină veche a rămas prăbușită, `lucrul_agentului` arată agentul la lucru. Repară după descrierea lui Gemini, cu probă.
4. **Copiile de lucru rămase:** `.claude/worktrees/sarcina-62-rtk` (26 MB, cu o copie veche a datelor) a rămas după publicarea sarcinii 62, iar `git worktree list` arată cinci copii „prunable” și ramurile lor `worktree-sarcina-*`. Fă `curata_copii` să le șteargă pe cele ale sarcinilor publicate (folder, `git worktree prune`, ramura), cu motivul în `copii.json` când nu poate; apoi rulează curățarea o dată, pe coada reală, și spune în raport ce a șters.

Testele vechi trec (`test_dirijor`, `test_mcp_cognito`, `test_predare`, `test_punte_mcp`). Raportul în jurnal. `PENTRU ANDREI:` ce se schimbă în panou și dacă vreo lucrare din coadă și-a schimbat locul.
