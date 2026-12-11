# Registrul Strategic Cognito · Plan Complet pentru Sprintul de 1 Lună (Fable / Opus 5.5)

**Data:** 11 decembrie 2026  
**Autor:** Antigravity (Gemini 4 Neon — Audit complet & Plan principal)  
**Destinatari:** Andrei și Fable / Opus 5.5 (sesiunea de mâine, cu capacitate brută mare, **doar pentru 1 lună**)  
**Document complementar (a doua părere independentă):** `Cognito/Echipa/Registru_Opinie_2_2026-12-11.md`  
**Principiu de bază al lunii:** *În Luna 1 (capacitate brută mare) construim active permanente — arhitectură curată, fabrică automată ieftină, AI local funcțional și conținut verificat pentru toate materiile din semestru — astfel încât din Ziua 31 sistemul să ruleze sustenabil aproape gratuit, fără abonamentul mare.*

---

## 1. Audit Complet Cap-Coadă (Starea Reală la 11 Decembrie 2026)

### 1.1. Ce am construit și funcționează solid

| Componentă | Stare reală verificată | Cifre exacte din sistem |
|---|---|---|
| **Baza SQLite (`Sistem/cognito.db`)** | Schemă v4 (WAL, FK ON, FTS5, revizii, istoric fără ștergere fizică, vederi SQL). `registru.py` = 1.296 linii, `importa.py` = 504 linii (tranzacțional + `--proba` + `--recupereaza`). | `1` sursă (`pascanu2005`), `72` secțiuni, `284` cerințe, `315` itemi activi (**`271` verificați**, `44` nesiguri), `1.575` variante, `6` profiluri (Pașcanu cap. I–VI), `44` pagini OCR în FTS5 (doar I–IV). |
| **Dicționarul & Banca de date (JSON)** | `apis.py` (1.017 linii), `tyto.py` (1.399 linii), `harta.py` (913 linii). | `registru_apis.json`: **`1.067` elemente**, `8` loturi (`Farmacologie#1` pe pauză, `Genetică#1–#2` active, `#3–#7` în așteptare). `lexic.json`: `168` elemente lucrate (`81` stăpânite, `7` neclare), `42` runde istoric, `211+` linii `incercari.jsonl`. `date.json`: bancă comună activă. |
| **Harta cunoașterii (`Harta/`)** | Jurnal imuabil + consolidare automată (`harta.py`). | `14` blocuri, `49` concepte (`46` `[✓]`, `3` `[~]`, `0` `[✗]`), `7` tipare recurente de eroare documentate, `2` curiozități parcate. |
| **Aplicația Desktop (`Aplicatia/` + `Tyto-nou/`)** | Două aplicații Electron (`Tyto.app` pe `main` și `Tyto nou.app` pe `interfata-noua`), securizate (CSP strict, fără internet, sandbox). **`runde.js` (612 linii) a fost deja extras și e identic** pe ambele ramuri (`test_paritate.cjs` activ). | `Tyto nou` are Etapele 1–2 implementate (`Start`, `Teste` cu toate cele 6 moduri, panou sursă PDF via PDFKit, `⌘K`, `⌘⇧N`, `⌘⇧I`, `semnalari.jsonl`). `10` încercări reale pe grile (10 dec 16:43–17:17), `59` citiri (puse accidental la cap. I). |
| **Fabrica & Orchestrarea (`Echipa/` + `Sistem/`)** | `pregateste.py` (613 linii), `pachet_verificare.py` (519 linii), `dirijor.py` (912 linii, Pueue + reluare limită + `Consum.tsv` detaliat), `predare.py` (488 linii, flux liniar + verificare 3/3 testată pe copii). | `14` rulări în `Consum.tsv`; `9,78M` tokeni brut, dar ~95% din cache (~280k–500k tokeni reali). Producția e în pauză (`Echipa/PAUZA`). |
| **Protocoale & Pedagogie (`Protocoale/`)** | `Nucleu v1.26`, `Corvus v3.12`, `Tyto v1.32`, `Apis v1.33`, `Principii_invatare.md` (bazat pe meta-analize reale), `Ghidul_sistemului_de_studiu.md/.pdf`. | Coerente și mature; `Cognito_Testeri` are ediții RO și ES (doar Corvus, v1.17/v3.9). |
| **AI Local (`Sistem/local/`)** | Ollama instalat pe MacBook Air M5 (16 GB RAM), `qwen3.5:9b` + `apis-local-v2`. Evaluare pilot pe Pașcanu cap. IV (pp. 42, 44, 47): **`23/27` repere găsite**, `79/86` candidați validați în OCR, ~55 s/pagină. | `~/.cognito-venv` (Python 3.12) are deja `pymupdf`, `docling`, `marker`, `ocrmac`, plus CLI `tesseract`, `ocrmypdf`, `pueue`, `ccusage`, `agy`, `codex`, `claude`. |
| **Biblioteca (`Biblioteca/Anul II/`)** | **8 materii deja colectate (`186 MB`)**, din care aproape toate PDF-urile au deja strat de text! | ~1.100 pagini PDF + 7 prezentări `.pptx` + 8 documente `.doc`/`.docx` (detaliate în §6). |

### 1.2. Ce este blocat, incomplet sau defect (ce trebuie reparat imediat)

1. **Cele 7 semnalări critice ale lui Andrei din `Tyto nou` (`Sistem/semnalari.jsonl`, 10 dec 16:38–17:17) — DIAGNOSTIC EXACT ÎN COD:**
   - **Semnalarea #1 („Nu-mi place tipografia, se citește greu”):** `Tyto-nou/nou.html` folosește `Cormorant Garamond` (font display subțire cu contrast mare) pentru **enunțuri** (`.prompt`, `.prompt.long`), **justificări** (`.just` la `16.5px italic`!) și liste de dicționar. Este excelent pentru titluri mari (`36–56px`), dar obositor la citire rapidă de examen.
   - **Semnalarea #4 („Stai mult să vezi dacă e corect sau greșit... vezi tot pe verde și nu știi. Mai ales că greșit și corect îs ambele în același context fiind de fapt corecte”):** **BUG MAJOR DE DESIGN COGNITIV în `Tyto-nou/nou.html:1671–1672`!**
     - Când o variantă e FALSĂ și Andrei NU a bifat-o (`v.corecta === false`, `bif === false`), codul pune clasa `.okv` (**verde**) și scrie **`„Greșită, n-ai bifat-o ✓”` cu verde**!
     - Când o variantă e ADEVĂRATĂ și Andrei NU a bifat-o (`v.corecta === true`, `bif === false`), codul pune bordura `.right` (**verde**), dar textul `.badv` (**roșu**) `„Corectă, lipsea ✗”`!
     - **Cauza:** amestecă *valoarea de adevăr a afirmației* (Adevărat/Fals) cu *evaluarea alegerii studentului* (Bine/Greșit) folosind aceleași cuvinte și culori contradictorii.
   - **Semnalarea #3 („E greu de citit, meniul e prea fix, monoton... depui mult efort să vezi ce ai selectat, ce nu”):** La `nou.html:130`, starea selectată `.gopt[aria-checked=true]` schimbă fundalul din `#FAF8F2` în `#FFFDF8` (aproape invizibil, bej pe bej!). Lipsește un checkbox real, contrast ferm la selecție și un separator vizual clar între opțiuni.
   - **Semnalarea #6 („Totul e foarte liniar și trebuie să cobori ca să vezi rezultatul. Trebuie ceva mai interactiv și legibil”):** Blocul de verdict `#gfb` (Corect/Greșit + Pasul decisiv) stă **sub** toate cele 5 variante expandate cu justificări (`nou.html:1641, 1680`), obligând la scroll după fiecare răspuns.
   - **Semnalarea #7 („La grilele greșite nu-mi place explicația. Nu prea îți dai seama în ce ai greșit”):** Toate 5 variantele se expandează identic, cu text mic și mut; nu scoate în evidență imediat **diferența exactă** (ce ai bifat fals + ce ai omis adevărat) și **de ce** s-a rupt pasul decisiv.
   - **Semnalarea #5 („De ce e pe rang B și care cum îi?”):** Badge-ul `rangul B` (`nou.html:1638`) nu explică ce înseamnă D/C/B/A/S (nici la clic, nici legendă discretă) și nu există filtru rapid de rang la pornirea rundei.
   - **Semnalarea #2 („E foarte simplu startul”):** Startul are doar un buton și trei micro-butoane; îi lipsește un rezumat vizual util al bibliografiei active (progres pe zone, greșeli de atacat, opțiune de filtru rang / mod OSPE / Planșe).

