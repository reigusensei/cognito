# Analiza profundă a proiectului Medicina / Cognito

**Data analizei:** 10 decembrie 2026  
**Folder analizat:** `/Users/andrei/Desktop/Medicina`  
**Componentele inspectate:** `Cognito/` (`Ghidul_sistemului_de_studiu.md`, `Protocoale/`, `Sistem/`, `Aplicatia/`, `Echipa/`, `Harta/`, `Materii/`), `Tyto-nou/`, `Cognito_Testeri/`, `Biblioteca/`.

---

## 1. Imaginea de ansamblu și verdictul

Ai construit o arhitectură cognitivă și inginerească remarcabil de matură pentru un proiect personal de studiu la Medicină, dar în stadiul actual sistemul suferă de un dezechilibru clar: **„fabrica de infrastructură” consumă mult mai multă energie decât studiul propriu-zis**.

Datele reale din sistem confirmă această observație:
- În `Sistem/cognito.db` există `1` sursă, `35` de secțiuni, `211` cerințe, `242` de itemi (grile), `4` profiluri și `44` de pagini OCR indexate în FTS5 (`registru.py verifica` trece fără erori).
- Totuși, din cei `242` de itemi: **`213` sunt în starea `nesigur` (în afara scorului)** și doar **`29` sunt `verificat`**.
- În tabelele de progres din baza nouă apar **`0` încercări (`incercari`)**, **`0` stări (`stari`)** și **`0` citiri (`citiri`)** (`runde` = `1`).
- În `Sistem/registru_apis.json` (`apis.py loturi`), ambele sloturi de loturi deschise sunt ocupate de două loturi foarte mari (`Farmacologie` lotul 1 cu `458` elemente noi și `3` completări; `Genetică medicală` lotul 1 cu `445` elemente noi), în timp ce loturile 2–5 de Genetică (`8`, `27`, `12`, `70` elemente) stau blocate `în așteptare`.
- În paralel, proiectul a acumulat **10.218 linii** în cele 9 fișiere principale de cod inspectate (`apis.py`, `tyto.py`, `harta.py`, `registru.py`, `importa.py`, `Aplicatia/index.html`, `Aplicatia/fisiere.js`, `Tyto-nou/nou.html`, `Tyto-nou/fisiere.js`), `886` linii în `Cognito/Echipa/Jurnal.md` și zeci de iterații de protocol în `Protocoale/Changelog_sistem.md`.

**Concluzie centrală:** Ai o bază tehnică și pedagogică solidă, dar următorul salt de valoare nu vine din funcții noi sau din rescrierea interfeței, ci din **deblocarea datelor existente** (verificarea celor 213 grile și eliberarea loturilor) și din **folosirea reală a aplicației în sesiuni de studiu**.

---

## 2. Ce este excepțional în proiect

### 2.1. Pedagogie bazată pe dovezi empirice, nu pe modă
Documentul `Cognito/Protocoale/Principii_invatare.md` este unul dintre cele mai curate puncte forte ale proiectului:
- Fiecare mecanism este legat explicit de studii controlate și meta-analize (evocare activă, reînvățare succesivă, indicii retrase treptat, autoexplicare, pre-antrenare, exemple rezolvate cu ajutor retras treptat, contiguitate spațială, instruire morfologică).
- Mai important, sistemul are o secțiune explicită **„Ce am lăsat deoparte și de ce”**:
  - ai eliminat calendarul rigid de repetiții cu scadențe zilnice după ce a adunat ~40 de repetiții scadente pe zi și a blocat înaintarea;
  - ai respins explicit *gamification*-ul (serii de zile, puncte, confetti, notificări);
  - ai respins pseudo-știința (stilurile de învățare, hărțile radiale fără dovezi).

### 2.2. Arhitectură conceptuală clară (`Apis` / `Corvus` / `Tyto` / `Octopus`)
- **Separarea responsabilităților:** `Apis` pregătește vocabularul și rădăcinile; `Corvus` predă pe lanțuri cauzale în module mici cu barieră de raționament și casete separate pentru memorat; `Tyto` verifică independent în 6 moduri (`grile`, `redactare`, `oracol`, `lexic`, `date`); `Octopus` face audit pe sesiuni reale.
- **Principiul „scripturile calculează, modelele judecă”:** Modelele AI nu au voie să țină scoruri sau validări „din ochi”; cheile se scriu înaintea rundei (`tyto.py`), iar formatul și integritatea se verifică determinist prin scripturi.

