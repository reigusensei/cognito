# Tyto nou: inventarul (sarcina 114, 12.12.2026)

Făcut din cod și din teste, pe ramura `interfata-noua` (`Tyto-nou/`, ultimul commit `0352d6d`): `INTERFATA.md`, `AGENTS.md`, `nou.html`, `index.html`, `runde.js`, `fisiere.js`, `test_nou.cjs`, `test_paritate.cjs`, `test_electron_nou.cjs`, plus titlurile probelor din `test_loturi.cjs`, `test_tyto.cjs`, `test_grile.cjs`, `test_reluare.cjs` și `test_neclar.cjs` (care rulează pe `index.html`).

**Rulat azi, pe o copie a datelor din `$TMPDIR`:**
- `node test_nou.cjs nou.html`: o rulare 140/140; alte două 140/141 și 139/140, cu câte o probă picată, de fiecare dată alta („după răspuns, focusul rămâne, cu verdictul și explicația”, respectiv „„Discută grila” copiază grila ca întrebare…”).
  - Cauza e una singură și ține de test, nu de aplicație. La rândul 559, testul corectează cheia grilei `proba2005:c2:r02:g1`, ca s-o facă să-și piardă explicația. După aceea, probele care urmează se așteaptă tot la explicația ei (`EXPL[id]`). Când selecția aleatorie nimerește grila asta, proba pică.
  - Remedierea e în lucrarea A3.
- `node test_paritate.cjs index.html nou.html`: 3/3 OK.
- `test_electron_nou.cjs` nu l-am rulat: Electron nu pornește în sandboxul sesiunilor din coadă (`AGENTS.md` din Tyto-nou).

Stările din tabelul 1:
- **probat**: făcut, cu o probă care trece (numele probei e în coloana a treia);
- **fără probă**: făcut, dar nicio probă nu-l verifică pe `nou.html`;
- **pe jumătate**: făcut în parte (în coloana a treia scrie ce lipsește);
- **nefăcut**.

## 1. Specificația (`INTERFATA.md` §4, §5, §8), punct cu punct

