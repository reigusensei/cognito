# Planul Cognito · 12 decembrie 2026, 03:30

**Regula (Andrei, 11.12):** trei fire în paralel, sistemul AI primul. În fiecare fir, pașii vin unul după altul. Un fir are un singur agent odată. În date scrie un singur agent odată. Fără date de calendar.

**Ordinea o schimbă doar Andrei.** O idee nouă nu schimbă pasul în lucru: intră la firul ei sau la „După cele trei fire”. Orice schimbare de ordine se notează la „Schimbări de ordine”, cu data și motivul.

Starea agenților și a cozii: `Stare.md`. Sarcinile: `Coada/` (pornesc singure) și `Coada/ciorne/` (așteaptă).

**Octopus, la pornire:** citește `Protocoale/Octopus_instructiuni.md` (instrucțiunile primite de la proiectul claude.ai pot fi textul vechi), apoi `Stare.md` și fișierul ăsta. Lui Andrei îi scrie fără numere de sarcini fără nume: unde suntem, ce s-a făcut, ce face el, ce se așteaptă de la el.

## Firul 1 · Sistemul AI (primul)
**Se închide când:** Andrei scrie o cerere o singură dată; sarcina pornește fără terminal; el vede cine lucrează și câtă cotă are fiecare agent; primește rezultatul în două rânduri pe înțelesul lui. Probat pe trei sarcini reale diferite (una de cod, un capitol, o verificare), fără intervenția lui. După închidere, cod nou de coordonare se scrie doar dacă se strică ceva.

| Pas | Ce | Cine | Starea |
|---|---|---|---|
| 1 | Coada pornește și sarcinile de cod | Claude Code | făcut (sarcina 43); confirmat de sarcina 39, pornită și terminată din coadă |
| 2 | Lucru în paralel: un agent lucrează la o singură sarcină odată, agenți diferiți lucrează deodată, scrierile în date una câte una | Claude Code | făcut (sarcina 44) |
| 3 | Fără terminal (făcut, cu sarcinile 46, 46b, 47b și 54): dirijorul instalează aplicația, veghea ia singură codul nou, copiile de lucru se curăță; două rânduri „Pentru Andrei” la fiecare lucrare | Claude Code | făcut (sarcina 46); proba reală a instalării și pazele cerute de al doilea cititor: sarcina 46b, în lucru. De adăugat: după instalare, dirijorul verifică și că aplicația pornește până la Start |
| 4 | Tot ce ține de AI și e făcut de comunitate: afișare, control, consum, alegerea modelului, legături externe. Pentru fiecare, o citire, o probă mică și decizia „păstrăm / nu”. Candidați: CodexBar; Claude Token Optimizer („CTO”), Token Optimizer, RTK; better-model, claude-router, AutoMode; skill Cognito comun, MCP Cognito, Promptfoo, MCP PubMed | Gemini citește (sarcina 48), Andrei instalează ce alege, agenții probează | citirea făcută (sarcina 48, raportul e în `Jurnal.md`). Verdictul lui Gemini: de probat CodexBar (instalat de Andrei pe 11.12; panoul de control îi citește cotele) și RTK (`rtk-oss`); `ccusage` e deja folosit de dirijor; nu: Claude Token Optimizer, Token Optimizer, better-model, AutoMode; mai târziu: Promptfoo, PubMed MCP, claude-router, context-mode. Andrei alege ce instalează; RTK se probează după măsurătoarea de bază din sarcina 49. MCP Cognito se scrie după panoul de control |
| 5 | Panoul de control: `http://127.0.0.1:8747/`. Andrei vede agenții (ce fac acum, cota în procente, din CodexBar), coada și rezultatele pe scurt, și pornește, oprește sau reia o sarcină; notificare când îl așteaptă ceva | Claude Code | făcut (sarcina 47); făcut și probat de Andrei pe 11.12; aspectul nou (întunecat, cyan, litere de terminal), cerut de el, e aplicat (sarcina 52) |
| 6 | Al doilea cititor: alt furnizor citește planul și sarcinile scrise de Octopus; părerea ajunge la Andrei în cuvinte simple | Gemini acum, GPT de marți | prima citire făcută (sarcina 43b); se repetă la fiecare plan sau sarcină mare |
| 7 | Consumul: modelul ales pe sarcină (`Model:`, făcut în 46b); ce se încarcă la pornirea unei sarcini și producția la `Efort: medium`, sarcina 49: pornirea unei sesiuni Claude din coadă a scăzut de la circa 30,7 k la circa 13 k tokeni (estimat; se confirmă la următoarea sarcină); producția la `Efort: medium` nu s-a putut rula din sandbox și se măsoară la următorul capitol real, cerut direct cu `Efort: medium`; consumul unei sesiuni Corvus: citit de Gemini (sarcina 50): pornirea ar scădea de la 38 KB la circa 21 KB dacă salvarea, harta materiei, auditul și regulile echipei s-ar citi doar la nevoie | Claude Code, Gemini | 49 în coadă; împărțirea protocoalelor: aprobată de Andrei pe 11.12; ciornele le scrie Gemini (sarcina 53), le verifică și le aplică Octopus |