### 2.3. Inginerie defensivă de nivel înalt (pentru un proiect personal)
- **`Cognito/Sistem/registru.py` (1.216 linii):** schemă SQLite versionată (`MIGRARI` 1–4), mod WAL, chei străine activate (`PRAGMA foreign_keys = ON`), vederi SQL reutilizabile (`profil_cerinte`, `profil_itemi`, `itemi_in_scor`, `cerinte_ranguri`, `profil_cerinte_ranguri`), istoric de modificări (`modificari`) fără ștergere fizică, revizii ale itemilor (`item_revizii`, `itemi_cheie`) astfel încât corectarea unei grile să nu îi invalideze istoricul anterior și să nu îi crediteze automat revizia nouă, plus index FTS5 (`texte`) cu normalizarea diacriticelor.
- **`Cognito/Sistem/importa.py` (504 linii):** coordonare tranzacțională între `cognito.db` și cele două fișiere JSON (`registru_apis.json`, `date.json`), cu jurnal persistent (`Sistem/.copii/import-*/in_curs`), `--proba` pe copie temporară, `--recupereaza` după oprire brutală, scrieri atomice (`mkstemp` + `flush` + `fsync` + `os.replace`) și blocare prin `fcntl.flock`.
- **Securitatea aplicației Electron (`main.js`, `preload.js`, `fisiere.js`):**
  - `contextIsolation: true`, `sandbox: true`, `nodeIntegration: false`;
  - CSP strict (`default-src 'self'; connect-src 'none'`) și blocarea oricărei cereri de rețea în `session.defaultSession.webRequest.onBeforeRequest`;
  - blocarea navigării și a ferestrelor noi (`will-navigate`, `setWindowOpenHandler`);
  - recalcularea verdictelor în procesul principal (`fisiere.js:salveazaIncercareGrila`) pe baza variantelor din SQLite;
  - randarea paginii PDF reale prin `osascript` / PDFKit (`Tyto-nou/fisiere.js:paginaSursa`) protejată împotriva path traversal (`f.startsWith(bib + path.sep)`).

---

## 3. Punctele slabe și riscurile tehnice

### 3.1. Fragmentarea stării în 5 surse de adevăr diferite
În prezent, starea sistemului este împărțită între:
1. `Sistem/cognito.db` (surse, secțiuni, cerințe, itemi, profiluri, încercări grile, stări grile, citiri, runda de grile, FTS5);
2. `Sistem/registru_apis.json` (dicționarul comun și loturile Apis);
3. `Sistem/date.json` (banca de date pentru Cifre/Nume/Liste);
4. `Sistem/lexic.json` + `Sistem/incercari.jsonl` (treptele și rundele Lexic/Date + semnalări vechi `Neclar`);
5. `Harta/*.md`, `Materii/*/Harta materiei.md`, `Materii/*/Casete.md` (starea Corvus și casetele în așteptare).

Deși `importa.py` și `fisiere.js` atenuează foarte bine riscurile de corupere:
- `importa.py` folosește `fcntl.flock` pe directorul `Sistem/`, în timp ce `fisiere.js` și `tyto.py` folosesc fișierul `lexic.json.lock` cu polling (`{flag: "wx"}`).
- Așa cum notează și `Jurnal.md`, dacă aplicația Tyto citește fișierele exact între scrierea JSON-urilor și `COMMIT`-ul SQLite din `importa.py`, poate observa o stare temporar mixtă.
- Semnalările utilizatorului sunt împărțite între `lexic.json` (`motiv_neclar`, unde `date:gen-lp12-0-04` este încă deschis) și noile fișiere din `Tyto-nou` (`semnalari.jsonl` și `idei.jsonl`).

### 3.2. Duplicarea masivă între `Cognito/Aplicatia` și `Tyto-nou`
- `Cognito/Aplicatia/index.html` (`2.035` linii) și `Tyto-nou/nou.html` (`2.302` linii, pe ramura git `interfata-noua`) conțin fiecare întregul HTML + CSS + JavaScript într-un singur fișier.
- Întreaga logică de domeniu (generarea rundelor, selecția, treptele, evaluarea răspunsurilor, persistarea, legătura cu registrul) a fost copiată din `index.html` în `nou.html`.
- `Tyto-nou/fisiere.js` (`461` linii) și `Cognito/Aplicatia/fisiere.js` (`373` linii) au început deja să difere, iar `main.js` / `preload.js` comută capabilități după `productName === "Tyto nou"`.
- Dacă se continuă implementarea etapelor 3–5 din `INTERFATA.md` fără extragerea logicii comune în module JS separate, costul de întreținere și riscul de buguri divergente vor crește rapid.

### 3.3. Zgomot și copii reziduale în `Cognito/` (`55 MB`)
Folderul `Cognito/` conține arhive și artefacte temporare care încarcă inutil căutările și contextul agenților:
- `Cognito/Echipa/Noapte/Import-c2`, `Import-c3`, `Verificare-c1` (copii cu baze de date și JSON-uri complete);
- `Cognito/Echipa/Noapte/noapte.log` (~1,8 MB conform analizei interne din `Propunere_eficienta_2026-12-10.md`);
- `Cognito/Aplicatia/prototip/hartie.html` (~4,4 MB) și `Cognito/Claude outputs/`;
- `Cognito/Sistem/.copii/` (aprox. 45 de fișiere/foldere de backup acumulate);
- `Biblioteca/_tmp_dict.json` și `Biblioteca/_tmp_data.json`.

