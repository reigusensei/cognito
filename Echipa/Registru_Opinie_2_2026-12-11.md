# Registru Independent de Arhitectură — „A Doua Părere” (11.12.2026)

**Destinatari:** Andrei (Anul II Medicină, UMFST) și Fable (Opus 5.5 — sprint strategic de 30 de zile)  
**Rol:** Chief Systems Architect & Medical Education Critic (audit read-only pe starea reală din `/Users/andrei/Desktop/Medicina`)  
**Teză centrală:** Cognito are o fundație pedagogică rară și o bază de date sănătoasă, dar **a intrat în capcana „fabricii de infrastructură”** (orchestrare greoaie, consens birocratic 3/3, cod duplicat, UX respins la primul contact real). Sprintul de 1 lună cu Fable trebuie să construiască **active permanente de studiu (aplicație unică, UX curat, Imagini, OSPE/OSCE, pipeline ieftin)** care funcționează **cu 0 lei/lună în luna 2**, nu mașinării multi-agent care mor când expiră abonamentul.

---

## 1. Audit independent & „Adevăruri incomode” (Red Flags)

### Ce merge excelent (de protejat necondiționat)
- **Disciplina pedagogică (`Protocoale/Principii_invatare.md`):** Peste 95% din aplicațiile EdTech comerciale. Evocare activă, reguli NBME, zero gamificare toxică (fără streak-uri/scadențe zilnice), separare curs vs. literatură, regulă strictă „fără imagini medicale generate AI”.
- **Modelul relațional din `Sistem/cognito.db`:** 17 tabele curate (surse → secțiuni → cerințe → itemi → variante → încercări → stări + FTS5 + audit revizii), deja cu **284 cerințe, 315 itemi (271 verificați, 44 nesiguri), 1.575 variante**.
- **Calitatea lanțurilor cauzale (`Harta/Harta_consolidata.md`):** 49 de concepte (46 `[✓]`, 3 `[~]`) cu diagnostic real al **7 tipare recurente de eroare cognitivă** ale lui Andrei.
- **Mecanismul `semnalari.jsonl` (`⌘⇧N`):** În 39 de minute de studiu real (10.12, 16:38–17:17), cele 7 semnalări ale lui Andrei au dezvăluit mai multe adevăruri de produs decât 100 KB de discuții între agenți.

### Red Flags & Adevăruri incomode (cifre măsurate din workspace)

| Indicator măsurat | Valoare reală azi | Semnificație critică |
|---|---|---|
| **Cod + documentație de sistem** | **17.286 linii cod** + **468 KB** (`.md` în `Protocoale/` și `Echipa/`) | Raport extrem de mare infrastructură / uz real. |
| **Orchestrare vs. estimare** | `dirijor.py` (912 linii) + `predare.py` (488 linii) + teste (662 linii) = **2.062 linii** | Propunerea din 10.12 (`§5`) cerea „~150 de rânduri”. A explodat de **13× într-o singură zi**. |
| **Consum tokeni (`Consum.tsv`, 10.12)** | **9.786.800 tokeni** în 14 rulări (Codex: 8,79M; Agy: 0,99M) | **56% (~5,49M tokeni)** arși pe dirijor/infrastructură (`12-verificare-robusta` singură: **3,15M**!). Producția Cap. V a costat **703k** și Cap. VI **2,60M** (față de ținta de 50–80k — **10×–35× peste țintă**!). |
| **Studiu real în `cognito.db`** | **10 încercări de grile** (o singură sesiune, 10.12, 6 corecte / 4 greșite), **0 confirmate** | 240/284 cerințe au grile verificate și stau neatinse. În `incercari.jsonl`: 247 încercări Lexic/Date (9–10 dec). |
| **Acoperire materii Anul II** | **2 din 8 materii** atinse (`Genetică`, început `Farmacologie`) | **6 din 8 materii** din `Biblioteca/Anul II/` au **0 itemi, 0 cerințe, 0 planșe**. |
| **Balast pe disc și în context** | `Sistem/.copii/`: **128 MB** (90 copii); `Lucru/`: **31 MB**; `Jurnal`+`Arhiva`+`Changelog`: **270 KB** | Zgomot masiv care încetinește agenții, poluează căutările și umflă facturile de tokeni. |
| **Cod și date fragmentate** | 2 aplicații Electron (`Aplicatia/` 16 MB vs. `Tyto-nou/` 6,2 MB) + **5 store-uri** (`cognito.db`, `registru_apis.json`, `date.json`, `lexic.json`, `incercari.jsonl`) | Drift garantat. `nou.html` are **1.837 linii inline** (HTML+CSS+JS într-un singur fișier), iar Electron 45.6.2 crapă deja cu `SIGABRT` în mediul CLI al agenților. |

**Diagnosticul brutal:** Proiectul a alunecat din „unealtă de studiu pentru un student la medicină” în „platformă distribuită multi-agent cu consens 3/3 și blocaje `PAUZA`”. În plus, designul editorial „atlas ceresc cu `Cormorant Garamond` italic” a fost ales de AI pentru estetică, nu pentru citit intensiv, și **a picat primul test real cu utilizatorul**.

---

## 2. Strategia „Sprint de 1 lună cu Fable/Opus 5.5, apoi sustenabilitate fără el”

**Principiu financiar-arhitectural:** Fable/Opus 5.5 (30 de zile) este **CapEx (construcție de capital fix)**, nu **OpEx (operațiuni zilnice)**. Orice feature care necesită Opus 5.5 în luna 2 pentru a funcționa este un **eșec de arhitectură**.

### Ce MERITĂ făcut în cele 30 de zile (ROI permanent)
1. **Arhitectura aplicației unice Tyto v2** (frontend modular + backend local SQLite + acces iPad/tabletă) și **rezolvarea integrală a celor 7 semnalări UX**.
2. **Construirea celor 2 motoare noi reutilizabile 5 ani (Anii II–VI):**
   - **Modulul Interactiv pe Imagini** (ocluzie, pin/identificare, click-to-locate, perceptual drill + editor vizual rapid de adnotare);
   - **Modulul OSPE / OSCE** (stații cu dezvăluire progresivă, integrare imagini/analize, checklist/barem cu pași critici, timer opțional, 100% funcțional offline).