**Ce mai trebuie ca firul 1 să se închidă (12.12, 00:55):** reparațiile din revizia lui Gemini asupra codului de coordonare (12 defecte, 5 grave: sarcinile 67–70, apoi verificarea lor de către Gemini, sarcina 71). Până trec, nu pornește nicio lucrare mare care scrie în date. Făcute: MCP Cognito merge din Claude Code, din Claude Desktop și din chatul Octopus (puntea, sarcina 60; probat de Andrei și de Octopus pe 12.12, 00:02); RTK se măsoară (sarcina 62; prima lucrare: 45 de comenzi, 17,6 k tokeni la intrare, 9,9 k scutiți); serverul MCP întărit după revizia GPT și commitul pentru Codex făcut de dirijor (sarcina 66); cele cinci reparații din proba uscată a protocoalelor, aplicate (Nucleu v1.31, Corvus v3.14, Apis v1.35, Tyto v1.34). Făcute și: comparațiile pe capitolele XI, X, XII și VI (sarcinile 72–75) și Ghidul, partea de sistem (Gemini, sarcina 76).

**Mutarea folderului Medicina din Desktop (nu mai e necesară pentru MCP: puntea merge; rămâne doar dacă altă unealtă se lovește de același zid):** e reparația cauzei (macOS nu lasă procesele pornite de Claude Desktop să citească din Desktop). Măsurat pe 11.12: în cod sunt 17 fișiere care numesc drumul, aproape toate ca valoare implicită sau exemplu; dirijorul își găsește singur folderul. Costul e în afara folderului: coada oprită, legătura Git dintre `Aplicatia` și `Tyto-nou`, folderul ținut minte de Tyto și Tyto nou, folderele legate în Claude (și în chatul Octopus), legăturile MCP, încrederea celor trei agenți în folderul nou. Dacă puntea merge, mutarea nu mai e necesară pentru MCP; dacă nu merge, mutarea e pasul următor, cu un script rulat o dată de Andrei.

**Comparația verificatorilor pe capitolele XI, X, XII și VI (sarcinile 72–75, 110 grile, 12.12):** chei care coincid cu referința și tokeni în total: Gemini la efort mediu 110/110, 451 k; Gemini la efort mare 110/110, 475 k; Claude la efort mic 107/110, 258 k; Claude la efort mediu 110/110, 259 k; Claude Sonnet la efort mediu 110/110, 261 k; Claude Haiku la efort mediu 110/110, 289 k. Efortul mic pierde chei (două în capitolul XI, una în VI); efortul mare nu aduce nimic peste cel mediu; Sonnet și Haiku n-au pierdut nicio cheie. De ținut minte: referința a fost verificată de Claude Opus, iar grilele produse de Gemini, deci ambele familii pot fi avantajate; GPT n-a intrat. Propunere pentru Andrei, la reluarea producției: etapa oarbă la efort mediu, cu Claude Sonnet ca verificator al grilelor produse de Gemini. Tabelele: `Lucru/comparatii/`.

**Comparația verificatorilor, rezultatul (sarcina 59, capitolul XIII, 14 grile):** toate cele trei configurații au nimerit 14 din 14; tokeni: Claude la efort mediu 34,5 k (12 s), GPT la efort mare 42 k (13 s), Gemini la efort mare 73,3 k (1 min 18 s). Pe acest capitol diferă doar costul. Propunere pentru Andrei, la reluarea producției: etapa oarbă a verificării la efort mediu, cu un verificator de la alt furnizor decât producătorul. Tabelul: `Lucru/comparatii/59-comparatie-c13.md`.

