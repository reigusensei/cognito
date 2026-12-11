# Ghidul sistemului de studiu

Actualizat: 10 decembrie 2026

## Comenzile

Fiecare chat începe cu comanda unui sistem, iar sistemul rămâne activ până la comanda altuia. Poți schimba sistemul în același chat; cu comanda lui fără material (`Corvus`), un sistem pornit deja continuă de unde a rămas.

| Sistem | Comanda | Ce face |
|---|---|---|
| Apis | `Apis: [material]` | lotul nou al materiei: doar termenii noi, în ordinea de citire, scriși direct în dicționarul comun |
| Apis | `Apis tyto: [materie]` | fișele pentru Tyto: glosă, definiție, clasă, categorie, forma lungă (la abrevieri), sinonime; verificate prin simulare |
| Corvus | `Corvus: [material]` | predarea pe lanțuri cauzale, modul cu modul |
| Corvus | `gata` | am citit modulul; urmează bariera |
| Corvus | `aprofundează` | un nivel mai jos pe conceptul curent |
| Corvus | `sari peste` | sari bariera modulului curent; conceptul rămâne [~] |
| Corvus | `sari peste [nr]` | sari un modul încă nepredat |
| Tyto | `Tyto [mod] [rang]: [materie]` | verificarea în chat; modurile: grile, redactare, oracol, lexic (`piese` sau `definitii`), date (`cifre`, `nume` sau `liste`) |
| Tyto | aplicația **Tyto** | Dicționarul (tot registrul, alfabetic, cu căutare) și Testul în cinci moduri: Piese, Definiții, Cifre, Nume, Liste |
| Tyto | `Tyto lexic [piese\|definitii] random [rang]` | lexic în chat, din tot dicționarul (pentru C și A sau fără aplicație) |
| Tyto | `Tyto date banca: [materie]` | trece casetele modulelor predate în banca de date |
| Tyto | `încă` | încă o rundă, cu aceleași setări (la lexic și la date ciclul continuă singur) |
| Tyto | `contest [nr]` | contești cheia sau evaluarea unei întrebări |
| Tyto | `indiciu` | un singur pas spre soluție, doar la oracol |
| Tyto | `end cycle` | oprește ciclul de la lexic sau de la date |
| Toate | `stop` / `play` | pauză: doar „Oprit.” până la `play` |
| Toate | `salvează` | blocul [ACTUALIZARE HARTĂ], adăugat singur la sfârșitul hărții |
| Toate | `unde am rămas` | rezumat din hartă: progresul pe materii, lacune, puncte slabe |
| Toate | `audit` | raportul de dezvoltare pentru Octopus |

**Rangurile Tyto:** D nivelul de promovare · C nivelul academic · B excelența academică · A standardul internațional, de tip USMLE · S nivelul de cercetare · SS frontiera cunoașterii. Semnul „!” după rang (B!) înseamnă jumătatea de sus a rangului. La lexic se folosesc doar D, C, B și A; la date, doar D și B.

La Apis și Corvus, după două puncte scrii ce lucrezi (un curs, un capitol, un LP) și atașezi materialul în chat; la `Apis tyto` și la Tyto scrii materia. **Sistemul salvează doar materia, nu fiecare material:** fiecare materie are o singură hartă Corvus și un singur fișier de casete, iar toate materiile au un singur dicționar Apis și o singură bancă de date, care cresc cu fiecare material; din material rămâne doar lotul Apis (un număr, cu sursele lui). Materialul îl atașezi: un fișier sau mai multe, de orice fel (PDF-uri, prezentări, capitole, poze, capturi de ecran). Sistemele lucrează pe tot ce atașezi; nu aleg singure ce parte intră. Dacă vrei să se limiteze la o tematică (pagini, capitole), le spui explicit și atașezi tematica.

**Exemple:** `Apis: Genetică medicală, LP 3` · `Corvus: Microbiologie, LP6` · `Apis tyto: Genetică medicală` · `Tyto grile B: Microbiologie` · `Tyto lexic piese C: Genetică medicală` · `Tyto lexic definitii random D` · `Tyto date cifre D: Microbiologie, ramura 2`.

**Întinderea la Tyto.** După materie poți adăuga o parte: modulele sau ramura din harta materiei (`Tyto grile B: Microbiologie, modulele 11–19`). La lexicul din chat, implicit toată materia; poți cere un lot sau o clasă. Fără întindere, Tyto lucrează pe tot ce ai parcurs din materie.

## Pe scurt

Sistemul are un nucleu și trei sisteme: Apis îți dă limba materiei, Corvus te învață, iar Tyto te verifică. Nucleul ține regulile comune, iar fiecare sistem are fișierul lui; toate stau în folderul Cognito, în `Protocoale/`.

**Sistemele sunt separate.** Apis și Corvus nu se folosesc unul de altul: Corvus nu citește dicționarul Apis și nu predă altfel dacă există unul, iar Apis nu folosește harta materiei. Doar Tyto folosește ce au produs celelalte: dicționarul Apis în aplicație și la lexic, harta materiei și casetele Corvus la întindere și la date. Ordinea în care le folosești o alegi tu. O ședință pe un material nou arată, de obicei, așa:

1. `Apis: [materie, material]` — Apis scrie lotul materialului în dicționarul comun: doar elementele noi, în ordinea în care le citești; ce există deja (din orice materie) nu se repetă, iar un detaliu nou se lipește la elementul existent (completare);
2. `Apis tyto: [materie]` — în același chat: fișele pentru aplicație, verificate prin simulare;
3. **Tyto, aplicația** — lotul apare la „Materialele deschise”: îl citești o dată, de sus în jos, apoi îl testezi: întâi **Piese** (părțile de cuvânt și formele lungi ale abrevierilor), apoi **Definiții**, care se deblochează pentru fiecare cuvânt după ce i-ai stăpânit piesele;
4. `Corvus: [materie, material]` — predarea, cu vocabularul deja familiar; modulele noi se adaugă la harta materiei;
5. `Tyto date banca: [materie]`, după modulele predate — casetele lor intră în banca materiei și în „Date de examen.pdf” al materiei, iar din `Casete.md` se scot, după ce `harta.py stare` confirmă că sunt în bancă (harta materiei rămâne). Apoi **Tyto, Date**; grilele și redactarea, în chat, cu Tyto.

