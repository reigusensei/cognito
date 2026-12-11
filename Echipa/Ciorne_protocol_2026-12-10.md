# Ciorne de actualizare a protocoalelor — 2026-12-10

Ciorne exacte, gata de inserat în protocoale și în `Aplicatia/AGENTS.md`, pregătite din intrările din 10.12.2026 ale `Echipa/Jurnal.md` (sarcinile 3, 5, 6, intrările Gemini și deciziile Octopus/GPT). Niciun protocol nu a fost modificat.

**Corecturile Octopus (10.12, 22:10) sunt incluse în textele noi de mai jos** (vocea „aleg eu” la Tyto §6; „în date scrie câte unul odată”, pornirea cu `Stare.md`, `De_facut.md` și intrările adresate, regulile noi ale jurnalului și verificarea Gemini în pași la Nucleu §3). Aplică textele noi exact cum sunt; versiunile noi: Tyto v1.32, Nucleu v1.26.

---

## 1. Tyto §3 — Regula pentru enunțul grilei (fără trimiteri la sursă)

**Loc:** `Protocoale/Tyto_v1.31.md`, §3 („Grile”), linia 58.

**Textul vechi:**
```markdown
- **Redactarea** (ghidul NBME): enunțul se poate rezolva fără variante; fără „toate cele de mai sus” sau „niciuna”; fără enunțuri negative; fiecare variantă e judecabilă singură, în contextul enunțului și al sursei.
```

**Textul nou:**
```markdown
- **Redactarea** (ghidul NBME): enunțul grilei se poate rezolva fără variante și întreabă direct conținutul, fără trimiteri la carte, autor, tabel, figură sau pagină (sursa stă doar în justificare și în câmpul paginii); fără „toate cele de mai sus” sau „niciuna”; fără enunțuri negative; fiecare variantă e judecabilă singură, în contextul enunțului și al sursei.
```

**Motivul:** Enunțul trebuie să fie autonom și rezolvabil fără sursa deschisă, regula fiind deja aplicată în cele 121 de reformulări din 10.12 și introdusă în `Sistem/pregateste.py`.

---

## 2. Tyto §6 — Paragraful „Materialele deschise” (sarcina 3)

**Loc:** `Protocoale/Tyto_v1.31.md`, §6 („Lexic”), linia 88.

**Textul vechi:**
```markdown
**Materialele deschise.** Cel mult două loturi Apis (Apis, §6) sunt deschise deodată; al doilea e pentru urgențe (un examen, două materii în paralel). Un lot nou se deschide singur, dacă are loc; altfel stă „în așteptare” până se închide unul. Lotul deschis e o singură listă, în ordinea în care l-a scris Apis, fără grupuri; un element deja în Dicționar, completat de lot, apare în listă cu ce aduce sursa nouă. Din lot pornesc testul în oricare dintre cele cinci moduri, pe elementele lui, pe datele materiei lui legate de ele și pe părțile de cuvânt de care au nevoie termenii lui, cât nu sunt stăpânite. Lotul se închide singur când toate elementele lui sunt stăpânite la Piese și la Definiții, sau cu „Închide lotul”; de atunci rămâne doar în Dicționar. Starea loturilor stă în harta lexicului; aplicația nu scrie în registru. Aplicația ține minte, pentru fiecare lot, unde ai rămas cu cititul („Continuă lectura”).
```