3. **Unificarea datelor în `cognito.db` v2** (migrarea `registru_apis.json`, `date.json`, `lexic.json`, `incercari.jsonl` + tabele noi pentru Imagini, OSPE și FSRS) + **1 MCP / CLI curat (`cognito`)** care înlocuiește jungle-ul actual de scripturi.
4. **Pipeline de ingestie ieftin, determinist și testat „fără Opus”:** PDF/PPTX/DOCX → text + imagini extrase local → generare structurată single-shot (< 80k tokeni/capitol) + verificare încrucișată cu 1 alt model + validare mecanică Python.
5. **Conținut-sămânță + etaloane (gold sets) pe toate cele 8 materii din `Biblioteca/Anul II/`:** Cât ai forță brută, transformi materialele existente (cele 6 cazuri de Fiziopatologie, cele 64 imagini de Anatopatologie, LP-urile de Histo/Micro/Embriologie, Farmacologie, Fiziologie, restul Geneticii) în primele seturi reale de studiu.

### Ce ar fi RISIPĂ PURĂ în luna cu Fable (STOP imediat)
- Dezvoltarea în continuare a `dirijor.py`, `predare.py` și a consensului 3/3 (birocrație cu zero impact pe note).
- Construirea **Atlasului ceresc animat cu stele și sextante** (Etapa 3 din `INTERFATA.md`) înainte ca Grilele, Imaginile și OSPE-ul să fie impecabile. Un arbore curat de Progres + „Zone slabe” acoperă 95% din utilitate cu 10% din cod.
- Rularea lui Opus 5.5 pe extracție mecanică Apis, OCR sau generare în buclă agentică de 50 de pași.
- Fine-tuning LoRA pe modele locale 9B (efort mare, fragil, depășit la următoarea generație de modele open-weights).

### Cum arată Luna 2+ (sustenabilitate cu 0 abonamente scumpe)
- **Studiul zilnic:** **100% offline, 0 tokeni, 0 USD/lună** (Grile, Imagini, OSPE, Lexic, Date, Dicționar, Progres — toate rulează local din `cognito.db`).
- **Ingestia unui material nou:** Script Python local (PyMuPDF/Docling) + 1 apel structurat GPT/Gemini standard + 1 verificare oarbă a celuilalt model = **~40k–80k tokeni/capitol** (sub 0,20 USD echivalent / intră lejer în abonamente standard).
- **Predare Corvus & întrebări ad-hoc:** Chat standard (GPT/Gemini/Claude obișnuit) conectat la MCP-ul `cognito` (citește sub 2k tokeni de stare, nu 50k de jurnale).

---

## 3. Ecosistemul celor 3 AI + AI Local (Mac M5 16GB + PC RTX 3080 10GB)

### Critica tranșantă a protocolului 3/3 și a cozii actuale
Modelul curent (`Predare.md`: 3 verificări obligatorii de la Codex + Gravity + Claude, cu dovezi citate și aplicare blocată până la 3/3 + revizuire manuală Octopus) are **trei defecte fatale**:
1. **Disponibilitate zero la cotă:** Când 1 din 3 modele atinge limita (exact ce s-a întâmplat cu Claude la 1% pe 10.12), **toate reviziile se blochează la 2/3**.
2. **Cost triplu pentru randament marginal mic:** Pentru 85–90% din itemi, o cheie rezolvată independent de al doilea model coincide cu primul. Al treilea model arde tokeni doar ca să confirme evidența.
3. **Complexitate software nejustificată:** 2.062 de linii de cod de coordonare (`dirijor.py` + `predare.py`) au consumat deja peste 5 milioane de tokeni de debug.

### Protocolul nou recomandat: „1 + 1 + Script” (zero birocrație)
1. **Validare mecanică deterministă (0 tokeni, script Python):** Verifică structura JSON, 5 variante, 1–4 corecte, existența paginii, lipsa cuvintelor-trădare NBME („întotdeauna”, „niciodată”, „toate cele de mai sus”), echilibrul lungimilor, citat regăsit în OCR. Respinge automat erorile triviale înainte de a plăti un singur token de verificare.
2. **Producător (Model A) → Verificator orb (Model B, alt vendor):**
   - Model A primește pachetul pregătit și produce JSON-ul într-un **singur apel structurat** (sau batch de max 25 itemi), FĂRĂ explorare liberă de fișiere.
   - Model B primește itemii **fără cheie** (blind solving) + paginile/imaginile scurte (`p069.png`, nu căi de 90 de caractere!) și rezolvă independent.
3. **Regula de promovare automată:**
   - **Cheia A == Cheia B și 0 semnale critice** ⇒ **`verificat` automat** (scriptul aplică direct în `cognito.db`, fără blocaj și fără al treilea model!).
   - **Dezacord A ≠ B sau semnal OCR/fapt** ⇒ intră în fila scurtă **`disputat`** (10–15% din itemi), unde arbitrează Model C (sau Andrei în 20 secunde pe pagina reală).

### Distribuția clară a rolurilor

| Agent / Resursă | Rol în Luna 1 (cu Fable) | Rol în Luna 2+ (fără Fable) | Ce NU face |
|---|---|---|---|
| **Claude (Fable / Opus 5.5 → standard)** | Arhitectură Tyto v2, UX/UI, Imagini, OSPE, audit pedagogic, cazuri clinice grele, etaloane | Corvus (mecanisme grele), arbitraj pe itemii `disputat`, revizii punctuale | OCR, extracție mecanică Apis, rulare bucle de scripturi |
| **GPT / Codex** | Scripturi Python deterministe, migrare SQLite, teste, generare batch JSON (strict pachet fix!) | Producător principal grile/date + mentenanță cod mică | Sesiuni agentice libere cu 50 tool-calls (așa a ars 8,79M tokeni!) |
| **Gemini (Antigravity / Pro)** | Verificator vizual pe scanuri/PDF-uri/PPTX, extractor pe cursuri pline de imagini (Histo/Anatopat/Micro) | Verificator orb principal + procesare documente lungi multimodale | Scriere directă cu căi lungi nevalidate (folosește doar ID-uri scurte!) |
| **Scripturi Python (0 tokeni)** | Extracție text/imagini, validare NBME/schema, aplicare DB, backup comprimat, raportare stare | Identic — coloana vertebrală a sistemului | Judecată medicală sau reformulare semantică |

