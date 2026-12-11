Lucrător: codex
Efort: high
Dosar: ~/Desktop/Medicina/Cognito

# Sarcina 10: verificările Gemini pornite din dirijor

Citești: raportul sarcinii 5 din `Echipa/Jurnal.md`, `Echipa/dirijor.py` (adaptorul `agy`), `python3 Sistem/pachet_verificare.py --help` și `Lucru/verificare-2026-12-10-1/pachet.md` (doar primele 15 rânduri, instrucțiunea).

`agy` (Antigravity CLI 1.5.28) e acum instalat pe Mac, cu contul Google AI Pro. Faci un tip nou de sarcină în dirijor, **„verificare”**: antetul numește profilul (`Profil: genetica-c3-pascanu`). Dirijorul rulează `pachet_verificare.py pregateste`, apoi pornește `agy` neinteractiv, cu modelul Gemini Neon și efortul din antet, în folderul pachetului, cu instrucțiunea standard (cheile din sursă întâi, apoi `propunere.json`, rezultatul în `verdicte-gemini.json`, fără scripturi și fără alte fișiere). **Aplicarea verdictelor rămâne manuală**, după controlul lui Octopus.

Nu apelezi `agy` real, pentru că sandboxul nu are rețea: testezi cu un `agy` fals și scrii în raport comanda cu care Andrei face o probă reală mică.
