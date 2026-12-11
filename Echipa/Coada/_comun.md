# Coada Cognito: regulile comune ale fiecărei sarcini

Lucrezi la o singură sarcină, cea de mai jos. Andrei poate lipsi, așa că nu pui întrebări: ce nu e clar notezi în raport și alegi varianta cea mai prudentă.

- **Citești doar ce îți cere sarcina.** Nu explorezi folderul și nu citești protocoalele întregi; dacă îți trebuie o regulă, citești doar secțiunea numită. `.ignore` din rădăcină exclude ce nu trebuie căutat.
- **Datele** (`Sistem/cognito.db`, `registru_apis.json`, `date.json`, `lexic.json`) se schimbă numai prin scripturile din `Sistem/`, niciodată prin SQL direct, și numai dacă sarcina o cere explicit. Testele le faci pe copii (`/tmp` sau `--dosar`). Nu ștergi nimic fizic.
- **Protocoalele și Ghidul nu le modifici** (le modifică Octopus). Dacă munca ta cere o schimbare de protocol, o descrii exact în raport.
- **Codul aplicației:** urmezi `Aplicatia/AGENTS.md` (secțiunile „Cum lucrăm” și „Testele”); toate testele vechi trebuie să treacă.
- **Raportul**, la final, ca intrare nouă la sfârșitul `Echipa/Jurnal.md`: `## [data și ora] — [cine ești] → Claude (Octopus): sarcina [număr]`. Cel mult 15 rânduri: ce ai făcut, comenzile noi, testele, fișierele atinse, ce a rămas deschis, schimbările de protocol necesare. Detaliile lungi le pui în fișiere și le legi.
- **Ultima linie a răspunsului tău final** este `REZULTAT: făcut` sau `REZULTAT: nefăcut — motivul`. Fără ea, sau la „nefăcut”, dirijorul nu publică sarcina, ci o pune la „De decis de Andrei”, iar sarcinile care depind de ea nu pornesc.
- **Scrierile în `Sistem/`** se declară în antetul sarcinii cu `Scrie în Sistem: da`. Doar aceste sarcini așteaptă ca Tyto și Tyto nou să fie închise; munca la cod pornește și cu Tyto deschis.

---