**Unde stă închiderea firului 1 (11.12, 23:45), față de condițiile de mai sus:** o sarcină de cod a mers de la fișier până pe `main` fără intervenție (commitul făcut de dirijor, sarcina 58); o verificare a pornit dintr-un clic și a dat rezultatul în două rânduri (comparația, sarcina 59); capitolul rămâne de probat la reluarea materialului. Intervențiile din Terminal de azi și starea lor: commitul aplicației (închis, sarcina 58); aducerea pe `main` a unei sarcini care atinge `Sistem/` (închis prin regula antetului); legarea MCP la Claude Desktop (în lucru, sarcina 60); cifrele RTK (în lucru, sarcina 62). Revizii de la alt furnizor, în lucru: protocoalele împărțite (63), codul de coordonare (64), serverul MCP (65, GPT).

**Făcut pe 11.12, seara:** împărțirea protocoalelor în „pornire” și „la nevoie” (Nucleu v1.30, Corvus v3.13, Apis v1.34, Tyto v1.33, șase fișiere la nevoie; pornirea unei sesiuni Corvus: 40,1 KB → 26,9 KB). Pachetul de pornire e același pentru cei trei asistenți: `AGENTS.md`, Nucleul și protocolul cerut. Instrucțiunile Octopus sunt la zi (secțiunea „Planul și răspunsurile”).

**Coada de noapte, 12.12 (Andrei, 01:30: „facem o coadă faină”, ca să nu stea cota):** întâi reparațiile de sistem (67–70) și reviziile lui Gemini (77–79, 71). Apoi refacerea explicațiilor, din firul 3, pe capitolele deja verificate din Pașcanu, după `Echipa/Import/EXPLICATII.md`: Claude rescrie, Gemini verifică fiecare explicație cu cele șase întrebări ale sondajului, Claude îndreaptă ce pică și importă. Pilotul: capitolele 3 și 9 (sarcinile 80–83). Celelalte capitole (84–113) pornesc doar dacă pilotul trece pragul din sarcina 82 (cel puțin 80% trec din prima verificare, cel mult două greșeli de fapt). Importurile au o pază: nu scriu în date dacă Gemini spune, în verificarea reparațiilor (71) sau în revizia scripturilor de date (78), că nu e sigur; atunci explicațiile rămân în fișiere, iar importul așteaptă la „De decis”. Explicațiile vechi rămân în baza de date (tabelul `modificari`) și în `Sistem/.copii/`; fișierele din `Lucru/explicatii/` intră în Git din 12.12. La coada cozii, ca să nu stea Claude Code dacă explicațiile se opresc la prag: inventarul lui Tyto nou față de specificație și de Tyto vechi (sarcina 114, doar citire și o listă); din el, Octopus scrie lucrările etapelor din `INTERFATA.md` care nu cer o alegere de aspect.

**Decizii 12.12, 02:30 (Andrei):** explicațiile nu pornesc până la reparații — pilotul 80 așteaptă 119 (verificarea reparațiilor), iar 116 nu mai așteaptă 81. Cartea (115) nu intră până se închide firul 1: fișierul e în `Coada/ciorne/`, dar jobul din pueue rămâne; Andrei îl închide (`inchide 115`). Verificatorul de producție și împărțirea cotei între modele le facem cum propune Octopus (verificări pe GPT și Claude până pe 15.12, Claude medium ca verificator) și le analizăm la final. Puntea MCP (118) și testul care caută în coada reală: aprobate.

**Coada de noapte, starea la 03:18:** făcute 67–70, 114 (inventarul Tyto nou, `Lucru/tyto-nou-inventar.md`), 116–118. Gemini (71): 9 din 12 reparate, 3 pe jumătate, 4 defecte noi; spune că lucrările mari care scriu în date pot porni. Defectele noi 1–4 → sarcina 120, de care depinde acum importul pilotului (83). Rulează 119 (Gemini verifică 116–118). 115 a picat fără fișier, cum era de așteptat: rămâne în ciorne, nu cere nimic. Din inventar, Octopus a scris trei ciorne fără alegere de aspect: 121 (mărunte, A3), 122 (Lista pe niveluri, B2), 123 (Semnalări, B10); intră după firul 1, cu acordul lui Andrei.

**Coada de noapte, starea la 04:05:** 119 (Gemini): toate cele 12 defecte ale scripturilor de date reparate, 8 din 9 la punte (rămâne panoul cu cheie, decizia lui Andrei); e sigur să scrie în date. Defectele noi: `.copii/` ignorat acum oriunde (Octopus, `.gitignore`), restul în sarcina 144 (după 130). 120 făcută. **Pilotul explicațiilor e sub prag:** 54 din 72 trec (75%, pragul 80%), 0 greșeli de fapt; pică mai ales la termenii neexplicați (Q4, 13) și la capcane incomplete (Q6, 12); din 6 explicații c9 lăsate nerescrise, 5 au picat. Capitolele 84–113 nu pornesc; hotărăște Andrei (propunerea Octopus: se îndreaptă cele 18 în 83, apoi pragul se ia din nou pe alte două capitole, cu regula din `EXPLICATII.md` întărită la Q4 și Q6 și fără explicații lăsate nerescrise). Importul pilotului (83) așteaptă tot 81 și 120.

