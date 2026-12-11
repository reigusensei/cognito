# Harta de lucru Cognito · 11 decembrie 2026

**Ordinea aprobată de Andrei (11.12):** întâi ordinea sistemului și consumul, apoi ecranul de studiu, apoi conținutul. Lucrăm continuu. GPT revine marți (cota săptămânală); până atunci lucrează Claude, Gemini și scripturile.

**Gravity** este Antigravity, unealta Google, iar **Gemini** modelul care răspunde prin ea; `gemini` și `agy` sunt numele din scripturi. Ollama/Qwen rulează local pentru extracția Apis.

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

## Runda 1
- [x] Arhiva completă (`Cognito_copii/`) și Git local (11.12).
- [x] Curățenia: `_arhiva/`, `Echipa/Noapte/`, pachetele terminate din `Lucru/`, copiile vechi din `Sistem/.copii/`; `Lucru/` în `.ignore` (11.12).
- [x] Un singur drum de comunicare: `Stare.md`, `De_facut.md`, `Jurnal.md`; `AGENTS.md` pe feluri de muncă; instrucțiunile Octopus la zi (11.12).
- [x] `registru.py`: 10 copii păstrate; un lot face o singură copie (11.12).
- [x] Un apel pe etapă și promovarea automată în `dirijor.py` (sarcina 13); regula în Nucleu v1.27 (11.12).
- [x] Proba reală: verificarea capitolului VI cu Gemini (sarcina 15) și sondajul Octopus pe scan (11.12).
- [x] Ecranul de verdict și tipografia în Tyto nou (sarcina 14, 11.12). Rămâne proba lui Andrei: 20 de grile.
- [ ] „Anulează citirea” și anularea celor 59 de citiri de la capitolul I.
- [x] Enunțurile reformulate de Gemini în II–IV: Octopus a citit toate cele 90 lângă forma veche (11.12). Toate păstrează sensul și cheia. La `c4:g010`, cheia urmează cartea (p. 42 trece trisomia 8 între excepțiile viabile), iar literatura actuală o consideră viabilă doar în mozaic; diferența e notată în justificare și rămâne așa, pentru că cheia urmează sursa profilului.
- [x] Autonomia cozii, paza datelor și tabloul agenților (sarcina 30); Nucleu v1.28 (11.12).

## Urmează (starea la 11.12, 17:25)
- **Explicațiile grilelor pentru student: scrise toate, 456 din 456** (capitolele VI–XIII adăugate de Octopus pe 11.12, din textul paginii). Stau în `Lucru/explicatii/`, câte un fișier pe capitol, în Git. Cele din VI–XIII sunt în medie mai lungi (411 caractere față de 303), pentru că grilele au mai multe fapte pe variantă. De făcut: un sondaj de alt furnizor pe 20 de explicații.
- **Proba cozii cu o sarcină de cod (11.12, 17:25) a picat, fără pagube:** sarcina 39, pornită de coadă, a rulat Claude Code fără Bash și Edit (`--permission-mode dontAsk` fără unelte permise), n-a lucrat nimic și a consumat 224 k tokeni; dirijorul a notat-o totuși „publicat”. Sarcina 40 s-a oprit cu „Tyto este deschis”, deși `pgrep` se găsise pe sine. Octopus a mutat 40 și 41 în `Coada/ciorne/`, ca să nu pornească greșit.
- **Pasul lui Andrei, în terminalul Claude Code:** „Citește `Echipa/Coada/_comun.md` și execută `Echipa/Coada/ciorne/43-coada-porneste-claude-code.md`.” Sarcina 43 repară cele trei defecte, apoi repune singură în coadă 39, 40 și 41:
  - `39` (Claude Code): tabelul `explicatii` în registru și afișarea „De ce” și „Capcana” pe ecranul de verdict din Tyto nou. Răspunde semnalării lui Andrei de la `c1:g024`.
  - `40` (Claude Code, după 39): două corecturi în capitolul XI și importul explicațiilor în bază.
  - `41` (GPT, după 40): verificarea celor două grile corectate.
