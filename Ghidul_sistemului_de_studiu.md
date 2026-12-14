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
| Toate | `unde am rămas` | progresul pe bibliografie din registru (capitole trecute și stăpânite, cerințe necitite și netestate), apoi lacunele și punctele slabe din hartă |
| Toate | `audit` | raportul de dezvoltare pentru Octopus |

**Rangurile Tyto:** D nivelul de promovare · C nivelul academic · B excelența academică · A standardul internațional, de tip USMLE · S nivelul de cercetare · SS frontiera cunoașterii. Semnul „!” după rang (B!) înseamnă jumătatea de sus a rangului. La lexic se folosesc doar D, C, B și A; la date, doar D și B.

La Apis și Corvus, după două puncte scrii ce lucrezi (un curs, un capitol, un LP) și atașezi materialul în chat; la `Apis tyto` și la Tyto scrii materia. **Sistemul salvează doar materia, nu fiecare material:** fiecare materie are o singură hartă Corvus și un singur fișier de casete, iar toate materiile au un singur dicționar Apis și o singură bancă de date, care cresc cu fiecare material; din material rămâne doar lotul Apis (un număr, cu sursele lui). Materialul îl atașezi: un fișier sau mai multe, de orice fel (PDF-uri, prezentări, capitole, poze, capturi de ecran). Sistemele lucrează pe tot ce atașezi; nu aleg singure ce parte intră. Dacă vrei să se limiteze la o tematică (pagini, capitole), le spui explicit și atașezi tematica.

**Exemple:** `Apis: Genetică medicală, LP 3` · `Corvus: Microbiologie, LP6` · `Apis tyto: Genetică medicală` · `Tyto grile B: Microbiologie` · `Tyto lexic piese C: Genetică medicală` · `Tyto lexic definitii random D` · `Tyto date cifre D: Microbiologie, ramura 2`.

**Întinderea la Tyto.** După materie poți adăuga o parte: modulele sau ramura din harta materiei (`Tyto grile B: Microbiologie, modulele 11–19`). La lexicul din chat, implicit toată materia; poți cere un lot sau o clasă. Fără întindere, Tyto lucrează pe tot ce ai parcurs din materie.

## Pe scurt

Sistemul are un nucleu și trei sisteme: Apis te face să memorezi cuvintele și datele de examen, Corvus îți explică mecanismul și le leagă, iar Tyto te verifică. Nucleul ține regulile comune, iar fiecare sistem are fișierul lui; toate stau în folderul Cognito, în `Protocoale/`.

**Apis pregătește, Corvus leagă.** Un capitol se parcurge în ordinea asta: Apis scoate numele și datele lui, Tyto ți le pune în memorie prin trepte, apoi Corvus predă capitolul cu ele ca știute — nu le mai definește, le leagă — iar Tyto verifică pe grile. Corvus citește la pornire lotul capitolului din dicționar; Apis nu predă; Tyto folosește ce au produs amândoi. Ritmul îl alegi tu; ordinea pe capitol e asta. O ședință pe un capitol nou arată așa:

