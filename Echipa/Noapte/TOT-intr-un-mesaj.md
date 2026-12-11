Lucrare de noapte. Andrei doarme, deci nu pune întrebări: unde nu e clar, notezi și treci mai departe.
Citește întâi: Aplicatia/AGENTS.md, Aplicatia/REGISTRU.md, Protocoale/Tyto_v1.31.md (§2 și §3), Protocoale/Apis_v1.33.md, Protocoale/Nucleu_v1.25.md (§3: Biblioteca și Sursa), plus `python3 Sistem/registru.py --help`. Regulile de acolo au prioritate față de acest text.
Întâi copia de siguranță: arhivează folderul Cognito în ~/Cognito_copii/Cognito-AAAA-LL-ZZ-HHMM.zip și verifică arhiva cu unzip -t. Fără o copie bună nu atingi nimic.
Cartea: ../Biblioteca/Anul II/Genetica/Pascanu 2005 - Aplicatii practice in genetica umana.pdf. Pagina PDF = pagina tipărită + 3. OCR-ul greșește cifrele, așa că orice cifră, formulă sau nume o verifici pe imaginea paginii.
Reguli: datele se modifică numai prin registru.py, apis.py și tyto.py, niciodată prin SQL direct. Nu ștergi nimic fizic. Nu modifici protocoalele și nu atingi Aplicatia/prototip/. Dacă un pas eșuează, te oprești din pasul acela, notezi și treci la următorul.
Raportul îl scrii la final direct în Echipa/Jurnal.md, ca intrare „GPT → Claude (Octopus)”. Andrei îți dă voie pentru lucrarea de noapte.

Părțile se fac în ordine; fiecare are raportul ei în jurnal. Dacă una se blochează, treci la următoarea. Un capitol nu se începe pe jumătate.

PARTEA 1: verificarea celor 90 de grile din profilul „Genetică, capitolul 1 Pașcanu” (generate de Claude, toate „nesigure”).
- Pentru fiecare grilă verifici: verdictul fiecăreia dintre cele 5 variante, față de pagină; justificarea și pagina fiecărei variante; că rangul se potrivește cu ce cere grila; regulile de construcție din Tyto §3 (NBME), inclusiv că enunțul cere exact ce verifică variantele; pasul decisiv.
- Rezultatul, numai prin registru.py:
  a) grila e corectă: o marchezi verificată (item verifica);
  b) grila are o greșeală reparabilă: o corectezi sau o înlocuiești (item inlocuieste) cu motivul scris. Grila modificată rămâne nesigură, pentru verificarea lui Claude;
  c) nu poți decide: rămâne nesigură, cu motivul notat.
- g069: enunțul întreabă „de ce depinde de tată sexul copilului”, dar varianta A („se stabilește la fecundare”) e adevărată fără să răspundă la „de ce”. Repar-o.
- Cerința pascanu2005:c1:r04 cuprinde homogametic și heterogametic, dar are legătură doar la t:homogametic. Adaugă legătura la termenul pentru heterogametic, dacă există în registru_apis.json. Dacă nu există, doar notezi.
- Distribuția variantelor corecte e dezechilibrată (23 de grile cu una, 19 cu două, 38 cu trei, 10 cu patru). Unde poți schimba o variantă fără să faci grila mai slabă, apropie distribuția de una echilibrată. Fiecare grilă schimbată rămâne nesigură.
- La final, `registru.py verifica` și `PRAGMA quick_check` trebuie să treacă.
Raportul: câte grile ai verificat, câte ai corectat sau înlocuit (lista și motivul), câte au rămas nesigure (cu motiv), distribuția nouă și ce ai făcut la g069 și r04.