**Textul nou:**
```markdown
**Materialele deschise.** Cel mult două loturi Apis (Apis, §6) pot fi în lucru deodată. Până la prima alegere manuală, Tyto deschide loturile în ordinea înregistrării, în limita locurilor disponibile. „Pune pe pauză” eliberează un loc, iar „Pune în lucru” activează un lot pe pauză sau în așteptare dacă există un loc liber. După prima alegere manuală, aleg eu ce loturi ocupă locurile libere. Pe Start, loturile sunt grupate vizual după carte și ediție, iar un lot cu mai multe surse apare sub referința lor comună. Fiecare lot rămâne selectabil separat, cu lista lui în ordinea scrisă de Apis. Un element deja în Dicționar, completat de lot, apare în listă cu ce aduce sursa nouă. Dintr-un lot în lucru pornește testul în oricare dintre cele cinci moduri, pe elementele lui, pe datele materiei legate de ele și pe părțile de cuvânt de care au nevoie termenii lui, cât nu sunt stăpânite. Pauza păstrează ID-urile, treptele și locul lecturii, disponibil din „Continuă lectura” după reluare. Un lot în lucru se închide singur când toate elementele lui sunt stăpânite la Piese și la Definiții, sau cu „Închide lotul”. De atunci, elementele rămân în Dicționar. Registrul rămâne sursa loturilor și a ID-urilor. Harta lexicului păstrează starea și locul lecturii pentru fiecare lot.
```

**Motivul:** Aliniază protocolul cu implementarea „Pune pe pauză / Pune în lucru” și gruparea vizuală după carte și ediție din sarcina 3 (commit `769dfb7`), care deblochează loturile în așteptare păstrând progresul.

---

## 3. Nucleu §3 — Punctul „Echipa” (`Echipa/Stare.md` și rolurile)

**Loc:** `Protocoale/Nucleu_v1.25.md`, §3 („Reguli comune”), linia 41.

**Textul vechi:**
```markdown
- **Echipa.** Cognito îl folosesc doi asistenți, Claude și GPT, câte unul odată; aplicația Tyto, care scrie `lexic.json`, intră și ea în regula asta. `Echipa/Jurnal.md` e jurnalul lor: la pornire citești ultimele intrări, iar în el scrii doar când îți spun „tellhim” (o observație sau o întrebare pentru celălalt asistent, după regulile din capul jurnalului), ca să nu scrieți amândoi deodată. Progresul rămâne în hartă (§4).
```

**Textul nou:**
```markdown
- **Echipa.** Cognito îl folosesc trei asistenți: GPT (Corvus, producția de materiale și grile; verifică producția Gemini), Gemini (verifică grilele produse de GPT) și Claude/Octopus (deciziile de sistem, protocoalele și sondajele). Munca tehnică trece prin coadă (`Echipa/Coada/`, `dirijor.py`); la verificarea Gemini, cheile din sursă se fixează înainte de propunere, iar verdictele le aplică Octopus. În date scrie câte unul odată; aplicația Tyto, care scrie `lexic.json`, intră și ea în regula asta. La pornire rulezi `python3 Echipa/dirijor.py stare` și citești `Echipa/Stare.md`, `Echipa/De_facut.md` și, din `Echipa/Jurnal.md`, intrările adresate ție de după ultima ta intrare, căutate după oră. În jurnal scrii doar când îți spun „tellhim”, după regulile din capul lui. Progresul rămâne în hartă (§4).
```

**Motivul:** Reflectă împărțirea rolurilor între cei trei asistenți (GPT, Gemini, Claude/Octopus) decisă pe 10.12 și introduce citirea `Echipa/Stare.md` la pornire, propusă în raportul sarcinii 5.

---

## 4. `Aplicatia/AGENTS.md` — `runde.js` și comanda de paritate (sarcina 6)

### 4a. Secțiunea „Fișierele” (`runde.js`)

**Loc:** `Aplicatia/AGENTS.md`, „Fișierele”, linia 6.