1. `Apis: [materie, material]` — Apis scrie lotul capitolului în dicționarul comun: doar numele noi (nu descrieri, nu rânduri de tabel), în ordinea în care le citești; ce există deja (din orice materie) nu se repetă, iar o nuanță nouă se lipește la elementul existent (completare); la sfârșit scrie în bancă datele de examen ale capitolului (valori, procente, liste, ordini, formule, eponime), fiecare legată de termenul ei. La o carte nouă, lotul primului capitol se oprește până îl citești tu;
2. `Apis tyto: [materie]` — în același chat: fișele pentru aplicație, verificate prin simulare;
3. **Tyto, aplicația** — lotul apare la „Materialele deschise”: îl citești o dată, de sus în jos, apoi îl testezi: întâi **Piese** (părțile de cuvânt și formele lungi ale abrevierilor), apoi **Definiții**, care se deblochează pentru fiecare cuvânt după ce i-ai stăpânit piesele;
4. **Tyto, Date** — cifrele, numele și listele capitolului, prin aceleași trepte, până treci o dată prima treaptă pe tot lotul;
5. `Corvus: [materie, material]` — predarea, cu cuvintele și datele deja memorate: Corvus le folosește pe nume și le leagă; modulele noi se adaugă la harta materiei; caseta [DATE DE EXAMEN] a modulului notează doar ce a scăpat lui Apis, iar `Tyto date banca: [materie]` trece scăpările în bancă;
6. **Tyto, grilele** capitolului — capitolul devine „trecut”, apoi „stăpânit” la revenire.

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
5. Aplicația **Tyto** (și „Tyto nou”, interfața nouă) e o aplicație de Mac construită din `Cognito/Aplicatia/` (respectiv `Tyto-nou/`): o construiește și o instalează coada, în Applications, la fiecare lucrare cu `Construiește:` în antet; cu mâna, `Aplicatia/construieste.sh`. La prima deschidere confirmi folderul Cognito.

Materialele de curs nu intră în proiect: le atașezi în chatul în care le lucrezi.

**Folderul Cognito.** Numele de foldere și de fișiere sunt fără diacritice.

```
Cognito/
├── Ghidul_sistemului_de_studiu.pdf (+ .md)
├── Protocoale/   Nucleu, Apis, Corvus, Tyto, Principii_invatare, Octopus_instructiuni, Changelog_sistem.md
├── ~/Desktop/Medicina/Atelier/Echipa/       Stare.md, De_facut.md, Jurnal.md (între asistenți), Coada/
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

**Coada și legătura MCP.** Coada și panoul de control (`http://127.0.0.1:8747/`) pornesc împreună, din folderul Cognito:

```
COGNITO_ROOT="$HOME/Desktop/Medicina/Cognito" python3 ~/Desktop/Medicina/Atelier/Echipa/dirijor.py porneste
```

Dacă vrei doar să pornești panoul și să-i vezi adresa, rulezi `COGNITO_ROOT="$HOME/Desktop/Medicina/Cognito" python3 ~/Desktop/Medicina/Atelier/Echipa/dirijor.py panou`.

Ca asistenții să poată vedea starea cozii, să pregătească ciorne și să acționeze cu acordul tău, legi MCP Cognito o singură dată (merge doar din aplicațiile de pe Mac, nu din browser):

- **Claude Code:** `claude mcp add -s user cognito -e COGNITO_ROOT=/Users/andrei/Desktop/Medicina/Cognito -e PATH=/opt/homebrew/bin:/Users/andrei/.local/bin:/usr/bin:/bin:/usr/sbin:/sbin -- /usr/bin/python3 /Users/andrei/Desktop/Medicina/Atelier/Echipa/mcp_cognito.py`
- **Claude Desktop** (prin puntea locală, după ce panoul e pornit): `/usr/bin/python3 ~/.cognito-6159b908f8b7a7c6/punte_mcp.py --leaga`, apoi închizi complet Claude Desktop (`⌘Q`) și îl redeschizi. Copia configurării de dinainte se păstrează automat.

**O copie de siguranță** a folderului Cognito o faci din când în când, în alt loc de pe calculator: harta e singura memorie a sistemului. Scripturile folosesc mereu harta din folderul în care stau, nu copia.

**Copiile automate.** Înainte ca un script (apis.py, tyto.py) să scrie registrul, banca sau harta lexicului, pune o copie a fișierului în `Sistem/.copii/` (cel mult 10 pe fișier, care se rotesc: se suprascrie cea mai veche). Treptele scrise direct de aplicația Tyto nu au copii automate. Dacă un fișier se strică, Octopus îl poate reface din ultima copie bună. Copiile nu înlocuiesc copia de siguranță a întregului folder, pe care o faci tu din când în când.

## Apis — terminologia