**Octopus în Terminal (Andrei, 12.12, 02:40):** Octopus trece din chatul claude.ai în Claude Code, pe Mac, după ce se golește coada de noapte. Pornirea, din `Cognito/`: `claude --model opusplan "Ești Octopus. Citește Protocoale/Octopus_instructiuni.md, apoi AGENTS.md felul 3."` (Opus pentru plan, Sonnet pentru execuție). `CLAUDE.md` trimite la `AGENTS.md`. Doi subagenți în `.claude/agents/`, folosiți doar de Octopus: `analist` (Fable, analize grele, context gol) și `cititor` (Sonnet, rapoartele și starea cozii). Andrei nu alege modele. Creditele API ale abonamentului (de legat de Andrei în Console): lucrătorul opțional `claude-api` pentru verificări, cu întoarcere la Claude obișnuit când nu e cheie sau credit — sarcină de cod după ce Andrei leagă organizația.

**Decizii 12.12, 03:14 (Andrei: „repară tot ce ai găsit”), după analiza Octopus a sistemului:** (1) banca de date lega ~100 de date din Pașcanu V–XIII de module cu alt subiect (screeningul prenatal sub „Analiza la microscop”, tratamentul și anomaliile structurale sub „Bolile genetice”), pentru că harta materiei n-avea modulele lor: Octopus a adăugat ramurile 10–18 (modulele 51–78) în `Materii/Genetica medicala/Harta materiei.md`; remaparea: propunere (sarcina 128, Claude), verificare (129, Gemini), aplicare (130, după verificarea reparațiilor); regula nouă e în Tyto v1.35 §7 și în `Sistem_echipa.md`. (2) Dirijorul: amânarea lasă joburi Pueue vechi în coadă înaintea celor noi (două surse de adevăr pentru dependențe), `-u`/`flush` la promovare, „Lucrează la…” fals, copiile de lucru rămase (sarcina 131); apoi afișarea: încercările lui Andrei în `Stare.md` și panou, orele greșite din jurnal îndreptate la publicare, sarcinile închise fără „?”, jurnalele mari din `stare/` tăiate după 7 zile (sarcina 132). (3) Registrul: tipurile cerințelor pe listă închisă (migrarea 6), `decalaj_pdf` la toate secțiunile Pașcanu, textul capitolelor V–XIII în `texte` (sarcina 133). (4) Pragul pilotului de explicații (sarcina 82) are și un prag de consum: dacă estimarea pentru cele zece grupuri de capitole depășește cota rămasă a lui Claude, capitolele așteaptă la „De decis”. (5) Protocoale: Nucleu v1.32, Tyto v1.35, `Salvare_harta.md`, `Sistem_echipa.md`, `Octopus_instructiuni.md`, Ghidul (.md; PDF-ul rămâne la refacere), `.gitignore` (explicațiile din `Lucru/explicatii/` intră în Git). Al doilea cititor al celor șase sarcini: Gemini (sarcina 127); 128, 131 și 133 pornesc după el. Rămase pentru Andrei: instrucțiunile proiectului Octopus din claude.ai sunt versiunea veche — se înlocuiesc cu textul din `Protocoale/Octopus_instructiuni.md` (și descrierea proiectului, care spune încă „protocolul Prometheus”); `Aplicatia/` are schimbări necomise (`AGENTS.md`, `INTERFATA.md`, `prototip/`) de hotărât ce intră în Git. În rezervă, cu decizie separată: id-urile grilelor în două formate (`pascanu2005:c1:g001` la I–IV, `pascanu2005-c11-g20` la V–XIII; normalizarea atinge `lexic.json`, încercările și explicațiile, deci e o migrare cu tabel de corespondență); rotirea lunară a `Jurnal.md` (324 KB, citit la fiecare sesiune), care cere o regulă în capul lui.