- **Două erori de tipar găsite la scrierea explicațiilor, confirmate pe scan:** p. 138 „hidroxialanină” (hidroxilamină) în `c11-g12`, varianta C; p. 142 „acid fumaric” (acid formic) în `c11-g20`, varianta D. Corecturile sunt în `Lucru/corecturi/`, probate pe o copie.
- **De citit de Andrei, fără grabă** (cartea spune altceva decât literatura; grilele urmează cartea și cheia rămâne): `c10-g8`, varianta B, profilaxia secundară cu „hematii cu antigen D”; `c12-g3`, „supraestimarea vârstei gestaționale” crește AFP. Explicațiile nu repetă aceste formulări ca fapte.
- **Ciornă, pornește cu acordul lui Andrei:** `Coada/ciorne/42-mod-focus-si-lizibilitate.md`, din semnalările și ideea lui de la proba din 11.12 (modul focus, caseta de dicționar, ecranul de Start).
- **Sarcina 36, încheiată (11.12, 17:09):** `Tip: productie` în dirijor (trei apeluri fără unelte pe capitol) și linterul din `importa.py`. Proba pe capitolul XIII: 886 k tokeni față de 1,38 M (−36%), 15 din 15 grile promovate. De încercat: `Efort: medium` la producție. Propunere pentru Nucleu §3, în așteptarea lui Andrei: „Un capitol nou se cere cu `Tip: productie`, `Sursa`, `Pagini`, `Profil`; dirijorul produce, probează și aplică; fișierul sarcinii dă doar notele capitolului.”
- **Cota Claude în tabloul agenților** (acum „necunoscută”): un statusline Claude Code care o salvează.
- **Sondajul grilelor (0 tokeni, 11.12, 442 de grile):** niciun enunț cu trimitere la carte sau cu negație; cuvintele absolute apar în 89 de variante greșite față de 20 corecte; la 38 de grile variantele corecte sunt de peste 1,5 ori mai lungi. Linterul le prinde de acum la import.
- **Atenție:** cu modul automat pornit, orice fișier `.md` pus direct în `Echipa/Coada/` pornește singur. Ciornele stau în `Coada/ciorne/`.

## Planul, pe etape
Etapele se fac una după alta, fără date și fără pauze; ce nu depinde de etapa în curs pornește în paralel.

| Etapa | Ce conține | Cine lucrează |
|---|---|---|
| **1. Ordine și consum** | Runda 1 de mai sus. Încheiată pe 11.12. | Octopus, Claude Code, Gemini |
| **2. Aplicația de studiu** | Proba lui Andrei pe ecranul de verdict (începută 11.12; 4 observații noi). „Anulează citirea” și cele 59 de citiri. Explicațiile grilelor afișate în Tyto nou (sarcinile 39–40). Modul focus (ciorna 42). Tyto nou devine singura aplicație (reluarea lecturii și a Dicționarului). | Claude Code scrie, Andrei probează, GPT revizuiește de marți |
| **3. Genetica închisă** | Capitolul VI verificat; `c3:g011`, `c4:g020`, `c4:g034`; cele 88 de enunțuri (Claude); restul cărții Pașcanu (pp. 79–166). Corvus cu Andrei: modulul 34 de reluat, 36 de continuat. | Gemini produce, Claude verifică; GPT de marți (Corvus, producție) |
| **4. Fabrica pentru orice material** | Inventarul Bibliotecii. O singură intrare pentru PDF, PPTX și DOCX. Măsurătoarea pe trei formate (procente de cotă, minute ale lui Andrei). Apis local pe alt manual. Datele din JSON mutate în SQLite. | Claude Code și Codex (cod), Gemini (documente cu imagini), modelul local (termeni) |
| **5. Celelalte materii** | În ordinea examenelor (o spune Andrei), fiecare în formatul ei. O planșă reală și o stație OSPE pilot, apoi extinderea lor. | toți trei, pe loturi: unul produce, altul verifică |
| **6. Închiderea** | Fără funcții noi. Probă offline, restaurare în alt dosar, un capitol adăugat fără abonamentul mare, Ghidul și ediția testerilor la zi. | Octopus, Claude Code |

**Biblioteca (decizia lui Andrei, 11.12):** în afară de Pașcanu, nimic din `Biblioteca/` nu intră în producție până nu o organizează Andrei. Etapele 4 și 5 pornesc când spune el.

**În paralel, tot timpul:** Andrei studiază pe ce e deja verificat și semnalează din aplicație (⌘⇧N); semnalările intră în etapa în curs.

## Restanțe precise din Genetică

