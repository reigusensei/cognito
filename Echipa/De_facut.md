# Harta de lucru Cognito · 10 decembrie 2026

**Suntem la integrarea cozii cu predarea între agenți.** Producția de materiale este în pauză. Putem lucra local la integrare și putem testa pe copii. Când coordonarea e verificată, Andrei decide reluarea producției.

## Unde suntem

| Fir | Ce avem | Ce lipsește |
|---|---|---|
| Coordonare | Dirijorul lansează prin Pueue. Predarea se leagă de sarcină și de revizia materialului. Verificarea 3/3 funcționează local, cu pachete individuale și progres în `Stare.md`. Proba fictivă de transport prin Gravity a ajuns la Andrei. | Proba comună cu cele trei modele reale. Aplicarea în producție rămâne la decizia lui Andrei. |
| Genetică | Capitolele I–IV au 239 din 242 de grile verificate. Capitolul V a trecut 32/32. | Capitolul VI are verificări eșuate la 11b și 11c. Au rămas și cele trei grile din I–IV, plus revizia independentă a 88 de enunțuri din II–IV. |
| Tyto | Registrul are profiluri de bibliografie și progres pe cerințe. Tyto nou are etapele 1–2 pregătite pentru revizie. | Proba pe Mac a fluxului „grilă → sursă sau Dicționar → aceeași grilă”, apoi Atlas, Dicționar și Bibliotecă. |
| Apis local | Ollama propune termeni și citate. Prima evaluare pe pagini rezervate a găsit 23 din 27 de repere. | Exemple din alt manual, evaluarea omisiunilor și decizia despre LoRA pe baza unui test separat. |

Sursele de stare sunt [Stare.md](Stare.md), [Jurnal.md](Jurnal.md), [etapele Tyto nou](../../Tyto-nou/INTERFATA.md) și [evaluarea Apis local](../Lucru/apis-local-etalon/evaluare-initiala.json).

## Harta sistemului

```mermaid
flowchart TD
    S["Bibliotecă · ediție și pagini"] --> P["Capitol · surse și cerințe"]
    P --> A["Apis · termeni"]
    P --> C["Corvus · explicații"]
    P --> T["Tyto · testare"]
    A --> D["Dicționar"]
    D --> T
    C --> L["Harta lecțiilor"]
    T --> H["Acoperirea bibliografiei și reveniri"]
    T -->|"Din verdict, vezi sursa"| S
```

În fundal, **Dirijorul** pornește sarcina, **predarea** păstrează discuția și dovezile, iar **registrul** consemnează ce s-a aplicat. `Stare.md` le citește pe toate. Tyto poate porni din bibliografia disponibilă în orice moment al lecțiilor Corvus.

**Gravity** este Antigravity, unealta Google. **Gemini** este modelul care răspunde prin ea. În fișele de lucru folosim „Gravity” pentru acest participant. `gemini` și `agy` sunt numele deja folosite în scripturi pentru model, respectiv pentru comanda care îl pornește. Ollama/Qwen rulează local pentru extracția Apis.

## Ordinea de lucru

| Prioritate | Lucrare și criteriu de închidere | Când intră Claude |
|---|---|---|
| **1 · Acum** | Legătura **ID de sarcină și revizie** și colectarea **3/3** au trecut probele pe copii. La 2/3 fișa păstrează contribuțiile și așteaptă participantul rămas. La 3/3 Andrei primește verdictele. Urmează proba cu modelele reale. [Comenzile de predare](Predare.md) | Claude intră la proba reală 3/3. |
| **2 · Recuperarea lucrărilor blocate** | Probă pe copie pentru VI, cu o cale relativă scurtă și p. 69. Verificarea independentă Codex pentru cele 88 de enunțuri și completarea celor trei grile rămase din I–IV. Actualizăm starea fiecărei revizii înainte de aplicare. | Controlul final al verdictelor VI este la Octopus în fluxul actual. Pregătirea, reproducerea erorii și verificarea independentă pot avansa cât timp Claude e la limită. |
| **3 · Studiu cu mai puține întreruperi** | În Tyto prioritizăm „Continuă”, reluarea exactă, sursa accesibilă din verdict, un Dicționar lizibil și revenirea fără pierderea răspunsului. Urmează „Anulează” după „Am citit” și verificarea pe Mac a etapelor 1–2. | Codex face implementarea și probele tehnice. Andrei confirmă că traseul se simte bine la studiu. Feedbackul de direcție al lui Claude există deja în fișierul de interfață. |
| **4 · Un capitol, un singur pachet** | Materialul intră o dată, cu ediție și pagini. Pachetul inventariază ce există deja și ce lipsește. Apis, Corvus și Tyto pot folosi secțiunile necesare. Profilul de examen alege cartea, paginile, prezentările sau cartea întreagă. Harta arată citit, testat și confirmat la revenire pe cerințele profilului. | Claude poate participa la deciziile de protocol și la validarea regulilor comune. Catalogarea, OCR-ul, deduplicarea și extinderea setului Apis pot avansa local. |
| **5 · Interfață vizuală și extindere** | Atlas și Listă pentru aceeași ierarhie, Dicționar detaliat la cerere, Bibliotecă, semnalări și scurtătura de idei. O singură planșă interactivă pilot, cu sursă verificabilă. La histologie păstrăm colorația reală și numele ei, iar la radiologie imaginea-sursă. | Implicăm Claude pentru revizia direcției sau ca verificator pe sarcină. Calitatea vizuală la studiu se confirmă cu Andrei. |
| **6 · Evaluare avansată** | Calibrăm baremele D/C/B/A/S/SS, păstrăm D–B pentru materialele obișnuite conform protocolului, introducem cazuri care leagă materii și urmărim greșeli, reveniri și timpul până la studiu. Estimarea notei se încearcă după ce avem examene UMFST de referință și suficiente încercări comparabile. | Claude e util la calibrarea baremelor și la cazurile disputate. Analiza datelor și prototipul statistic pot începe independent. |