**Decizii 12.12, 03:34 (Andrei), cele două puncte din rezervă de la 03:14:** (1) Id-urile grilelor se aduc la o singură formă, după reparații și după pilotul explicațiilor (80–83), înainte de capitole noi. Înainte de migrare, o citire numără unde apar id-urile (baza de date, `Lucru/explicatii/`, `lexic.json`, încercările; în `lexic.json` și în `incercari.jsonl` nu s-a găsit niciun id de grilă, la 12.12). Migrarea are tabel de corespondență și trece prin scripturile din `Sistem/`. (2) Rotirea jurnalului: în `Jurnal.md` rămân intrările din ultimele 7 zile; cele mai vechi se mută, săptămânal, într-o arhivă lunară (`Echipa/Jurnal_arhiva/AAAA-LL.md`), fără să se șteargă nimic; regula se scrie în capul jurnalului. De preferat făcută de dirijor (veghea), nu de mână. **Cerința lui Andrei: la trecerea duminică–luni nu se pierde nimic.** Deci: o intrare se mută după ora din titlu (mai veche de 7 zile), nu după săptămâna din calendar; intrările fără oră citibilă rămân în jurnal; întâi se scrie și se verifică arhiva, abia apoi se scoate din jurnal (dacă se oprește la mijloc, o intrare poate apărea în ambele, dar niciodată în niciunul); rotirea ține lacătul jurnalului, ca un agent care scrie chiar atunci să nu-și piardă intrarea; la final, numărul de intrări din jurnal plus arhive e același ca înainte, altfel nu se publică nimic; rotirea repetată nu dublează nimic. Testul ei: pe o copie, cu intrări de duminică 23:59 și luni 00:00 și un agent care scrie în timpul rotirii. Sarcinile le scrie Octopus.

**12.12, 03:50 (Andrei):** sarcina 128 scoasă în `Coada/ciorne/` până dimineață: Gemini (127) a găsit tabelul pagină → modul greșit (modulul 67 `132–127`, modulul 68 `129–132` peste cap. XI, paginile 145–148 lipsă la modulul 73). Octopus îl îndreaptă și o repune; 129, 130 și 133 așteaptă după ea.

**12.12, 03:55 (Andrei: „modelul local stă liber”):** Ollama pornit ca serviciu (`brew services`, pornește și la login), modelul `apis-local-v2` creat din `Sistem/local/apis-local.Modelfile`. Sarcinile 134–138 (`Tip: apis-local`, tot Pașcanu, pp. 7–165, pe grupuri de capitole) rulează în grupul lui, în paralel cu restul cozii; nu scriu în date, rezultatul e `candidati.json` în `Coada/stare/`. Proba pe p. 120: 39 s pe pagină, 14 candidați, 13 fără potrivire în registru. Ce intră în Apis hotărăște Octopus, după verificare. La 04:05, Andrei: „dă-i de muncă până îi zic stop” → după Pașcanu, sarcinile 139–143: aceeași extragere pe Bănescu 2015, pp. 5–250 (cam 3 ore). Tot atunci, întrebarea lui: trimiterile la carte după autori („Pascanu 2005, p. 34”) sunt greu de citit; hotărât de Andrei (04:10): doar afișarea — aplicația arată titlul cărții din `surse.titlu` (de ex. „Aplicații practice în genetica umană, p. 34”), datele rămân neschimbate. Sarcina mică (Claude Code, în aplicație) o scrie Octopus.

**Cartea de curs de Genetică (Andrei, 12.12, 01:40: „și dacă punem în coadă și cartea de curs?”):** Bănescu 2015 intră în producție; regula „nimic în afară de Pașcanu până se organizează Biblioteca” rămâne pentru celelalte materii. Textul pe pagini e în `Texte/Banescu 2015/` (scos de Octopus din stratul OCR al PDF-ului; pagina PDF = pagina tipărită + 6). Sarcina 115 pune cartea în registru (sursa, cuprinsul, textul) și lasă ciornele primului capitol. Producătorul e Claude, nu Gemini ca la Pașcanu: cota lui Gemini merge la verificări, iar a lui Claude e cea de consumat; verificarea oarbă rămâne la alt furnizor. Primul capitol e și proba „un capitol real, fără intervenție” din condițiile firului 1. Celelalte capitole pornesc după ce se vede primul.

## Firul 2 · Aplicația
**Se închide când:** Tyto nou e singura aplicație și Andrei face 20 de grile la rând fără nicio semnalare nouă despre citit.