Închise (11.12): cartea Pașcanu este întreagă în registru, capitolele I–XIII: **456 de grile verificate, niciuna nesigură**.

- XIII: 14 grile produse de Gemini (sarcina 34), 13 promovate de Claude (sarcina 35). `c13-g1` a fost arbitrată: din varianta E a ieșit exemplul tipărit greșit la p. 159 (factor VIII în „hemofilia tip B”); forma finală e a lui GPT (sarcina 37), confirmată de Octopus pe scan.
- `c3:g011` (FRAXE) e înlocuită de `c3:g049`, care întreabă despre situsul Xq27.3 fără denumirea tipărită greșit la p. 32; verificată de Gemini (sarcina 38).
- Sondaj Octopus pe scan, grile promovate: 6 din 6 corecte (pp. 67, 72, 92, 139, 152, 165).
- De ținut minte la producția viitoare: grilele lui Gemini din XIII au varianta corectă vizibil mai lungă decât celelalte (de exemplu `c13-g7`); linterul din sarcina 36 trebuie să o prindă.

## Eficiența sistemului
- [ ] Aplicarea automată a verdictelor (cheia oarbă coincide, verdict ok, fără semnale), după sondajul lui Claude pe capitolele II–IV.
- [ ] `Stare.md` să arate cota rămasă și resetarea pentru fiecare agent (Codex, Gemini, Claude). Regula: coada nu stă goală cât există cotă în fereastra curentă.
- [x] Modelul local: adaptorul Ollama și proba de extracție Apis au trecut pe copii (10.12). [Set pilot și evaluare](../Lucru/apis-local-etalon/README.md)
- [ ] Extinderea setului Apis cu altă bibliografie, apoi evaluarea unui adaptor pe pagini rezervate.
- [ ] Skill Cognito comun pentru Claude, GPT și Gemini, plus un MCP Cognito (`stare`, `pregătește`, `validează`).
- [ ] Promptfoo: compararea verificatorilor pe același pachet.
- [ ] MCP PubMed pentru diferențele dintre curs și literatură.
- [ ] Datele din JSON mutate în SQLite (`Aplicatia/REGISTRU.md`, etapa a doua).
- [x] Instrucțiunile Octopus actualizate la structura de acum (11.12).
- [ ] PC-ul de acasă (RTX 3080) pentru un model local mai mare; Mac Studio decis pe cifrele din `Consum.tsv`.

## Textul cărților (OCR)
- [ ] Româna (`ron`) pentru Tesseract și OCRmyPDF; modelele Docling și Marker; proba pe tabele (`Texte/Pascanu 2005/comparatie-ocr.md`).
- [ ] Paginile PDF din Pașcanu sunt deschideri cu două pagini tipărite: de verificat pentru „Vezi pagina”.

## Tyto
- [ ] Butonul „Anulează” după „Am citit”, plus `registru.py citiri anuleaza`. Anularea celor 59 de citiri puse din greșeală la capitolul I.
- [ ] Tyto nou: revizia GPT și proba lui Andrei pe etapele 1–2; etapa 3 (Atlasul), 4 (Dicționarul), 5 (Biblioteca, Semnalările).
- [ ] Ghidul: secțiunea de instalare (încă descrie artefactul) și regulile „tellhim” și „readit”.
- [ ] Ghidul PDF: de regenerat din `.md` pe Mac (Chrome), după Nucleu v1.27; `.md` e la zi.

## Apis și protocoalele
- [ ] „Vecini de sens” în Apis (zigo-, junct-, apt-; atenție, apt- din haptein ≠ aptus).
- [ ] Limita schemei: o cerință are un singur termen Apis (de exemplu r04 homogametic/heterogametic). De discutat.
- [ ] Modulele FUNDAMENTAL (★) nu sunt folosite: le folosim sau scoatem regula.

## Conținut
- [x] Capitolele I–IV Pașcanu: 239 de grile verificate din 242 (10.12).
- [x] Capitolul V Pașcanu: 32/32 verificate și aplicate (10.12).
- [x] Capitolul VI: repararea căilor imaginilor și proba pe copie (11.12).
- [ ] Capitolul VI: verificarea reală și controlul verdictelor după reluare.
- [ ] Restul cărții Pașcanu; Farmacologie; alte materii.

## Studiul (cel mai important)
- Tyto nou pe capitolele I–IV; Corvus cu GPT.