**Materialele care se suprapun.** Poți lua sursele în orice ordine (cartea de LP, apoi cursul, apoi materia întreagă); sistemul nu dublează și nu pierde nimic:

- **Apis** nu repetă un termen deja în dicționar; dacă sursa nouă îi adaugă un detaliu, îl trece ca *completare*: detaliul se lipește la sensul existent, cu lotul, și fișa intră la revizuire la `Apis tyto`;
- **Corvus** așază materialul pe harta materiei: o temă nouă primește un modul nou, la sfârșit; o „completare a modulului N” e un modul nou, care predă doar ce e nou (caseta are doar datele noi sau diferite, cu sursa fiecăreia); o temă deja acoperită trimite la modulul ei („= modulul N”) și nu se predă. Numerele vechi nu se schimbă niciodată;
- **Tyto** compară modulele noi cu banca materiei: o dată identică se leagă de cea existentă (același progres în aplicație; feedbackul arată toate sursele), aceeași întrebare cu alt răspuns e oprită până spui sursa în întrebare, iar un posibil dublet e semnalat.

La îndoială, o dată se păstrează: o repetare costă mai puțin decât o omisiune.

Corvus și Tyto citesc și scriu harta cunoașterii, singura memorie dintre chaturi. Apis nu scrie în hartă: tot ce produce intră în registrul Apis, dicționarul comun al tuturor materiilor. Octopus, arhitectul, lucrează separat, în proiectul de dezvoltare, și modifică sistemul pe baza sesiunilor tale.

## De ce aceste nume

Fiecare nume vine de la un comportament real, documentat științific, care seamănă cu rolul sistemului.

| Nume | Rolul | Comportamentul real |
|---|---|---|
| **Corvus** (corbul, cioara) | predă, pe lanțuri cauzale | Corvidele rezolvă probleme cauzale în mai mulți pași: cioara de Noua Caledonie folosește unelte în secvență, iar corbii pot planifica pentru un eveniment viitor. |
| **Tyto** (bufnița-albă) | verifică | Își localizează prada în întuneric complet, doar după sunet: creierul calculează poziția din diferențele de timp și de intensitate dintre urechile așezate asimetric (cercetările lui Konishi). Găsește ce e ascuns, cum găsește examinatorul lacunele tale. |
| **Apis** (albina) | terminologia | Dansul albinei codifică direcția și distanța până la hrană. Karl von Frisch l-a decodat și a primit Nobelul în 1973. Apis decodează la fel termenii, prin părțile lor. |
| **Octopus** (caracatița) | arhitectul | Aproximativ două treimi dintre neuroni sunt în brațe, care lucrează pe jumătate independent, coordonate de creierul central. Cele trei sisteme sunt brațele, iar Octopus le ține coerente. |

## Configurarea

**Proiectul de studiu („Cognito”).** Un singur proiect pentru toată medicina, ca materiile să se lege prin aceeași hartă.

1. În instrucțiunile proiectului pui un singur rând, care nu se mai schimbă la versiunile noi: „Instrucțiunile tale sunt în folderul Cognito, în `Protocoale/`: Nucleul (`Nucleu_vX.md`, singurul fișier Nucleu) și protocolul sistemului pe care îl pornesc. Citește Nucleul la începutul fiecărui chat și urmează-l. Dacă nu-l găsești, spune-mi înainte de orice.”
2. Folderul Cognito, de pe calculator, e legat ca sursă a proiectului: protocoalele, harta și scripturile se citesc direct de acolo, deci nu urci nimic separat. De aceea pornești sesiunile de studiu din aplicația desktop, cu folderul Cognito atașat.
3. În folder stă câte un singur fișier pe sistem; versiunile vechi se șterg. Regulile care nu se aplică la fiecare sesiune (salvarea în hartă, construirea hărții materiei, finalul materialului, auditul, fazele 2–3) stau în fișiere separate, pe care asistentul le citește doar când ajunge la ele; așa, o sesiune pornește cu mai puțin text.
4. Pentru Corvus alegi cel mai capabil model disponibil.
5. Instalezi aplicația **Tyto** (fostul Tyto Lexic, același link): deschizi https://claude.ai/artifact/8dCrmyjMc9E8ZWsKJDsJsn în aplicația Claude pentru desktop și alegi „Install as app” din meniul artifactului (sau butonul din pagină). La prima deschidere îi dai acces complet și confirmi folderul Cognito.

Materialele de curs nu intră în proiect: le atașezi în chatul în care le lucrezi.

**Folderul Cognito.** Numele de foldere și de fișiere sunt fără diacritice.

```
Cognito/
├── Ghidul_sistemului_de_studiu.pdf (+ .md)
├── Protocoale/   Nucleu, Apis, Corvus, Tyto, Principii_invatare, Octopus_instructiuni, Changelog_sistem.md
├── Echipa/       Stare.md, De_facut.md, Jurnal.md (între asistenți), Coada/
├── Harta/        Harta_cunoasterii.md (jurnalul), Harta_consolidata.md
├── Materii/
│   └── Genetica medicala/        ← un folder pe materie, cu trei fișiere
│       ├── Harta materiei.md     ← modulele Corvus ale întregii materii; crește, numerele nu se schimbă
│       ├── Casete.md             ← casetele modulelor predate, până trec în bancă
│       └── Date de examen.pdf    ← casetele din banca de date
├── Aplicatia/    codul aplicației Tyto și testele (îl modifică asistenții)
└── Sistem/       scripturile și fișierele aplicației; nu le editezi de mână
    ├── harta.py, tyto.py, apis.py
    ├── registru_apis.json   (dicționarul comun: toate elementele, o singură dată, și loturile)
    ├── lexic.json           (treptele tale pe moduri, semnalările și starea loturilor)
    ├── date.json            (banca de date comună, cu textul casetelor)
    ├── chei/                (cheile rundelor Tyto din chat)
    └── .copii/              (copiile automate, vezi mai jos)
```


