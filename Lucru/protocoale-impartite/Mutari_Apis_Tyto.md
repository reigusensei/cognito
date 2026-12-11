# MUTĂRI DIN NUCLEU SPRE APIS ȘI TYTO
Textele extrase cuvânt cu cuvânt din `Protocoale/Nucleu_v1.29.md` care țin doar de Apis și Tyto, cu locul propus în `Protocoale/Apis_v1.33.md` și `Protocoale/Tyto_v1.32.md` (pentru aplicare de către Octopus).

## 1. Din Nucleu §1 (`Materia e unitatea`, l. 18, propozițiile 3–5)
Text extras cuvânt cu cuvânt:
> Termenii și datele de examen nu sunt nici ale materiei, nici ale materialului: stau într-un singur dicționar comun (registrul Apis) și într-o singură bancă de date (Tyto), fiecare la clasa și categoria lui, iar materia e doar o etichetă a lor. Singura urmă a unui material e lotul Apis: un număr fără nume, pus de `apis.py`, ca aplicația Tyto să știe ce elemente au intrat împreună. Sursa și paginile apar doar ca informație, în text.

- **Loc în `Apis_v1.33.md`:** `## 0. Rol`, paragraful `**Registrul.**` (l. 15), imediat după prima propoziție („Tot ce a intrat vreodată în dicționar stă în registrul Apis...”).
- **Loc în `Tyto_v1.32.md`:** `## 0. Rol`, după paragraful `**Sursa:**` (l. 9), sau la începutul `## 6. Lexic`, paragraful `**Materialele deschise.**` (l. 88).

## 2. Din Nucleu §3 (`Sursa`, l. 44)
Text extras cuvânt cu cuvânt:
> - **Sursa.** Fiecare element nou din registru și fiecare dată nouă din bancă primește `sursa`: fișierul (numele din Biblioteca, fără extensie, sau materialul atașat) și pagina tipărită, iar în paranteză pagina din PDF când diferă (`Banescu 2015, p. 34 (PDF 40)`); la prezentări, numărul slide-ului. Elementele vechi o primesc când reintră în lucru.

- **Loc în `Apis_v1.33.md`:** `## 6. Răspunsul` (l. 69), imediat după paragraful în care apare câmpul `` `sursa` (Nucleu §3) ``; trimiterea `(Nucleu §3)` se scoate.
- **Loc în `Tyto_v1.32.md`:** `## 7. Date`, paragraful `**Banca**` (l. 135), imediat după propoziția „iar fiecare item nou are `sursa` (Nucleu §3)”; trimiterea `(Nucleu §3)` se scoate.

## 3. Din Nucleu §3 (`Folderul Cognito`, l. 47 — fișierele din `Sistem/`)
Text extras cuvânt cu cuvânt:
> `Sistem/`, cu scripturile, **registrul Apis** (`registru_apis.json`: dicționarul comun, cu tot ce a intrat vreodată în el, fiecare element o singură dată, și loturile, cu ordinea de citire a fiecăruia; aplicația Tyto le afișează în Dicționar și la materialele deschise), **harta lexicului** (`lexic.json`: treapta fiecărui element în fiecare mod al aplicației și loturile închise), **banca de date** (`date.json`: banca comună, fiecare dată legată de elementul ei din registru) și cheile rundelor (`chei/`). Fișierele din `Sistem/` le scriu doar scripturile și aplicația Tyto (Tyto, §6).

- **Loc în `Apis_v1.33.md`:** `## 0. Rol`, paragraful `**Registrul.**` (l. 15) — descrierea lui `Sistem/registru_apis.json` și regula scrierii doar prin scripturi și aplicația Tyto (înlocuind trimiterea `(Nucleu, §3)` din l. 15).
- **Loc în `Tyto_v1.32.md`:** `## 0. Rol`, ca paragraf `**Fișierele din Sistem/.**` după l. 9 (sau împărțit între `## 6. Lexic` l. 86/106, `## 7. Date` l. 133 și `## 8. Cheia` l. 166); se actualizează trimiterile `(Nucleu, §3)` din l. 9, l. 106 și l. 176.

## 4. Din Nucleu §4 (`Citirea, la începutul fiecărui chat`, l. 58–59)
Text extras cuvânt cu cuvânt (Tyto, l. 58):
> - Tyto: `harta.py slabe --materie "[materie]"`;

- **Loc în `Tyto_v1.32.md`:** `## 0. Rol`, la sfârșitul secțiunii (după l. 9), ca pas de citire la pornire după `harta.py rezumat` (Nucleu, §4), corelat cu `## 9. Ce scrie Tyto în hartă`, paragraful `**Revenirea la greșeli.**` (l. 182), care deja folosește `harta.py slabe`.

Text extras cuvânt cu cuvânt (Apis, l. 59):
> - Apis: `apis.py lista` (ce e deja în registru) și `harta.py concepte --complet --domeniu "[domeniu]"` pe domeniile materialului (ce e [✓]).

- **Loc în `Apis_v1.33.md`:** `## 0. Rol`, paragraful `**Registrul.**` (l. 15), care deja cere `python3 Sistem/apis.py lista` și `python3 Sistem/apis.py loturi` la pornire; se adaugă acolo și `harta.py concepte --complet --domeniu "[domeniu]"` pe domeniile materialului (folosit de regula „concepte [✓] din hartă” din §3, l. 37).

## 5. Trimiteri din `Apis_v1.33.md` și `Tyto_v1.32.md` de verificat la aplicare
- `Tyto_v1.32.md` §2 l. 38: `**Profilul de surse** (Nucleu §3)` — regula `Progresul pe bibliografie` trece în `Protocoale/Sistem_echipa.md`; trimiterea se actualizează sau se scoate (l. 38 definește deja profilul pe loc).
- `Tyto_v1.32.md` §9 l. 174: `La salvează (Nucleu, §4)` — se poate completa cu trimiterea la `Protocoale/Salvare_harta.md` (deja cerută imperativ în Nucleu §2).
- `end cycle` (scos din Nucleu §3 l. 40): există deja complet în `Tyto_v1.32.md` §1 (l. 19), §6 (l. 122) și §7 (l. 154); nu cere adăugare nouă.