2. **Restanțe de date și cod:**
   - **Genetică:** `44` grile nesigure (`41` în cap. VI după eșecul `11b`/`11c` cu căile lungi; `3` în III–IV: `c3:g011` FRAXE de refăcut, `c4:g020`, `c4:g034`), auditul independent al celor `88` de enunțuri reformulate de Gemini (cap. II–IV), lipsa paginilor cap. V–VI (pp. 51–78) din indexul `FTS5` (`texte` are doar 44 pagini, I–IV), plus restul cărții Pașcanu (pp. 79–166), Bănescu 2015 (256p) și OCR pe Csép 2021 (96p scanate).
   - **Citiri greșite:** `59` de citiri marcate accidental la cap. I — lipsesc `registru.py citiri anuleaza` și butonul „Anulează”.
   - **Fragmentarea datelor (5 surse de adevăr):** `cognito.db` + `registru_apis.json` + `date.json` + `lexic.json`/`incercari.jsonl` + `Harta/*.md` + `semnalari.jsonl`. Etapa a doua din `REGISTRU.md` (unificarea în SQLite) nu e făcută.
   - **Loturile mamut Apis:** `Farmacologie#1` (`458` elemente) și `Genetică#1` (`445` elemente) sunt prea mari față de principiul bucăților mici.
   - **Limitarea schemei `cerinte.element`:** o cerință poate lega un singur ID Apis (ex. `r04` leagă doar `homogametic`, pierzând `heterogametic`). Necesită tabel M:N `cerinta_elemente`.
   - **Divergența `Aplicatia/` vs `Tyto-nou/`:** două worktree-uri, `AGENTS.md` necomise pe ambele, `fisiere.js` deja diferit (+92 linii în `Tyto-nou`), Etapele 3–5 din `INTERFATA.md` neimplementate.
   - **Zgomot în folder (`196 MB` în `Cognito/`):** `128 MB` în `Sistem/.copii/` (90 copii), `31 MB` în `Lucru/` (19 foldere vechi), `15 MB` în `Echipa/`, `16 MB` în `Aplicatia/` (prototipuri vechi).
   - **Inconsistențe de protocol și documentație:** `Octopus_instructiuni.md` descrie încă sistemul vechi (2 asistenți, fără `Echipa/`, `cognito.db`, `importa.py`, `Tyto nou`); `Ghidul` încă descrie instalarea ca artifact Claude; modulele `★ FUNDAMENTAL` din `Corvus` nu sunt folosite nicăieri (`0` în `Harta_consolidata.md`).
   - **Dezechilibrul principal:** `19.299` linii de cod + zeci de revizii de protocol vs. doar `10` încercări reale de grile în `cognito.db`.

---

## 2. Profilul lui Andrei și Anticiparea Cerințelor Viitoare

Pe baza `Nucleu §0`, `Harta_consolidata.md` (cele 7 tipare recurente de eroare și curiozitățile parcate), `Principii_invatare.md`, `INTERFATA.md`, `Jurnal.md` și `semnalari.jsonl`, se conturează un profil foarte clar:

- **Motivație și stil cognitiv:** Ambiție intelectuală rară (vrea înțelegere mecanistică profundă până la principii prime + țintește cercetarea/Faza 3), dar baze fragmentate și tendință de a se pierde în „de ce”-uri înainte de aplicare sau de a construi infrastructura în locul studiului.
- **Tipare de eroare deja măsurate în `Harta_consolidata.md`:** (1) confundă termeni apropiați fonetic/funcțional, (2) confundă mărimea pe unitate cu totalul (`k1` vs viteza), (3) confundă mărimi diferite cu același număr (`10 nm` vs `10:1`), (4) confundă ce numără o notație (cromozomi vs cromatide), (5) presupune reguli automate în loc să deducă din mecanism, (6) nimerește răspunsul cu justificare inversă/imprecisă.
- **Sensibilități UX nenegociabile:** Zero toleranță pentru fricțiune administrativă, monotonie vizuală, tipografie obositoare sau gamification ieftin (streaks, puncte, due-counts). Iubește estetica rafinată de instrument științific (atlas / schițe tehnice) în ramă, dar **claritate chirurgicală și contrast maxim** în momentul exercițiului.

### Ce vei cere aproape sigur în următoarele 2 săptămâni – 12 luni (de pregătit arhitectural ACUM)

1. **Acces pe tabletă / iPad (chiar în luna 1–2):** Să exersezi Grile, Lexic și Planșe interactive pe canapea, la bibliotecă sau pe hol înainte de LP, cu sincronizare instantanee pe același `cognito.db`.
2. **Diagnostic personal al propriilor capcane („De ce greșesc eu repetat?”):** Nu doar procent de scor, ci grupare automată a greșelilor pe tiparele tale (ex. *confuzie unități/mărimi*, *generalizare fără excepție*, *răspuns sigur dar greșit*).
3. **Modul Vocal / Examen Oral & OSCE:** La UMFST multe examene practice și clinice sunt orale. Vei vrea să vorbești răspunsul (STT local cu Whisper, în română) și să primești evaluarea lanțului cauzal / checklist-ului OSCE fără să tastezi paragrafe întregi.
4. **Comparator între surse („Ce aduce nou cursul / Bănescu / Robbins față de ce am făcut deja?”):** Când treci de la carte LP la curs sau la un tratat internațional, vei vrea un diff semantic pe secțiune, nu să citești 40 de pagini din care știi 75%.
5. **Simulare fidelă UMFST + Generator de dovadă pentru contestații:** Reguli exacte de punctaj UMFST (complement simplu/multiplu, praguri), seif separat pentru subiectele reale nevăzute și export rapid de pasaj + pagină + literatură (PubMed) când un barem pare greșit.
6. **Tranziția preclinic → clinic (Anul III–VI, Semiologie, Rezidențiat, USMLE):** *Illness Scripts* (fișe structurate de boală/sindrom), tabele de diagnostic diferențial contrastiv, interpretare ECG/analize/radiologie și Faza 2 („Cum știm?” → experimentul-cheie din literatură).
7. **Mod Demo / Export curat pentru `Cognito_Testeri` și YouTube:** Un mod care exportă aplicația sau o bază demo fără datele tale personale și fără munca manuală de întreținere a versiunilor RO/ES.

---

## 3. Decizia de Arhitectură: O Singură Aplicație sau Aplicații Separate?

### Verdict ferm: **O SINGURĂ APLICAȚIE pentru tine, construită intern ca MONOLIT MODULAR (cu punte locală PWA pentru tabletă)**

| Opțiune | Verdict | De ce |
|---|---|---|
| **Aplicații separate** (ex. Tyto Grile, Atlas Imagini, OSPE App, Dicționar) | **NU** | Distruge cel mai valoros activ al Cognito: **legătura instantanee**. Când greșești o lamă de histologie (OSPE) sau o grilă, trebuie ca într-un clic să deschizi fișa termenului, pagina reală din curs și o grilă țintită — fără să schimbi fereastra, fără să duplici lacăte SQLite și fără să întreții 3 codebase-uri. |
| **Monolit HTML gigant** (continuat ca un singur `nou.html` de 4.000+ linii) | **NU** | Deja la 1.837 linii costă mulți tokeni la editare, crește riscul de regresii și nu se poate împărți curat pe module noi (Planșe, OSPE, CBM). |
| **Monolit Modular Unic („Cognito / Tyto Studio”)** — Electron pe Mac + server local HTTP opțional pentru iPad/tabletă | **DA (Recomandat)** | **O singură aplicație**, **o singură bază SQLite (`cognito.db`)**, **o singură sursă de adevăr**, dar codul împărțit în module mici, independente (`50–250` linii fiecare), încărcate cu Vite/ES modules (fără framework greu obligatoriu — merge TypeScript/JS curat sau Preact/Svelte ușor, compilat offline într-un bundle local). |

**Cum rezolvă și problema iPad-ului FĂRĂ să rescriem aplicația (Electron nu rulează pe iPadOS!):**
- Pe Mac, rulezi **Electron** (`Tyto.app`) direct peste `Sistem/cognito.db` prin `node:sqlite` (zero rețea externă).
- Adăugăm un comutator opțional **„Mod Tabletă (LAN / Tailscale)”** în Electron (un micro-server HTTP/WebSocket local Node pe `127.0.0.1` sau pe IP-ul privat Tailscale, protejat de un PIN de 6 cifre).
- Pe iPad deschizi Safari → *Add to Home Screen* → rulezi **exact aceeași interfață** și **exact același `cognito.db`** aflat pe Mac (sau, offline, citești snapshot-ul cu sincronizare append-only a `incercari`). Zero cost de întreținere dublă, zero migrare riscantă în Tauri/Rust în Luna 1!