**Proiectul Octopus.** În instrucțiunile proiectului pui un singur rând: „Instrucțiunile tale sunt în fișierul `Protocoale/Octopus_instructiuni.md` din folderul Cognito: citește-l la începutul fiecărui chat și urmează-l. Dacă nu-l găsești, spune-mi înainte de orice.” Folderul Cognito e legat și de acest proiect. Aici aduci chaturile de studiu, rapoartele de audit sau problemele descrise pe scurt, ori de câte ori ai nevoie.

**O copie de siguranță** a folderului Cognito o faci din când în când, în alt loc de pe calculator: harta e singura memorie a sistemului. Scripturile folosesc mereu harta din folderul în care stau, nu copia.

**Copiile automate.** Înainte ca un script (apis.py, tyto.py) să scrie registrul, banca sau harta lexicului, pune o copie a fișierului în `Sistem/.copii/` (cel mult 10 pe fișier, care se rotesc: se suprascrie cea mai veche). Treptele scrise direct de aplicația Tyto nu au copii automate. Dacă un fișier se strică, Octopus îl poate reface din ultima copie bună. Copiile nu înlocuiesc copia de siguranță a întregului folder, pe care o faci tu din când în când.

## Apis — terminologia

Apis îți dă terminologia fiecărui material ca un lot, în ordinea materialului, ca să nu ai niciodată o listă lungă și amestecată în față.

Pornești cu `Apis: [material]`; Apis scrie direct în **dicționarul comun** (registrul Apis), un singur dicționar pentru toate materiile, nu un glosar pe materie. Materialul devine un **lot**: un număr fără nume (Farmacologie, lotul 1), cu sursele și paginile ca informație, și elementele noi în ordinea în care le citești: în fiecare parte mare a materialului, întâi părțile noi de cuvânt, apoi termenii decodabili, noțiunile și capcanele. Fiecare rând e un singur termen. Ce există deja în dicționar, din orice materie, nu se mai repetă; excepția e un cuvânt cu alt sens în materia nouă. Lotul se citește de sus în jos, ca un text: fiecare definiție folosește doar cuvinte obișnuite, termeni scriși mai sus și termeni din dicționar, care se deschid cu un clic. Elementele sunt de patru feluri:

1. **Părțile noi:** prefixele, rădăcinile și sufixele care apar în mai mulți termeni (*fago-* „a mânca”, *cit-* „celulă”, *-oză* „proces”).
2. **Termenii decodabili:** se citesc din părți (*fagocitoză* = „celula mănâncă”). Încerci să-i deduci sensul din părți înainte să-l citești; verificarea vine la Test.
3. **Noțiunile:** termenii pe care părțile nu-i explică (*complianță*, *interacțiune de deplasare*). Se înțeleg, nu se decodează.
4. **Capcanele:** perechile care se confundă, cu criteriul care le deosebește.

Apis nu inventează etimologii: unde originea e nesigură, scrie „(incert)”. Înainte de trimitere verifică descompunerile, că nicio noțiune nu e de fapt decodabilă și că nicio definiție nu trimite la un termen de mai jos. Elementele (părți, termeni, noțiuni, capcane) intră direct în dicționar, cu sensul și descompunerea lor, ca să nu se repete la alte materii.

**Apis tyto.** Imediat după, în același chat, `Apis tyto: [materie]` scrie fișele: o glosă scurtă (ideea principală, în cuvinte simple; termenii din dicționar pe nume, nu prin perifraze), o definiție de cel mult ~25 de cuvinte, cu ce îl deosebește de vecini, o **clasă** (una din 12, aceleași la toate materiile: structură, substanță endogenă, substanță exogenă, material genetic, proces normal, anomalie și proces patologic, boală și sindrom, semn/simptom/efect, metodă, organism, calificativ, noțiune și mărime) și o **categorie** scurtă, din care vin variantele greșite; la abrevieri, forma lungă (ce înseamnă literele), întrebată la Piese. Scriptul refuză glosele care conțin numele cuvântului, cele care trimit la alt termen și rădăcinile cu același sens nedeosebite; simularea arată itemii exact cum îi vei vedea. Un cuvânt fără fișă completă nu apare în test. La lexic intră doar cuvintele de specialitate, cele deductibile din rădăcini și cuvintele-cheie; expresiile din cuvinte obișnuite („metode directe”) rămân doar în dicționar, în afara testului.

## Corvus — sesiunea de învățare

Corvus te învață materialul de la zero, pe lanțuri cauzale, iar bariera de după fiecare modul verifică doar dacă ai înțeles logica.

