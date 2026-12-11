# Planul Cognito · 11 decembrie 2026, 19:35

**Regula (Andrei, 11.12):** trei fire în paralel, sistemul AI primul. În fiecare fir, pașii vin unul după altul. Un fir are un singur agent odată. În date scrie un singur agent odată. Fără date de calendar.

**Ordinea o schimbă doar Andrei.** O idee nouă nu schimbă pasul în lucru: intră la firul ei sau la „După cele trei fire”. Orice schimbare de ordine se notează la „Schimbări de ordine”, cu data și motivul.

Starea agenților și a cozii: `Stare.md`. Sarcinile: `Coada/` (pornesc singure) și `Coada/ciorne/` (așteaptă).

**Octopus, la pornire:** citește `Protocoale/Octopus_instructiuni.md` (instrucțiunile primite de la proiectul claude.ai pot fi textul vechi), apoi `Stare.md` și fișierul ăsta. Lui Andrei îi scrie fără numere de sarcini fără nume: unde suntem, ce s-a făcut, ce face el, ce se așteaptă de la el.

## Firul 1 · Sistemul AI (primul)
**Se închide când:** Andrei scrie o cerere o singură dată; sarcina pornește fără terminal; el vede cine lucrează și câtă cotă are fiecare agent; primește rezultatul în două rânduri pe înțelesul lui. Probat pe trei sarcini reale diferite (una de cod, un capitol, o verificare), fără intervenția lui. După închidere, cod nou de coordonare se scrie doar dacă se strică ceva.

| Pas | Ce | Cine | Starea |
|---|---|---|---|
| 1 | Coada pornește și sarcinile de cod | Claude Code | făcut (sarcina 43); confirmat de sarcina 39, pornită și terminată din coadă |
| 2 | Lucru în paralel: până la trei agenți deodată, scrierile în date una câte una | Claude Code | sarcina 44, în coadă |
| 3 | Fără terminal: dirijorul instalează aplicația, veghea ia singură codul nou, copiile de lucru se curăță; două rânduri „Pentru Andrei” la fiecare lucrare | Claude Code | sarcina 46, în coadă după 44 |
| 4 | Uneltele și agenții din comunitate: pentru fiecare, o probă mică și decizia „păstrăm / nu”. Întâi cele pentru afișare și control; apoi skill Cognito comun, MCP Cognito, Promptfoo, MCP PubMed | Octopus alege, agenții probează | în lucru (Octopus) |
| 5 | Panoul de control: un loc unde Andrei vede agenții (ce fac acum, cota în procente), coada și rezultatele pe scurt, și de unde pornește, oprește sau reia o sarcină | o unealtă gata făcută sau o pagină proprie, după pasul 4 | așteaptă pasul 4 și alegerea lui Andrei |
| 6 | Al doilea cititor: alt furnizor citește planul și sarcinile scrise de Octopus; părerea ajunge la Andrei în cuvinte simple | Gemini acum, GPT de marți | sarcina 43b, în coadă |
| 7 | Consumul: `Efort: medium` la `Tip: productie`, măsurat pe un capitol deja făcut | Gemini | de pornit |

## Firul 2 · Aplicația
**Se închide când:** Tyto nou e singura aplicație și Andrei face 20 de grile la rând fără nicio semnalare nouă despre citit.

| Pas | Ce | Cine | Starea |
|---|---|---|---|
| 1 | Explicațiile („de ce” și „capcana”) pe ecranul de verdict | Claude Code | făcut în cod (sarcina 39); se văd după ce Andrei reconstruiește aplicațiile |
| 2 | Lizibilitatea: modul focus, caseta de dicționar într-o coloană, două variante de Start | Claude Code | ciorna 42; așteaptă acordul lui Andrei |
| 3 | Proba lui Andrei: 20 de grile; cele 10 semnalări din `Sistem/semnalari.jsonl` le închide el | Andrei | după pașii 1–2 |
| 4 | Tyto nou ajunge la tot ce face Tyto vechi (revizia GPT, de marți); apoi Atlasul, Dicționarul, Biblioteca, Semnalările. Tyto vechi se retrage | Claude Code, GPT | după pasul 3 |
| 5 | Direcția vizuală: interfață de program, minimalistă, cu influență de planșă tehnică și atlas de constelații; pe hărți, două degete și ciupire | Claude Code, cu variante din care alege Andrei | după pasul 4 |