| Pas | Ce | Cine | Starea |
|---|---|---|---|
| 1 | Explicațiile („de ce” și „capcana”) pe ecranul de verdict | Claude Code | făcut (sarcina 39); văzut de Andrei în aplicație pe 11.12, 20:21 |
| 2 | Lizibilitatea: modul focus, caseta de dicționar într-o coloană, două variante de Start, „Se încarcă…” la pornire, butonul „Discută grila” | Claude Code | făcut (sarcina 42), instalat în Tyto nou. Start: Andrei a văzut variantele pe 11.12; B e mai bună decât A, dar nu-i place nici ea. Rămâne deschis; nu se lucrează până nu se închide firul 1 |
| 3 | Proba lui Andrei: 20 de grile; cele 10 semnalări din `Sistem/semnalari.jsonl` le închide el | Andrei | după pașii 1–2 |
| 4 | Tyto nou ajunge la tot ce face Tyto vechi (revizia GPT, de marți); apoi Atlasul, Dicționarul, Biblioteca, Semnalările. Tyto vechi se retrage | Claude Code, GPT | după pasul 3 |
| 5 | Direcția vizuală: interfață de program, minimalistă, cu influență de planșă tehnică și atlas de constelații; pe hărți, două degete și ciupire | Claude Code, cu variante din care alege Andrei | după pasul 4 |

## Firul 3 · Studiul și conținutul
**Se închide, pentru luna asta, când:** fiecare examen din semestru are în sistem bibliografia lui prioritară, în formatul potrivit materiei, iar Andrei studiază în aplicație fără tokeni.

| Pas | Ce | Cine | Starea |
|---|---|---|---|
| 1 | Corecturile `c11-g12` și `c11-g20` și importul celor 456 de explicații | coada | făcut: 456 de grile verificate, 0 nesigure |
| 2 | Andrei organizează `Biblioteca/` și spune care examen e primul. Până atunci, nimic în afară de Pașcanu nu intră în producție | Andrei | oricând |
| 3 | Corvus pe Genetică: modulul 34 de reluat, apoi 36–50 și ramurile noi 10–18 (modulele 51–78, din Pașcanu V–XIII, adăugate de Octopus pe 12.12). Nu așteaptă firul 1: ultima sesiune salvată e din 4.12, iar din 456 de grile verificate Andrei a răspuns la 19 (12.12). La reluare, Corvus va găsi în `harta.py stare` nepotriviri venite din producția cozii (modulele 26, 28b, 33b, 35 cu casetă și în bancă; 34, 39, 41–50 în bancă fără PROGRES): sunt datele produse în coadă, nu module predate; le confirmă cu Andrei și merge mai departe | Andrei, cu GPT sau cu Claude (de decis) | oricând |
| 4 | Fabrica pe alte formate, măsurată: un LP cu imagini și o prezentare. Aici se probează Docling, Marker și OCRmyPDF | Gemini produce, alt furnizor verifică | după pasul 2 |
| 5 | Materiile, în ordinea examenelor, fiecare în formatul ei (grile, liste, planșe, stații) | coada | după pasul 4 |
| 6 | Sondaj de alt furnizor pe 20 de explicații | Gemini | făcut (sarcina 51): 20 din 20 sunt corecte față de carte; doar 5 din 20 explică mecanismul și termenul de care depinde răspunsul. Refacerea explicațiilor după acest standard: amânată de Andrei până se închide firul 1 |

## După cele trei fire
Nu pornesc înainte. Ordinea e o propunere: o planșă interactivă și o stație OSPE, ca pilot; rangurile B–A și cazurile clinice; statisticile și harta de acoperire cu punct de control pe examen; literatura de referință (Robbins, Fausto); treapta în care Andrei scrie sensul rădăcinii; încrederea în răspuns („sigur / ghicesc”); măsurarea progresului în timp; Tyto pe tabletă; ediția nouă pentru testeri; Ghidul la zi.

## Cine ce face
| Agent | Rol | Acum |
|---|---|---|
| Octopus (chat) | planul, fișierele de sarcină, arbitrajul pe scan, protocoalele | firul 1, pasul 4 |
| Claude Code | codul (dirijor, registru, aplicație) | reparațiile din revizia lui Gemini (67–70), apoi explicațiile: scrierea, îndreptarea și importul (80–113) |
| Gemini (agy) | producția capitolelor, verificarea oarbă, al doilea cititor, citirea uneltelor | reviziile 77–79, verificarea reparațiilor (71), apoi verificarea explicațiilor (81 și următoarele) |
| GPT (Codex) | a treia verificare, revizia codului, Corvus | liber; cota săptămânală 6%, revine marți 15.12 |
| Modelul local | extracția Apis | liber |