1. **Pornirea.** Deschizi un chat nou în proiectul de studiu, scrii `Corvus: [material]` și atașezi materialul (și tematica, dacă vrei să se limiteze la ea) sau îl numești din Biblioteca (vezi „Echipa și Biblioteca”). Corvus citește din hartă ce stăpânești deja ([✓]) și nu repetă, iar cu `harta.py stare` vede ce module au casetă, care sunt în bancă și care sunt salvate; dacă un modul are casetă, dar nu e salvat, îl verifică cu tine înainte să continue.
2. **Pre-testul.** 2–3 întrebări despre tema nouă, înainte de predare. E normal să nu le știi; nu se evaluează. Scopul e să-ți îndrepte atenția.
3. **Harta materiei.** Modulele grupate în 3–5 ramuri; fiecare ramură începe cu 1–2 fraze despre firul ei cauzal, fiecare modul e un rând scurt, cu nivelul marcat: ★ fundamental, „memorare”, „premisă”. La un material nou, sub fiecare modul stau sursa și paginile (sau slide-urile) din care vine; o temă deja acoperită primește doar o linie cu paginile ei și „= modulul N”. Premisele (inclusiv cele de matematică) apar chiar înaintea modulului care le folosește; tu decizi dacă le faci. Harta e a materiei, nu a materialului: `Materii/[Materie]/Harta materiei.md`, separată de casete. Fiecare material nou își adaugă modulele la sfârșit, cu numerele următoare; ce ai făcut deja trimite la modulul lui („= modulul N”). Dacă reiei într-un chat nou, Corvus o ia de acolo.
4. **Modulele, unul câte unul.** Fiecare începe cu rândul de poziție, de exemplu Microbiologie › Protozoare › Giardia: diagnosticul (8), iar sub el, secțiunile din sursă pe care le acoperă. Modulele despre o structură, o poziție, o ierarhie, o numărătoare sau un proces încep cu o schemă statică, ca în manual. Citești explicația o dată, pui întrebările și scrii `gata`.
5. **Caseta [DATE DE EXAMEN].** La finalul fiecărui modul: valorile, listele, clasificările și definițiile exact ca în curs. Fiecare termen și fiecare notație din casetă au fost explicate în modul. Caseta se scrie singură în `Casete.md` al materiei; Corvus nu ți-o verifică, o verifică Tyto, la modul date. O materie are o singură hartă și un singur fișier de casete, oricâte materiale și chaturi ar avea.
6. **Bariera.** O singură problemă de raționament, cu 1–2 întrebări: un contrafactual sau un scenariu în pași; enunțul îți dă valorile de care ai nevoie. Răspunzi cu cuvintele tale și contează doar lanțul cauzal. Un termen greșit se semnalează, dar nu te oprește. Modulele [MEMORARE] n-au barieră, iar la premise e o singură întrebare.
7. **Când nu înțelegi,** spui asta: Corvus te întreabă ce nu se leagă și reexplică din alt unghi, mai simplu, fără să te trimită spre barieră. Dacă spui exact pasul sau trimiți o captură, pornește direct de la el. Reexplică prin numere sau din alt punct de pornire, fără analogii; formulele le desface pas cu pas.
8. **Intercalarea cu Tyto.** Poți verifica o ramură cu Tyto în același chat, apoi scrii `Corvus` și continui de unde ai rămas.
9. **Finalul materialului.** Reconstruiești din memorie lanțurile, verifici acoperirea secțiunilor și rezolvi o problemă de sinteză. Corvus generează singur blocul pentru hartă.
10. **Închiderea.** Dacă lași chatul înainte de final, scrii `salvează`: blocul se adaugă singur în hartă, iar Corvus confirmă.

## Tyto — verificarea

Tyto te verifică în cinci moduri, la rangul pe care îl alegi tu; rangul nu se schimbă niciodată după rezultate.

| Mod | Ce primești | Cum se corectează |
|---|---|---|
| grile | 10 grile, 5 variante, între 1 și 4 corecte; nu știi câte | tot sau nimic pe grilă; scorul (calculat de tyto.py), apoi doar grilele greșite |
| redactare | 3 probleme: cauzalitate, comparație, aplicare | notă 1–10 față de rang, verigile lipsă, un răspuns-model |
| oracol | o problemă la limita gândirii, rezolvabilă din ce știi | ce a fost solid, unde s-a rupt lanțul, soluția și alternativele |
| lexic | 10 itemi scurți pe trepte, un singur mod pe rundă: piese (parte → sens, abreviere → forma lungă) sau definiții (cuvânt → glosă, apoi definiție → cuvânt) | scorul la scrierea liberă, apoi greșelile, cu răspunsul corect |
| date | 10 itemi de un singur tip (cifre, nume sau liste), din casetele Corvus | scorul la prima încercare, apoi greșelile și legătura care face data deductibilă |

| Rang | Standardul |
|---|---|
| D | nivelul de promovare: ce scrie în curs |
| C | nivelul academic: de ce, mecanismul |
| B | excelența academică: detalii, excepții, capcane de grilă |
| A | standardul internațional, de tip USMLE: cazuri în pași, materii integrate |
| S | nivelul de cercetare: date, perturbări, limitele metodei |
| SS | frontiera cunoașterii: ipoteze noi și experimentul care le-ar testa |

Rangul spune ce cere întrebarea; profilul de surse (cărțile, edițiile, paginile alese) spune din ce, iar cheia urmează profilul. Grilele au 5 variante, cu 1–4 corecte, punctaj tot sau nimic; enunțul întreabă direct conținutul, fără trimiteri la carte, autor, tabel, figură sau pagină, iar sursa apare în justificarea și pagina fiecărei variante. Pentru o cerință din carte pornești cu o grilă; altele noi apar doar când e nevoie de o revenire nevăzută.

**Aplicația Tyto: ecranul de start.** Sus, dicționarul desenat ca un cer: fiecare element e o stea, aurie când l-ai stăpânit și violet când e în lucru; ții mouse-ul pe o stea ca să vezi termenul, iar un clic îl deschide în Dicționar. Dedesubt, materialele în lucru (grupate vizual după carte și ediție) și, pentru fiecare, cele cinci moduri, câte un rând cu progresul; un clic pe rând pornește testul. Mai jos: loturile pe pauză, cele în așteptare și loturile închise.

**Materialele deschise.** Cel mult două loturi pot fi în lucru deodată. Până la prima alegere manuală, Tyto deschide loturile în ordinea înregistrării, în limita locurilor disponibile; „Pune pe pauză” eliberează un loc, iar „Pune în lucru” activează un lot pe pauză sau în așteptare dacă există un loc liber. După prima alegere manuală, alegi tu ce loturi ocupă locurile libere. Pe ecranul de start, loturile sunt grupate vizual după carte și ediție (un lot cu mai multe surse apare sub referința lor comună), iar fiecare lot rămâne selectabil separat, ca o listă în ordinea scrisă de Apis. Dintr-un lot în lucru pornești testul în oricare mod, pe elementele lui, pe datele materiei lui și pe piesele de care au nevoie termenii lui. Pauza păstrează ID-urile, treptele și locul lecturii, disponibil din „Continuă lectura” după reluare. Un lot în lucru se închide singur când toate elementele sunt stăpânite la Piese și la Definiții, sau cu „Închide lotul”; după închidere, elementele rămân în Dicționar.