## Firul 3 · Studiul și conținutul
**Se închide, pentru luna asta, când:** fiecare examen din semestru are în sistem bibliografia lui prioritară, în formatul potrivit materiei, iar Andrei studiază în aplicație fără tokeni.

| Pas | Ce | Cine | Starea |
|---|---|---|---|
| 1 | Corecturile `c11-g12` și `c11-g20` și importul celor 456 de explicații | coada | făcute (sarcina 40); verificarea celor două grile de către GPT (sarcina 41) pornește după ce Andrei închide sarcina 40 |
| 2 | Andrei organizează `Biblioteca/` și spune care examen e primul. Până atunci, nimic în afară de Pașcanu nu intră în producție | Andrei | oricând |
| 3 | Corvus pe Genetică: modulul 34 de reluat, apoi 36–50 | Andrei, cu GPT sau cu Claude (de decis) | oricând |
| 4 | Fabrica pe alte formate, măsurată: un LP cu imagini și o prezentare. Aici se probează Docling, Marker și OCRmyPDF | Gemini produce, alt furnizor verifică | după pasul 2 |
| 5 | Materiile, în ordinea examenelor, fiecare în formatul ei (grile, liste, planșe, stații) | coada | după pasul 4 |
| 6 | Sondaj de alt furnizor pe 20 de explicații | GPT sau Gemini | de pornit |

## După cele trei fire
Nu pornesc înainte. Ordinea e o propunere: o planșă interactivă și o stație OSPE, ca pilot; rangurile B–A și cazurile clinice; statisticile și harta de acoperire cu punct de control pe examen; literatura de referință (Robbins, Fausto); treapta în care Andrei scrie sensul rădăcinii; încrederea în răspuns („sigur / ghicesc”); măsurarea progresului în timp; Tyto pe tabletă; ediția nouă pentru testeri; Ghidul la zi.

## Cine ce face
| Agent | Rol | Acum |
|---|---|---|
| Octopus (chat) | planul, fișierele de sarcină, arbitrajul pe scan, protocoalele | firul 1, pasul 4 |
| Claude Code | codul (dirijor, registru, aplicație) | sarcinile 44 și 46 |
| Gemini (agy) | producția capitolelor, verificarea oarbă, al doilea cititor | sarcina 43b |
| GPT (Codex) | a treia verificare, revizia codului, Corvus | sarcina 41; cota săptămânală 6%, revine marți 15.12 |
| Modelul local | extracția Apis | liber |

## Ce așteaptă Andrei
- **Acum, în Terminal:** reconstruirea celor două aplicații și închiderea sarcinii 40 (comenzile sunt în raportul sarcinii 40 din `Jurnal.md`). Până atunci Tyto și Tyto nou nu deschid baza.
- Acordul pentru ciorna 42 (modul focus, caseta de dicționar, variantele de Start).
- Unde face Corvus: cu GPT (de marți) sau cu Claude.
- Care examen e primul.
- Textele propuse pentru Nucleu §3 de sarcinile 36 și 43: cererea unui capitol cu `Tip: productie`; câmpul `Scrie în Sistem: da` și linia `REZULTAT:`.
- Două grile care urmează cartea, deși literatura spune altceva: `c10-g8` varianta B și `c12-g3`.
- GPT Pro: se cumpără când apare una dintre condițiile de mai jos.

## Schimbări de ordine
- 11.12: sistemul AI trece primul, înaintea aplicației și a conținutului (Andrei).
- 11.12, seara: în firul 1 intră afișarea, controlul și uneltele din comunitate, cerute de Andrei. Proiectele din afara Cognito nu intră în acest plan (Andrei).

