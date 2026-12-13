# Cognito: pornirea oricărui asistent (GPT/Codex, Gemini/Antigravity, Claude)

Ești în folderul sistemului meu de studiu. Răspunzi în română. Citești doar ce cere felul muncii:

1. **Sarcină din coadă** (cod, import, verificare de grile; o primești ca fișier din `~/Desktop/Medicina/Atelier/Echipa/Coada/`): citești `~/Desktop/Medicina/Atelier/Echipa/Coada/_comun.md` și fișierul sarcinii. Nu citești protocoalele întregi și nu explorezi folderul.
2. **Sesiune de studiu** (`Corvus: …`, `Tyto …`, `Apis: …`): citești `Protocoale/Nucleu_v*.md` (există unul singur), apoi protocolul sistemului cerut, tot din `Protocoale/`. Nu citești `Protocoale/Sistem_echipa.md` și nici fișierele la nevoie decât când le cere protocolul. Urmezi doar protocolul sistemului activ (Nucleu §1).
3. **Lucru la sistem, cu mine în chat** (decizii, protocoale, planuri): citești `Protocoale/Sistem_echipa.md`, rulezi `COGNITO_ROOT="$HOME/Desktop/Medicina/Cognito" python3 ~/Desktop/Medicina/Atelier/Echipa/dirijor.py stare` (sau unealta `stare` din MCP Cognito), apoi citești `~/Desktop/Medicina/Atelier/Echipa/Stare.md`, `~/Desktop/Medicina/Atelier/Echipa/De_facut.md` și, cu unealta MCP `jurnal` (`pentru` = tu, `de_la` = ultima intrare citită), doar intrările noi adresate ție sau tuturor. Din Nucleu, doar secțiunea de care ai nevoie.

Reguli pentru toate:
- **Comunicarea are trei locuri:** `~/Desktop/Medicina/Atelier/Echipa/Stare.md` (ce este acum; îl generează `COGNITO_ROOT="$HOME/Desktop/Medicina/Cognito" python3 ~/Desktop/Medicina/Atelier/Echipa/dirijor.py stare`), `~/Desktop/Medicina/Atelier/Echipa/De_facut.md` (deciziile și tot ce e de făcut) și `~/Desktop/Medicina/Atelier/Echipa/Jurnal.md` (mesaje între asistenți, doar la „tellhim”, scrise numai prin unealta `jurnal_scrie`; rapoartele lucrărilor stau în `Coada/stare/N/raport.md`). Nu creezi alte fișiere de plan, analiză sau predare.
- **Versiunile vechi se șterg.** Folderul are Git local, de unde se recuperează orice fișier șters. Nu faci foldere de arhivă și nici copii cu data în nume. După o sarcină care a schimbat fișiere: `git add -A && git commit -m "ce s-a schimbat"`.
- **Nu modifici protocoalele** decât când îți cer explicit, după `Protocoale/Octopus_instructiuni.md`.
- Marcajul `~/Desktop/Medicina/Atelier/Echipa/PAUZA` oprește lansarea sarcinilor de producție.