**Dicționarul.** Toate elementele, de la toate materiile, o singură dată, în ordine alfabetică, pe litere: în stânga, lista literei (un rând pe element, cu sensul scurt și un punct pentru stare: auriu stăpânit, violet în lucru); în dreapta, intrarea aleasă. La redeschidere, Dicționarul revine la ultima intrare citită. După ce ai închis un lot, un termen îl cauți (tasta /): după nume, abreviere, formă lungă sau sens, fără diacritice; numele sau abrevierea scrise exact apar primele (*Ic* înaintea lui *-ic*). Nu există meniu pe clase sau pe categorii și nu trebuie să catalogheze nimeni nimic. Fiecare intrare: elementul, clasa (ca etichetă), glosa, definiția, descompunerea cu sensul literal (fiecare parte se deschide cu un clic), forma lungă, originea, „Apare în” (intrările care o pomenesc; la o parte de cuvânt, termenii care o conțin), „Înrudite”, capcanele, treapta și datele de examen legate de ea. Un termen din dicționar care apare într-un text se deschide cu un clic: de exemplu, în *criterii cantitative*, fiecare dintre L, Lr, R, Ic și Im; în Dicționar, linkul deschide intrarea în locul celei curente, iar „Înapoi” te întoarce. Testul pe tot dicționarul sau pe o materie (pentru datele de examen ale unei materii) se pornește cu butonul „Testează”.