---

## 4. Ecosistemul Multi-AI (3 AI Cloud + AI Local) & Strategia „Doar o Lună”

### 4.1. Regula de aur a ecosistemului: **Verificare proporțională cu riscul (eliminăm birocrația)**

Protocolul actual de verificare `3/3` din `predare.py` e valoros pentru decizii de arhitectură, dar **ucide viteza** dacă e aplicat la orice schimbare mică sau la fiecare lot. Propunem 3 trepte clare:

- **Nivel 0 (Determinist, 0 tokeni):** Scripturi Python/Node (`importa.py --proba`, linter NBME, verificare OCR/pagini, teste unitare/jsdom). Nu consumă niciun AI.
- **Nivel 1 (Cross-check 2 modele, producție standard):** Modelul A produce → scripturile validează mecanic → Modelul B fixează cheia oarbă și verifică. Dacă există consens și 0 semnale critice → **auto-promovare** (cu sondaj aleatoriu 10% pentru control).
- **Nivel 2 (Audit 3/3 sau decizie Fable + Andrei):** Doar pentru modificări de schemă SQLite, reguli de scor, protocoale `Nucleu/Tyto/Corvus` sau dezacorduri de fond între verificatori.

### 4.2. Matricea rolurilor (Luna 1 vs. Luna 2+)

| Engine | Rol în **Luna 1 (Sprint Capacitate Mare)** | Rol în **Luna 2+ (Fără abonamentul mare)** |
|---|---|---|
| **Fable / Opus 5.5** *(capacitate mare 30 zile)* | **Arhitect-șef & Constructor de active grele:** Refactor UX Tyto, unificare SQLite Etapa 2, motor Planșe Interactive + OSPE/OSCE, generare itemi grei (Rang B/A/S, cazuri clinice integrate, bareme OSPE/OSCE), aliniere protocoale & MCP Cognito. | Revine pe tier standard / rar: doar decizii grele de protocol, cazuri S/SS și audituri punctuale. |
| **GPT / Codex** | **Tutorele Corvus** (preferința ta!) + **Inginer implementare/teste paralele** + **Producător/Verificator cross-model** (verifică ce produce Gemini/Fable; scrie teste automate, migrări și scripturi Python/JS). | Tutore Corvus + mentenanță cod + jumătate din producția/verificarea capitolelor noi. |
| **Gemini 4 Neon (`agy` / Antigravity)** | **Motor Multimodal & Verificator de Volum:** Ingestie PDF/PPTX cu multe imagini (Histologie, Microbiologie, Anatopatologie, Fiziologie), verificare oarbă a grilelor pe scanuri reale, fan-out paralel pe capitole (`run_workflow`), propunere de zone/etichete pe imagini reale. | Verificator principal cross-model + ingestie multimodală (cotă separată Google AI Pro). |
| **AI Local — MacBook Air M5 (16 GB) + PC acasă (RTX 3080 10 GB)** | **Construit și calibrat în Săptămânile 2–3**, apoi preia toată munca repetitivă cu 0 tokeni cloud. | **Coloana vertebrală zilnică:** extracție candidați Apis, verificare vizuală OCR/tabele (`mlx-vlm`), căutare semantică & deduplicare (`sqlite-vec`), transcriere vocală OSPE/oral (`mlx-whisper`), drafturi pe RTX 3080 via Tailscale. |

### 4.3. Cum implementăm și folosim AI Local MAI INTELIGENT (Realist, fără iluzii)

Hardware real confirmat: **MacBook Air M5 (16 GB RAM unificat, la cămin)** + **PC de acasă (RTX 3080 10 GB VRAM, Ryzen 9 5900X, 96 GB RAM, 2× NVMe)**. **Nu merită Mac Studio acum** — cu optimizarea fluxului + Tailscale spre RTX 3080 economisești peste 2.500 €.

1. **Pe MacBook Air M5 (16 GB) — trecere pe MLX nativ + Ollama:**
   - **Rulează doar câte un model local odată** (buget RAM max 8–9 GB, ca macOS + Electron să nu facă swap).
   - **Rol 1 — Extracție candidați Apis (`apis-local`):** Păstrăm ce a mers deja (`qwen3.5:9b`, `23/27` repere, `0` halucinații datorită verificării deterministe în OCR!), dar îl trecem pe **`mlx-lm`** (4-bit) — pe Apple Silicon e cu 25–45% mai rapid decât Ollama și consumă mai puțină memorie. *LoRA:* merită antrenat cu `mlx_lm.lora` abia după ce adunăm ~100–150 exemple validate din **3+ materii** (Genetică + Microbiologie + Farmacologie), nu doar pe 15 fragmente dintr-o carte!
   - **Rol 2 — Verificator vizual local pentru tabele, exponenți și figuri (`mlx-vlm`):** În loc să trimiți 40 de PNG-uri la cloud pentru a verifica `10⁻⁴` sau un tabel OCR, rulezi local `mlx-community/Qwen2.5-VL-3B-Instruct-4bit` (sau `Qwen3-VL-4B-4bit`, ~2.5–3 GB RAM) sau `mlx-community/medgemma-1.5-4b-it-4bit` strict pe paginile marcate în `Semnalari.tsv`!
   - **Rol 3 — Căutare semantică & Deduplicare la 0 tokeni (`sqlite-vec` + embeddings locale):** Cu `nomic-embed-text` sau `bge-m3` (multilingv, excelent pe română medicală, ~1.2 GB RAM) indexăm toate secțiunile, cerințele, termenii Apis și grilele în `cognito.db`. Când adaugi o carte nouă (ex. Bănescu 2015 peste Pașcanu 2005), sistemul calculează instant ce paragrafe sunt **deja acoperite** și ce aduce **nou**, reducând cu 40–60% volumul trimis la modelele cloud!
   - **Rol 4 — Dictare vocală locală pentru OSPE/Oral (`mlx-whisper`):** Răspunzi oral la un caz Fiziopatologie sau la o barieră Corvus → transcriere instantanee în română offline, fără API plătit.
   - **Rol 5 — Linter determinist pre-cloud (0 AI!):** Script Python care prinde mecanic greșelile clasice înainte de orice model cloud (absoluți „întotdeauna/niciodată”, trimiteri la „tabel/figură/pagina” în enunț, lungimi disproporționate ale variantelor, dubluri exacte/fuzzy).

2. **Pe PC-ul de acasă (RTX 3080 10 GB VRAM + 96 GB RAM) — Nod de noapte prin Tailscale:**
   - Instalezi **Tailscale** pe ambele mașini (gratuit pentru uz personal, VPN privat WireGuard fără port forwarding), expui Ollama pe Tailnet (`OLLAMA_HOST=0.0.0.0:11434`) și setezi Wake-on-LAN / program de pornire.
   - Ce rulează pe PC-ul de acasă:
     - Modele de **12B–14B Q4** (`qwen3.5:14b`, `gemma3:12b`) pentru curățarea OCR-ului, structurarea PPTX/DOCX, generarea de drafturi pentru definiții/glose Apis (verificate apoi rapid de un model mare) și extragere de date din casete.
     - Conversie grea de PDF-uri scanate (**Docling** cu `tableformer` + **Marker/Surya** + **OCRmyPDF `ron+eng`**) — nu încălzește MacBook Air-ul fără ventilator!
     - Antrenare QLoRA nocturnă dacă evaluarea pe setul etalon demonstrează câștig real.

3. **Linia roșie (ce NU face AI local):** Nu generează și nu validează singur chei de grile B/A/S, nici raționamente clinice OSCE sau etimologii greco-latine (deja dovedit la proba p. 51: a greșit etimologiile frecvent).

---

## 5. Cele 3 Implementări Majore (Specificatii Realiste, Gata pentru Fable)

### 5.1. Refactor UX/UI „Tyto Studio” (rezolvarea tuturor celor 7 semnalări din `semnalari.jsonl`)

Înainte de orice modul nou, reparăm exact fricțiunile reale semnalate de Andrei:

1. **Tipografie lizibilă (Adio `Cormorant Garamond` în text funcțional):**
   - `Cormorant Garamond` rămâne **strict** pentru titluri decorative de copertă (`Start`, titlu de capitol, gravuri de atlas).
   - **Întrebările, variantele, justificările și dicționarul** trec pe **Atkinson Hyperlegible** (deja inclus în `fonturi/`!) sau **Manrope** (`15.5–17px`, `line-height: 1.55`, fără italic pe justificări!). Contrast > 8:1.
   - Adăugăm **Temă de Noapte** (`--bg: #16181D`, text `#ECE9E2`) cu comutator `⌘⇧D`, esențială pentru sesiunile de seară (lucrezi frecvent noaptea — dovadă: timestamp-urile din `Jurnal.md` și `semnalari.jsonl`!).
