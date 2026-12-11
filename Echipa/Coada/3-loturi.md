Efort: high
Dosar: ~/Desktop/Medicina/Cognito

# Sarcina 3: deblocarea loturilor Apis în Tyto (aplicația veche)

**Problema:** Tyto ține deschise cel mult două loturi. Farmacologie #1 (458 de elemente) și Genetică #1 (445) le ocupă pe amândouă, iar Genetică #2–5 (8, 27, 12 și 70 de elemente) stau în așteptare.

Citești: `Protocoale/Tyto_v1.31.md` §6 (paragraful „Materialele deschise”), `Aplicatia/AGENTS.md`, `Aplicatia/REGISTRU.md` și `python3 Sistem/apis.py loturi`.

Faci, **doar în `Aplicatia/`** (Tyto vechi, ramura `main`; Tyto nou preia la sarcina 6):
- **„Pune pe pauză” / „Pune în lucru”** la fiecare lot. Andrei alege care două loturi sunt active; un lot pus pe pauză nu se închide și nu pierde nimic: locul lecturii, treptele, ID-urile.
- **Loturile grupate vizual după carte și ediție,** cu fiecare lot mic selectabil separat. Loturile nu se unesc.
- **Starea** rămâne în harta lexicului (`lexic.json`), compatibilă înapoi. Tyto nou trebuie să poată citi în continuare fișierul fără erori.
- Teste noi pentru pauză, reluare și păstrarea progresului, iar testele vechi trebuie să treacă.

Dacă scrierea în `/Applications` nu e permisă, nu reconstruiești aplicația: în raport scrii comanda pentru Andrei (`./construieste.sh`). Schimbarea textului din Tyto §6 o descrii exact, pentru Octopus.