PARTEA: importul complet al capitolului II din Pascanu 2005 („Tehnici de evidențiere a cromozomilor umani”, paginile tipărite 21–29, PDF 24–32; verifică limitele pe cuprins). Același flux ca la capitolul 1; folosește ce există deja în cognito.db pentru capitolul 1 drept model.
- Delimitezi capitolul din cuprins.
- Sursa există deja; adaugi secțiunile capitolului, cu paginile tipărite, prin registru.py.
- Termenii noi prin apis.py, fiecare cu „sursa” în forma „Pascanu 2005, p. X (PDF Y)”, și fișele lor. Verifici întâi dicționarul: nu dublezi termenii existenți și nu schimbi definițiile existente. Rulezi întâi pe o copie completă a folderului (cu Harta/), apoi pe original.
- Cerințele verificabile ale fiecărei secțiuni, cu pagina, legate de termenii din dicționar.
- Datele de examen (cifre, valori, clasificări) prin tyto.py, cu sursa și cu cifrele verificate pe imaginea paginii.
- Grilele D, C și B după Tyto §3: 5 variante, 1–4 corecte, cu numărul de corecte echilibrat de la început, justificare cu pagină pentru fiecare variantă și pasul decisiv. Fiecare cerință are cel puțin o grilă. Toate rămân nesigure, pentru verificarea lui Claude.
- Profilul „Genetică, capitolul 2 Pașcanu”, cu tot ce ai adăugat.
- La final, `registru.py verifica` și `apis.py verifica` trebuie să treacă.
Raportul: paginile capitolului și numărul de secțiuni, termeni noi, cerințe, date și grile pe rang, plus distribuția numărului de variante corecte și problemele de OCR găsite.

PARTEA: importul complet al capitolului III din Pascanu 2005 („Cariotipul uman normal”, paginile tipărite 30–40, PDF 33–43; verifică limitele pe cuprins). Același flux ca la capitolul 1; folosește ce există deja în cognito.db pentru capitolul 1 drept model.
- Delimitezi capitolul din cuprins.
- Sursa există deja; adaugi secțiunile capitolului, cu paginile tipărite, prin registru.py.
- Termenii noi prin apis.py, fiecare cu „sursa” în forma „Pascanu 2005, p. X (PDF Y)”, și fișele lor. Verifici întâi dicționarul: nu dublezi termenii existenți și nu schimbi definițiile existente. Rulezi întâi pe o copie completă a folderului (cu Harta/), apoi pe original.
- Cerințele verificabile ale fiecărei secțiuni, cu pagina, legate de termenii din dicționar.
- Datele de examen (cifre, valori, clasificări) prin tyto.py, cu sursa și cu cifrele verificate pe imaginea paginii.
- Grilele D, C și B după Tyto §3: 5 variante, 1–4 corecte, cu numărul de corecte echilibrat de la început, justificare cu pagină pentru fiecare variantă și pasul decisiv. Fiecare cerință are cel puțin o grilă. Toate rămân nesigure, pentru verificarea lui Claude.
- Profilul „Genetică, capitolul 3 Pașcanu”, cu tot ce ai adăugat.
- La final, `registru.py verifica` și `apis.py verifica` trebuie să treacă.
Raportul: paginile capitolului și numărul de secțiuni, termeni noi, cerințe, date și grile pe rang, plus distribuția numărului de variante corecte și problemele de OCR găsite.

PARTEA: importul complet al capitolului IV din Pascanu 2005 („Mutații genetice”, paginile tipărite 41–50, PDF 44–53; verifică limitele pe cuprins). Același flux ca la capitolul 1; folosește ce există deja în cognito.db pentru capitolul 1 drept model.
- Delimitezi capitolul din cuprins.
- Sursa există deja; adaugi secțiunile capitolului, cu paginile tipărite, prin registru.py.
- Termenii noi prin apis.py, fiecare cu „sursa” în forma „Pascanu 2005, p. X (PDF Y)”, și fișele lor. Verifici întâi dicționarul: nu dublezi termenii existenți și nu schimbi definițiile existente. Rulezi întâi pe o copie completă a folderului (cu Harta/), apoi pe original.
- Cerințele verificabile ale fiecărei secțiuni, cu pagina, legate de termenii din dicționar.
- Datele de examen (cifre, valori, clasificări) prin tyto.py, cu sursa și cu cifrele verificate pe imaginea paginii.
- Grilele D, C și B după Tyto §3: 5 variante, 1–4 corecte, cu numărul de corecte echilibrat de la început, justificare cu pagină pentru fiecare variantă și pasul decisiv. Fiecare cerință are cel puțin o grilă. Toate rămân nesigure, pentru verificarea lui Claude.
- Profilul „Genetică, capitolul 4 Pașcanu”, cu tot ce ai adăugat.
- La final, `registru.py verifica` și `apis.py verifica` trebuie să treacă.
Raportul: paginile capitolului și numărul de secțiuni, termeni noi, cerințe, date și grile pe rang, plus distribuția numărului de variante corecte și problemele de OCR găsite.