2. **Eliminarea confuziei „Verde = Greșită” (matrice clară 2×2 pe fiecare variantă):**
   - Fiecare variantă primește o etichetă vizuală clară, fără ambiguitate:
     - **Adevărată · ai bifat-o** → **Verde solid** (`✓ Corect ales`)
     - **Adevărată · ai omis-o** → **Chihlimbar/Portocaliu intens** (`! Omisă — era adevărată`)
     - **Falsă · ai bifat-o greșit** → **Roșu sanguină** (`✗ Greșit bifată — era falsă`)
     - **Falsă · corect nebifată** → **Gri neutru discret** (`— Falsă, ignorată corect`, colapsată implicit, expandabilă la clic!)
   - **Rezultat:** dintr-o privire de **0,3 secunde** vezi exact ce ai greșit (doar chihlimbar + roșu ies în evidență!), fără „verde care scrie Greșită”.
3. **Verdictul & Eroarea sus, nu jos (Zero Scroll!):**
   - Imediat după `Verifică`, în partea de SUS a cardului apare un **Banner Compact de Verdict** (ex. `GREȘIT · Ai omis C, ai bifat greșit E · Corecte: A, B, C`) + **Pasul decisiv** + buton `Vezi pagina p. 17`.
   - Justificările pentru variantele **greșite/omise** sunt deschise și evidențiate automat; celelalte au un toggle `Arată toate cele 5 justificări`.
4. **Selecție imposibil de ratat:** Checkbox explicit în stânga literei `A–E`, fundal clar distinct la selecție (nu bej pe bej) + bară subțire laterală de accent.
5. **Ranguri transparente și filtrabile:** Badge-ul de rang (`D`, `C`, `B`, `A`, `S`) are cod de culoare discret + tooltip/popover la clic cu descrierea protocolului (`Tyto §2`), iar pe `Start` și în `Teste` ai un selector rapid de rang (ex. `Toate` / `Doar D–C` / `Doar B–A`).
6. **Start cu utilitate reală (păstrând „o singură acțiune principală”):** Păstrăm butonul principal `Testează-mă (Enter)`, dar sub el arătăm un **Panou de Stare Compact**: acoperirea profilului (citit / testat / confirmat), **top 2 capcane recente**, și acces 1-clic la `Grile` · `Planșe` · `OSPE` · `Lexic/Date`.
7. **Unificarea `Tyto-nou` în `Aplicatia/`:** Odată ce noile ecrane trec testele și proba ta, `interfata-noua` devine `main` și dispare dublarea `Tyto.app` / `Tyto nou.app`!

### 5.2. Modulul „Planșe Interactive” (Imagini: Anatomie, Histologie, Microbiologie, Anatopatologie, Genetică)

Respectăm regula fermă din `INTERFATA.md` §9: **ZERO imagini anatomice/histologice generate de AI în exerciții punctate**. Folosim exclusiv imagini reale (extrase din PDF-urile/PPTX-urile tale din `Biblioteca/` + atlase cu licență deschisă).

- **3 tipuri de interacțiune progresivă (pe aceeași imagine):**
  1. **Explorează (cu zoom fin):** Pan + zoom pe trackpad/touch, etichete comutabile pe straturi, păstrând **fidelitatea absolută a colorației** (H&E, Giemsa, Gram, Ziehl-Neelsen — cu eticheta colorației și mărirea afișate clar) și tonurile de gri reale la radiografii.
  2. **Ocluzie de etichete (stil Anki Image Occlusion, dar automatizat!):** Pentru scheme și figuri deja etichetate din cursuri/PDF-uri (ex. Fig. 2 Pașcanu cromozomi, scheme Fiziologie/Embriologie), un script cu `PyMuPDF` detectează automat casetele de text (`page.get_text("words")`) și propune măști dreptunghiulare normalizate `0..1`. Aplicația ascunde o etichetă sau toate etichetele și te testează (alegere 4 variante → scriere liberă).
  3. **Pin-Drop / Poligon (Identificare pe imagine curată):** Pentru histologie, microbiologie, anatomie, cariograme, anatopatologie — *„Apasă pe celulele parafoliculare C”* sau *„Indică centromerul / banda de deleție”* sau *„Ce structură e marcată cu săgeata?”*. Hit-testing pe poligon/punct în coordonate normalizate `[0..1]` (rezistă la orice zoom și la ecran de iPad!).
- **Tehnologie verificată (GitHub, offline în Electron):**
  - Pentru planșe standard (figuri PDF/PPTX, 1–4 MP): **SVG Overlay peste `<img>` cu pan/zoom (CSS transform / Panzoom)** — ultraușor, <200 linii JS, zero latență, editabil rapid direct în aplicație (mod *Editor de Planșe* cu un clic: adaugi poligon sau pin în 15 secunde!).
  - Pentru lame histologice/patologice de rezoluție foarte mare (WSI / Deep Zoom): **`OpenSeadragon` + `@annotorious/openseadragon` (v3)** — standardul industrial open-source în patologia digitală, export nativ W3C Web Annotation JSON-LD.
- **Extensie minimă în SQLite (`cognito.db`, Migrarea 5):**
  ```sql
  CREATE TABLE planse (
    id TEXT PRIMARY KEY,
    sursa TEXT REFERENCES surse(id),
    sectiune TEXT REFERENCES sectiuni(id),
    pagina INTEGER,
    fisier_imagine TEXT NOT NULL,      -- cale relativă în Biblioteca/ sau Media/
    titlu TEXT NOT NULL,
    tip TEXT NOT NULL,                 -- 'histologie'|'anatomie'|'microbiologie'|'genetica'|'patologie'|'radiologie'|'schema'
    coloratie_sau_incidenta TEXT,      -- ex: 'H&E 40x', 'Giemsa bandare G', 'Gram', 'Rx PA'
    mod_implicit TEXT DEFAULT 'pin',   -- 'ocluzie'|'pin'|'identificare'
    stare TEXT DEFAULT 'nesigur',
    creat TEXT, modificat TEXT
  );

  CREATE TABLE regiuni_plansa (
    id TEXT PRIMARY KEY,
    plansa TEXT NOT NULL REFERENCES planse(id),
    cerinta TEXT REFERENCES cerinte(id),
    element_apis TEXT,                 -- legătură directă cu Dicționarul!
    eticheta TEXT NOT NULL,
    criteriu_recunoastere TEXT,        -- DE CE e structura asta (criteriu diagnostic, nu doar nume!)
    geometrie_tip TEXT NOT NULL,       -- 'rect'|'polygon'|'point'
    coordonate_json TEXT NOT NULL,     -- coordonate normalizate 0..1
    ordine INTEGER DEFAULT 0
  );
  ```
- **Flux realist de creare a planșelor (ca să nu stai tu să desenezi sute de poligoane):**
  - **Calea A (Semi-automată pentru figuri etichetate din PDF/PPTX):** Script Python extrage imaginile + bounding box-urile etichetelor din PDF/PPTX → generează direct măști de ocluzie → tu doar ștergi eventualele cutii inutile.
  - **Calea B (Asistată pentru preparate curate):** Gemini Neon extrage descrierea și criteriile de diagnostic din slide-urile de LP (ex. Histologie LP 4–5, Microbiologie LP 3–6), iar tu pui rapid 3–5 poligoane/pin-uri cu mouse-ul/Apple Pencil în **Editorul rapid din Tyto** (30 secunde per lamă — iar actul de a marca structura este în sine **învățare activă / Drawing Effect**!).

### 5.3. Modulul „Examen OSPE / OSCE” (Practic + Clinic)

În anul II ai **OSPE** (examene practice pe stații: lame histologice, frotiuri/culturi microbiologie, cariograme/pedigree genetică, piese/lame anatopatologie, grafice/ECG fiziologie), iar din anul III–VI **OSCE** (stații clinice cu anamneză, examinare, diagnostic diferențial, conduită). Deja ai **6 cazuri clinice reale** în `Biblioteca/Anul II/Fiziopatologie/LP 2` și `LP 3`!