### AI Local: Realist, fără iluzii (MacBook M5 16GB + PC RTX 3080 10GB)
- **Limitele hardware reale:**
  - **Mac M5 16GB (memorie unificată):** După macOS + browser/app rămân **~8–10 GB** utili ⇒ rulează fluid modele **4B–9B (Q4/Q6)** cu `ctx` 4k–8k. Preferă ecosistemul nativ Apple Silicon (**`ml-explore/mlx-lm`** și **`Blaizzy/mlx-vlm`**) față de Ollama generic pentru viteză/RAM mai bună (la proba `apis-local-v2` pe `qwen3.5:9b`, 3 pagini au durat **167 sec — ~55 sec/pagină** și au clasificat greșit „articulară”, „palide”, „mâini scurte” drept `parte`).
  - **PC acasă (RTX 3080 10GB VRAM):** 10 GB VRAM este limita strictă CUDA ⇒ rulează excelent modele **7B–12B Q4_K_M** (sau **14B Q4** cu context 4k) la viteză de **3–5× mai mare** decât M5, expus privat și gratuit pe Mac/iPad prin **Tailscale** (fără port-forwarding). **Nu** încap modele 32B+ în VRAM (offload pe RAM = inutilizabil de lent).
- **4 utilizări cu ROI real pentru AI local (0 lei/lună):**
  1. **Conversie PDF/PPTX → Markdown + structură:** `docling-project/docling` (cu `VlmPipeline` pe `mlx-vlm` pe M5) sau `datalab-to/marker` pe RTX 3080, plus `PyMuPDF` pentru extragere rapidă de imagini native.
  2. **Transcriere audio de cursuri/LP-uri:** `ggml-org/whisper.cpp` (Metal pe M5 / CUDA pe RTX 3080) → transcript românesc curat local, fără cloud.
  3. **Căutare semantică cross-materii:** embeddings locale (`bge-m3` / `multilingual-e5`) stocate direct în `cognito.db` cu **`asg017/sqlite-vec`**.
  4. **Pre-filtrare verificabilă determinist:** propuneri de candidați Apis cu fragment exact din text (dar **fără etimologie și fără glose** — deja dovedit că 9B halucinează etimologii ca *delatio*, *phenos*).
- **Interzis pentru modele 4B–14B:** generare de grile medicale C–A, verificare factuală de medicină, etimologie greco-latină, evaluare de finețe clinică, fine-tuning LoRA prematur.

---

## 4. Decizia de arhitectură: O singură aplicație monolit-modulară vs. aplicații separate

**Poziție tranșantă: O SINGURĂ APLICAȚIE (Monolit Modular, local-first). Categoric NU aplicații separate.**

### De ce o singură aplicație (și de ce actualul Electron + `nou.html` 1.837 linii trebuie înlocuit acum)
1. **Un singur student o întreține (cu agenți AI):** Două aplicații (`Cognito/Aplicatia` + `Tyto-nou`) au produs deja drift, teste de paritate și confuzie. A separa Grile, Imagini și OSPE ar tripla mentenanța și ar rupe fluxul natural al studiului (din greșeala unei grile sau a unei stații OSPE trebuie să deschizi instant planșa, termenul Apis și pagina sursă).
2. **`nou.html` (1.837 linii vanilla JS inline) e la limita de colaps:** Fără TypeScript și componente modulare, adăugarea unui canvas pan/zoom cu poligoane (Imagini) și a unui motor de stații cu etape și checklist (OSPE) va transforma fișierul într-un monolit de 5.000+ linii pe care agenții îl vor strica la fiecare editare.
3. **Electron nu merge pe iPad/tabletă** (și Electron 45.6.2 deja dă `SIGABRT` la pornirea CLI).

### Arhitectura recomandată (Mac astăzi + iPad mâine, zero costuri recurente)
```
┌───────────────────────────────────────────────────────────────────┐
│  Frontend Unic: Vite + TypeScript + Preact/React (sau Svelte 5)  │
│  Module independente: /start · /grile · /imagini · /ospe         │
│                       /lexic · /dictionar · /progres · /semnalari │
└───────────────────────────────┬───────────────────────────────────┘
                                │ HTTP/JSON local (localhost:8765 / Tailscale)
┌───────────────────────────────▼───────────────────────────────────┐
│  Backend Local Unic (~350 linii Python FastAPI sau Node/Fastify)  │
│  • Singurul writer pe Cognito/Date/cognito.db (SQLite WAL)        │
│  • Randare pagini PDF cu PyMuPDF (elimină osascript + ObjC!)      │
│  • Servire imagini optimizate (WebP/PNG) din Date/Media/          │
│  • Căutare rapidă (FTS5 + opțional sqlite-vec)                    │
└───────────────────────────────────────────────────────────────────┘
```
- **Pe Mac:** Rulează ca aplicație curată în **Tauri v2** (~10 MB, `WKWebView` nativ, fără Chromium duplicat) sau chiar **PWA instalată** (fără build-uri grele Electron).
- **Pe iPad / tabletă (fără 99 USD/an Apple Developer inițial!):** Când Mac-ul e pornit acasă/pe Wi-Fi, iPad-ul deschide `http://mac-andrei.local:8765` (sau prin **Tailscale** din facultate/bibliotecă) ca **PWA Fullscreen („Add to Home Screen”)** cu suport complet touch + Apple Pencil pe planșe! Când Andrei va dori 100% offline pe iPad fără Mac pornit, **același frontend Vite+TS** se împachetează direct cu **`tauri-apps/tauri` v2 (iOS/iPadOS + `tauri-plugin-sql`)** sau snapshot SQLite-WASM/OPFS.
- **Avantaj colateral uriaș:** Un singur backend API elimină definitiv problema lacătelor concurente între aplicație și scripturile Python!

---

## 5. Cele 3 implementări majore cerute