| # | Punctul | Starea | Proba sau ce lipsește |
|---|---|---|---|
| **§4** | | | |
| 1 | Bara laterală: Start · Teste · Progres · Dicționar · Bibliotecă; jos Semnalări, cu numărul celor deschise, și Setări | probat | „bara laterală: Start, Teste, Progres, Dicționar, Bibliotecă; jos Semnalări și Setări”; „bara laterală numără semnalările deschise” |
| 2 | Bara de sus: calea curentă („Progres / Pașcanu / cap. I / Meioza”) | pe jumătate | Calea arată ecranul și profilul, plus runda (în Teste) sau secțiunea țintă (în Progres) (`crumb`, `nou.html:1186`). Lipsește ierarhia sursă / capitol / zonă, care vine cu nivelurile din Progres. Proba existentă: „calea arată unde ești: Teste / Grile / …” |
| 3 | Bara de sus: căutarea ⌘K, „Nu-mi place” și „Idee”, cu scurtăturile vizibile | probat | „bara de sus: calea, căutarea ⌘K, „Nu-mi place” și „Idee”, cu scurtăturile vizibile” |
| 4 | ⌘K caută cerințe, termeni, secțiuni și pagini („p. 17”) | probat | „⌘K găsește o pagină („p. 8”)…”, „…o secțiune”, „…o cerință”, „…un termen din dicționar” (`test_nou.cjs`); „⌘K deschide căutarea” (`test_electron_nou.cjs`) |
| 5 | ⌘K în test: termenul se deschide peste test | probat | „în test, termenul din ⌘K se deschide peste test (fișa: termenul și glosa)” |
| 6 | ⌘K: Enter pe o secțiune, o pagină sau o cerință duce acolo (Progres, cu ținta marcată) | fără probă | `alegeDinPaleta` și `marcheazaTinta` (`nou.html:1525`, `1608`). Nicio probă nu apasă Enter pe aceste rezultate |
| 7 | ⌘⇧N și ⌘⇧I: o fereastră cu o frază, contextul completat singur, scrierea în `semnalari.jsonl` și `idei.jsonl` | probat | „semnalarea apare în Sistem/semnalari.jsonl cu contextul corect…”; „⌘⇧I scrie ideea în Sistem/idei.jsonl…”; „semnalarea așteaptă lacătul comun…”; „⌘⇧N (tasta adevărată)…” (Electron) |
| 8 | ⌘[ și Esc: înapoi pe stiva de navigare; Esc închide întâi fereastra deschisă | probat | „Esc și ⌘[ duc înapoi pe drumul parcurs (Dicționar → Progres → Start)”; „Esc închide întâi fereastra (rămâi pe Start)” |
| 9 | Bibliografia activă se alege pe Start și se vede în calea din bara de sus | pe jumătate | Se alege pe Start (probat, rândul 10). În cale apare pe Start, în Progres și în test (eticheta rundei), dar nu și în Dicționar, Bibliotecă, Semnalări sau Setări. Nicio probă pentru cale |
| **§5.1 Start** | | | |
| 10 | Titlul bibliografiei active și schimbarea ei | probat | „Start: titlul bibliografiei active și schimbarea ei” |
| 11 | Un singur buton principal, „Testează-mă” (Enter): reia exact runda începută, altfel construiește una nouă | probat | „Enter pe Start pornește o rundă…”; „Enter pe Start reia runda începută…”; „o rundă întreruptă se reia exact, după repornire…”; „Enter pe Start reia și runda de Lexic începută…”; „Enter pe Start pornește runda (tasta adevărată, prin Electron)” |
| 12 | Varianta „Doar greșelile” | probat | „„Doar greșelile” arată câte grile greșite sunt”; „…și pornește o rundă doar cu ele” |
| 13 | Varianta „Alege secțiunea” (Progres, în modul de alegere) | probat | „„Alege secțiunea” deschide Progres în modul de alegere” |
| 14 | Varianta „Toată bibliografia” | probat | „o rundă nouă de grile pornește pentru explicații (Start → Toată bibliografia)”. Codul pornește o rundă pe bibliografia activă (`rundaNoua({k:"tot"})`), nu pe toate sursele. Specificația nu spune limpede care dintre ele e cerută |
| 15 | Un rând despre ultima sesiune | fără probă | `ultimaSesiune` (`nou.html:1250`). „Greșeala frecventă” e enunțul grilei greșite de cele mai multe ori, nu o pereche de termeni confundați ca în exemplul din specificație |
| 16 | Fără hartă pe Start | probat | „Start: fără hartă” |
| **§5.2 Teste** | | | |
| 17 | Filele modurilor (Grile · Piese · Definiții · Cifre · Nume · Liste), cu treptele existente | probat | „în test: filele Grile · Piese · Definiții · Cifre · Nume · Liste”; „fiecare mod (…) se deschide în noul ecran, cu fila lui” |
| 18 | Ecranul întrebării are doar: calea scurtă, rangul sau treapta, enunțul, variantele sau câmpul de scris, progresul pe segmente și butonul principal | probat | „ecranul întrebării: rangul, enunțul, variantele A–E, progresul pe segmente și butonul principal; fără decor” (la grile) |
| 19 | Tastele A–E bifează, Enter verifică, iar după verdict Enter trece mai departe | probat | Folosite în toate probele de grile; „alegerea la Lexic se face cu tastele A–D”; „în focus, tastele A–E bifează ca înainte” |
| 20 | După verdict, fiecare variantă își arată verdictul și justificarea cu pagina | probat | „după verdict, fiecare variantă își arată starea și are justificarea cu pagina”; „patru stări…”. Doar la grile; la Lexic verdictul e cel din Tyto vechi (răspunsul corect, fără pagină) |
| 21 | „Vezi pagina”: panoul sursei, cu imaginea paginii reale și justificarea deasupra; panoul nu ocupă loc înainte de răspuns | pe jumătate | La grile e probat: „„Vezi pagina” deschide panoul sursei…”, „panoul arată imaginea paginii reale din Biblioteca/…”, „„Vezi pagina” arată imaginea paginii din PDF” (Electron). La Piese…Liste lipsește, deși 311 din 1283 de elemente și 542 din 620 de date au pagina în câmpul `sursa` |
| 22 | Termenii din justificare sunt legături care deschid fișa peste test | probat | „termenul din justificare deschide fișa peste test” |
| 23 | „Neclar” și „Nu-mi place” rămân la îndemână | probat | „„Vezi pagina”, „Neclar” și „Nu-mi place” sunt la îndemână”; „după verdict la Lexic: „Neclar” și „Nu-mi place” la îndemână” |
| 24 | Căutarea în timpul testului (⌘K sau clic pe termen) deschide o fereastră peste test; Esc te lasă exact unde erai | probat | „Esc închide fișa: aceeași grilă, aceleași bife, aceeași poziție”; „…iar la închidere, verdictul e identic” |
| 25 | Sfârșitul rundei: un rezumat scurt, cu legături spre fiecare greșeală, și un singur pas următor | probat | „sfârșitul rundei: rezumat cu legături spre fiecare greșeală și un singur pas următor propus”; „legătura deschide greșeala peste rezumat”. Doar la grile; rezumatul de Lexic (`endRound`) n-are probă |
| **§5.3 Progres** | | | |
| 26 | Două vederi, Listă și Atlas, comutate dintr-un buton | nefăcut | Există doar Lista |
| 27 | Nivelurile: bibliografie → capitol → zonă → secțiune → cerință; Lista ca rânduri care se deschid în arbore | pe jumătate | Lista e imbricată (sursa ca titlu, apoi secțiunile pe toate nivelurile, cu cerințele pliate în `<details>`), dar secțiunile stau toate deschise: nu e un arbore care se deschide pe niveluri, iar zona nu apare ca nivel (`showAcoperire`, `nou.html:2083`) |
| 28 | Fiecare rând cu starea reală, citită din `cognito.db` (câte cerințe din câte, verificate o dată, confirmate la revenire) | fără probă | `statCerinte` și `statHTML`, la fel ca în Tyto vechi. Pe `nou.html`, doar „după anulare… (1 citite)” atinge cifrele; stările sunt probate numai pe Tyto vechi (`test_grile.cjs`) |
| 29 | „Testează aici” | probat | „„Testează aici” pe o secțiune pune în rundă doar itemii ei” |
| 30 | Atlasul, la nivelul capitolului: doar zonele, ca 4–5 regiuni cu nume și schiță | nefăcut | |
| 31 | Atlasul: clic pe zonă, apropierea lină, secțiunile și cerințele ei, calea de înapoi vizibilă | nefăcut | |
| 32 | Stelele: neatinsă (contur întrerupt), verificată o dată (punct de cerneală), confirmată la revenire (stea de sanguină) | nefăcut | |
| 33 | Fiecare stea cu eticheta vizibilă la apropiere; nimic doar la trecerea mouse-ului | nefăcut | |
| 34 | Examenul ca destinație, la nivelul bibliografiei, cu drumul parcurs | nefăcut | |
| 35 | Gesturile (două degete, ciupit, dublu clic, clicul doar alege), busola și rândul cu gesturile la prima deschidere | nefăcut | |
| 36 | Panoul din dreapta al elementului ales: textul cerinței, pagina, termenii legați, grilele pe ranguri, starea, „Testează aici” și „Vezi pagina” | nefăcut | Lista are doar numele termenului legat, care deschide fișa |
| **§5.4 Dicționar** | | | |
| 37 | O singură coloană de citire: căutarea sus, lista dedesubt, intrarea se deschide pe loc | nefăcut | Dicționarul e cel provizoriu, pe două coloane (lista în stânga, intrarea în dreapta), ca în Tyto vechi |
| 38 | Intrarea, la deschidere: termenul și glosa, atât | pe jumătate | Așa arată fișa deschisă peste test („fișa: termenul, felul lui, „Pe scurt”, apoi restul…”). În Dicționar, intrarea se deschide întreagă (`card`, `nou.html:1020`) |
| 39 | „Mai mult”: descompunerea, originea, capcanele | probat | „„Mai mult” deschide restul fișei”; „„Mai mult”: restul fișei, fiecare parte cu eticheta ei, în ordinea fixă…”. Doar în fișa peste test |
| 40 | „Mai mult”: sursa, cu „Vezi pagina” | nefăcut | |
| 41 | „Mai mult”: vecinii de sens | pe jumătate | Există „Înrudite”: aceeași categorie și aceeași clasă. Registrul n-are un câmp pentru vecinii de sens, deci trebuie lămurit ce înseamnă |
| 42 | „Apare în”: cerințele și termenii unde e folosit, fiecare cu legătură și cu „Testează pe acestea” | pe jumătate | Apar doar termenii, cu legătură. Lipsesc cerințele și „Testează pe acestea” |
| 43 | Aceeași fișă e și fereastra deschisă peste test | pe jumătate | Sunt două desene: `card()` în Dicționar și `restulFisei()` peste test |
| **§5.5 Bibliotecă** | | | |
| 44 | Cărțile bibliografiei active | pe jumătate | Apar toate sursele din registru, nefiltrate după profil (`showPagina`, `nou.html:1628`). Ecranul spune încă „Ecranul întreg vine în etapa 5” |
| 45 | Starea fiecărei cărți: importată (cu ce capitole), de importat, fără text (scanată) | nefăcut | Baza are `surse.are_text`, dar `citesteRegistru` nu-l citește. Pentru „de importat” trebuie lista PDF-urilor din `Biblioteca/` |
| 46 | Progresul pe cerințele fiecărei cărți | pe jumătate | Doar numărul de cerințe |
| 47 | „Adaugă material”: copiază cererea gata scrisă pentru Claude Code și arată unde se lipește | nefăcut | Există doar un rând de text cu cererea |
| **§5.6 Semnalări** | | | |
| 48 | Lista semnalărilor și a ideilor, fiecare cu contextul și starea (deschisă; rezolvată în versiunea X), doar de citit | fără probă | E făcută (`nou.html:1633`); doar numărul din bara laterală e probat. Ecranul spune încă „Ecranul întreg vine în etapa 5” |
| **§8 Acceptarea** | | | |
| 49 | Etapa 1: Enter pe Start pornește sau reia runda; o semnalare apare în fișier cu contextul corect; Esc și ⌘[ duc înapoi pe drumul parcurs | probat | Probele de la rândurile 7, 8 și 11 |
| 50 | Etapa 2: într-o grilă bifată deschizi și închizi un termen, apoi pagina, iar bifele, verdictul și poziția rămân identice; o rundă întreruptă se reia exact | probat | „în mijlocul unei grile bifate: termen deschis și închis, pagină deschisă și închisă — bifele, verdictul și poziția sunt identice”; „o rundă întreruptă se reia exact, după repornire…”; probele „reluare, …” |
| 51 | Etapa 3: aceeași cerință aleasă în Listă și în Atlas deschide același panou | nefăcut | Nu există nici Atlasul, nici panoul |
| 52 | Etapa 3: „Testează aici” pe o secțiune pune în rundă doar itemii ei | probat | Proba de la rândul 29 |
| 53 | Etapa 3: gesturile de trackpad funcționează (verificare fizică făcută de Andrei) | nefăcut | |

**Totalul: 53 de puncte.** 25 probate, 4 fără probă, 10 pe jumătate, 14 nefăcute.

Etapele 4 și 5 n-au criterii de acceptare scrise în §8, deși §8 spune că fiecare etapă le are. Le-am socotit pe punctele din §5.4–§5.6 (rândurile 37–48).

În afara specificației, Tyto nou mai are câteva lucruri luate din Tyto vechi sau venite din sarcinile 16, 39 și 42:
- „Continuă”;
- „Am citit” și „Anulează”;
- explicația grilei;
- modul focus;
- „Discută grila”;
- „Se încarcă…”;
- lectura loturilor.

## 2. Ce face Tyto vechi (`index.html`) și Tyto nou nu

| # | Funcția | Unde e în Tyto vechi | Ce are Tyto nou |
|---|---|---|---|
| 1 | Punerea unui lot în lucru (cel mult două deodată) | `index.html:1100–1102`, clicul la `1135`, `setLotWork` la `663–682`; regula e în `runde.js:121` (`schimbareStareLot`, comun ambelor) | Nimic. Bibliotecă arată loturile în lucru și pe pauză, fără butoane (`nou.html:1618–1624`) |
| 2 | Pauza unui lot, de pe Start și din lectura lotului | `index.html:1101`, `1134`, `1162`, `1167` | Nimic. Lotul pe pauză apare doar ca text („pe pauză”) |
| 3 | Închiderea manuală a unui lot, cu confirmare („Rămâne în Dicționar și îl poți redeschide”) | `index.html:1101`, `1136–1143` | `closeLot` există, dar nu e folosită (`nou.html:763`) |
| 4 | Lista loturilor închise, cu data, și „Redeschide” | `index.html:1125–1129`, `1145` | `reopenLot` există, dar nu e folosită (`nou.html:764`) |
| 5 | Loturile în așteptare (cărțile cu „Pune în lucru”) și rândul „N din 2 loturi în lucru” | `index.html:1118–1124` | Nimic: loturile în așteptare nu se văd |
| 6 | Gruparea loturilor pe carte și ediție | `groupLots`, `index.html:638–662` | Nimic |
| 7 | Cardul lotului: câte o bară de progres pe fiecare mod, care pornește testul lotului, și eticheta „Fișe în pregătire” | `lotCard`, `index.html:1090–1106` | Butoanele modurilor (stăpânite/total) apar doar în lectura lotului (`nou.html:1082`). Lipsesc barele și eticheta |
| 8 | „Reveniri (N)”, de pornit oricând de pe Start | `index.html:1527`, `1532`, `1147` | Doar din rezumatul de la sfârșitul unei runde de grile (`nou.html:2028`, `2032`) |
| 9 | Cifrele grilelor bibliografiei: câte sunt, câte au fost verificate de celălalt model, câte sunt nesigure, verificate o dată, confirmate la revenire | `renderRegistruStart`, `index.html:1526–1531` | Rândul de pe Start numără cerințe, nu grile (`cuprinsHTML`, `nou.html:1272–1279`) |
| 10 | Ce cuprinde bibliografia aleasă: „N cerințe și M intrări din dicționar; testul, Dicționarul și progresul se limitează la ea” | `index.html:1525` | Nimic |
| 11 | Cerul dicționarului (câte o stea pe element, aurie când e stăpânit; clic pe stea deschide intrarea), cu legenda (stăpânite, în lucru, noi, fără fișă) și rândul „N elemente din M materii și K date de examen” | `drawSky`, `index.html:995–1039`; legenda la `1111–1116` | Nimic. §5.1 interzice harta pe Start, deci cerul nu se mută acolo fără o hotărâre a lui Andrei. Cifrele legendei n-au un loc în specificație |
| 12 | Tasta „/” duce în căutarea din Dicționar | `index.html:1348` | Lipsește, deși Dicționarul scrie încă „Tasta / duce în căutare” (`nou.html:1722`) |

Câteva diferențe nu sunt lipsuri: Tyto nou le-a înlocuit, cum cere specificația.
- **Bara colorată de progres a modului din test** (`index.html:733–735`) a devenit segmentele rundei, cu aceleași cifre în text (§5.2).
- **Butoanele „← Înapoi” cu nume** (`index.html:986–993`) au devenit calea din bara de sus, plus Esc și ⌘[ (§4).
- **Fișa laterală întreagă** (`index.html:1337–1343`) a devenit fișa cu „Pe scurt” și „Mai mult” (§5.4).
- **Justificările mereu deschise** (`index.html:1471`) se desfac acum la cerere, iar cele greșite se desfac singure (commitul `87a6c9a`).
- **Butonul „Grile” din harta de acoperire** e înlocuit de fila Teste.

## 3. Lucrări propuse

Am pus întâi paritatea cu Tyto vechi (grupa A), cum a hotărât Andrei. Urmează etapele în ordinea din §8 (grupa B). Fiecare lucrare încape într-o sarcină. Cele marcate „da” la aspect nu se fac fără Andrei.

| # | Lucrarea | Criteriul de acceptare | Alegere de aspect a lui Andrei | Fișiere |
|---|---|---|---|---|
| A1 | **Loturile** (tabelul 2, rândurile 1–7):<br>• punerea în lucru, cel mult două<br>• pauza, și din lectura lotului<br>• închiderea, cu confirmare<br>• redeschiderea<br>• loturile în așteptare și cele închise<br>• rândul „N din 2 în lucru”<br>• gruparea pe carte<br>• cardul cu progresul pe moduri | Comportamentul lui Tyto vechi: cele șase verificări din `test_loturi.cjs` trec și pe `nou.html`, iar `test_paritate.cjs` rămâne 3/3 | **Da**: unde stau loturile și cum arată cardul. Start e exclus de §5.1; Tyto nou le-a pus deja în Bibliotecă | `nou.html`, `test_loturi.cjs` (ca să primească interfața ca argument, ca `test_paritate.cjs`), `test_nou.cjs`, `AGENTS.md` din Tyto-nou (rândul „pauza și alegerea loturilor rămân deocamdată în Tyto”) |
| A2 | **Reveniri și cifrele grilelor** (tabelul 2, rândurile 8–10):<br>• „Reveniri (N)”, de pornit fără să termini o rundă<br>• cifrele grilelor<br>• ce cuprinde bibliografia | Comportamentul lui Tyto vechi:<br>• „Reveniri” pune în rundă doar grilele de revenit (`deRevenit`);<br>• cifrele sunt aceleași cu ale lui `index.html` pe aceeași bază de probă.<br>Probe noi în `test_nou.cjs` | **Da**: unde stau. Start are voie doar la butonul principal, trei variante și un rând | `nou.html`, `test_nou.cjs` |
| A3 | **Mărunte:**<br>• tasta „/” în Dicționar (tabelul 2, rândul 12)<br>• o probă pentru rândul „ultima sesiune” (tabelul 1, rândul 15)<br>• o probă pentru Enter din ⌘K pe o secțiune sau o cerință (rândul 6)<br>• repararea probei instabile din `test_nou.cjs`: grila corectată la rândul 559 iese din `EXPL` | „/” se comportă ca la `index.html:1348`; `test_nou.cjs` trece de cinci ori la rând | Nu | `nou.html`, `test_nou.cjs` |
| B1 | **§5.2, etapa 2:** „Vezi pagina” și la Piese, Definiții, Cifre, Nume și Liste, pentru elementele și datele care au pagina în câmpul `sursa` (tabelul 1, rândul 21) | Criteriul etapei 2 („panoul sursei cu pagina reală”) și acceptarea etapei 2, repetată pe o întrebare de Lexic | Nu e o alegere de aspect, dar cere ca Andrei să confirme că vrea pagina și la Lexic: Tyto vechi n-o are acolo. Potrivirea textului `sursa` cu o carte din registru se face ca în `sursaInProfil` | `nou.html`, `test_nou.cjs` |
| B2 | **§5.3 și §4, etapa 3:** Lista pe niveluri:<br>• un arbore care se deschide pe niveluri (bibliografie → capitol → zonă → secțiune → cerință)<br>• fiecare rând cu starea reală și „Testează aici”<br>• calea din bara de sus cu nivelurile (rândurile 2, 27, 28) | §8.3: „Testează aici” pe o secțiune pune în rundă doar itemii ei (proba rămâne). Probe noi:<br>• calea arată nivelurile;<br>• stările din listă sunt cele din `cognito.db` (`stari`, `citiri`, `cerinte_ranguri`) | Nu: structura e fixată de §5.3, iar aspectul urmează `Aplicatia/prototip/atlas.html` | `nou.html`, `test_nou.cjs` |
| B3 | **§5.3:** panoul din dreapta al elementului ales (rândul 36):<br>• textul cerinței, pagina, termenii legați, grilele pe ranguri, starea<br>• „Testează aici”, și pe o singură cerință<br>• „Vezi pagina” | §8.3, latura Listei: cerința aleasă deschide panoul; „Testează aici” pe o cerință pune în rundă doar grilele ei | Nu, dacă panoul urmează `atlas.html` | `nou.html`, `test_nou.cjs`, `runde.js` (o întindere „cerință” în `grileDin`) și `test_paritate.cjs`. `runde.js` e comun cu `main`, deci schimbarea trece pe ambele ramuri |
| B4 | **§5.3:** Atlasul la nivelul capitolului (rândurile 26, 30, 51):<br>• comutatorul Listă/Atlas<br>• zonele ca 4–5 regiuni, cu nume și schiță<br>• stările reale | §8.3: aceeași cerință aleasă în Listă și în Atlas deschide același panou | **Da**: desenul regiunilor și al schițelor | `nou.html` (sau un modul nou pentru Atlas), `test_nou.cjs` |
| B5 | **§5.3:** Atlasul în interiorul zonei (rândurile 31–34):<br>• apropierea lină (~0,8 s), care respectă „Reduce motion”<br>• secțiunile și cerințele ca stele, în trei stări<br>• etichetele vizibile la apropiere<br>• calea de înapoi<br>• examenul ca destinație, cu drumul parcurs | §5.3 și §9:<br>• nicio informație doar la trecerea mouse-ului (fiecare stea are eticheta în pagină fără hover);<br>• stările vin din `cognito.db` | **Da** | Ca la B4 |
| B6 | **§5.3:** gesturile (rândurile 35, 53):<br>• două degete mută harta, ciupitul face zoom, dublu clic apropie, clicul doar alege<br>• busola readuce vederea întregului nivel<br>• rândul cu gesturile la prima deschidere | §8.3: verificarea fizică a lui Andrei, plus probe jsdom pentru evenimente și busolă | Nu, dar cere proba lui Andrei pe trackpad | Ca la B4, plus `test_electron_nou.cjs` |
| B7 | **§5.4, etapa 4:** Dicționarul într-o coloană (rândurile 37, 38, 43):<br>• căutarea sus și lista dedesubt<br>• intrarea se deschide pe loc, cu termenul și glosa<br>• „Mai mult” cu aceeași fișă ca peste test (`restulFisei`)<br>• rămân căutarea, literele și „Testează” din Tyto vechi | §5.4. Verificările Dicționarului din `test_tyto.cjs` (căutarea „Ic” și „-ploid”, legăturile L, Lr, R, Ic, Im, „benzile R”) trec și pe `nou.html` | **Da**, dar numai pentru locul barei de litere și al panoului „Testează”, pe care §5.4 nu le pomenește | `nou.html`, `test_nou.cjs` (probele din `test_tyto.cjs` mutate pe `nou.html`) |
| B8 | **§5.4:** „Mai mult” complet (rândurile 40–42):<br>• sursa, cu „Vezi pagina”<br>• „Apare în” cu cerințele (`cerinte.element`) și cu termenii, fiecare cu „Testează pe acestea”<br>• vecinii de sens | §5.4 | Nu e o alegere de aspect, dar trebuie lămurit ce sunt „vecinii de sens”: registrul n-are un astfel de câmp, iar azi „Înrudite” înseamnă aceeași categorie și clasă. Depinde de B1 (pagina din `sursa`) și de B3 (întinderea „cerință”) | `nou.html`, `runde.js` (o întindere pe o listă de termeni, pentru Lexic), `test_paritate.cjs`, `test_nou.cjs` |
| B9 | **§5.5, etapa 5:** Bibliotecă (rândurile 44–47):<br>• cărțile bibliografiei active<br>• starea fiecăreia: importată (cu capitolele), de importat, fără text<br>• progresul pe cerințe al fiecărei cărți<br>• „Adaugă material”, care copiază cererea și arată unde se lipește | §5.5. Probe noi:<br>• doar cărțile profilului;<br>• starea din `surse.are_text`;<br>• cererea ajunge în clipboard | Puțin: ce înseamnă „de importat” (un PDF din `Biblioteca/` care nu e în registru?) se hotărăște înainte | `nou.html`, `fisiere.js` (`citesteRegistru` dă și `are_text`; o funcție nouă, doar de citire, cu PDF-urile din `Biblioteca/`), `preload.js`, `test_nou.cjs`, `test_electron_nou.cjs` (lista funcțiilor din `tytoFisiere`) |
| B10 | **§5.6:** Semnalări, ecranul final (rândul 48): lista cu contextul și starea, fără textul provizoriu | §5.6. Probă nouă:<br>• o semnalare scrisă cu ⌘⇧N apare în listă, cu contextul ei;<br>• o linie `rezolvata` cu versiune, scrisă de test în locul lui Octopus, apare „rezolvată în X” și nu mai e numărată în bara laterală | Nu | `nou.html`, `test_nou.cjs` |

## Ce rămâne de lămurit, fără cod

- Ce pornește varianta „Toată bibliografia” de pe Start: bibliografia activă, cum face codul acum, sau toate sursele? (rândul 14)
- Etapele 4 și 5 n-au criterii de acceptare scrise în `INTERFATA.md` §8. Octopus ar trebui să le scrie înainte de B7–B10.
- Ce înseamnă „vecinii de sens” (B8) și „de importat” (B9).