Apis îți dă numele și datele fiecărui capitol ca un lot, în ordinea materialului, ca să le ai în memorie înainte de Corvus: când citești capitolul, cuvintele și cifrele sunt deja ale tale, iar Corvus le leagă. Un element e un nume, nu o descriere: ce e descriere sau rând de tabel nu intră; ce e de examen, dar nu e nume, e o dată, în bancă, legată de termenul ei.

Pornești cu `Apis: [material]`; Apis scrie direct în **dicționarul comun** (registrul Apis), un singur dicționar pentru toate materiile, nu un glosar pe materie. Materialul devine un **lot**: un număr fără nume (Farmacologie, lotul 1), cu sursele și paginile ca informație, și elementele noi în ordinea în care le citești: în fiecare parte mare a materialului, întâi părțile noi de cuvânt, apoi termenii decodabili, noțiunile și capcanele. Fiecare rând e un singur termen. Ce există deja în dicționar, din orice materie, nu se mai repetă; excepția e un cuvânt cu alt sens în materia nouă. Lotul se citește de sus în jos, ca un text: fiecare definiție folosește doar cuvinte obișnuite, termeni scriși mai sus și termeni din dicționar, care se deschid cu un clic. Elementele sunt de patru feluri:

1. **Părțile noi:** prefixele, rădăcinile și sufixele care apar în mai mulți termeni (*fago-* „a mânca”, *cit-* „celulă”, *-oză* „proces”).
2. **Termenii decodabili:** se citesc din părți (*fagocitoză* = „celula mănâncă”). Încerci să-i deduci sensul din părți înainte să-l citești; verificarea vine la Test.
3. **Noțiunile:** numele pe care părțile nu le explică (*complianță*, *anticipație*). Se învață ca atare, nu se decodează.
4. **Capcanele:** perechile care se confundă, cu criteriul care le deosebește.

Apis nu inventează etimologii: unde originea e nesigură, scrie „(incert)”. Înainte de trimitere verifică descompunerile, că nicio noțiune nu e de fapt decodabilă și că nicio definiție nu trimite la un termen de mai jos. Elementele (părți, termeni, noțiuni, capcane) intră direct în dicționar, cu sensul și descompunerea lor, ca să nu se repete la alte materii; sensul e o propoziție care spune ce e lucrul, fără mecanism (al lui Corvus) și fără valori (ale băncii). Datele de examen ale capitolului le scrie Apis în bancă, la sfârșit, legate de termenii lor.

**Apis tyto.** Imediat după, în același chat, `Apis tyto: [materie]` scrie fișele: o glosă scurtă (ideea principală, în cuvinte simple; termenii din dicționar pe nume, nu prin perifraze), o definiție de cel mult ~25 de cuvinte, cu ce îl deosebește de vecini, o **clasă** (una din 12, aceleași la toate materiile: structură, substanță endogenă, substanță exogenă, material genetic, proces normal, anomalie și proces patologic, boală și sindrom, semn/simptom/efect, metodă, organism, calificativ, noțiune și mărime) și o **categorie** scurtă — ce fel de lucru e, la felul cel mai apropiat care are cel puțin trei membri; nu o disciplină, nu o clasă, nu un cuvânt generic — din care vin variantele greșite; clasa nu se afișează; la abrevieri, forma lungă (ce înseamnă literele), întrebată la Piese. Scriptul refuză glosele care conțin numele cuvântului, cele care trimit la alt termen și rădăcinile cu același sens nedeosebite; simularea arată itemii exact cum îi vei vedea. Un cuvânt fără fișă completă nu apare în test. La lexic intră doar cuvintele de specialitate, cele deductibile din rădăcini și cuvintele-cheie; expresiile din cuvinte obișnuite („metode directe”) rămân doar în dicționar, în afara testului.

## Corvus — sesiunea de învățare

Corvus te învață materialul de la zero, pe lanțuri cauzale, iar bariera de după fiecare modul verifică doar dacă ai înțeles logica.

