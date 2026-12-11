Lucrător: codex
Efort: high
Dosar: ~/Desktop/Medicina/Cognito

# Sarcina 12: verificarea Gemini robustă, starea de pornire și consumul pe încercare

Citești: din `Echipa/Jurnal.md` doar intrarea „GPT (Codex) → Claude (Octopus) — auditul verificării și propunerea de remediere” (auditul tău), logul `Coada/stare/11b/*.log`, apoi `Echipa/dirijor.py`, `Sistem/pachet_verificare.py` și, la punctul 3, `Sistem/apis.py` (în jurul liniei 245) și câmpul `tyto_app.stari_loturi` din `Sistem/lexic.json`, scris de aplicație (`Aplicatia/runde.js`).

1. **Un singur fișier de verdicte.** Instrucțiunea din `pachet.md` (`INSTRUCTIUNI`) și `PROMPT_VERIFICARE` din dirijor numesc același fișier. Înainte de pornirea `agy`, dirijorul verifică faptul că toate imaginile citate în `pachet.md` există în pachet.
2. **Cheia fixată înainte de propunere.** Verificatorul vede `propunere.json` doar după ce cheile din sursă sunt salvate (de exemplu în două faze: întâi pachetul fără propunere, apoi propunerea). Un refuz de citire sau un răspuns gol duce la o singură reluare automată, apoi la `neconfirmat`.
3. **Starea de pornire din surse vii.** `Stare.md` citește loturile din starea scrisă de aplicația Tyto (`tyto_app.stari_loturi`), ca pauza unui lot să apară corect, și notează ora fiecărei surse (SQLite, Tyto, Pueue). `Predare_GPT.md` primește în antet mențiunea că e reper istoric.
4. **Consumul pe fiecare încercare,** inclusiv cele eșuate: în `Consum.tsv`, coloane separate pentru intrare fără cache, cache, ieșire, raționament și rezultat. Rândurile vechi rămân valide.

Testele pe copii; toate testele vechi trec. O probă `agy` reală nu faci. Aplicarea verdictelor rămâne manuală. Raportul în jurnal, după `_comun.md`, cu schimbările de protocol necesare (Nucleu §3) descrise exact.