## Ce așteaptă Andrei
- Când pagina de stare cere „Închide Tyto și Tyto nou”: le închide, iar instalarea pornește singură (proba din sarcina 46b).
- Unde face Corvus: cu GPT (de marți) sau cu Claude.
- Care examen e primul.
- Două grile care urmează cartea, deși literatura spune altceva: `c10-g8` varianta B și `c12-g3`.
- GPT Pro: se cumpără când apare una dintre condițiile de mai jos.
- Panoul cu cheie (sarcina 118, punctul 1): contează doar dacă Mac-ul are și alt cont. Propunerea lui Octopus: nu, cât Mac-ul are un singur cont.
- Din inventarul lui Tyto nou (114), pentru mai târziu: pagina sursei și la Lexic (B1); ce pornește „Toată bibliografia”; ce sunt „vecinii de sens” (B8) și „de importat” (B9).

## Mărunte de sistem, pentru următoarea sarcină de cod
- Aplicația leagă termenul de prima parte găsită; scripturile, după sarcina 117, de partea din materia lui („nondisjuncție” → `p:dis-` din Genetică medicală). De aliniat în aplicație (firul 2).
- Cele două probe ale punții sărite în sandbox (`test_cap_la_cap`, socketul străin): o rulare pe Mac, `python3 Echipa/test_punte_mcp.py`.
- `.git/logs/HEAD` are o a doua legătură fizică în afara `Medicina` (văzută de 116–118; de aceea worktree-ul e refuzat). De aflat unde.
- `importa.scrie_atomic` și `apis.scrie_atomic`: două copii ale aceluiași mecanism; aplicația scrie `lexic.json` fără `fsync`.
- Proba `test_ciorna_capitolului_xiii_se_citeste`, legată de coada reală: intră în sarcina 62.
- După instalare, dirijorul verifică dacă aplicația pornește.

## Protocoale, la zi
- 12.12, 03:30: Nucleu v1.32, Tyto v1.35, `Salvare_harta.md`, `Sistem_echipa.md`, `Octopus_instructiuni.md` și Ghidul (.md), după analiza Octopus (vezi „Decizii 12.12, 03:14”). Instrucțiunile și descrierea proiectului din claude.ai: înlocuite de Andrei cu fișierul (12.12). `Aplicatia/` nu mai are schimbări necomise.
- 12.12: Nucleu v1.31, Corvus v3.14, Apis v1.35, Tyto v1.34: cele cinci reparații din proba uscată (Gemini, sarcina 63), cu acordul lui Andrei.
- Git din shellul Octopus: după fiecare repornire a lui Claude Desktop se cere din nou dreptul de ștergere, înaintea primului commit; altfel rămân fișiere `.lock` în `.git`.
- Regulă pentru sarcinile scrise de Octopus: o sarcină care schimbă un script din `Sistem/` are în antet `Scrie în Sistem: da`; fără el, agentul nu-și poate aduce munca pe `main` (sarcina 56, 11.12).
- 11.12: Nucleu v1.29 (§3: punctul „Coada”, rolurile de acum, al doilea cititor), cu acordul lui Andrei.
- 11.12, seara: Nucleu v1.30, Corvus v3.13, Apis v1.34, Tyto v1.33 și fișierele citite la nevoie (`Salvare_harta.md`, `Audit.md`, `Corvus_harta_materiei.md`, `Corvus_final.md`, `Faze.md`, `Sistem_echipa.md`), cu acordul lui Andrei pentru cele cinci clarificări. De urmărit la prima sesiune Corvus: citește `Salvare_harta.md` înainte de bloc și `Corvus_harta_materiei.md` la un material nou.
- Trimiterile din `Tyto-nou/AGENTS.md`, `Aplicatia/AGENTS.md` și `Aplicatia/REGISTRU.md` duc acum la `Protocoale/Sistem_echipa.md`. `Aplicatia/AGENTS.md` avea deja schimbări necomise ale altcuiva: rândul e schimbat, commitul nu e făcut.
- Ghidul `.md` e la zi; PDF-ul Ghidului rămâne cel din 10.12 până la refacerea Ghidului („După cele trei fire”).

