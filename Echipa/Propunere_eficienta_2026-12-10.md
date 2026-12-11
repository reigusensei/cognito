# Propunere Octopus: folosirea eficientă a AI în Cognito – 10.12.2026

Pentru Andrei, iar după decizia lui, pentru GPT (critică) și pentru Codex (aplicare). Cifrele măsurate sunt marcate ca atare; restul sunt estimări de verificat.

## 1. Ce am găsit

**Consumul măsurat (`Echipa/Noapte/noapte.log`).**

| Sesiune | Tokeni | Pași (comenzi) |
|---|---:|---:|
| Verificarea capitolului I (90 de grile) | 154.773 | – |
| Capitolul II | 211.245 | 50 |
| Capitolul III | 191.567 | – |
| Capitolul IV | 247.049 | – |

La 03:02, capitolele V, VI și reluarea au eșuat în 2 secunde fiecare. Mesajul a fost limita Codex de 5 ore („try again at 4:53”), nu limita săptămânală. Scriptul de noapte n-a așteptat, iar cele două ore rămase din noapte s-au pierdut.

**De unde vin tokenii.** Un agent retrimite modelului tot contextul acumulat la fiecare pas. Costul crește deci cu numărul de pași înmulțit cu mărimea contextului:
- **Contextul de pornire e mare.** `_comun.md` cere citirea a cinci documente (AGENTS, REGISTRU, Tyto §2–3, Apis întreg, Nucleu §3) și a `--help`. În log, `AGENTS.md` apare citit de zeci de ori.
- **Pașii sunt mulți și mici:** 50 de comenzi pe capitol, plus circa 46 de referințe la imagini de pagină.
- **Munca se face de două ori,** pe copie și apoi pe original.
- **Efortul e același peste tot:** `model_reasoning_effort=high` la fiecare sarcină, inclusiv la cele mecanice.

**Ce s-a rezolvat deja azi-dimineață (Codex).** Unirea capitolelor II–IV, `Sistem/importa.py` (`--proba` înlocuiește lucrul pe copie), `Echipa/Import/FISA.md` (o pagină în loc de cinci documente) și textul PDF24 pe pagini în `Texte/Pascanu 2005/`, cu `Semnalari.tsv`. Apple Vision n-a pornit în mediul Codex (CoreVideo −6662), deci comparația OCR rămâne deschisă.

**Alte surse de risipă.**
- `Echipa/Jurnal.md` are circa 34.000 de tokeni și crește. Nucleul cere ca fiecare asistent să citească la pornire „ultimele intrări”, iar predările se scriu de mână în fiecare conversație.
- `Protocoale/Changelog_sistem.md` are circa 17.000 de tokeni.
- Folderul conține lucruri pe care un agent care caută cu `rg` sau `ls` le întâlnește degeaba: `prototip/hartie.html` (4,4 MB), `Echipa/Imagini/` (circa 10 MB), copiile din `Noapte/Import-c2`, `Import-c3` și `Verificare-c1` (cu baze de date întregi), `noapte.log` (1,8 MB) și `Claude outputs/`.
- Instrucțiunile proiectului Octopus descriu structura veche: nu pomenesc `Echipa/`, `cognito.db`, `importa.py` sau aplicația nouă.
- Mac-ul are 16 GB (din `Idei.md`). Claude, Codex și un model local deodată se strâng pe memorie.

## 2. Principiul

**Scripturile calculează și pregătesc, modelele judecă, fișierele duc contextul.** Fiecare apel la un model primește un pachet făcut dinainte, cu exact ce-i trebuie. Nu explorează, nu recitește protocoalele, scrie un singur rezultat (JSON) și se oprește. Tot ce se poate verifica mecanic verifică un script, înainte și după model.

Asta continuă ce există deja (Nucleu §3: „judecata e a ta, calculul e al scripturilor”), aplicat și agenților, nu doar sesiunilor de studiu.

## 3. Cine ce face