---

## 4. Analiză de produs, flux operațional și pedagogie

### 4.1. Blocajul „213 vs 29” (verificarea cross-model)
Regula de calitate („grila produsă de un model este verificată de celălalt model înainte de a intra în scor”) și-a demonstrat utilitatea la capitolul I Pașcanu (auditul a prins variante eliminabile prin absoluti, pagini greșite și justificări imprecise). Totuși, la volum real, verificarea manuală în chat a costat ~155.000 de tokeni pentru 90 de grile și a lovit limitele de cotă. Rezultatul este că 213 grile din capitolele I–IV sunt importate, dar inutilizabile pentru scor și pentru harta de acoperire.

### 4.2. Loturile Apis sunt supradimensionate
Un lot de `458` de elemente (Farmacologie) și unul de `445` (Genetică) contrazic principiul bucăților mici din `Principii_invatare.md`. Pentru că aplicația ține deschise cel mult două loturi simultan, aceste două loturi blochează cele 4 loturi noi (`8`, `27`, `12`, `70` elemente), care sunt dimensiunea ideală pentru învățare.

### 4.3. Decalajul între specificație și utilizarea reală
- **Modulele `FUNDAMENTAL` (`★`):** Deși `Corvus` rezervă întrebarea „Cum știm?” pentru modulele fundamentale, în hărțile de materie nu a fost marcat niciun modul `★`, iar în `Harta_consolidata.md` nu există concepte `FUNDAMENTAL`.
- **Atlasul din `Tyto-nou/INTERFATA.md` (Etapa 3):** Specificația vizuală (hartă cu stele, zoom cu două degete pe trackpad, gravuri, arc de sextant) arată excelent pe hârtie, dar **raportul valoare pedagogică / efort de implementare este mic** comparativ cu vederea de Listă, care deja rezolvă navigarea pe capitole, secțiuni și cerințe.
- **Costul cognitiv al echipei multi-agent:** Coordonarea dintre Claude, GPT/Codex, Gemini, `Jurnal.md`, `noapte.sh`, `Cognito_Testeri` (RO și ES) și `Changelog_sistem.md` a produs un sistem impresionant, dar te obligă să administrezi o mică „firmă de software” în paralel cu anul II de Medicină.

---

## 5. Recomandări prioritizate (în ordinea impactului)

1. **Îngheață dezvoltarea UI pentru 1–2 săptămâni și treci la utilizare reală.**
   - `Tyto-nou` are deja Etapele 1 și 2 funcționale (`Start`, cele 6 moduri de test, justificări pe variante cu pagina PDF reală, fișa termenului peste test, `⌘K`). Este suficient pentru 90% din nevoile zilnice de studiu.
   - Amână **Etapa 3 (Atlasul vizual)** până acumulezi măcar câteva sute de `incercari` reale în `cognito.db`; vei vedea din practică ce îți lipsește cu adevărat.

2. **Deblochează datele existente înainte de a importa materiale noi:**
   - Implementează fluxul propus în `Cognito/Echipa/Propunere_eficienta_2026-12-10.md` (`pregateste.py` + `pachet_verificare.py`) pentru a verifica cele `213` grile `nesigur` la cost mic de tokeni și a le trece în scor.
   - Sparge sau închide temporar cele două loturi mamut (`458` și `445` elemente) ori relaxează limita de 2 loturi deschise, ca loturile mici de `8–70` elemente să poată fi lucrate imediat.

3. **Fă curățenie în structura de lucru (o singură dată):**
   - Mută copiile încheiate (`Import-c2`, `Import-c3`, `Verificare-c1`, `_tmp_*.json`) în afara `Cognito/` și adaugă un `.ignore` la rădăcină pentru `prototip/`, `Echipa/Imagini/`, `Sistem/.copii/`, `*.log`, `Claude outputs/`.

4. **Consolidează arhitectura software abia când reiei codul:**
   - **Frontend:** înainte de Etapele 4–5 din `INTERFATA.md`, extrage logica de domeniu (rundă, evaluare, selecție, trepte) din `nou.html` și `index.html` într-un modul JS comun, pentru a elimina duplicarea.
   - **Backend:** execută **Etapa a doua din `REGISTRU.md`** (mutarea `registru_apis.json` și `date.json` în `cognito.db`), astfel încât toate datele de studiu și testare să trăiască într-o singură bază SQLite tranzacțională.

5. **Setează `/Users/andrei/Desktop/Medicina` (sau `Cognito/`) ca active workspace** în Antigravity atunci când lucrezi pe proiect, pentru a evita blocajele de sandbox la accesarea fișierelor și rularea scripturilor.