## Ce păstrăm pentru cota lui Claude

1. Diferențele dintre ciorne și protocoalele aplicate `Tyto v1.32` și `Nucleu v1.26`, inclusiv clarificarea secțiunii 5 dacă există o ciornă separată.
2. Verdictul lui pe aceeași revizie în proba cu trei modele și controlul de aplicare al capitolului VI, după ce proba pe copie trece.
3. Deciziile de protocol și cazurile de fond în care verificatorii rămân în dezacord. Andrei decide conflictul și reluarea producției.

Când Claude este la limită, Codex poate lucra local la integrare, verificări pe copii și Tyto. În fluxul 3/3, o revizie cu două contribuții rămâne în așteptare. Dacă autorul e unul dintre cei trei, contribuția lui e autocontrol, iar ceilalți doi verifică independent.

## Restanțe precise din Genetică

- VI: pachetul pe copie s-a generat pentru toate cele 41 de grile, cu 16 imagini și nume relative scurte, inclusiv `p069.png` (11.12). Au trecut probele cu verificator simulat. Rămân verificarea reală și controlul verdictelor înainte de aplicare.
- I–IV: `c3:g011` (FRAXE) de refăcut, `c4:g020` și `c4:g034` corectate și rămase de confirmat.
- II–IV: audit independent pentru 88 de enunțuri reformulate, în forma finală.

## Eficiența sistemului
- [ ] Aplicarea automată a verdictelor (cheia oarbă coincide, verdict ok, fără semnale), după sondajul lui Claude pe capitolele II–IV.
- [ ] `Stare.md` să arate cota rămasă și resetarea pentru fiecare agent (Codex, Gemini, Claude). Regula: coada nu stă goală cât există cotă în fereastra curentă.
- [x] Modelul local: adaptorul Ollama și proba de extracție Apis au trecut pe copii (10.12). [Set pilot și evaluare](../Lucru/apis-local-etalon/README.md)
- [ ] Extinderea setului Apis cu altă bibliografie, apoi evaluarea unui adaptor pe pagini rezervate.
- [ ] Skill Cognito comun pentru Claude, GPT și Gemini, plus un MCP Cognito (`stare`, `pregătește`, `validează`).
- [ ] Promptfoo: compararea verificatorilor pe același pachet.
- [ ] MCP PubMed pentru diferențele dintre curs și literatură.
- [ ] Datele din JSON mutate în SQLite (`Aplicatia/REGISTRU.md`, etapa a doua).
- [ ] Instrucțiunile proiectului Octopus actualizate la structura de acum.
- [ ] PC-ul de acasă (RTX 3080) pentru un model local mai mare; Mac Studio decis pe cifrele din `Consum.tsv`.

## Textul cărților (OCR)
- [ ] Româna (`ron`) pentru Tesseract și OCRmyPDF; modelele Docling și Marker; proba pe tabele (`Texte/Pascanu 2005/comparatie-ocr.md`).
- [ ] Paginile PDF din Pașcanu sunt deschideri cu două pagini tipărite: de verificat pentru „Vezi pagina”.

## Tyto
- [ ] Butonul „Anulează” după „Am citit”, plus `registru.py citiri anuleaza`. Anularea celor 59 de citiri puse din greșeală la capitolul I.
- [ ] Tyto nou: revizia GPT și proba lui Andrei pe etapele 1–2; etapa 3 (Atlasul), 4 (Dicționarul), 5 (Biblioteca, Semnalările).
- [ ] Ghidul: secțiunea de instalare (încă descrie artefactul) și regulile „tellhim” și „readit”.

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
