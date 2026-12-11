# Planul Cognito · 11 decembrie 2026, 17:45

**Regula (Andrei, 11.12):** sarcini diferite în paralel, cu sistemul AI primul. Un fir are un singur agent odată. În date scrie un singur agent odată.

Starea agenților și a cozii: `Stare.md`. Sarcinile: `Coada/` (pornesc singure) și `Coada/ciorne/` (așteaptă).

## Firul 1 · Sistemul AI (primul)
Scopul: Andrei scrie ce vrea, iar agenții pornesc, lucrează în paralel și raportează singuri.
1. **43, în lucru** (Claude Code, pornită de Andrei din terminal): coada pornește sarcini de cod; o sarcină nelucrată nu mai e „publicat”; alarma falsă „Tyto deschis”. La sfârșit repune singură 39, 40, 41.
2. **44, ciornă:** două benzi în coadă (lucru în paralel, scrieri una câte una) și `Prioritate: sistem`. Pornește după 43.
3. **Tabloul agenților:** cota Claude (acum „necunoscută”) și, pe agent, sarcina în lucru.
4. **Consumul producției:** `Efort: medium` la `Tip: productie`, măsurat pe un capitol deja făcut.
5. **Un al doilea cititor pentru plan și pentru protocoale:** alt furnizor citește ce scrie Octopus înainte să se execute (Gemini acum, GPT de marți). Răspunsul vine în `Jurnal.md`.

## Firul 2 · Aplicația
1. **39** (după 43): explicațiile în registru și pe ecranul de verdict din Tyto nou.
2. **42, ciornă, cu acordul lui Andrei:** modul focus, caseta de dicționar, două variante pentru Start.
3. Tyto nou devine singura aplicație: revizia GPT (de marți), apoi Atlasul, Dicționarul, Biblioteca și Semnalările.

## Firul 3 · Conținut și studiu
1. **40 și 41** (după 39): corecturile `c11-g12` și `c11-g20` (erori de tipar la pp. 138 și 142, confirmate pe scan), importul explicațiilor, verificarea de către GPT.
2. Andrei studiază în Tyto nou și semnalează din aplicație; semnalările intră în firul 2.
3. Corvus pe Genetică: modulul 34 de reluat, 36 de continuat.
4. Sondaj de alt furnizor pe 20 de explicații.
5. Restul Bibliotecii așteaptă organizarea făcută de Andrei. Atunci pornesc fabrica pentru orice material și celelalte materii.

## Cine ce face
| Agent | Rol | Acum |
|---|---|---|
| Octopus (chat) | planul, fișierele de sarcină, arbitrajul pe scan, protocoalele | planul și ciornele |
| Claude Code | codul (dirijor, registru, aplicație) | 43 |
| Gemini (agy) | producția capitolelor, verificarea oarbă, al doilea cititor | liber; cota săptămânală 57% |
| GPT (Codex) | a treia verificare, revizia codului, Corvus | cota săptămânală 6%, revine marți 15.12 |
| Modelul local | extracția Apis | liber |

## Ce așteaptă decizia lui Andrei
- Pornirea ciornei 42.
- Textul pentru Nucleu §3 propus de sarcina 36: „Un capitol nou se cere cu `Tip: productie`, `Sursa`, `Pagini`, `Profil`; dirijorul produce, probează și aplică; fișierul sarcinii dă doar notele capitolului.”
- Două grile care urmează cartea, deși literatura spune altceva: `c10-g8` varianta B și `c12-g3`.
- GPT Pro: se cumpără când apare una dintre condițiile de mai jos.

## Când se cumpără GPT Pro
- două sarcini de cod așteaptă în banda de lucru și Claude Code e ocupat sau la limită;
- Claude ajunge la limita săptămânală înainte de duminică, 10:00;
- Corvus cu GPT pornește zilnic înainte de marți.

## Făcut pe 11.12
Git local și curățenia; un singur drum de comunicare; verificarea oarbă de la alt furnizor cu promovare automată (Nucleu v1.27–v1.28); tabloul agenților; Pașcanu I–XIII în bază, 456 de grile verificate; producția în trei apeluri și linterul (sarcina 36: 886 k tokeni față de 1,38 M pe capitolul XIII); „Anulează citirea”; explicațiile pentru student, 456 din 456, în `Lucru/explicatii/`. Amănuntele sunt în Git și în `Jurnal.md`.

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
- Sistem: skill Cognito comun și un MCP Cognito (`stare`, `pregătește`, `validează`); Promptfoo pentru compararea verificatorilor; MCP PubMed; datele din JSON mutate în SQLite; extinderea setului Apis local; PC-ul cu RTX 3080 pentru un model local mai mare.
- Textul cărților: româna pentru Tesseract și OCRmyPDF, Docling și Marker, proba pe tabele; paginile PDF duble din Pașcanu, pentru „Vezi pagina”.
- Ghidul: secțiunea de instalare, regulile „tellhim” și „readit”, PDF-ul de regenerat.
- Apis și protocoale: „vecini de sens” (zigo-, junct-, apt-); o cerință are un singur termen Apis; modulele FUNDAMENTAL (★) nefolosite.
- În afara lunii: Tauri/Vite, FSRS, sqlite-vec, Whisper, Tailscale, estimarea notei, Atlasul animat.
- Sondajul grilelor (442 de grile): cuvinte absolute în 89 de variante greșite față de 20 corecte; la 38 de grile variantele corecte sunt de peste 1,5 ori mai lungi. Linterul le prinde de acum la import.

**Atenție:** cu modul automat pornit, orice fișier `.md` pus direct în `Echipa/Coada/` pornește singur. Ciornele stau în `Coada/ciorne/`.
