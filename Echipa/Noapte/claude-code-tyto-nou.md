Lucrare de noapte: „Tyto nou”, etapele 1 și 2. Andrei doarme, deci nu pune întrebări: unde nu e clar, alegi varianta cea mai prudentă, notezi și mergi mai departe.

Citește: Aplicatia/INTERFATA.md (specificația, are prioritate), Aplicatia/AGENTS.md, Aplicatia/CLAUDE.md și ultimele intrări din Echipa/Jurnal.md despre interfață (atlas, Nielsen). Prototipul de stil e Aplicatia/prototip/atlas.html.

ATENȚIE, în paralel rulează Codex (lucrarea de noapte din Echipa/Noapte/): scrie în datele reale din Sistem/ și, la final, în Aplicatia/ pe ramura principală. Deci:
- Nu lucra în Aplicatia/. Creează un worktree: `git -C Aplicatia worktree add ~/Desktop/Medicina/Tyto-nou -b interfata-noua` și lucrează numai acolo.
- Nu scrie în Sistem/ real. Testele rulează numai pe copii ale datelor, făcute în /tmp.
- Construiește aplicația separat: nume „Tyto nou”, alt identificator de aplicație, alt folder de construcție decât ~/.tyto-build, instalată ca „/Applications/Tyto nou.app”. Aplicația existentă Tyto.app nu se atinge.

DE FĂCUT: etapa 1 (rama) și etapa 2 (teste) din INTERFATA.md §8, cu criteriile lor de acceptare, ca teste jsdom pe copii. Reutilizează logica existentă (runde, trepte, verdicte, încercări, selecție, fisiere.js cu lacătul) și schimbă doar interfața. Formatele datelor rămân neschimbate. Fonturile (Manrope, Cormorant Garamond) se includ local în fonturi/, prin npm (@fontsource). Testele vechi trebuie să treacă în continuare.

Commituri mici, pe ramura interfata-noua. Dacă un pas eșuează, te oprești din pasul acela, notezi și treci la următorul. Nu ștergi nimic din afara worktree-ului.

RAPORTUL: Andrei îți dă voie să-l scrii direct în Echipa/Jurnal.md, ca intrare „Claude Code → Octopus”: ce s-a făcut din fiecare etapă, commiturile, testele, ce n-a fost făcut și de ce, și cum se pornește „Tyto nou”.