## Schimbări de ordine
- 12.12, 03:14: „repară tot ce ai găsit” (Andrei): sarcinile 127–133 intră în coadă; firul 3, pasul 3 (Corvus) nu mai așteaptă închiderea firului 1.
- 11.12: sistemul AI trece primul, înaintea aplicației și a conținutului (Andrei).
- 11.12, seara: în firul 1 intră afișarea, controlul și uneltele din comunitate, cerute de Andrei.
- 11.12, 20:12: în firul 1 intră tot ce ține de AI, inclusiv legăturile externe (MCP), skill-ul comun și Promptfoo (Andrei, peste a doua părere a lui Gemini). MCP iese de la „În afara lunii”. Proiectele din afara Cognito nu intră în acest plan (Andrei).
- 11.12, 22:44: rămânem la sistemul AI (Andrei). Până se închide firul 1, nicio sarcină a aplicației nu intră în coadă, nici dacă un agent stă liber. Lizibilitatea din Tyto nou (sarcina 42) a rulat pentru că Octopus a pus-o în coadă pe banda liberă a lui Claude Code, cu acordul de la 20:40; a întârziat MCP Cognito cu circa 25 de minute.

## Când se cumpără GPT Pro
- două sarcini de cod așteaptă în banda de lucru și Claude Code e ocupat sau la limită;
- Claude ajunge la limita săptămânală înainte de duminică, 10:00;
- Corvus cu GPT pornește zilnic înainte de marți.

## Făcut pe 11.12
Git local și curățenia; un singur drum de comunicare; verificarea oarbă de la alt furnizor cu promovare automată (Nucleu v1.27–v1.28); tabloul agenților; Pașcanu I–XIII în bază, 456 de grile verificate; producția în trei apeluri și linterul (sarcina 36: 886 k tokeni față de 1,38 M pe capitolul XIII); „Anulează citirea”; explicațiile pentru student, 456 din 456, în `Lucru/explicatii/`. Seara: coada pornește sarcini de cod (43); explicațiile în registru și pe ecranul de verdict din Tyto nou (39); corecturile din capitolul XI și importul celor 456 de explicații (40). Amănuntele sunt în Git și în `Jurnal.md`.

## Deciziile din 11.12
Vin din cele patru registre GPT și Gemini și din opinia Octopus. Registrele sunt în Git, în commitul `56ba370`.

- **O singură aplicație.** Tyto nou devine cea principală după paritate și proba lui Andrei. Nu se rescrie în alt cadru.
- **Semnalările deschise** din `Sistem/semnalari.jsonl` (10 pe 11.12) trec înaintea oricărei funcții noi în aplicație. Proba: 20 de grile făcute de Andrei.
- **Verificarea grilelor:** un producător, un verificator orb de la alt furnizor și scriptul. Cheile coincid și nu există semnale de format sau de pagină: verificat automat. Altfel: al treilea model sau Andrei. Trei verificări doar la protocol și la schemă. Regula e în Nucleu §3 (v1.27).
- **Un apel pe pachet** la producție și la verificare, în locul unei sesiuni cu zeci de comenzi.
- **Studiul merge offline, fără tokeni.** Fiecare materie în formatul ei (grile, planșe, stații, liste).
- **Modelul local** doar pentru prefiltre verificabile. Fără LoRA acum.
- **Git local în `Cognito/`.** Versiunile vechi se șterg; fără foldere de arhivă.
- **În afara lunii:** Tauri/Vite, FSRS, sqlite-vec, Whisper, Tailscale, estimarea notei, Atlasul animat, proba reală 3/3, mutarea folderelor.
- **GPT Pro** se cumpără când o sarcină are nevoie de Codex și cota o oprește.

## Rezervă, neordonată (nu se lucrează până nu urcă într-un fir)
- Sistem: datele din JSON mutate în SQLite; extinderea setului Apis local; PC-ul cu RTX 3080 pentru un model local mai mare. (Skill-ul comun, MCP Cognito, Promptfoo și MCP PubMed sunt în firul 1, pasul 4.)
- Textul cărților: româna pentru Tesseract și OCRmyPDF, Docling și Marker, proba pe tabele; paginile PDF duble din Pașcanu, pentru „Vezi pagina”.
- Ghidul: secțiunea de instalare, regulile „tellhim” și „readit”, PDF-ul de regenerat.
- Apis și protocoale: „vecini de sens” (zigo-, junct-, apt-); o cerință are un singur termen Apis; modulele FUNDAMENTAL (★) nefolosite.
- În afara lunii: Tauri/Vite, FSRS, sqlite-vec, Whisper, Tailscale, estimarea notei, Atlasul animat.
- Sondajul grilelor (442 de grile): cuvinte absolute în 89 de variante greșite față de 20 corecte; la 38 de grile variantele corecte sunt de peste 1,5 ori mai lungi. Linterul le prinde de acum la import.

**Atenție:** cu modul automat pornit, orice fișier `.md` pus direct în `Echipa/Coada/` pornește singur. Ciornele stau în `Coada/ciorne/`.