PARTEA: importul complet al capitolului V din Pascanu 2005 („Sindroamele heterozomale cromozomiale”, paginile tipărite 51–57, PDF 54–60; verifică limitele pe cuprins). Același flux ca la capitolul 1; folosește ce există deja în cognito.db pentru capitolul 1 drept model.
- Delimitezi capitolul din cuprins.
- Sursa există deja; adaugi secțiunile capitolului, cu paginile tipărite, prin registru.py.
- Termenii noi prin apis.py, fiecare cu „sursa” în forma „Pascanu 2005, p. X (PDF Y)”, și fișele lor. Verifici întâi dicționarul: nu dublezi termenii existenți și nu schimbi definițiile existente. Rulezi întâi pe o copie completă a folderului (cu Harta/), apoi pe original.
- Cerințele verificabile ale fiecărei secțiuni, cu pagina, legate de termenii din dicționar.
- Datele de examen (cifre, valori, clasificări) prin tyto.py, cu sursa și cu cifrele verificate pe imaginea paginii.
- Grilele D, C și B după Tyto §3: 5 variante, 1–4 corecte, cu numărul de corecte echilibrat de la început, justificare cu pagină pentru fiecare variantă și pasul decisiv. Fiecare cerință are cel puțin o grilă. Toate rămân nesigure, pentru verificarea lui Claude.
- Profilul „Genetică, capitolul 5 Pașcanu”, cu tot ce ai adăugat.
- La final, `registru.py verifica` și `apis.py verifica` trebuie să treacă.
Raportul: paginile capitolului și numărul de secțiuni, termeni noi, cerințe, date și grile pe rang, plus distribuția numărului de variante corecte și problemele de OCR găsite.

PARTEA: importul complet al capitolului VI din Pascanu 2005 („Anomaliile cromozomiale structurale”, paginile tipărite 58–78, PDF 61–81; verifică limitele pe cuprins). Același flux ca la capitolul 1; folosește ce există deja în cognito.db pentru capitolul 1 drept model.
- Delimitezi capitolul din cuprins.
- Sursa există deja; adaugi secțiunile capitolului, cu paginile tipărite, prin registru.py.
- Termenii noi prin apis.py, fiecare cu „sursa” în forma „Pascanu 2005, p. X (PDF Y)”, și fișele lor. Verifici întâi dicționarul: nu dublezi termenii existenți și nu schimbi definițiile existente. Rulezi întâi pe o copie completă a folderului (cu Harta/), apoi pe original.
- Cerințele verificabile ale fiecărei secțiuni, cu pagina, legate de termenii din dicționar.
- Datele de examen (cifre, valori, clasificări) prin tyto.py, cu sursa și cu cifrele verificate pe imaginea paginii.
- Grilele D, C și B după Tyto §3: 5 variante, 1–4 corecte, cu numărul de corecte echilibrat de la început, justificare cu pagină pentru fiecare variantă și pasul decisiv. Fiecare cerință are cel puțin o grilă. Toate rămân nesigure, pentru verificarea lui Claude.
- Profilul „Genetică, capitolul 6 Pașcanu”, cu tot ce ai adăugat.
- La final, `registru.py verifica` și `apis.py verifica` trebuie să treacă.
Raportul: paginile capitolului și numărul de secțiuni, termeni noi, cerințe, date și grile pe rang, plus distribuția numărului de variante corecte și problemele de OCR găsite.

PARTEA: cele două cazuri de reluare rămase deschise (vezi intrarea ta din Echipa/Jurnal.md despre 721e0ef).
- Folosește `incercari` drept sursă a verdictului și a eligibilității pentru scor, după ID-ul `runda.id:item`, atât la reluarea rundelor vechi, cât și la salvarea în timpul avansului.
- Scrie întâi testele de regresie pentru cele două cazuri și verifică că pică. Apoi faci reparația și le treci, plus toate suitele existente, rulate numai pe copii.
- Commit în Aplicatia/. Reconstruiește Tyto.app cu construieste.sh; dacă nu ai permisiune în afara folderului, nu forța, doar notezi.
Raportul: commitul și rezultatele testelor.