**Înapoi.** Butonul din stânga sus spune unde te duce („← Start”, „← meioză”) și te întoarce exact unde erai: din test, la locul din care l-ai pornit; dintr-o intrare deschisă printr-un link, la intrarea de dinainte. Merge și cu ⌘[ sau cu butonul înapoi al mouse-ului. Fâșia de sus a ferestrei, cu numele Tyto, servește doar la mutarea ferestrei.

**Cele cinci moduri**, fiecare cu un singur tip de întrebare:
- **Piese:** parte de cuvânt → sensul ei; abreviere → forma lungă;
- **Definiții:** la treapta 1, cuvânt → glosă; la treptele 2 și 3, definiție → cuvânt. Un cuvânt intră aici abia după ce i-ai stăpânit piesele;
- **Cifre**, **Nume**, **Liste:** datele de examen din bancă (valori și formule; nume; liste și succesiuni). La liste ordinea nu contează, decât la succesiuni, dar lista trebuie să fie completă.

**Treptele**, aceleași în toate modurile: (1) alegi dintre 4; (2) scrii, cu jumătate din litere date; (3) scrii. Corect: urci o treaptă; greșit: cobori una. Corect la treapta 3, fără indiciu: verificat o dată; din nou corect într-o zi ulterioară: confirmat la revenire (regula intră în aplicație odată cu registrul nou). Un item fără două variante greșite potrivite pornește de la treapta 2. La formule și la valori nu există treapta 2: după alegere scrii direct, pentru că literele lăsate ar da aproape tot răspunsul. Răspunzi cu tastele 1–4 sau scriind, iar Enter trece mai departe; elementele greșite revin în runda următoare, cu o treaptă mai jos.

**După fiecare răspuns greșit** vezi răspunsul corect, ce ai ales tu și ce înseamnă acel element; la Definiții, și descompunerea. Trei butoane: „Vezi în Dicționar” (panou lateral, fără să pierzi runda), „Neclar” (la Piese „Sens neclar” sau „Formă lungă greșită”, la Definiții „Glosă sau definiție neclară”, la date „Dată greșită sau neclară”; se notează la clic, împreună cu ce ai răspuns, iar motivul e opțional) și „Nu e vocabular” / „Nu e de examen” (elementul iese din test; dicționarul și banca nu se schimbă).

**Ce se acceptă la scriere:** singular sau plural, cu sau fără articol, sinonimele; la Piese, și cuvântul-sursă din origine (*kardia* pentru *card-*); la abrevieri, doar literele; la cifre, virgula zecimală contează (1,5 ≠ 15), iar o cifră greșită e greșeală. O literă greșită într-un cuvânt de cel puțin 8 litere se acceptă, dacă nu dă alt termen din dicționar.

**Datele.** Banca de date e una singură, comună tuturor materiilor (`Sistem/date.json`), și crește: după ce ai predat module cu Corvus, într-un chat Tyto scrii `Tyto date banca: [materie]`; casetele lor trec în bancă și în „Date de examen.pdf” al materiei. După fiecare răspuns la date vezi și rândul din casetă din care vine („Din casetă”). Unde cartea și literatura diferă, răspunsul urmează cartea, iar diferența apare după răspuns.

**Lexic random.** `Tyto lexic [piese|definitii] random [rang]` întreabă în chat din tot dicționarul, de la toate materiile, fără să atașezi nimic: întâi ce e în lucru și ce ai greșit, apoi ce n-ai văzut, apoi ce ai stăpânit deja, direct la scrierea liberă.

**Datele, în chat.** Modul date te verifică, câte un tip pe rundă (cifre, nume sau liste), pe ce e de memorat din casetele Corvus: valori cu unitatea, liste complete, clasificări cu criteriul, perechi care se confundă. Itemii greșiți revin reformulați până la 10/10; datele știute din prima nu mai revin în chat. Ciclul se oprește la `end cycle`.

**Revenirea la greșeli.** Ce greșești intră în hartă ca GREȘIT. Când pornești Tyto din nou pe aceeași temă, primele întrebări (cel mult 3 din 10) țintesc punctele slabe; un răspuns corect din prima, într-un chat ulterior, le trece la REZOLVAT. Un termen știut o dată nu e încă învățat: reia lexicul și datele pe același material altă dată.

**Runda interactivă.** La grile, lexic și date, runda apare în chat ca element interactiv: apeși variantele (la grile bifezi oricâte), scrii în câmpuri și trimiți totul cu un singur buton. Răspunsurile corecte nu sunt în runda afișată; corectarea vine după ce trimiți. Redactarea și oracolul rămân text.

**Cheia.** Înainte să-ți arate runda, Tyto scrie răspunsurile corecte într-un fișier, cu tyto.py, în `Sistem/chei/`; la grile, scorul îl calculează scriptul. Așa, corectarea nu poate schimba ce s-a construit. Cu `contest [nr]` contești o întrebare: Tyto reevaluează, iar dacă ai dreptate, cheia (la grile) sau evaluarea (la lexic) se schimbă prin script, cu motivul păstrat. Când nu e sigur de cheie, mai ales la S și SS, îți spune.

## Echipa și Biblioteca

**Trei asistenți, o singură memorie.** Cognito îl folosesc trei asistenți și un model local: Gemini (producția capitolelor, verificarea oarbă, al doilea cititor), GPT (Corvus, a treia verificare, revizia codului), Claude (Octopus, în chat: planul, deciziile de sistem, protocoalele, arbitrajul pe scan; Claude Code: codul) și modelul local (termenii candidați pentru Apis); oricare poate verifica grila altuia. Memoria comună e folderul, nu conversațiile: progresul stă în hartă, istoricul modificărilor în `Changelog_sistem.md`. Munca tehnică trece prin coadă (`Echipa/Coada/`, `dirijor.py`). O grilă o verifică orb un model de la alt furnizor decât producătorul (`Tip: verificare`, cu `agy`, `claude` sau `codex`), într-un apel pe etapă: întâi cheile din sursă, apoi comparația cu propunerea. Dacă cheile coincid, verdictul e „ok” și nu există semnale de format sau de pagină, dirijorul o trece în verificate; altfel rămâne nesigură, în lista „de arbitrat”, pentru al treilea model sau pentru tine. O grilă promovată cu semnal OCR (scanul paginii e în pachet) intră în lista „de sondat pe scan”, pe care o controlează Octopus. Trei verificări se cer doar la protocol și la schemă. Planul și sarcinile mari scrise de Octopus le citește, înainte de execuție, un model de la alt furnizor; părerea lui ajunge la tine, în cuvinte simple. Coada pornește cu `python3 Echipa/dirijor.py porneste` și ia singură sarcinile noi din `Echipa/Coada/`; ciornele stau în `Echipa/Coada/ciorne/`. Agenți diferiți lucrează deodată, câte o sarcină pe agent; scrierile în date trec una câte una, iar după fiecare dirijorul verifică baza și, dacă verificarea pică, oprește coada și arată ultima copie bună. Antetul fiecărei sarcini spune ce are voie: agentul, efortul, modelul, de ce alte sarcini depinde, dacă scrie în date (`Scrie în Sistem: da`) și dacă la sfârșit se instalează aplicația (`Construiește:`); aplicația o instalează dirijorul, cu Tyto și Tyto nou închise. Un capitol nou se cere cu `Tip: productie`, sursa, paginile și profilul. Fiecare sarcină se încheie cu un rând pentru tine, în română, pe care îl vezi în `Echipa/Stare.md`, la „Ultimele lucrări, pe scurt”; tot acolo vezi ce face fiecare agent și cota lui. Aceleași lucruri le vezi în panoul de control, în browser, la `http://127.0.0.1:8747/` (pornește odată cu coada): de acolo pornești și oprești coada, pornești o ciornă, reiei sau închizi o sarcină. Un eșec fără scrieri se reia cu `reia N`; unul cu scrieri posibile așteaptă decizia ta (`reia N --forteaza` sau `inchide N --motiv`) și apare la „De decis de Andrei”. O sarcină oprită de limita unui agent se amână și se reia singură. Stările din `Echipa/Coada/stare/` nu se șterg cu mâna. În date scrie câte unul odată (și aplicația Tyto, care scrie `lexic.json`, intră în regula asta). La pornire rulează `python3 Echipa/dirijor.py stare` și citesc `Echipa/Stare.md`, `Echipa/De_facut.md` și, din `Echipa/Jurnal.md`, intrările adresate lor de după ultima lor intrare, căutate după oră; în jurnal scriu doar când le spui „tellhim”, după regulile din capul lui. Tu nu mai copiezi texte de la unul la altul. Un dezacord între ei ajunge la tine, cu ambele argumente; decizia e a ta. Codul aplicației Tyto stă în `Aplicatia/` (cu modulul comun `runde.js` pentru cele două interfețe și verificarea de paritate `test_paritate.cjs`): implicit îl modifică Claude Code și îl verifică Codex (invers, la schimbările care pornesc din Corvus), iar Claude, din proiectul Octopus, probează aplicația instalată și o publică.

**Biblioteca.** Cărțile și cursurile stau în `Biblioteca/`, lângă folderul Cognito, organizate cum vrei tu (acum `Biblioteca/Anul II/[materie]/`); asistentul găsește materia după nume. Atunci nu mai atașezi nimic: în comandă numești sursa și partea, de exemplu `Corvus: Genetică medicală, cartea Pașcanu, p. 31–40`. Paginile sunt cele tipărite în carte; pagina din PDF o găsește asistentul. Cărțile scanate merită trecute prin OCR (de exemplu PDF24, cu limba română, rezultatul fiind un PDF cu text căutabil), ca asistentul să poată căuta în ele; cifrele și tabelele le verifică totuși pe imaginea paginii. Dacă folderul nu e conectat în chat, asistentul îți cere întâi acces. De acum, fiecare termen și fiecare dată nouă rețin cartea și pagina din care vin. Dacă sunt două surse sau două ediții și nu e clar care, asistentul te întreabă. Lucrul rămâne pe capitole sau pe pagini; tematica decide ce intră, iar datele de examen urmează cursul.

## Harta cunoașterii

Harta e singura memorie a sistemului între chaturi și are două fișiere, în `Harta/`: **Harta_cunoasterii.md**, jurnalul, unde blocurile se adaugă unul sub altul și nu se rescriu niciodată, și **Harta_consolidata.md**, ce știi acum (conceptele pe domenii, cu ultima stare, punctele slabe, sursele, scorurile), recalculată după fiecare bloc. Pe amândouă le citește și le scrie scriptul harta.py: modelul judecă ce se scrie, scriptul verifică formatul și calculează starea.

| Linie | Scrisă de | Ce înseamnă |
|---|---|---|
| CONCEPT | Corvus | un lanț cauzal, cu starea lui: [✓] verificat, [~] neverificat sau cu fisuri, [✗] lacună |
| PROGRES | Corvus | ce ai parcurs din harta materiei, ce ai sărit și de unde continui |
| DOMENIU NOU | Corvus | un domeniu de concepte nou (mecanism sau sistem, niciodată materie) |
| SCOR | Tyto | scorurile rundelor |
| GREȘIT | Tyto | un punct slab, cu confuzia lui |
| REZOLVAT | Tyto | un punct slab rezolvat într-un chat ulterior |
| EROARE | Corvus, Tyto | un tipar de greșeală care se repetă |
| CURIOZITATE | oricare | o digresiune parcată pentru mai târziu |

Cum arată un bloc (câmpurile se despart doar prin |):

```
### 2026-11-02 — Corvus, Tyto — Microbiologie — Protozoarele intestinale
CONCEPT | Diagnosticul de laborator: proba și metoda | Giardia: proba de scaun | [✓] | STANDARD | Giardia trăiește în duoden și eliberează chisturi intermitent; de aceea se recoltează trei probe, în zile diferite
PROGRES | modulele 1–14 parcurse, până la Toxoplasma: diagnosticul; modulul 12 sărit; următorul: 15
SCOR | grile B | 7/10
GREȘIT | Toxoplasma: căile de infectare | confund oochistul cu chistul tisular
```

**Actualizarea.** La finalul chatului scrii `salvează`: blocul apare în chat, harta.py îi verifică formatul, îl adaugă la sfârșitul jurnalului și recalculează Harta_consolidata.md, iar modelul confirmă cu „Adăugat în hartă: …”. Dacă folderul nu răspunde, lipești tu blocul la sfârșitul Harta_cunoasterii.md, iar chatul următor îl verifică. Nu sortezi nimic: pentru fiecare concept sau element, cea mai recentă linie e cea valabilă.

**Fără compactare.** Jurnalul nu se rescrie niciodată. Ce știi acum e în Harta_consolidata.md, pe care o poți deschide oricând; `unde am rămas` îți dă rezumatul ei în chat.

**Punctul fragil:** dacă uiți să salvezi, chatul următor nu știe ce ai făcut. Dacă după salvare nu vezi confirmarea „Adăugat în hartă”, blocul n-a ajuns în hartă. Casetele Corvus, registrul Apis și treptele de la lexic se salvează singure, separat de hartă. Liniile RĂDĂCINI și SURSĂ din jurnalul vechi au rămas doar ca istoric: părțile de cuvânt stau acum în registrul Apis, iar progresul se scrie pe materie, cu PROGRES. Ce exersezi în aplicația Tyto nu intră în hartă: aplicația își ține singură progresul și greșelile.

## Metodologia

Fiecare pas aplică o tehnică testată experimental. Ideea comună: înveți când scoți informația din memorie cu efort, când o legi de ce știi și când revii la ea în timp, nu când o recitești. Toate tehnicile folosite de la începutul sistemului, cu dovezile lor (studiile și cât de solide sunt), unde se aplică, cum vedem dacă merg și ce am lăsat deoparte, sunt în `Protocoale/Principii_invatare.md`. Orice regulă nouă care se sprijină pe știința învățării trece întâi prin el.

## Reguli de aur

- **Nu reciti explicațiile.** Dacă ai uitat ceva, încearcă întâi să-ți amintești, apoi întreabă.
- **Scrie lanțul cauzal, nu doar rezultatul.** Un răspuns fără pași nu trece bariera.
- **Spune când nu înțelegi.** Nu e o digresiune: Corvus reexplică înainte de orice altceva.
- **Un chat pentru fiecare material.** Când devine prea lung, salvezi și continui într-unul nou; continuitatea o dau harta, harta materiei și casetele ei și progresul Tyto.
- **Scrie `salvează` ori de câte ori lași un chat de Corvus sau Tyto.** Fără pasul ăsta, sistemul uită.
- **Verifică-te și pe teme vechi.** Fără calendar de repetiții, spațierea depinde de tine.
- **Nu modifica sistemul în timpul studiului.** Notezi ideea și o aduci la Octopus.
- **Nu crede nimic pe cuvânt.** Dacă ceva nu se potrivește cu cursul sau cu manualul, spune și verifică.
- **Efortul e semnul bun.** Metodele care cer efort par mai puțin eficiente decât sunt.

## Fazele și întreținerea

Sistemul crește odată cu tine, în trei faze; treci la următoarea doar când o ceri tu, iar faza curentă e scrisă în hartă.

| Faza | Scopul | Ce se adaugă în Corvus |
|---|---|---|
| 1 — Fundamente (acum) | stăpânirea mecanistică a materiei și examenele | o frază „Cum știm?” la modulele fundamentale |
| 2 — Gândire experimentală | să înțelegi cum s-a descoperit ce știi | experimentul-cheie pe larg, limitele cunoașterii, întrebările deschise |
| 3 — Cercetare | să lucrezi ca un cercetător | articole originale, design experimental, statistică |

**Versiunile actuale.**

| Fișier | Versiune | Locul |
|---|---|---|
| Nucleu_v1.31.md | 1.31 | `Protocoale/` (instrucțiunile proiectului de studiu trimit la el) |
| Corvus_v3.14.md | 3.14 (fostul Prometheus) | `Protocoale/` |
| Tyto_v1.34.md | 1.34 (fostul ARES) | `Protocoale/` |
| Principii_invatare.md | — | `Protocoale/` (tehnicile de studiu și dovezile lor) |
| Apis_v1.35.md | 1.35 | `Protocoale/` |
| Salvare_harta.md, Audit.md | — | `Protocoale/` (citite la `salvează` sau la finalul unui material, respectiv la `audit`) |
| Corvus_harta_materiei.md, Corvus_final.md, Faze.md | — | `Protocoale/` (Corvus le citește la un material nou, la finalul materialului, la trecerea în faza 2 sau 3) |
| Sistem_echipa.md | — | `Protocoale/` (echipa, coada, progresul pe bibliografie; se citește doar la lucrul la sistem) |
| Changelog_sistem.md | — | `Protocoale/` (istoricul versiunilor tuturor protocoalelor; îl citește doar Octopus) |
| Tyto | aplicație (Dicționar, Test în cinci moduri) | aplicația desktop, din artifactul Tyto |
| harta.py, tyto.py, apis.py | — | `Sistem/` |
| registru_apis.json, lexic.json, date.json | — | `Sistem/` (le scriu doar scripturile și aplicația; copiile automate în `Sistem/.copii/`) |
| Harta_cunoasterii.md + Harta_consolidata.md | — | `Harta/` |
| Octopus_instructiuni.md | — | `Protocoale/` (instrucțiunile proiectului Octopus trimit la el) |

**Întreținerea.** Sistemul se modifică doar în proiectul Octopus, pe baza sesiunilor reale, ori de câte ori ai nevoie: aduci chaturile sau scrii `audit` la finalul unei sesiuni și lipești raportul. Fiecare modificare primește o versiune nouă și o linie în `Protocoale/Changelog_sistem.md`; protocoalele conțin doar regulile în vigoare, ca chaturile de studiu să nu citească istoricul; ce e comun stă doar în Nucleu, ca fișierele să nu se contrazică. Octopus modifică direct fișierele din folder; instrucțiunile proiectelor sunt un rând fix, care trimite la ele, deci nu le recopiezi.

**Evoluția hărții.** Modelul nu citește jurnalul întreg: harta.py îi dă rezumatul și extrasele de care are nevoie, așa că harta poate crește ani de zile fără să încarce chaturile. Toate fișierele sunt text simplu, deci le poți muta oricând într-o IA locală.

## Surse

Referințele sunt citate fără linkuri; titlurile se pot căuta direct.

- Adesope, Trevisan și Sundararajan (2017). *Rethinking the use of tests: a meta-analysis of practice testing.* Review of Educational Research.
- Barbieri, Clerjuste și Chawla (2023). *A meta-analysis of the worked examples effect on mathematics performance.* Educational Psychology Review.
- Bastani și colab. *Without guardrails, generative AI can harm education* (Wharton).
- Bisra, Liu, Nesbit, Salimi și Winne (2018). *Inducing self-explanation: a meta-analysis.* Educational Psychology Review.
- Bowers, Kirby și Deacon (2010). *The effects of morphological instruction on literacy skills: a systematic review of the literature.* Review of Educational Research.
- Brunmair și Richter (2019). *Similarity matters: a meta-analysis of interleaved learning and its moderators.* Psychological Bulletin.
- Catrambone (1998). *The subgoal learning model: creating better examples so that students can solve novel problems.* Journal of Experimental Psychology: General.
- Chan, Meissner și Davis (2018). *Retrieval potentiates new learning: a theoretical and meta-analytic review.* Psychological Bulletin.
- Cowan (2001). *The magical number 4 in short-term memory.* Behavioral and Brain Sciences.
- Dunlosky, Rawson, Marsh, Nathan și Willingham (2013). *Improving students' learning with effective learning techniques.* Psychological Science in the Public Interest.
- Fiechter și Benjamin (2018). *Diminishing-cues retrieval practice: a memory-enhancing technique that works when regular testing doesn't.* Psychonomic Bulletin & Review.
- Fiechter și Benjamin (2019). *Techniques for scaffolding retrieval practice: the costs and benefits of adaptive versus diminishing cues.* Psychonomic Bulletin & Review.
- Finley, Benjamin, Hays, Bjork și Kornell (2011). *Benefits of accumulating versus diminishing cues in recall.* Journal of Memory and Language.
- Fyfe, McNeil, Son și Goldstone (2014). *Concreteness fading in mathematics and science instruction: a systematic review.* Educational Psychology Review.
- Goodwin și Ahn (2010). *A meta-analysis of morphological interventions.* Annals of Dyslexia.
- Goodwin și Ahn (2013). *A meta-analysis of morphological interventions in English: effects on literacy outcomes for school-age children.* Scientific Studies of Reading.
- Larsen, Butler și Roediger (2009). *Repeated testing improves long-term retention relative to repeated study.* Medical Education.
- Mayer (2021). *Multimedia Learning*, ediția a 3-a. Cambridge University Press.
- McNamara, Kintsch, Songer și Kintsch (1996). *Are good texts always better? Interactions of text coherence, background knowledge, and levels of understanding in learning from text.* Cognition and Instruction.
- Nesbit și Adesope (2006). *Learning with concept and knowledge maps: a meta-analysis.* Review of Educational Research.
- Noetel și colab. (2022). *Multimedia design for learning: an overview of reviews with meta-meta-analysis.* Review of Educational Research.
- Rawson, Dunlosky și Sciartelli (2013). *The power of successive relearning.* Educational Psychology Review.
- Rowland (2014). *The effect of testing versus restudy on retention: a meta-analytic review of the testing effect.* Psychological Bulletin.
- Schroeder, Nesbit, Anguiano și Adesope (2018). *Studying and constructing concept maps: a meta-analysis.* Educational Psychology Review.
- Soderstrom și Bjork (2023). *Pretesting enhances learning in the classroom.* Educational Psychology Review.