### 5.1 Fixarea UX/UI Tyto nou — Chirurgie directă pe cele 7 semnalări din `semnalari.jsonl`

Inspecția codului real din `Tyto-nou/nou.html` și a itemilor din `cognito.db` explică **exact** fiecare nemulțumire a lui Andrei:

| # | Semnalarea lui Andrei (`semnalari.jsonl`) | Cauza exactă din cod (`Tyto-nou/nou.html` / DB) | Fix concret și verificabil |
|---|---|---|---|
| **1** | *„Nu mi place tipografia, se citeste greu.”* (`progres`) | `--disp: "Cormorant Garamond"` (L16) folosit la titluri, enunțuri (`prompt.long`, L123) și **italic de 16.5px pe justificări (L139!)**, peste fundal bej-gri `#ECE7DB` cu text secundar `#6B6862`. | **Elimină `Cormorant Garamond` din toate ecranele de studiu!** Folosește **`Atkinson Hyperlegible`** (deja prezent în `fonturi/`!) sau `Inter` / `system-ui` (16–17px, `line-height: 1.58`, zero italic pe explicații), carduri curate cu contrast ridicat + **Dark Mode real** din ziua 1. |
| **2** | *„E foarte simplu startul. Banuiesc ca inca lipsesc pasi in dezvoltare.”* (`start`) | `showStart()` (L1110–1136) are doar 1 `<select>` mic, 1 buton negru și 3 butoane plate — zero vizibilitate pe materii, moduri (Imagini/OSPE/Grile/Lexic) și zone slabe. | **Dashboard orientat pe studiu (fără gamificare):** 1) Selector vizual de **Materie / Profil**; 2) Hero CTA „Continuă” cu progres exact; 3) Carduri de lansare rapidă pentru **Grile · Imagini · OSPE · Lexic/Date** cu acoperire reală (`10/90 testate · 4 greșite`); 4) Lista scurtă „Capitole cu cele mai multe greșeli”. |
| **3** | *„E greu de citit si meniu in sine este foarte greu de procesat. E prea fix, monoton si greu legibil. Depui mult efort ca sa vezi ce ai selectat ce nu. Ce e bine si ce e rau.”* (`g072`) | `aria-checked=true` (L130) schimbă fundalul de la `#FAF8F2` la `#FFFDF8` (**diferență insesizabilă de ~3%!**). Sidebar fix 196px + topbar + 6 file = monotonie și zgomot în test. | 1) **Stare „Selectat” inconfundabilă:** fundal albastru-cerneală tintat (`rgba(37,99,235,0.10)`), bordură `2px` colorată, checkbox/literă plină + semn clar. 2) **Focus Mode automat în test:** sidebar colapsabil la un buton discret, lăsând ecranul aerisit. |
| **4** | *„Stai mult sa vezi daca e corect sau daca e gresit. Ar lipsi un enumerator sau ceva direct. Ca asa vezi tot pe verde si nu stii. Mai ales ca gresit si corect is ambele in acelasi context find defapt corecte”* (`g060`) | **BUG CRITIC UX la L1672:** `<span class="${bine ? "okv" : "badv"}">${v.corecta ? "Corectă" : "Greșită"}...${bine ? " ✓" : " ✗"}</span>`. Când o variantă e **FALSĂ și nebifată**, `bine === true` ⇒ apare **VERDE „Greșită, n-ai bifat-o ✓”**! Pe `g060` (rezolvată corect), toate 5 variantele au ieșit VERZI cu `✓`! | **Separă „adevărul variantei” de „acțiunea studentului” în 4 stări vizuale distincte:**<br>• **Corect bifat:** verde deschis + `✓ Adevărată · Ai bifat`<br>• **Fals corect exclus:** **gri neutru estompat (NICIODATĂ verde!)**, compact pe 1 linie (`Falsă · Exclusă corect`)<br>• **Fals bifat greșit:** roșu/coral + `✗ Falsă · Ai bifat greșit`<br>• **Corect omis:** portocaliu/amber + `! Adevărată · Ai omis`<br>+ **Enumerator direct sus** (`Corecte: A, B, D · Ai bifat: A, B, D`). |
| **5** | *„acum mi am dat seama, de ce e pe rang B si care cum ii?”* (`g090`) | L1638 afișează sec `rangul B` fără legendă, fără tooltip și fără opțiune de filtrare pe rang la începutul rundei. | 1) Badge explicit cu sens (`Rang B · Capcane & excepții`) + popover la clic cu scara completă D→SS. 2) **Filtru rapid de rang** la pornire („D–C bază” / „D–B examen” / „B–A avansat”), respectând `Tyto §2`. |
| **6** | *„Totul e foarte liniar si trebuie sa cobori ca sa vezi rezultatul. Trebuie ceva mai interactiv si legibil.”* (`g013`) | După verificare, toate 5 variantele se expandează simultan cu justificări, împingând `#gfb` (verdictul `Corect`/`Greșit` + `Pasul decisiv`) **sub fold**, obligând la scroll. | **Verdict Above-the-Fold (0 scroll):** 1) Bannerul mare de verdict (`✓ CORECT` / `✗ GREȘIT` + chip-uri litere) apare **SUS**, imediat sub enunț! 2) **Progressive disclosure:** se expandează automat doar variantele greșite/omise (restul au toggle rapid / tasta `J`). 3) Pe desktop lat, **split-pane**: stânga întrebarea + opțiuni, dreapta explicația / pasul decisiv / pagina sursă. |
| **7** | *„La grilele gresite nu mi place explicatia. Nu prea iti dai seama in ce ai gresit.”* (`g008`) | `pas_decisiv` din DB e scris în limbaj de autor/verificator (*„Elementele obligatorii sunt la p. 8. Rangul de dedesubt confundă...”*), iar justificările sunt telegrame fără legătură cu ce a bifat greșit studentul. | 1) **Bloc dinamic „Unde ai greșit”** generat în UI din diff (`Ai bifat greșit: D` + motivul direct; `Ai omis: A, B, E` + motivul direct). 2) În schema itemilor, separă `nota_verificator` (internă) de **`explicatie_student`** (2 propoziții clare: mecanismul + contrastul „X vs Y”). |