| Lucrător | Ce face | De ce |
|---|---|---|
| **Scripturile** (0 tokeni) | pachetele, validarea, distribuția cheilor, copiile, aplicarea, coada, reluarea după limită, contorul de consum | deterministe, gratuite |
| **Codex (GPT)** | producția: capitol → JSON; codul (scripturi, aplicație) | aseară a mers bine; are fereastră de 5 ore și limită săptămânală |
| **Claude** | verificarea grilelor din pachete; Corvus (predarea); deciziile de arhitectură (Octopus) | unde contează cel mai mult calitatea explicației și a judecății |
| **Gemini (Google AI Pro, 25 de lei)** | al doilea producător sau verificatorul grilelor făcute de Codex când Claude e la limită | cotă separată; în AI Pro intră și Gemini CLI, deci poate rula din script, nu doar în Antigravity. De verificat dacă oferta de student are drepturile Pro complete și cât ține cota |
| **Model local** | doar prefiltre verificabile: termeni candidați pentru Apis (planul din `Idei.md`), curățarea OCR-ului, potrivirea paginilor | pe 16 GB încap modele de 4–9B; pe PC-ul de acasă (RTX 3080), până la circa 14B. Nu pentru grile: o grilă greșită costă mai mult decât tokenii economisiți |

Regula de verificare rămâne: grila unui model o verifică alt model. Cu trei modele există trei perechi, deci limitele blochează mai rar.

## 4. Fluxul unui capitol („fabrica”)

1. **`pregateste.py`** (script nou) face folderul `Lucru/<carte>-c<N>/` cu un singur `pachet.md`:
   - textul paginilor capitolului;
   - semnalările OCR pentru acele pagini;
   - ID-urile Apis existente care apar în text (căutare simplă);
   - modulele materiei;
   - FISA.

   Imaginile se fac doar pentru paginile semnalate (figuri, formule, exponenți), la rezoluție moderată.
2. **Producătorul** (Codex, efort mediu) primește o instrucțiune de trei rânduri: citește `pachet.md`, scrie `capitol.json`, rulează `importa.py --proba` până trece, apoi se oprește.
3. **Aplicarea:** `importa.py capitol.json` (scriptul, cu copie automată).
4. **`pachet_verificare.py`** (script nou): pentru fiecare grilă nesigură pune enunțul, variantele și paragraful de pe pagina citată. Înainte face verificările mecanice: pagina există, textul justificării se regăsește pe pagină, formatul e corect.
5. **Verificatorul** (alt model) scrie doar `verdicte.json` (ok / corectură / respinsă, cu motiv). Un script aplică verdictele prin `tyto.py`. Verificatorul nu atinge baza.

**Ținta, de măsurat la capitolul V:** 50–80 de mii de tokeni pentru producție și 30–50 de mii pentru verificarea a circa 50 de grile, față de 190–250 de mii și 155 de mii acum. Sunt estimări.

## 5. Dirijorul (ce-i dirijează pe agenți)

Nu e nevoie de un cadru de orchestrare (CrewAI, LangGraph și altele). Ar adăuga complexitate și tokeni. Ajunge un script de circa 150 de rânduri, `Echipa/dirijor.py`:
- **Coada** e `Echipa/Coada/`, cu un fișier pe sarcină: tipul, intrarea, lucrătorul (codex / claude / gemini), efortul și rezultatul așteptat. Andrei pune o sarcină cu o comandă sau o cere unuia dintre noi.
- **Ordinea:** rulează sarcinile una câte una, cu lacătul existent. Nu rulează două scrieri deodată și nu pornește cât e Tyto deschis.
- **Limita:** când un lucrător spune „try again at HH:MM”, dirijorul așteaptă și reia sarcina sau trece la alt lucrător, dacă sarcina permite. Nu mai pierde restul nopții.
- **Consumul:** scrie în `Echipa/Consum.tsv` data, sarcina, lucrătorul, tokenii și durata. Deciziile despre Antigravity, modelul local sau Mac Studio se iau pe cifrele de aici, nu pe impresii.
- **Efortul pe tip de sarcină:** mediu la producție, ridicat la verificarea grilelor de rang B și la cod, scăzut la sarcinile mecanice.
- **Lucrătorii** se pornesc din linia de comandă: `codex exec`, `claude -p` (Claude Code), `gemini` (Gemini CLI).