- **Arhitectura unei sesiuni OSPE / OSCE în Tyto:**
  - **Circuit multi-stație:** 1–10 stații consecutive dintr-o materie sau mixte.
  - **Mod Antrenament (fără timer, respectând `Nucleu §0`)** vs. **Mod Simulare Examen (timer opțional pe stație, ex. 3–7 min, doar când îl pornești tu explicit!)**.
  - **5 tipuri de stații suportate:**
    1. `OSPE Vizual` — primești o planșă/lamă + 2–3 întrebări structurate: *(a) Identifică preparatul/organul, (b) Indică structura X pe imagine, (c) Dă 2 criterii morfologice + rol/patologie*.
    2. `OSPE Interpretare Date` — primești un cariotip/arbore genealogic (Genetică), un buletin de antibiogramă (Microbiologie) sau un ECG/spirometrie (Fiziologie) → scrii interpretarea în pași.
    3. `OSPE Procedură / Protocol` — pașii critici în ordine (ex. recoltare hemocultură, colorație Gram, cariotipare) + erori fatale.
    4. `OSCE Caz Clinic / Diagnostic` — vinietă progresivă (exact ca în `Fiziopatologie/LP 2–3`: anamneză → examen obiectiv → analize dezvăluite la cerere → diagnostic pozitiv + diferențial + mecanism fiziopatologic + conduită).
    5. `OSCE Interactiv (cu AI / Voce)` — opțional, pornești stația cu un agent (GPT Corvus / Fable / local Qwen+Whisper) în rol de pacient standardizat, iar la final răspunsul tău se punctează automat pe **baremul structurat (checklist)** din SQLite!
- **Schema SQLite pentru OSPE/OSCE (`cognito.db`, Migrarea 5):**
  ```sql
  CREATE TABLE statii_ospe (
    id TEXT PRIMARY KEY,
    tip TEXT NOT NULL,                 -- 'ospe_vizual'|'ospe_date'|'ospe_procedura'|'osce_caz'|'osce_interactiv'
    materie TEXT NOT NULL,
    profil TEXT REFERENCES profiluri(id),
    rang TEXT NOT NULL,                -- D, C, B, A, S
    titlu TEXT NOT NULL,
    durata_sec_recomandata INTEGER DEFAULT 300,
    enunt_scenar TEXT NOT NULL,        -- promptul stației
    materiale_json TEXT,               -- referințe la planse.id, tabele de analize, etape progresive
    model_raspuns TEXT,                -- răspunsul-model sintetic
    sursa TEXT REFERENCES surse(id),
    pagina INTEGER,
    stare TEXT DEFAULT 'nesigur',
    generat_de TEXT, verificat_de TEXT, creat TEXT
  );

  CREATE TABLE barem_ospe (
    id TEXT PRIMARY KEY,
    statie TEXT NOT NULL REFERENCES statii_ospe(id),
    ordine INTEGER NOT NULL,
    categorie TEXT NOT NULL,           -- 'obligatoriu'|'critic_siguranta'|'rationament'|'bonus'
    criteriu TEXT NOT NULL,            -- ex: "Menționează 3 probe de scaun în zile diferite"
    puncte INTEGER DEFAULT 1,
    cerinta TEXT REFERENCES cerinte(id)
  );

  CREATE TABLE incercari_ospe (
    id TEXT PRIMARY KEY,
    statie TEXT NOT NULL REFERENCES statii_ospe(id),
    mod TEXT NOT NULL,                 -- 'antrenament'|'simulare'
    raspuns_text TEXT,                 -- răspuns scris sau transcris din voce
    rezultat_barem_json TEXT,          -- per criteriu: bifat (0/1/2) + notă evaluator
    scor_obtinut REAL,
    scor_maxim REAL,
    critic_ratat INTEGER DEFAULT 0,    -- 1 dacă a ratat un criteriu 'critic_siguranta'!
    evaluator TEXT,                    -- 'auto'|'fable'|'gpt'|'gemini'|'local'
    timp_ms INTEGER,
    data TEXT NOT NULL
  );
  ```

---

## 6. Strategia pe Toate Materiile din Semestru (Cele 8 Materii din `Biblioteca/Anul II/`)

**Lecție critică:** Nu trata toate materiile la fel! Să faci 300 de grile identice pentru Histologie sau Embriologie e risipă — fiecare disciplină are propriul format optim de examen și propriul pipeline:

| Materie (stare în `Biblioteca/Anul II/`) | Volum real disponibil | Format prioritar în Cognito | Pipeline recomandat (Luna 1) |
|---|---|---|---|
| **1. Genetică medicală** (`93 MB`) | Pașcanu 2005 (170p, OCR gata; I–VI importate, pp. 79–166 rămase); Bănescu 2015 (256p, text ✓); Csép 2021 (96p, scanat fără text) | Grile D–B + Date + **OSPE Cariotip/Pedigree** + Diff Bănescu vs Pașcanu | **Săpt. 1:** Închide cap. VI + 3 grile I–IV + 88 enunțuri + index FTS5 V–VI. **Săpt. 2:** Restul Pașcanu (pp. 79–166) + OCR Csép 2021 + 6 stații OSPE (cariotip/FISH/pedigree). **Săpt. 3:** Diff semantic Bănescu 2015 (doar ce e nou!). |
| **2. Microbiologie** (`17 MB`) | Curs 1 (30p) + LP 1–6 (337p, **toate cu text ✓** + multe imagini + `Intrebari.jpeg`/2) | **Grile D–B** + **Planșe (Gram, culturi, paraziți)** + **OSPE Laborator** + Matrice Patogeni | **Săpt. 2:** Extragere text + imagini din LP 1–6 (`PyMuPDF`), loturi Apis mici (30–40 termeni/LP), grile pe LP 1–6 (inclusiv bazate pe `Intrebari.jpeg`), 8 planșe + 6 stații OSPE (diagnostic microbiologic + antibiogramă). |
| **3. Fiziopatologie** (`7.6 MB`) | LP 1–3 (4 `.pptx` + **6 cazuri clinice `.doc`/`.docx`**) | **Pilot OSCE Cazuri Clinice** + Lanțuri cauzale (**Corvus**) + Grile Rang C/B/A | **Săpt. 2:** Conversie `.pptx`/`.doc` → text structurat, transformarea celor 6 cazuri clinice reale (Meningită bacteriană, Sindrom febril prelungit, Angină streptococică, Hipertermie, Hipotermie, Infecție virală resp.) în **primele 6 stații OSCE** + grile integrate C/A! |
| **4. Histologie** (`10 MB`) | LP 4 (20p) + LP 5 (41p), **ambele cu text ✓ + microfotografii** | **Planșe Interactive (prioritate #1!)** + **OSPE Recunoaștere Lamă** + Liste criterii diagnostic | **Săpt. 3:** Extragere imagini reale de lame din LP 4–5 (păstrând colorația originală!), creare 12–15 planșe interactive + 6 stații OSPE („identifică țesutul + 2 criterii morfologice + funcția”), nu grile repetitive de umplutură! |
| **5. Farmacologie** (`13 MB`) | M1 curs 1 (57p) + lp 1 (17p, text ✓); M2 LP1 (`.docx` + `.pptx`); + lotul mamut `#1` (458 termeni) | **Spargere lot #1 în sub-loturi** + **Matrice Clase/Mecanisme/Reacții adverse** + Grile C/B/A | **Săpt. 1:** Sparge lotul #1 de 458 în sub-loturi tematice de ~35–45 elemente. **Săpt. 3:** Ingestie M1 + M2 în `cognito.db` + profil de examen + grile mecanistice C/B și cazuri de interacțiuni medicamentoase A. |
| **6. Fiziologie** (`10 MB`) | Curs 1 (36p, slide-uri cu 62 imagini!) + LP 1–3 (106p, text ✓) | **Corvus `[FUNDAMENTAL]`** (lanțuri fizico-chimice) + **Date/Formule** + **Planșe grafice/curbe** + OSPE | **Săpt. 3–4:** Ingestie Curs 1 + LP 1–3 (verificare vizuală Gemini pe slide-urile cu grafice), planșe interactive pe grafice/curbe fiziologice, grile C/B + 4 stații OSPE interpretare parametri. |
| **7. Anatopatologie** (`35 MB`) | `Introducere 1 Tulburari hemodinamice.pptx` (35 MB imagini macro/micro!) + `Neuro/` | **Planșe macro/micro** + Lanț `cauză → mecanism → leziune → consecințe` + OSPE | **Săpt. 4:** Script Python extrage slide-urile și imaginile macro/micro din `.pptx`, generează planșe cu leziuni reale + grile C/B + 4 stații OSPE. |
| **8. Embriologie** (`100 KB`) | `LP2 - Arcurile faringiene.docx` (+ materiale noi când le adaugi) | **Tabele de derivate (Liste/Nume)** + **Ocluzie pe diagrame** + Grile D/B | **Săpt. 4:** Ingestie rapidă `.docx` (tabelele derivatelor arcurilor faringiene sunt perfecte pentru modul `Liste` și `Nume` din Tyto + ocluzie de diagrame). |

*Notă realistă:* Pe măsură ce încarci cursuri/LP-uri noi din semestru în `Biblioteca/Anul II/`, **aceeași fabrică automată** (construită în Săptămânile 1–2) le va procesa cu 1 singură comandă (`cognito-ingest`) inclusiv după ce expiră luna de Fable!

---

## 7. Planul Complet pe 30 de Zile (Sprintul Fable / Opus 5.5 + Pregătirea pentru Ziua 31)

**Regulă nenegociabilă pe toată luna (Anti-Capcana Infrastructurii):**  
- **Andrei studiază zilnic minim 60–90 minute** pe materialele deja verificate (începând chiar din Ziua 1 pe Genetică I–V!), notând fricțiunile prin `⌘⇧N`.  
- **Agenții construiesc în paralel** (Fable = arhitectură/cod greu/OSPE/Rang B–A; Codex = teste/module/Corvus; Gemini = verificare imagini & pachete mari; Local AI = pre-procesare).

### Săptămâna 1 (Zilele 1–7) — Fundația, Deblocarea și UX-ul pe care CHIAR îți place să studiezi
- **Ziua 1–2 (P0 — Reparare UX Tyto & Deblocare Genetică):**
  - Fable revizuiește cele două registre (acesta + `Registru_Opinie_2`), decide cu tine lista scurtă de „Go/No-Go” și **repară imediat toate cele 7 semnalări din `semnalari.jsonl`** în Tyto (tipografie Atkinson/Manrope, temă de noapte, matrice clară 2×2 la variante fără „verde=greșită”, banner verdict sus, selecție cu contrast mare, tooltip + filtru de rang, buton „Anulează citirile” + anularea celor 59 de citiri de la cap. I).
  - În paralel, **Codex + Gemini** închid restanțele de Genetică: verificarea reală a cap. VI (41 grile, căi scurte deja reparate), cele 3 grile din III–IV (`c3:g011`, `c4:g020`, `c4:g034`), auditul celor 88 de enunțuri și spargerea lotului mamut `Farmacologie#1` (`458`) + `Genetică#1` (`445`).
  - **Curățenie structurală o singură dată:** mutăm `Sistem/.copii/` (`128 MB`) și `Lucru/` vechi (`31 MB`) în `Medicina/_backups/` și `Medicina/_cache/`, unim `Tyto-nou` în `Aplicatia/` (o singură aplicație oficială!), actualizăm `Octopus_instructiuni.md` și creăm `AGENT_BRIEF.md` (<120 linii).
- **Ziua 3–5 (Unificarea Datelor — SQLite Etapa 2 + Schema v5):**
  - Fable proiectează și implementează (cu teste de paritate scrise de Codex pe copii!) **Etapa 2 din `REGISTRU.md`**: migrarea `registru_apis.json`, `date.json`, `lexic.json`, `incercari.jsonl` și `semnalari.jsonl` în **`Sistem/cognito.db`** (cu export automat read-only JSON doar unde mai au nevoie scripturile de chat) + adăugarea tabelelor `cerinta_elemente` (M:N), `planse`, `regiuni_plansa`, `statii_ospe`, `barem_ospe`, `incercari_ospe` și câmpurile silent-FSRS + CBM (`certitudine`).
- **Ziua 6–7 (Modularizarea Aplicației + `cognito-mcp`):**
  - Fable sparge `nou.html` (1.837 linii) în module ES curate (`core/`, `modules/grile`, `modules/lexic`, `modules/dictionar`, `modules/progres`, `modules/biblioteca`), păstrând 100% offline/Electron + integrare **silent `ts-fsrs`** (fără due-counts!) și **Certainty-Based Marking (1/2/3)** opțional.
  - Construim **serverul unic `cognito-mcp` (cu `FastMCP`)** care expune `stare`, `cauta_fts_vec`, `pregateste_pachet`, `valideaza_import`, `raport_greseli` tuturor celor 3 AI (Claude/Fable, Codex, Gemini) + conectăm `pubmed-mcp-server`.
- **Criteriu de ieșire Săpt. 1:** Tu faci minim 150 de încercări reale pe Genetică I–VI în noul Tyto fără să-ți obosească ochii; 1 singură bază SQLite; 1 singură aplicație; consumul per capitol scade sub 60k tokeni reali.

### Săptămâna 2 (Zilele 8–14) — Planșe Interactive, Motor OSPE/OSCE v1 & Fabrica Multi-Format (PDF/PPTX/DOCX)
- **Ziua 8–10 (Modulul Planșe Interactive + Editor Rapid):**
  - Fable implementează modulul `modules/planse` în Tyto: **SVG overlay normalizat (`0..1`)** pentru ocluzie de etichete + pin-drop + poligon (cu pan/zoom trackpad + touch), **OpenSeadragon + Annotorious v3** pentru lame mari de histologie, fidelitate strictă a colorației și **Editor rapid in-app** (pui pin/poligon în 15 secunde).
  - Script Python (`extrage_material.py`) cu `PyMuPDF` + `python-pptx` + `python-docx` + `OCRmyPDF (ron+eng)` pentru a ingera automat **nu doar PDF-uri, ci și PPTX și DOC/DOCX** (inclusiv extragerea imaginilor reale din slide-uri și bounding-box-urilor etichetelor!).
- **Ziua 11–13 (Modulul Examen OSPE / OSCE v1):**
  - Fable implementează `modules/ospe` în Tyto: circuit multi-stație, mod Antrenament (fără timer) + mod Simulare (timer opțional), integrare directă cu `planse` (pentru OSPE vizual), checklist interactiv cu marcaje `critic_siguranta`, evaluare automată/asistată și salvare în `incercari_ospe`.
  - **Pilot real:** transformăm cele **6 cazuri clinice din `Fiziopatologie/LP 2–3`** în primele 6 stații OSCE + **6 stații OSPE Genetică** (cariotip/FISH/pedigree).
- **Ziua 14 (Producție în masă — Valul 1 de materii):**
  - Pornim fabrica automată pe **Microbiologie (LP 1–6)** și **restul Pașcanu (pp. 79–166)** + OCR pe **Csép 2021** (Codex/Fable produc, Gemini verifică oarbă pe imagini, `importa.py` publică).
- **Criteriu de ieșire Săpt. 2:** Ai parcurs minim 2 circuite OSPE/OSCE reale și 10+ planșe interactive; Microbiologie LP 1–6 și Genetică completă sunt în `cognito.db`.

### Săptămâna 3 (Zilele 15–21) — AI Local Inteligent, Restul Materiilor Semestrului & Mod Tabletă
- **Ziua 15–17 (Upgrade AI Local — M5 + RTX 3080 via Tailscale):**
  - Configurăm **`mlx-lm`** + **`mlx-vlm`** (`Qwen2.5-VL-3B-4bit` / `medgemma-1.5-4b-it-4bit`) + **`mlx-whisper`** pe MacBook Air M5.
  - Configurăm **`sqlite-vec` + embeddings locale (`bge-m3`)** în `cognito.db` → activăm funcția **„Ce aduce nou cartea asta față de ce știu deja?”** (probată imediat pe **Bănescu 2015 vs Pașcanu 2005**!).
  - Conectăm **PC-ul de acasă (RTX 3080)** prin **Tailscale** (`OLLAMA_HOST` privat) pentru batch-uri 14B + Docling/Marker/OCRmyPDF greu.
  - Extindem setul etalon `apis-local` la 3 materii (Genetică + Microbiologie + Farmacologie) și decidem pe cifre dacă merită un adaptor LoRA.
- **Ziua 18–20 (Valul 2 de materii — Histologie, Farmacologie, Fiziologie):**
  - **Histologie (LP 4–5):** 12–15 planșe interactive pe microfotografiile reale + 6 stații OSPE.
  - **Farmacologie (M1 + M2):** loturi sparte corect, matrice de clase/mecanisme, grile C/B/A + cazuri de interacțiuni.
  - **Fiziologie (Curs 1 + LP 1–3):** planșe pe grafice/curbe + grile C/B + 4 stații OSPE + pregătire hărți Corvus `[FUNDAMENTAL]`.
- **Ziua 21 (Mod Tabletă / iPad + Dicționar Etapa 4 + Bibliotecă Etapa 5):**
  - Implementăm serverul local LAN/Tailscale în Electron pentru accesul de pe iPad la exact aceeași interfață (cu autentificare PIN locală) + finalizăm Dicționarul pe o coloană cu „Vecini de sens” și „Apare în” (Etapa 4) și ecranul Bibliotecă (Etapa 5).
- **Criteriu de ieșire Săpt. 3:** 6 din 8 materii au conținut verificat în Tyto; funcționează căutarea hibridă FTS5 + `sqlite-vec`; AI local face extracția Apis, verificarea OCR și transcrierea vocală fără tokeni cloud.

### Săptămâna 4 (Zilele 22–30) — Auto-Îmbunătățire, Ultimele 2 Materii, Simulare & Pregătire „Ziua 31”
- **Ziua 22–24 (Valul 3 de materii + Cazuri Integrate Rang A/S):**
  - **Anatopatologie (35 MB PPTX):** extragere imagini macro/micro → 10 planșe + 4 stații OSPE + grile C/B.
  - **Embriologie (LP 2):** tabele derivate arcuri faringiene (`Liste`/`Nume`) + diagrame ocluzie.
  - **Fable Sprint Final pe Valoare Maximă:** generează **20–30 de cazuri integrate trans-disciplinare (Rang A — stil USMLE)** care leagă Genetică + Fiziopatologie + Microbiologie + Farmacologie + Fiziologie (exact lucrul pe care doar un model de frontieră cu capacitate mare îl face excelent și care rămâne în bancă pentru tot anul!).
- **Ziua 25–27 (Motorul de Auto-Îmbunătățire + Simulare UMFST):**
  - **Bucla de Auto-Îmbunătățire pentru Studiu:** script `diagnostic.py` analizează `incercari` + `certitudine (CBM)` + `incercari_ospe` → identifică automat cerințele greșite cu încredere mare și tiparele recurente → propune generarea **grilelor-surori (#2/#3)** doar unde chiar greșești!
  - **Bucla de Auto-Îmbunătățire pentru Fabrică:** `Promptfoo` pe un set fix de 15 itemi-etalon + log automat de respingeri în `pachet_verificare.py` care actualizează regulile de producție.
  - **Modul Simulare Examen UMFST:** punctaj real (configurabil per profil), seif separat pentru subiecte reale nevăzute, raport post-simulare pe secțiuni + export dovadă pentru contestații.
  - **Atlasul vizual (Etapa 3 din `INTERFATA.md`):** implementat **doar** într-o variantă curată, ușoară (SVG interactiv pe zonele capitolului cu date reale din `cognito.db`), FĂRĂ să consume zile întregi de polişat grafic.
- **Ziua 28–30 (Hardening „Ziua 31” — Sustenabilitate fără Fable):**
  - Testăm întregul ciclu de adăugare a unui capitol nou **FĂRĂ Fable** (doar Local AI + Codex + Gemini Neon), verificând costul real în `Consum.tsv` / `ccusage`.
  - Actualizăm `Ghidul_sistemului_de_studiu.md/.pdf`, protocoalele (`Nucleu`, `Tyto`, `Apis`, `Corvus`, `Principii_invatare.md`, `Octopus_instructiuni.md`) și scriptul automat de export pentru `Cognito_Testeri`.
  - Backup complet verificat + tag Git `v2.0-luna1`.

---

## 8. Reorganizarea Fișierelor și a Datelor (Pentru AI + Pentru Tine)

Problema de azi: `Cognito/` are `196 MB` (din care `159 MB` sunt backup-uri și foldere temporare!), există două worktree-uri (`Aplicatia/` și `Tyto-nou/`), 5 formate de stocare a stării și un `Jurnal.md` de 807 linii / 126 KB.

### Structura țintă propusă (curată, rapidă, ieftină la tokeni)

```text
Desktop/Medicina/
├── Biblioteca/                        ← SURSELE TALE IMUTABILE (nu le modifică niciun script)
│   └── Anul_II/                       ← structură pe ani/materii + manifest.json generat automat
│       ├── Genetica/
│       ├── Microbiologie/
│       ├── Histologie/
│       ├── Farmacologie/
│       ├── Fiziologie/
│       ├── Fiziopatologie/
│       ├── Anatopatologie/
│       └── Embriologie/
│
├── Cognito/                           ← PROIECTUL ACTIV (< 20 MB fără node_modules!)
│   ├── AGENT_BRIEF.md                 ← SINGURUL fișier citit la pornire de orice AI (<120 linii!)
│   ├── Ghidul_sistemului.md (+ .pdf)  ← Manualul tău, actualizat automat la release
│   ├── Date/                          ← O SINGURĂ SURSĂ DE ADEVĂR
│   │   ├── cognito.db                 ← SQLite unic: surse, cerințe, grile, Apis, Date, Lexic,
│   │   │                                 Planșe, OSPE/OSCE, încercări, stări FSRS, CBM, semnalări,
│   │   │                                 FTS5 + sqlite-vec!
│   │   ├── Media/                     ← Imagini extrase/decupate pentru Planșe & OSPE (cu hash)
│   │   └── Export_chat/               ← Snapshot-uri read-only generate automat pentru sesiuni chat
│   ├── Studiu/                        ← Ce citești TU ca om (Hărți & PDF-uri)
│   │   ├── Harta_cunoasterii.md
│   │   ├── Harta_consolidata.md
│   │   └── Materii/<Materie>/         ← Harta materiei.md, Casete.md, Date de examen.pdf
│   ├── Protocoale/                    ← Nucleu, Corvus, Tyto, Apis, Principii_invatare, Octopus, Changelog
│   ├── App/                           ← O SINGURĂ APLICAȚIE (Electron Mac + LAN/Tailscale PWA iPad)
│   │   ├── main/                      ← Electron main, preload, server local tabletă, DB bridge
│   │   ├── core/                      ← runde.js, fsrs.js, cbm.js, db-client.js (teste pure)
│   │   ├── modules/                   ← start/, grile/, lexic-date/, planse/, ospe/, dictionar/, progres/, biblioteca/
│   │   └── tests/                     ← jsdom + paritate + Electron smoke
│   ├── Engine/                        ← Scripturi Python + MCP + AI local
│   │   ├── db.py                      ← Modul UNIC de acces SQLite + migrări
│   │   ├── ingest/                    ← extrage_material.py (PDF/PPTX/DOCX), ocr.py, pregateste.py, importa.py
│   │   ├── verify/                    ← pachet_verificare.py, linter_nbme.py, diagnostic.py
│   │   ├── local/                     ← apis_mlx.py, vlm_verify.py, embed_vec.py, whisper_ro.py
│   │   ├── mcp_server.py              ← FastMCP: unelte uniforme pentru Fable, Codex și Gemini!
│   │   └── cli/                       ← harta.py, apis.py, tyto.py (fațade peste db.py)
│   └── Ops/                           ← Coordonare multi-agent (mică, rotită automat)
│       ├── Stare.md                   ← Generat automat (max 30 linii, include cotele & Pueue)
│       ├── De_facut.md                ← Backlog prioritizat (max 80 linii)
│       ├── Jurnal.md                  ← Doar ultimele 7 zile (arhivat automat săptămânal!)
│       ├── Consum.tsv                 ← Tokeni reali necache-uiți + cost/grilă validată
│       ├── dirijor.py & predare.py
│       └── Coada/                     ← Doar sarcinile active (cele încheiate se mută în _cache)
│
├── _cache/                            ← EFEMER (exclus din git, backup și căutări AI!)
│   ├── texte_ocr/                     ← Textele extrase p-NNN.txt + Semnalari.tsv
│   ├── lucru/                         ← Pachete temporare de producție/verificare + PNG-uri
│   └── loguri/                        ← Loguri Pueue, noapte.log
│
├── _backups/                          ← SINCRONIZAT GOOGLE DRIVE / TIME MACHINE
│   ├── db_auto/                       ← Ultimele 15 snapshot-uri automate cognito.db (rotite!)
│   └── arhive_manuale/                ← Zip-uri la borne majore
│
└── Cognito_Testeri/                   ← Generat printr-un singur script de build (RO/ES)
```

**De ce câștigă ambele tabere:**
- **Pentru AI-uri (reducere masivă de tokeni):** `Cognito/` scade de la `196 MB` la `< 20 MB`; `AGENT_BRIEF.md` + `mcp_server.py` elimină 80% din explorarea repetitivă a folderului și citirea de loguri; `db.py` elimină confuzia dintre 5 fișiere de stare.
- **Pentru tine:** știi instant că în `Biblioteca/` pui cursuri, în `Studiu/` vezi hărțile și PDF-urile, deschizi **o singură aplicație `Tyto.app`**, iar `_cache/` nu te încurcă niciodată.

---

## 9. Resurse Externe & GitHub Verificate (Ce Reutilizăm în Loc să Reinventăm)

Toate uneltele de mai jos sunt reale, open-source și verificate:

| Categorie | Repo / Unealtă | Cum ne ajută concret în Cognito |
|---|---|---|
| **Imagini & Histologie** | `openseadragon/openseadragon` + `annotorious/annotorious` (`@annotorious/openseadragon` v3) | Zoom profund pe lame histologice/patologice + poligoane W3C Web Annotation JSON-LD în coordonate exacte de pixel; suportă și plugin WebGPU Segment Anything. |
| **Reveniri inteligente** | `open-spaced-repetition/ts-fsrs` | Calculează silențios *Stability ($S$)* și *Retrievability ($R$)* din `incercari` pentru a ordona întrebările optime — **fără** a afișa vreodată liste stresante de scadențe! |
| **Căutare hibridă locală** | `asg017/sqlite-vec` + SQLite `FTS5` | Căutare semantică + lexicală într-un singur fișier `cognito.db` pentru deduplicare multi-carte și „ce aduce nou sursa asta?”. |
| **AI Local Apple Silicon** | `ml-explore/mlx-lm` & `Blaizzy/mlx-vlm` (+ `mlx-whisper`) | Rulează `Qwen3.5`, `Qwen2.5-VL`/`Qwen3-VL`, `MedGemma-1.5-4B` (4-bit) și Whisper RO nativ pe M5 16 GB, mai rapid și mai economic decât Ollama; suportă și LoRA local. |
| **Conectare PC RTX 3080** | `tailscale/tailscale` | VPN privat zero-config între MacBook Air (cămin) și RTX 3080 (acasă) pentru modele 14B și OCR greu noaptea. |
| **Interfață AI comună** | `jlowin/fastmcp` + `cyanheads/pubmed-mcp-server` | Expune `cognito.db` și biblioteca printr-un server MCP unic tuturor celor 3 AI + verificare automată curs vs. literatură în PubMed/MeSH. |
| **OCR & Parsare PDF** | `pymupdf/PyMuPDF` (`pymupdf4llm`), `ocrmypdf/OCRmyPDF` (`ron+eng`), `docling-project/docling`, `datalab-to/marker` | `PyMuPDF` pentru extragere rapidă text + imagini + bounding boxes etichete (deja instalat!); `OCRmyPDF ron+eng` pentru Csép 2021; `Docling`/`Marker` pe RTX 3080 pentru tabele grele. |
| **Evaluare & Telemetrie** | `promptfoo/promptfoo` + `ryoppippi/ccusage` + `Nukesor/pueue` | `Promptfoo` testează regresia prompturilor între modele; `ccusage` măsoară consumul real Claude/Codex/Gemini (deja instalat!); `pueue` gestionează coada (deja instalat!). |
| **Atlase & Referințe deschise** | `Z-Anatomy/Models-of-human-anatomy` (CC BY-SA 4.0 / BodyParts3D), **OpenStax Anatomy & Physiology** (CC BY), **University of Michigan Virtual Microscopy**, **PathologyOutlines** | Surse verificate, legale, cu anatomie și histologie reală pentru planșe suplimentare când cursurile nu au imagini clare. |
| **Inspirație de produs** | **AMBOSS** (tooltip-uri inline + overlay pe imagini), **Anki Image Occlusion Enhanced**, **Geeky Medics** (checklist-uri OSCE cu flaguri de siguranță), **UCL LAPT** (Certainty-Based Marking) | Preluăm mecanismele demonstrate cu efect real și respingem complet gamification-ul și scadențele rigide. |

---

## 10. Recomandări de Tehnici de Studiu Noi (Pentru `Principii_invatare.md`)

Fiecare propunere trece filtrul strict al proiectului (dovezi empirice reale, populație/limite declarate, mod de măsurare):

1. **Certainty-Based Marking — CBM (Tony Gardner-Medwin, UCL Medical School; Butterfield & Metcalfe 2001 — efectul de hipercorecție):**
   - *Cum intră în Tyto:* Înainte/la trimitere apeși opțional o tastă: `1` (ghicit), `2` (probabil), `3` (sigur).
   - *De ce e aur la Medicină:* O greșeală făcută cu certitudine `3` („eram sigur!”) semnalează o **concepție greșită periculoasă**, dar cercetările arată că tocmai aceste erori se corectează cel mai durabil după feedback (*hypercorrection effect*). Aplicația îți afișează separat „Erori cu certitudine mare” — cel mai rapid levier de creștere a notei.
2. **Illness Scripts & Tabele Contrastive de Diagnostic (Schmidt & Rikers 2007; Charlin):**
   - *Cum intră:* Pentru sindroamele genetice (Down/Edwards/Patau/Turner/Klinefelter), bacterii/paraziți (Microbiologie) și sindroame clinice (Fiziopatologie), generăm fișe structurate în 3 blocuri fixe: *(1) Factori predispozanți/Etiologie, (2) Insult fiziopatologic/Mecanism, (3) Consecințe clinice & criterii diferențiatoare*. Se studiază în perechi care se confundă (*contrastive cases*).
3. **Script Concordance Testing — SCT (Charlin et al., validat în educația medicală):**
   - *Cum intră:* Format nou opțional la Tyto **Rang A / S**: primești o vinietă scurtă + o ipoteză diagnostică + o informație nouă (un rezultat de laborator/imagistică) și alegi pe scala `-2 ... +2` cum modifică acea informație probabilitatea ipotezei. Antrenează exact raționamentul clinic în condiții de incertitudine.
4. **Reînvățare Succesivă Silențioasă (`ts-fsrs` fără due-lists; Rawson & Dunlosky 2013):**
   - Păstrează avantajul matematic maxim al FSRS (reîntoarce itemul exact când probabilitatea de reamintire scade spre ~85%) **fără** a-ți arăta vreodată „Ai 147 de carduri restante azi!”.
5. **Efectul de Desenare / Adnotare Activă (Wammes, Meade & Fernandes 2016 — *The Drawing Effect*):**
   - Chiar actul de a pune 3–4 pin-uri / poligoane pe o lamă reală de histologie sau pe o schemă din curs în Editorul rapid din Tyto și de a scrie în 5 cuvinte *criteriul vizual* produce o codare dublă (vizuală + motorie + semantică) mult peste citirea pasivă a legendei.
6. **Etichetarea Personală a Tiparelor de Eroare + Practică Deliberată (Ericsson):**
   - Când greșești o grilă sau o stație OSPE, alegi opțional cu 1 clic **de ce** ai greșit: `Nu știam faptul` · `Confuzie de termeni` · `Capcană de formulare/excepție` · `Unitate/mărime/calcul` · `Lanț cauzal rupt`. După 50 de încercări, Tyto îți arată exact profilul tău de erori!

---

## 11. Checklist de Pornire pentru Fable Mâine (Primele 48 de Ore)

1. **Citește ambele registre:** acest fișier (`Registru_Plan_Luna_1_2026-12-11.md`) + a doua părere independentă (`Registru_Opinie_2_2026-12-11.md`) și prezintă-i lui Andrei în 10 rânduri **cele 4–5 decizii cheie** de confirmat (ex. unificarea aplicației, tema de noapte + tipografia Atkinson/Manrope, trecerea la verificare pe niveluri, ordinea materiilor, aprobarea migrării SQLite Etapa 2).
2. **Nu porni producția până nu:** (a) se ridică `Echipa/PAUZA` cu acordul lui Andrei și (b) se fac backup-urile curate în `_backups/` și curățenia `.copii/` / `Lucru/`.
3. **Execuție Ziua 1 (3 fire paralele):**
   - **Fir A (Fable):** Fixează toate cele 7 semnalări din `semnalari.jsonl` în interfața Tyto + butonul „Anulează citirile” → Andrei testează imediat pe Mac!
   - **Fir B (Codex + Gemini):** Închide cap. VI Genetică (`41` grile), cele `3` grile III–IV, cele `88` enunțuri și sparge loturile mamut Apis (`458` / `445`).
   - **Fir C (Fable):** Scrie specificația finală de migrare `SQLite v5` (Etapa 2 + `planse` + `statii_ospe` + `cerinta_elemente` + `cbm/fsrs`) și testele de integritate pe copie.
4. **Criteriu de succes la finalul Zilei 2:** Andrei studiază cursiv în noul Tyto pe Genetică I–VI (cu zero oboseală vizuală și zero confuzie verde/roșu), baza SQLite v5 trece 100% din teste pe copie, iar `Cognito/` e curățat și pregătit pentru sprintul de 30 de zile.