### 5.2 Modulul Interactiv pe Imagini (Histologie, Anatomie, Microbiologie, Anatopatologie, Genetică)
- **Regula nenegociabilă:** **0 imagini generate AI.** Sursa 100% reală: extragere automată din `Biblioteca/Anul II/` (avem deja **64 imagini** în `Anatopatologie/...pptx`, **38 imagini** în `Farmacologie M2`, **13 imagini** în `Embriologie LP2`, plus preparatele din PDF-urile de `Histologie LP 4–5`, `Microbiologie LP 03–06`, cariogramele din `Pașcanu`/`Csep`) + atlase deschise/locale ale lui Andrei.
- **Un singur motor vizual, 4 moduri de antrenament:**
  1. **Ocluzie (Image Occlusion — „Hide All, Guess One”):** Mascare peste etichetele unei scheme/planșe (Anatomie, Embriologie, sinapse Farmacologie, curbe Fiziologie).
  2. **Identificare pe pin / contur (Spot OSPE):** Săgeată/contur pe preparat neetichetat → studentul identifică structura, țesutul, colorația sau anomalia (scris liber sau alegere).
  3. **Găsește structura (Click-to-locate):** „Apasă pe celula parafoliculară / corpusculul Barr / zona de necroză” → validare geometrică în poligon (ideal cu Apple Pencil pe iPad!).
  4. **Antrenament perceptiv (Perceptual Learning Drill):** Răspuns rapid pe **exemplare diferite** (nu aceeași poză memorată!) pentru recunoaștere de modele (colorații H&E vs. PAS vs. Masson, Gram+/−, tipuri de țesut, cariograme), urmat de **overlay AMBOSS-style** care luminează trăsătura diagnostică.
- **Model de date curat în SQLite (imagini pe disc în `Date/Media/`, NICIODATĂ blob în DB):**
  - `imagini(id, sursa_id, pagina_slide, materie, fisier_relativ, latime, inaltime, modalitate, coloratie, marire, descriere_expert, licenta)`
  - `regiuni_imagine(id, imagine_id, forma_tip, coordonate_norm_json, eticheta, element_apis_id, cerinta_id, indiciu_vizual, explicatie)` — coordonate normalizate `[0..1]` pentru compatibilitate perfectă Mac + iPad.
- **Autorare fără chin:** 1) Script Python extrage automat imaginile + textul slide-ului/legendei adiacente; 2) **Editor vizual integrat în Tyto** (`Konva.js` sau SVG overlay cu pan/zoom) unde Andrei desenează poligoane/casete/pin-uri în < 60 secunde și le leagă de Dicționarul Apis. (Rezervăm `OpenSeadragon` + `Annotorious` doar dacă/când importă lame gigapixel WSI).

### 5.3 Modulul OSPE / OSCE (Stații practice & cazuri clinice — aliniat UMFST)
- **Active deja prezente în `Biblioteca/Anul II/`:** **6 cazuri clinice complete** în `Fiziopatologie/LP 2 & LP 3` (Meningită bacteriană cu *S. pneumoniae*, Angină streptococică, Hipertermie, Hipotermie, Sindrom febril prelungit, Infecție virală respiratorie) + LP-urile practice de Microbiologie, Histologie, Genetică, Anatopatologie și Fiziologie.
- **Fluxul unei stații (100% funcțional offline, fără API scump):**
  1. **Fișa de ușă (Door Note):** Scenariu scurt + sarcină precisă + **cronometru OPȚIONAL** (implicit *Oprit — mod studiu*, conform `Nucleu §0`; *Pornit 3/5/8 min* în *Mod Simulare OSPE/OSCE*).
  2. **Dezvăluire progresivă pe etape (Key Feature / Unfolding Case):**
     - *Etapa 1 (Date inițiale / Anamneză / Preparat):* Studentul formulează ipotezele, întrebarile esențiale sau descrierea preparatului.
     - *Etapa 2 (Investigații / Imagini — refolosește direct viewer-ul din Modulul Imagini!):* Buletin analize (cu valori normale de referință), frotiu/lamă/cariogramă/CT → interpretare + decizie critică (inclusiv întrebări de tip *Script Concordance*: „cum modifică noul rezultat ipoteza ta?”).
     - *Etapa 3 (Diagnostic pozitiv / Mecanism / Conduită / Sfat genetic).*
  3. **Barem / Checklist structurat (tip UMFST):** Răspunsul-model apare lângă răspunsul scris al lui Andrei, împărțit în **6–12 pași verificabili**, dintre care 2–3 marcați **`CRITIC`** (omisiunea lor pică stația). Andrei își bifează onest pașii (`Făcut / Parțial / Omis`), iar scorul + lacunele intră direct în `incercari`/`stari`!
  4. **Extensie opțională (când vrea simulare conversațională):** Buton „Antrenează anamneza cu pacient AI” (poate rula pe chat standard sau local Ollama/Whisper, fără a bloca modulul de bază offline).
- **Schema SQLite:** `statii_ospe(id, materie, tip_ospe_osce, titlu, durata_sec, door_note, sursa_id)`, `statie_etape(id, statie_id, ordine, titlu, continut_md, imagine_id, intrebare, tip_raspuns)`, `statie_barem(id, statie_id, etapa_id, criteriu, puncte, critic_bool, explicatie)`.

---

## 6. Acoperirea tuturor celor 8 materii din Anul II (Strategie diferențiată)

**Greșeala de evitat:** aplicarea aceluiași pipeline greu („OCR + 90 grile/capitol”) pe toate materiile. Fiecare disciplină cere instrumentul ei optim:

| Materie (`Biblioteca/Anul II/`) | Materiale reale disponibile azi | Modul primar (80% din valoare) | Modul secundar | Ce NU merită făcut |
|---|---|---|---|---|
| **1. Genetică medicală** | 3 PDF-uri (92 MB: Pașcanu, Bănescu, Csep caiet LP) | **Grile D–B** (deja 271 verificate) + **OSPE** (cariograme, formule, calcule din Csep) | **Imagini** (benzi G/Q/FISH, anomalii cromozomiale) | Grile pe fiecare frază din Bănescu + Pașcanu în paralel |
| **2. Fiziopatologie** | **6 cazuri clinice** (`.doc`/`.docx`) + 4 PPTX (120 slide-uri) | **OSPE/OSCE** (toate 6 cazurile!) + **Corvus** (lanțuri cauzale) | Grile **C–A** pe mecanisme & interpretare analize | Sute de grile D de memorare mecanică |
| **3. Histologie** | 2 PDF-uri LP (LP 4 endocrine, LP 5 conjunctiv — 10 MB) | **Imagini (Pin + Perceptual Drill + Ocluzie)** cu colorație și mărire | **OSPE lamă** (organ + structură + funcție) | Grile pur text care descriu verbal poze nevăzute |
| **4. Microbiologie** | Curs 1 + 6 LP PDF (recoltare, morfologie, cultivare, Ag-Ac, paraziți) + 2 poze `Intrebari.jpeg` | **Imagini** (frotiuri, colonii, paraziți) + **OSPE laborator** (algoritm diagnostic + antibiogramă) | **Date (Liste/Nume)** (medii, colorații) + grile din `Intrebari.jpeg` | Explicații Corvus lungi pentru liste pur tabelare |
| **5. Anatopatologie** | 1 PPTX uriaș (**35 MB, 55 slide-uri, 64 imagini** — Tulburări hemodinamice) | **Imagini** (cele 64 poze macro/microscopice reale!) + **OSPE piesă** | Grile **C–B** morfoclinice (leziune ↔ mecanism) | Carduri text fără piesă macro/microscopică |
| **6. Farmacologie** | 2 PDF M1 + DOCX & PPTX M2 (**38 imagini** — Neurotransmițători, stimulante) | **Corvus** (PK/PD, receptori) + **Date (Nume/Liste)** + **Grile C–B intercalate** pe clase apropiate | **Imagini** (ocluzie pe scheme de sinapsă și receptori) | Studiu neintercalat pe clase (risc confuzie #1) |
| **7. Fiziologie** | Curs 1 + LP 1, 2, 3 PDF | **Corvus** (mecanisme & feedback) + **Grile C–A de perturbare** („ce se întâmplă dacă…”) | **Imagini pe curbe/grafice** + **Date (Cifre)** (valori normale) | Memorare de definiții fără relații cauzale |
| **8. Embriologie** | LP2 DOCX (Arcurile faringiene, **13 imagini**) | **Imagini (Ocluzie pe scheme embrionare)** + **Date (Tabele/Liste derivate)** | Grile scurte B pe anomalii congenitale | Text lung fără matricea derivatelor |

---

## 7. Anticiparea cerințelor viitoare ale lui Andrei

Din tiparele reale observate (`Nucleu §0`, cele 7 erori recurente din `Harta_consolidata.md`, `semnalari.jsonl`, pozele `Intrebari.jpeg` din `Microbiologie/LP`, `Cognito_Testeri/`):

### În 2 săptămâni (imediat ce studiază zilnic)
1. **Dark Mode / Temă de noapte** (studiu seara/noaptea).
2. **Mod „Rapid pre-LP / pre-colocviu”:** selecție ad-hoc de 10–20 itemi + „doar greșelile mele de ieri”, fără a reconfigura profiluri.
3. **Undo / Editare rapidă & Notă personală pe item:** după incidentul cu cele 59 de citiri bifate din greșeală, va cere „Anulează” peste tot + un câmp mic „Nota mea / confuzia mea” pe grilă/imagine.
4. **„Aruncă o poză → devine planșă/item”** (deja face poze cu telefonul la LP-uri, ex. `Intrebari.jpeg`).
5. **Tabele contrastive automate „X vs. Y”** la greșeli (adresează direct erorile #1, #5 și #6 din `Harta_consolidata.md`: confuzii de termeni vecini, mărimi vs. raporturi, cromozomi vs. cromatide).

### În 2 luni (Sesiune + Semestrul 2)
1. **iPad / tabletă cu Apple Pencil** (pentru Imagini și Grile în deplasare / bibliotecă).
2. **Revenire inteligentă fără anxietate (FSRS invizibil):** La 1.500+ itemi pe 8 materii, simplul „verificat o dată / confirmat” nu mai detectează ce s-a uitat acum 6 săptămâni. Soluția: **`ts-fsrs` rulează în fundal ca motor de prioritizare** când apasă „Testează-mă”, **cu zero contoare zilnice și zero restanțe** (păstrând integral decizia din `Principii_invatare.md`).
3. **Simulare reală de examen UMFST:** 50–100 grile, timer, reguli configurabile de punctaj pe materie, analiză post-examen pe capitole.
4. **Transcriere audio de cursuri** (Whisper local) → rezumat + extragere repere ale profesorului.

### În Anii III–VI (Clinic, Rezidențiat, Cercetare — obiectivul declarat în `Nucleu §0`)
1. **Concepte transversale multi-materie (Knowledge Graph):** O patologie (ex. *meningită pneumococică*, *insuficiență cardiacă*) leagă simultan Microbiologie + Fiziopatologie + Farmacologie + Anatopatologie + Clinică — deci în `cognito.db` trebuie tabel de etichete transversale `concepte_transversale` / `etichete`, nu izolare rigidă pe o singură carte!
2. **Modul „Cercetare / Rang S–SS”:** Analiză critică de articole (PubMed MCP + interpretare grafice/studii clinice + design experimental + bias-uri statistice), servind direct obiectivul lui Andrei de a deveni cercetător.
3. **OSCE clinic complet + imagistică reală (ECG, Rx, CT, spirometrie)** și export de pachete curate pentru colegi (`Cognito_Testeri`) sau viitorul canal de YouTube.

---

## 8. Reorganizarea fișierelor și a datelor (ieftin la tokeni, ușor pentru Andrei)

### Probleme actuale de curățat
- 128 MB de backup-uri necomprimate în `Sistem/.copii/` (90 de fișiere), 31 MB de resturi în `Lucru/`, 270 KB de jurnale/changelog-uri neîmpachetate, două aplicații Electron (`Aplicatia/` și `Tyto-nou/`), fișiere cu versiuni în nume (`Nucleu_v1.26.md` → sparge referințe la fiecare edit).

### Structura țintă recomandată
```text
/Users/andrei/Desktop/Medicina/
├── Biblioteca/                  # Read-only: sursele originale (Ani / Materii)
└── Cognito/
    ├── AGENTS.md                # Max 35 linii (~400 tokeni): hartă + reguli de intrare
    ├── .ignore                  # Exclude Date/Media, _Arhiva, Lucru, node_modules
    ├── Date/                    # SINGURA sursă de adevăr
    │   ├── cognito.db           # SQLite WAL unificat (grile, apis, date, lexic, imagini,
    │   │                        #   ospe, incercari, stari_fsrs, semnalari, vec0)
    │   ├── harta.md             # Harta cunoașterii (Corvus)
    │   └── Media/               # Imagini optimizate WebP/PNG pe <materie>/
    ├── App/                     # SINGURA aplicație Tyto v2 (frontend/ + server/ + tauri/)
    ├── CLI/                     # Pachet Python curat `cognito` + server MCP (~250 linii)
    ├── Protocoale/              # Nume stabile în Git (fără _vX.Y în nume!), comprimate < 40 KB
    │   ├── Nucleu.md
    │   ├── Corvus.md
    │   ├── Tyto.md
    │   ├── Apis.md
    │   └── Principii_invatare.md
    ├── Echipa/
    │   ├── Stare.md             # Auto-generat din cognito.db (< 30 linii, ~400 tokeni)
    │   ├── Roadmap.md           # Priorități clare (înlocuiește De_facut + propuneri risipite)
    │   └── Jurnal.md            # Rotație automată la 150 linii → _Arhiva/
    ├── Lucru/                   # Temporar, auto-șters după import (în .ignore)
    └── _Arhiva/                 # Backup-uri SQLite comprimate (.db.gz, ultimele 10 + 1/săpt.),
                                 #   vechea Aplicatia/, Changelog vechi, jurnale arhivate
```
- **Câștig măsurat pe tokeni:** Pornirea unui agent scade de la **30k–60k tokeni** la **< 3k tokeni** (`AGENTS.md` + `Stare.md` + 1 apel MCP).
- **MCP `cognito` minimal (5 unelte):** `status`, `search`, `prepare_batch`, `validate_batch`, `apply_batch` — aceeași interfață pentru Claude Code, Codex și Antigravity.

---

## 9. Resurse externe verificate & Tehnici de studiu bazate pe dovezi

### Repo-uri GitHub și stack-uri verificate
- **Spaced Repetition invizibil:** [`open-spaced-repetition/ts-fsrs`](https://github.com/open-spaced-repetition/ts-fsrs) — implementare TypeScript oficială FSRS (FSRS-5/6), ideală ca motor invizibil de sortare fără UI de scadențe.
- **Imagini interactive & zoom:** [`konvajs/konva`](https://github.com/konvajs/konva) (canvas 2D ușor pentru ocluzii, poligoane, pin-uri pe desktop + touch iPad); [`openseadragon/openseadragon`](https://github.com/openseadragon/openseadragon) + [`annotorious/annotorious`](https://github.com/annotorious/annotorious) (pentru lame digitale gigapixel WSI în viitor); [`ankitects/anki`](https://github.com/ankitects/anki) (referință pentru modelul nativ de Image Occlusion, succesorul `glutanimate/image-occlusion-enhanced`).
- **OSCE / Cazuri clinice:** [`igembitsky/virtual-standardized-patient`](https://github.com/igembitsky/virtual-standardized-patient) (simulator OSCE open-source offline cu Ollama); [`NafisSam/osce-tutor`](https://github.com/NafisSam/osce-tutor) (referință checklist scoring); [`olab/Open-Labyrinth`](https://github.com/olab/Open-Labyrinth) (referință cazuri clinice ramificate).
- **Documente, OCR, AI local & căutare:** [`docling-project/docling`](https://github.com/docling-project/docling) (suportă `VlmPipeline` pe Apple Silicon cu `mlx-vlm`), [`datalab-to/marker`](https://github.com/datalab-to/marker), [`ml-explore/mlx-lm`](https://github.com/ml-explore/mlx-lm), [`Blaizzy/mlx-vlm`](https://github.com/Blaizzy/mlx-vlm), [`ggml-org/whisper.cpp`](https://github.com/ggml-org/whisper.cpp), [`asg017/sqlite-vec`](https://github.com/asg017/sqlite-vec) (căutare vectorială direct în SQLite).
- **App cross-platform Mac + iPad:** [`tauri-apps/tauri`](https://github.com/tauri-apps/tauri) (v2: macOS + iOS/iPadOS + `tauri-plugin-sql`).

### Ce copiem vs. ce evităm de la aplicațiile etalon
- **AMBOSS:** Copiază *overlay-ul vizual toggle-able* pe imagini (arată/ascunde conturul și reperele diagnostice) și *explicațiile individuale pe opțiune*. Evită supraîncărcarea editorială.
- **UWorld:** Copiază *obiectivul educațional de 2 rânduri* + *tabelele contrastive* pe perechi care se confundă.
- **Anki:** Copiază *„Hide All, Guess One”* la ocluzii. Evită definitiv coada zilnică de scadențe și anxietatea backlog-ului.

### Ce merită ADĂUGAT în `Principii_invatare.md` (bazat pe dovezi)
1. **Învățarea perceptivă (Perceptual Learning Modules — Kellman; Krasne et al. în histopatologie/ECG; Evered et al. în citopatologie):** Efect mare în recunoașterea vizuală medicală — necesită **exemplare multiple și variate** ale aceleiași entități + feedback vizual imediat cu evidențierea trăsăturilor diagnostice (nu memorarea unei singure poze!).
2. **Key Feature Problems (Bordage) & Script Concordance Testing (Charlin et al.):** Metode validate pentru raționamentul clinic și decizii sub incertitudine — fundația exactă a modulului OSPE/OSCE și a rangurilor B–A.
3. **Cazuri contrastive (Contrasting Cases):** Prezentarea simultană a perechilor care se confundă (ex. nondisjuncție anafaza I vs. II, edem transsudat vs. exsudat) într-un mini-tabel de 3 criterii diferențiatoare, imediat după o greșeală.
4. **Calibrarea încrederii / Efectul de hipercorecție** (deja trecut ca „de implementat” în `Principii_invatare.md` — un simplu toggle opțional `Sigur / Ghicesc` înainte de `Verifică`, cu impact direct pe eroarea recurentă #7 a lui Andrei).

**De evitat în continuare:** imagini AI decorative (efect de seducție/încărcare cognitivă), recitire pasivă, grile cu negație, gamificare artificială.

---

## 10. Checklist executabil pentru Fable mâine (Primele 48 de ore + Go/No-Go)

### Faza 0 · Ore 0–4 — Decizii cu Andrei & „Stop Hemoragia”
- [ ] **3 decizii tranșante cu Andrei (max 20 min):**
  1. Confirmare arhitectură **Aplicație Unică** (Vite+TS + server local Python/Node peste SQLite WAL, accesibilă și de pe iPad ca PWA) vs. păstrare Electron.
  2. Confirmare **înghețare definitivă** a consensului 3/3 și a dezvoltării `dirijor.py`/`predare.py` → trecere la **„1+1+Script”**.
  3. Confirmare **amânare Atlas ceresc** (Etapa 3) până după Grile UX + Imagini + OSPE.
- [ ] Arhivare sigură (cu verificare backup) a celor 90 de copii din `Sistem/.copii/` (păstrăm ultimele 5 comprimate) și a resturilor vechi din `Lucru/`.

### Faza 1 · Ore 4–20 — Chirurgie UX/UI pe Grile & Start (rezolvarea 100% a `semnalari.jsonl`)
- [ ] Schelet curat `App/` (Vite + TypeScript + componentizare clară) conectat la un server API local citind/scriind `cognito.db` în mod WAL (cu PyMuPDF pentru „Vezi pagina”).
- [ ] **Tipografie + Temă:** `Atkinson Hyperlegible` / `Manrope` / `system-ui`, zero `Cormorant Garamond` în ecrane de studiu, contrast ≥ 7:1 + **Dark Mode** funcțional.
- [ ] **Fix bug `okv` + 4 stări vizuale + Verdict SUS fără scroll + Progressive Disclosure** (doar greșelile/omisiunile expandate implicit) + bloc „Unde ai greșit”.
- [ ] **Legendă + filtru ranguri** + **Start dashboard** (materii, moduri, zone slabe) + **buton „Anulează citire”** (și curățarea celor 59 de citiri greșite din Cap. I).
- **CRITERIU GO / NO-GO #1 (Ora 20):** Andrei face **20 de grile reale** (10 Cap. I + 10 Cap. II). Dacă nu confirmă că **toate 7 semnalările** sunt rezolvate (citire ușoară, zero confuzie verde/roșu, zero scroll inutil), **NU se trece la Faza 2** — se iterează până trece!

### Faza 2 · Ore 20–36 — SQLite v2 + Pilot Modul Imagini
- [ ] Migrare schema `cognito.db` v2 (pe copie, cu test de paritate 100%): unificarea `registru_apis.json`, `date.json`, `lexic.json`, `incercari.jsonl` + tabelele `imagini`, `regiuni_imagine`, `statii_ospe`, `statie_etape`, `statie_barem`, `concepte_transversale`.
- [ ] Script Python de extracție automată imagini + legende din `Anatopatologie/Introducere 1...pptx` (64 imagini) și `Histologie/LP 4` & `LP 5`.
- [ ] Implementare **Viewer Imagini** (pan/zoom lin, metadate colorație/mărire, moduri **Ocluzie** + **Pin/Spot** + **Click-to-locate**) + **Editor vizual rapid** integrat în aplicație.
- [ ] Creare **5 planșe pilot reale** (2 Histologie, 2 Anatopatologie, 1 cariogramă Genetică).
- **CRITERIU GO / NO-GO #2 (Ora 36):** Andrei adnotează singur o planșă nouă în **< 90 secunde** și parcurge un drill vizual de 10 întrebări fără lag, cu zoom/pan fluid.

### Faza 3 · Ore 36–48 — Pilot Modul OSPE / OSCE + Validare End-to-End
- [ ] Implementare **Motor OSPE/OSCE** (Door Note, timer opțional, etape progresive cu imagini/analize integrate, checklist/barem cu pași **`CRITIC`**, auto-evaluare + salvare în `incercari`/`stari`).
- [ ] Popularea a **5 stații reale** din `Biblioteca/Anul II/`: **3 cazuri clinice** din `Fiziopatologie/LP 2 & LP 3` (Meningită bacteriană, Angină streptococică, Hipertermie) + **1 stație OSPE Histologie/Anatopatologie** + **1 stație OSPE Microbiologie**.
- **CRITERIU GO / NO-GO #3 (Ora 48):** Andrei parcurge 2 stații complete **100% offline** (inclusiv una pe iPad/browser prin Wi-Fi local) și confirmă utilitatea reală pentru LP/examen.

### Harta Săptămânilor 2–4 (cu Fable, pregătind Luna 2 fără el)
- **Săptămâna 2:** Dicționar curat, Bibliotecă, Progres (arbore + „Zone slabe” + tabele contrastive pe confuzii), import rapid de poză (`Intrebari.jpeg`), FSRS invizibil (`ts-fsrs`) în selecția rundelor, calibrare opțională `Sigur / Nesigur`.
- **Săptămâna 3:** Pipeline de ingestie ieftin **„1+1+Script”** + MCP `cognito` (~250 linii) + integrare Docling/PyMuPDF/Whisper/`sqlite-vec` pe Mac M5 & PC RTX 3080 (Tailscale) + populare conținut de bază pe **toate cele 8 materii din Anul II**.
- **Săptămâna 4 (Testul supraviețuirii — „Simulare Luna 2”):** Ingestia unui capitol/LP nou **fără Fable/Opus 5.5** (doar GPT/Gemini standard + local), verificarea consumului (**< 100k tokeni**), înghețarea versiunii **Tyto v2.0** și arhivarea definitivă a vechii `Aplicatia/`.