## 6. Comunicarea dintre AI și lucrul cu Andrei

- **`Echipa/Stare.md`**, cel mult o pagină: starea curentă (datele, ce e în lucru, ce urmează, limitele). Cine termină o sarcină o rescrie. Înlocuiește predările scrise de mână în fiecare conversație și e primul și, de obicei, singurul lucru citit la pornire.
- **`Jurnal.md`** rămâne pentru rapoarte și întrebări, dar scurte: un tabel cu cifre și problemele, iar detaliile în fișiere. Un script mută săptămânal intrările vechi în arhivă. „readit” înseamnă: citești `Stare.md` și intrarea adresată ție, nu tot jurnalul.
- **O conversație pe sarcină,** închisă cu actualizarea `Stare.md`. Asta previne și pierderea firului, ca azi la GPT.
- **Claude** se păstrează pentru verificare, Corvus și decizii. Octopus răspunde scurt și citește din `Changelog` doar secțiunea fișierului discutat.

## 7. Ordinea fișierelor (ieftină, o singură dată)

- Un fișier `.ignore` în rădăcina Cognito, respectat de `rg`. Exclude `Aplicatia/prototip/`, `Echipa/Imagini/`, `Sistem/.copii/`, `Echipa/Noapte/Import-*`, `Verificare-c1`, `*.log`, `Claude outputs/`.
- Copiile `Noapte/Import-c2`, `Import-c3` și `Verificare-c1` se mută în `~/Cognito_copii/`, pentru că unirea s-a făcut.
- Instrucțiunile proiectului Octopus se actualizează cu structura de acum.

## 8. Ce vine și cum se potrivește

- **Alte cărți și materii** (Farmacologie, restul anului II): fabrica e aceeași. Pe carte se schimbă doar `Texte/<carte>/` și decalajul paginilor.
- **Testerii:** `importa.py` și pachetele le permit să lucreze cu orice AI au.
- **Tyto nou (etapele 3–5) și canalul de YouTube:** sunt muncă de cod și de design, deci Codex sau Claude Code, în pași mari, cu specificația scrisă dinainte.
- **Modelul local și Mac Studio:** după o lună de `Consum.tsv`. Dacă producția și verificarea scad la țintă, probabil nu mai e nevoie de hardware nou.

## 9. Runda propusă (cinci modificări, decizia e a lui Andrei)

| # | Modificarea | Cine | Risc |
|---|---|---|---|
| 1 | `pregateste.py` și instrucțiunea scurtă de producție; proba pe capitolul V, cu măsurare | Codex | pachetul poate omite context; se vede la `--proba` și la verificare |
| 2 | `pachet_verificare.py`, `verdicte.json` și aplicarea prin script; prima folosire pe cele 61 de grile din capitolul I, duminică | Codex scrie, Claude verifică | verificările mecanice pot da alarme false; rămân doar semnale |
| 3 | `dirijor.py`: coada, reluarea după limită, `Consum.tsv`, efortul pe tip | Codex | o sarcină reluată pe jumătate; acoperit de `--recupereaza` și de lacăt |
| 4 | `Stare.md` și rotația jurnalului; Nucleu §3 („Echipa”) trimite la `Stare.md` | Octopus (Nucleu), Codex (script) | modificare de protocol, deci versiune nouă și Changelog |
| 5 | Ordinea fișierelor (§7) și actualizarea instrucțiunilor Octopus | Codex, Octopus | niciunul real; mutarea se face cu copie |

După rundă: Gemini ca al treilea lucrător (o probă pe capitolul VI) și modelul local pentru termenii Apis (proba din `Idei.md`).