**Textul vechi:**
```markdown
- `index.html`: interfața (HTML, CSS și JavaScript, un singur fișier). Ajunge la fișiere doar prin `window.tytoFisiere`. Dacă `Sistem/cognito.db` există, Start arată și **Grile** (runde de 10, 5 variante, 1–4 corecte, tot sau nimic, corectarea fiecărei variante cu pagina; cele nesigure se văd, dar sunt în afara scorului; reveniri oferite după rundă, fără liste de scadențe), alegerea **bibliografiei** (un profil din bază, ținut în `localStorage`, limitează Dicționarul, testele, cifrele de pe Start și grilele) și **Harta de acoperire** (pe sursă, capitol și secțiune: cerințe citite, testate și confirmate, pe ranguri; butonul „Am citit” marchează cerințele unei secțiuni). Fără bază, aplicația merge ca înainte; aplicația nu creează baza.
```

**Textul nou:**
```markdown
- `index.html`: interfața (HTML, CSS și stratul de prezentare; încarcă `./runde.js` pentru logica rundelor). Ajunge la fișiere doar prin `window.tytoFisiere`. Dacă `Sistem/cognito.db` există, Start arată și **Grile** (runde de 10, 5 variante, 1–4 corecte, tot sau nimic, corectarea fiecărei variante cu pagina; cele nesigure se văd, dar sunt în afara scorului; reveniri oferite după rundă, fără liste de scadențe), alegerea **bibliografiei** (un profil din bază, ținut în `localStorage`, limitează Dicționarul, testele, cifrele de pe Start și grilele) și **Harta de acoperire** (pe sursă, capitol și secțiune: cerințe citite, testate și confirmate, pe ranguri; butonul „Am citit” marchează cerințele unei secțiuni). Fără bază, aplicația merge ca înainte; aplicația nu creează baza.
- `runde.js`: **logica comună a rundelor**, identică pe ramurile `main` și `interfata-noua` (`index.html` și `nou.html`). Ține selecția, evaluarea, treptele, scorurile și starea rundelor pentru cele cinci moduri de Lexic și pentru Grile (inclusiv păstrarea rundei și excluderea de la închiderea automată pentru loturile pe pauză); interfețele furnizează datele și aplică scrierile prin `fisiere.js`.
```

**Motivul:** Documentează modulul comun `runde.js` extras în sarcina 6 (commiturile `9603037`–`aaf1e86` pe `main` și `be4a1c3`–`2f94cb0` pe `interfata-noua`), care elimină duplicarea logicii între cele două interfețe.

### 4b. Secțiunea „Testele” (comanda de paritate)

**Loc:** `Aplicatia/AGENTS.md`, „Testele”, liniile 40–44.