## Când se cumpără GPT Pro
- două sarcini de cod așteaptă în banda de lucru și Claude Code e ocupat sau la limită;
- Claude ajunge la limita săptămânală înainte de duminică, 10:00;
- Corvus cu GPT pornește zilnic înainte de marți.

## Făcut pe 11.12
Git local și curățenia; un singur drum de comunicare; verificarea oarbă de la alt furnizor cu promovare automată (Nucleu v1.27–v1.28); tabloul agenților; Pașcanu I–XIII în bază, 456 de grile verificate; producția în trei apeluri și linterul (sarcina 36: 886 k tokeni față de 1,38 M pe capitolul XIII); „Anulează citirea”; explicațiile pentru student, 456 din 456, în `Lucru/explicatii/`. Seara: coada pornește sarcini de cod (43); explicațiile în registru și pe ecranul de verdict din Tyto nou (39); corecturile din capitolul XI și importul celor 456 de explicații (40). Amănuntele sunt în Git și în `Jurnal.md`.

## Deciziile din 11.12
Vin din cele patru registre GPT și Gemini și din opinia Octopus. Registrele sunt în Git, în commitul `56ba370`.

- **O singură aplicație.** Tyto nou devine cea principală după paritate și proba lui Andrei. Nu se rescrie în alt cadru.
- **Cele 7 semnalări** din `Sistem/semnalari.jsonl` trec înaintea oricărei funcții noi în aplicație. Proba: 20 de grile făcute de Andrei.
- **Verificarea grilelor:** un producător, un verificator orb de la alt furnizor și scriptul. Cheile coincid și nu există semnale de format sau de pagină: verificat automat. Altfel: al treilea model sau Andrei. Trei verificări doar la protocol și la schemă. Regula e în Nucleu §3 (v1.27).
- **Un apel pe pachet** la producție și la verificare, în locul unei sesiuni cu zeci de comenzi.
- **Studiul merge offline, fără tokeni.** Fiecare materie în formatul ei (grile, planșe, stații, liste).
- **Modelul local** doar pentru prefiltre verificabile. Fără LoRA acum.
- **Git local în `Cognito/`.** Versiunile vechi se șterg; fără foldere de arhivă.
- **În afara lunii:** Tauri/Vite, FSRS, MCP, sqlite-vec, Whisper, Tailscale, estimarea notei, Atlasul animat, proba reală 3/3, mutarea folderelor.
- **GPT Pro** se cumpără când o sarcină are nevoie de Codex și cota o oprește.

## Rezervă, neordonată (nu se lucrează până nu urcă într-un fir)
- Sistem: datele din JSON mutate în SQLite; extinderea setului Apis local; PC-ul cu RTX 3080 pentru un model local mai mare. (Skill-ul comun, MCP Cognito, Promptfoo și MCP PubMed au trecut în firul 1, pasul 4.)
- Textul cărților: româna pentru Tesseract și OCRmyPDF, Docling și Marker, proba pe tabele; paginile PDF duble din Pașcanu, pentru „Vezi pagina”.
- Ghidul: secțiunea de instalare, regulile „tellhim” și „readit”, PDF-ul de regenerat.
- Apis și protocoale: „vecini de sens” (zigo-, junct-, apt-); o cerință are un singur termen Apis; modulele FUNDAMENTAL (★) nefolosite.
- În afara lunii: Tauri/Vite, FSRS, sqlite-vec, Whisper, Tailscale, estimarea notei, Atlasul animat.
- Sondajul grilelor (442 de grile): cuvinte absolute în 89 de variante greșite față de 20 corecte; la 38 de grile variantele corecte sunt de peste 1,5 ori mai lungi. Linterul le prinde de acum la import.

**Atenție:** cu modul automat pornit, orice fișier `.md` pus direct în `Echipa/Coada/` pornește singur. Ciornele stau în `Coada/ciorne/`.