1. **Pornirea.** Deschizi un chat nou în proiectul de studiu, scrii `Corvus: [material]` și atașezi materialul (și tematica, dacă vrei să se limiteze la ea) sau îl numești din Biblioteca (vezi „Echipa și Biblioteca”). Corvus citește din hartă ce stăpânești deja ([✓]) și nu repetă, citește din dicționar lotul capitolului (termenii și datele lui sunt știute: le folosește pe nume, fără să le definească; dacă nu există lot, o spune și predă ca înainte), iar cu `harta.py stare` vede ce module au casetă, care sunt în bancă și care sunt salvate; dacă un modul are casetă, dar nu e salvat, îl verifică cu tine înainte să continue.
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

**Biblioteca.** Ce e de memorat, pe capitol: alegi materia, cartea, apoi bifezi capitolele sau scrii un interval de pagini; vezi elementele lotului în ordinea cărții, fiecare cu glosa și definiția, și datele de examen lângă termenul lor, ca afirmații; detaliile sunt pliate, pagina originală e la un clic, antetul e un rând (carte, capitol, pagini). Nu există file pe „cifre / nume / liste” și nici grupe pe clase sau categorii: acelea sunt pentru test, nu pentru citit. Câte elemente vezi pe pagină alegi tu, sau derulezi continuu. Din orice selecție pornești testul.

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

**Cine ce face.** Sistemul e dus mai departe de trei asistenți și un model local, care împart același folder Cognito, nu conversațiile:

- **Claude (Octopus, în chat):** ține planul, propune și modifică protocoalele, scrie lucrările și verifică scanurile când o grilă are semne de citire greșită.
- **Claude Code:** scrie și repară codul (aplicația, coada, scripturile).
- **Gemini:** produce capitolele noi, verifică orb grilele și citește din urmă planul și lucrările mari scrise de Octopus, ca al doilea cititor (părerea lui ajunge la tine în cuvinte simple).
- **GPT:** predă în Corvus, revizuiește codul și face a treia verificare când două modele nu cad de acord.
- **Modelul local:** scoate termenii candidați pentru Apis.

Nu trebuie să copiezi texte de la un asistent la altul. Dacă doi asistenți nu sunt de acord, primești ambele argumente și decizi tu. O grilă o verifică orb un model de la alt furnizor decât producătorul: dacă cheile se potrivesc și nu sunt semne de format sau de pagină, intră singură la verificate; altfel intră la arbitraj. Poți rula și comparații între verificatori pe un capitol deja verificat, fără să atingi datele, ca să vezi cât de exact și cât de scump lucrează fiecare.

**Cum ceri o lucrare.** O spui o singură dată lui Octopus, în chat. El pregătește fișierul lucrării: ce stă în `~/Desktop/Medicina/Atelier/Echipa/Coada/` pornește singur cât timp coada e pornită, iar ce stă în `~/Desktop/Medicina/Atelier/Echipa/Coada/ciorne/` așteaptă să-i dai tu drumul. Poți porni o ciornă din panou sau dându-i acordul lui Octopus prin legătura MCP. Prin MCP (în Claude Code și, prin puntea locală, în Claude Desktop), asistenții pot citi starea, pot scrie ciorne și pot chema aceleași acțiuni ca butoanele din panou, mereu cu acordul tău.

Agenții diferiți lucrează în paralel, câte o lucrare odată pentru fiecare. Lucrările care scriu în date trec una câte una; după fiecare scriere, coada verifică baza și, dacă găsește o problemă, se oprește singură și păstrează copiile automate. Când o lucrare schimbă aplicația, tot coada o construiește, o instalează (după ce închizi Tyto și Tyto nou), salvează schimbările în Git și rulează probele cu capturi.

**Agentul liber.** Cât se dezvoltă aplicația (cel puțin decembrie 2026), când un agent rămâne liber și are multă cotă, pe 5 ore și pe săptămână, asistentul cu care lucrezi te întreabă dacă rămâne liber sau primește ceva, cu o propunere din plan.