**Textul vechi:**
````markdown
node test_reluare.cjs
copie; node test_lacat.cjs $T                                              # aplicația și tyto.py scriu deodată
copie; ~/.tyto-build/app/node_modules/.bin/electron test_electron.cjs $T     # aplicația Electron propriu-zisă
```
Toate rândurile trebuie să înceapă cu „OK”. Testele scriu în copia `lexic.json`, așa că refaci copia înainte de fiecare rulare. `test_tyto.cjs` și `test_neclar.cjs` folosesc chiar `fisiere.js`, cu folderul Cognito mutat pe copie. `test_lacat.cjs` pune în copie `tyto.py`, `apis.py` și un `Harta/Harta_cunoasterii.md` gol (ca `tyto.py` să nu caute folderul real) și verifică scrierile concurente, lacătele părăsite și cele ținute prea mult. `test_registru.py` copiază `registru.py` într-un folder Cognito temporar și verifică baza (WAL, schema, migrările, copiile), comenzile și fiecare verificare refuzată, fără nicio schimbare în bază. `test_grile.cjs` face în copie o bază de probă (cu `../Sistem/registru.py --dosar` și `proba_registru.json`) și verifică grilele, profilul (Dicționarul, testul, cifrele), harta de acoperire, „Am citit”, ce se scrie în bază și închiderea cu o încercare nesalvată. `test_electron.cjs` mută pe copie toate funcțiile din `fisiere.js`, pune și el în copie baza de probă și verifică o grilă, fonturile, blocarea internetului, fișierele atinse și închiderea: normală, cu salvarea întârziată, eșuată, „Închide oricum” și ⌘Q. `test_electron.cjs` are nevoie de o sesiune grafică (pe un Mac cu ecran); fără ea, Electron se poate opri la pornire.
````

**Textul nou:**
````markdown
node test_reluare.cjs
node test_paritate.cjs index.html ../../Tyto-nou/nou.html                  # paritatea Tyto vechi ↔ Tyto nou (din Tyto-nou/: index.html nou.html)
copie; node test_lacat.cjs $T                                              # aplicația și tyto.py scriu deodată
copie; ~/.tyto-build/app/node_modules/.bin/electron test_electron.cjs $T     # aplicația Electron propriu-zisă
```
Toate rândurile trebuie să înceapă cu „OK”. Testele scriu în copia `lexic.json`, așa că refaci copia înainte de fiecare rulare. `test_tyto.cjs` și `test_neclar.cjs` folosesc chiar `fisiere.js`, cu folderul Cognito mutat pe copie. `test_paritate.cjs` verifică în foldere temporare paritatea dintre `index.html` și `nou.html` pe cele cinci moduri de Lexic și pe Grile, reluarea rundelor în ambele sensuri și păstrarea lotului pe pauză. `test_lacat.cjs` pune în copie `tyto.py`, `apis.py` și un `Harta/Harta_cunoasterii.md` gol (ca `tyto.py` să nu caute folderul real) și verifică scrierile concurente, lacătele părăsite și cele ținute prea mult. `test_registru.py` copiază `registru.py` într-un folder Cognito temporar și verifică baza (WAL, schema, migrările, copiile), comenzile și fiecare verificare refuzată, fără nicio schimbare în bază. `test_grile.cjs` face în copie o bază de probă (cu `../Sistem/registru.py --dosar` și `proba_registru.json`) și verifică grilele, profilul (Dicționarul, testul, cifrele), harta de acoperire, „Am citit”, ce se scrie în bază și închiderea cu o încercare nesalvată. `test_electron.cjs` mută pe copie toate funcțiile din `fisiere.js`, pune și el în copie baza de probă și verifică o grilă, fonturile, blocarea internetului, fișierele atinse și închiderea: normală, cu salvarea întârziată, eșuată, „Închide oricum” și ⌘Q. `test_electron.cjs` are nevoie de o sesiune grafică (pe un Mac cu ecran); fără ea, Electron se poate opri la pornire.
````

**Motivul:** Adaugă comanda de paritate `test_paritate.cjs` din sarcina 6 în lista standard de teste, ca orice modificare în `runde.js` sau în interfețe să verifice automat echivalența dintre `index.html` și `nou.html`.

### 4c. Secțiunea „Tyto nou” (doar pe ramura `interfata-noua`, `Tyto-nou/AGENTS.md`)

**Loc:** `Tyto-nou/AGENTS.md`, secțiunea „Tyto nou (ramura `interfata-noua`, INTERFATA.md)”, linia 53 (nu există pe `main`).

**Textul vechi:**
```markdown
- `nou.html`: interfața nouă (etapele 1 și 2). Logica (runde, trepte, verdicte, încercări, selecție, salvare, registrul) e copiată neschimbată din `index.html`; s-a rescris doar stratul de interfață. Până când „Tyto nou” devine aplicația principală, o corectură de logică se face în ambele fișiere.
```

**Textul nou:**
```markdown
- `nou.html`: interfața nouă (etapele 1 și 2). Împarte logica de studiu (runde, trepte, selecție, evaluare, scoruri) cu `index.html` prin modulul comun `runde.js` (identic pe ambele ramuri) și scrie prin `fisiere.js`; echivalența se verifică cu `node test_paritate.cjs index.html nou.html`.
```

**Motivul:** Elimină mențiunea învechită despre logica duplicată între `index.html` și `nou.html`, înlocuită de modulul comun `runde.js` în sarcina 6.