**Panoul de control.** Îl deschizi în browser la `http://127.0.0.1:8747/`. Pornește odată cu coada, se reîmprospătează singur la 10 secunde și cere confirmare la fiecare buton. De sus în jos vezi:

- **Antetul:** starea cozii și butonul **Pornește coada** / **Oprește coada**. Oprirea oprește ce rulează și nu mai pornește nimic nou, dar lasă panoul deschis, ca să o poți reporni de acolo.
- **De făcut de tine:** lucrările care așteaptă un pas sau o decizie de la tine. Când nu e nimic, scrie „Nimic. Coada merge singură.” Pentru fiecare lucru nou primești o notificare pe Mac.
- **Agenții:** ce face fiecare acum și cota lui pe sesiune și pe săptămână (citită prin CodexBar, cu ora resetării). Sub ei apare, când există evidență, rândul cu cifrele RTK din coadă (câte comenzi au trecut prin filtru și câți tokeni au fost scutiți).
- **Coada:** ce rulează, ce urmează și **Ciorne**, unde fiecare ciornă are butonul **Pornește** (o mută în coadă și îi dă drumul când îi vine rândul).
- **Ultimele lucrări, pe scurt:** fiecare lucrare terminată lasă cel mult două propoziții pe înțelesul tău, despre ce s-a schimbat și dacă ai ceva de făcut (aceleași rânduri apar și în `~/Desktop/Medicina/Atelier/Echipa/Stare.md`).

**Cardurile de la „De făcut de tine”.** Fiecare card explică situația pe scurt și are dedesubt **Detalii**, dacă vrei să vezi fișierele sau mesajul tehnic:

- **Închide Tyto și Tyto nou:** o lucrare e gata să instaleze aplicația nouă. Închizi aplicațiile, iar instalarea pornește singură; restul cozii merge mai departe.
- **S-a oprit fără să schimbe nimic:** apeși **Reia** (intră din nou la rând) sau **Închide…**.
- **Instalarea aplicației n-a mers:** apeși **Reia instalarea** (reia doar instalarea, nu și munca agentului) sau **Închide…**.
- **Salvarea schimbărilor (commitul) n-a mers singură:** vezi la Detalii ce fișiere sunt în joc și alegi **Reia commitul** (încearcă din nou), **Commit cu tot** (include și ce era modificat dinainte în acele fișiere) sau **Fără commit** (publică lucrarea și lasă schimbările necomise).
- **S-a oprit la jumătate și poate fi schimbat deja ceva:** te uiți întâi în jurnal sau întrebi în chat ce a apucat să modifice. Apeși **Reia după control** doar după ce te-ai asigurat că nu strică nimic. Dacă nu mai vrei să continue, apeși **Închide…** și scrii pe scurt motivul (obligatoriu).
- **Copie de lucru neștearsă** sau **Datele au picat verificarea:** nu au butoane în panou; decizia o iei în chat cu Octopus.

**Limita unui agent.** Dacă un agent își atinge limita de utilizare în timpul unei lucrări, coada o recunoaște, amână lucrarea până la ora resetării (sau cu 30 de minute dacă ora nu e cunoscută) și o reia singură în aceeași sesiune. Lucrările care depind de ea nu pică, ci așteaptă la rând.

**Ce nu trebuie făcut cu mâna.**

- Nu șterge și nu edita fișierele din `~/Desktop/Medicina/Atelier/Echipa/Coada/stare/` și nici fișierele de date din `Sistem/`.
- Nu muta fișiere direct în `~/Desktop/Medicina/Atelier/Echipa/Coada/` dacă nu vrei să pornească imediat; pentru pregătire există `~/Desktop/Medicina/Atelier/Echipa/Coada/ciorne/`.
- Nu edita `~/Desktop/Medicina/Atelier/Echipa/Stare.md` — îl rescrie singură coada.
- Nu lăsa Tyto sau Tyto nou deschise când o lucrare trebuie să scrie în date sau să instaleze aplicația.

**Biblioteca.** Cărțile și cursurile stau în `Biblioteca/`, lângă folderul Cognito, organizate cum vrei tu (acum `Biblioteca/Anul II/[materie]/`); asistentul găsește materia după nume. Atunci nu mai atașezi nimic: în comandă numești sursa și partea, de exemplu `Corvus: Genetică medicală, cartea Pașcanu, p. 31–40`. Paginile sunt cele tipărite în carte; pagina din PDF o găsește asistentul. Cărțile scanate merită trecute prin OCR (de exemplu PDF24, cu limba română, rezultatul fiind un PDF cu text căutabil), ca asistentul să poată căuta în ele; cifrele și tabelele le verifică totuși pe imaginea paginii. Dacă folderul nu e conectat în chat, asistentul îți cere întâi acces. De acum, fiecare termen și fiecare dată nouă rețin cartea și pagina din care vin. Dacă sunt două surse sau două ediții și nu e clar care, asistentul te întreabă. Lucrul rămâne pe capitole sau pe pagini; tematica decide ce intră, iar datele de examen urmează cursul.

## Harta cunoașterii

Harta e singura memorie a sistemului între chaturi și are două fișiere, în `Harta/`: **Harta_cunoasterii.md**, jurnalul, unde blocurile se adaugă unul sub altul și nu se rescriu niciodată, și **Harta_consolidata.md**, ce știi acum (conceptele pe domenii, cu ultima stare, punctele slabe, sursele, scorurile), recalculată după fiecare bloc. Pe amândouă le citește și le scrie scriptul harta.py: modelul judecă ce se scrie, scriptul verifică formatul și calculează starea.

| Linie | Scrisă de | Ce înseamnă |
|---|---|---|
| CONCEPT | Corvus | un lanț cauzal, cu starea lui: [✓] verificat, [~] neverificat sau cu fisuri, [✗] lacună |
| PROGRES | Corvus | modulele parcurse din harta materiei și de unde continui (acoperirea pe pagini e în registru) |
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

**Progresul (din 14.12)** se citește din registru, pe carte → capitol → cerințe, în ecranul Progres al aplicației Cognito: o cerință e „citită” când Corvus a predat pagina ei, „verificată” la primul răspuns corect, „confirmată” la un răspuns corect în altă zi; un capitol e „trecut” (toate verificate, lexicul la ultima treaptă) sau „stăpânit” (toate confirmate). Harta rămâne memoria lui Corvus și Tyto (lanțuri, bariere, puncte slabe), nu măsura progresului; premisele se predau doar la `aprofundează`.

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
| Nucleu_v1.34.md | 1.34 | `Protocoale/` (instrucțiunile proiectului de studiu trimit la el) |
| Corvus_v3.16.md | 3.16 (fostul Prometheus) | `Protocoale/` |
| Tyto_v1.37.md | 1.37 (fostul ARES) | `Protocoale/` |
| Principii_invatare.md | — | `Protocoale/` (tehnicile de studiu și dovezile lor) |
| Apis_v1.37.md | 1.37 | `Protocoale/` |
| Salvare_harta.md, Audit.md | — | `Protocoale/` (citite la `salvează` sau la finalul unui material, respectiv la `audit`) |
| Corvus_harta_materiei.md, Corvus_final.md, Faze.md | — | `Protocoale/` (Corvus le citește la un material nou, la finalul materialului, la trecerea în faza 2 sau 3) |
| Sistem_echipa.md | — | `Protocoale/` (echipa, coada, progresul pe bibliografie; se citește doar la lucrul la sistem) |
| Changelog_sistem.md | — | `Protocoale/` (istoricul versiunilor tuturor protocoalelor; îl citește doar Octopus) |
| Tyto | aplicație (Dicționar, Test în cinci moduri) | aplicația de Mac din `Aplicatia/` (și `Tyto-nou/`), instalată de coadă |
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
