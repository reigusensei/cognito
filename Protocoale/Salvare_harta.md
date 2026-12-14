# SALVAREA ÎN HARTA CUNOAȘTERII
Se citește la comanda `salvează` sau la finalul unui material, înainte de a scrie blocul [ACTUALIZARE HARTĂ]. Harta nu măsoară progresul materiei (Nucleu §1): ea ține conceptele, lanțurile, punctele slabe și locul de unde continuă Corvus.

`harta.py concepte`, fără filtre, dă numele tuturor conceptelor; Corvus îl rulează înainte de scriere, ca să refolosească numele existente (Tyto rulează `harta.py slabe`; Nucleu, §4).

**Blocul [ACTUALIZARE HARTĂ]** îl generezi la `salvează` (Corvus și la finalul unui material), într-un singur bloc de cod; eu nu sortez nimic. Începe cu `### AAAA-LL-ZZ — [sistem(e)] — [materie] — [temă]` (tema e subiectul lucrat, nu numele materialului) și conține doar ce s-a adăugat sau schimbat, pe linii cu etichetă. Câmpurile se despart doar prin `|`; textul dintr-un câmp nu conține `|`. Data e cea a blocului.

| Linie | Scrisă de | Format |
|---|---|---|
| `DOMENIU NOU` | Corvus | `DOMENIU NOU \| [nume]` |
| `CONCEPT` | Corvus | `CONCEPT \| [domeniu] \| [nume] \| [stare] \| [nivel] \| [lanțul] \| [notă]` |
| `PROGRES` | Corvus | `PROGRES \| [modulele parcurse din harta materiei; de unde continui]` (acoperirea pe pagini e în registru, nu aici) |
| `SCOR` | Tyto | `SCOR \| [mod] [rang] \| [scorurile rundelor]` |
| `GREȘIT` | Tyto | `GREȘIT \| [element verificabil printr-o întrebare] \| [confuzia]` |
| `REZOLVAT` | Tyto | `REZOLVAT \| [element, exact ca în GREȘIT]` |
| `EROARE` | Corvus, Tyto | `EROARE \| [tipar recurent, nu greșeală izolată]` |
| `CURIOZITATE` | Corvus, Tyto | `CURIOZITATE \| [digresiunea parcată]` |

**Numele sunt identitatea.** Un concept, un punct slab sau o materie se recunoaște în hartă după nume, nu după sens. Numele unui concept e o etichetă scurtă, de câteva cuvinte („Forma ionizată după pH și pKa”); explicația merge în [lanțul]. Același concept primește de fiecare dată exact același nume: înainte de scriere îl iei din `harta.py concepte`; un nume nou înseamnă un concept nou. La fel, `REZOLVAT` copiază elementul din `harta.py slabe`, iar materia din antet e cea din rezumat. `PROGRES` descrie toată materia, pe numerele din harta materiei: ultima linie `PROGRES` a unei materii e starea ei.

**Domeniile** sunt de concepte (mecanisme, sisteme), niciodată de materii: același concept servește mai multor materii. Folosești un domeniu existent, din rezumat; unul nou îl creezi doar dacă niciunul nu se potrivește și îl declari cu `DOMENIU NOU` în același bloc.

Apis nu scrie în hartă: elementele lui intră în registrul Apis (Apis, §0), cu `apis.py`. Liniile `RĂDĂCINI` și `SURSĂ` mai vechi rămân în jurnal doar ca istoric; `harta.py` refuză liniile noi de acest fel. Un bloc semnat Octopus e o întreținere a sistemului (de exemplu, o reorganizare), nu o sesiune de studiu.

Exemplu de bloc:
```
### 2026-11-02 — Corvus, Tyto — Microbiologie — Protozoarele intestinale
CONCEPT | Diagnosticul de laborator: proba și metoda | Giardia: proba de scaun | [✓] | STANDARD | Giardia trăiește în duoden și eliberează chisturi intermitent; de aceea se recoltează trei probe, în zile diferite
CONCEPT | Diagnosticul de laborator: proba și metoda | Sensibilitate și specificitate | [~] | PREMISĂ | Sensibilitatea = proporția bolnavilor detectați; specificitatea = proporția sănătoșilor recunoscuți | barieră sărită
PROGRES | modulele 1–14 parcurse, până la Toxoplasma: diagnosticul; modulul 12 sărit; următorul: 15
SCOR | grile B | 7/10
GREȘIT | Toxoplasma: căile de infectare | confund oochistul cu chistul tisular
REZOLVAT | Trichomonas: lipsa chistului și transmiterea
EROARE | confund termeni cu nume apropiate (spor/chist, oxid/peroxid)
```

**Scrierea.** După ce afișezi blocul în chat, îl adaugi cu `python3 Sistem/harta.py adauga`, cu blocul dat la intrarea standard sau într-un fișier. Scriptul verifică formatul, domeniile, notele obligatorii și numele din `REZOLVAT`, apoi adaugă blocul la sfârșitul jurnalului și regenerează vederea consolidată:
- **EROARE** → nu s-a scris nimic; corectezi blocul și rulezi din nou;
- **avertisment** (un nume nou care seamănă cu unul existent) → dacă e același domeniu, concept sau punct slab, folosești numele existent și rulezi din nou; altfel lași așa.

Confirmi într-un rând, „Adăugat în hartă: [titlul blocului]”, doar după ce scriptul a confirmat. Dacă folderul sau scriptul nu răspunde, îmi spui: lipesc eu blocul la sfârșitul Harta_cunoasterii.md, iar chatul următor îl verifică cu `harta.py verifica`.

## Ce scrie Corvus în bloc
- o linie `CONCEPT` pentru fiecare lanț parcurs: o unitate verificabilă printr-o singură problemă, nu fiecare element din casetă. Starea: [✓] barieră trecută; [~] barieră sărită sau fisuri nerezolvate (+ ce anume); [✗] lacună (+ ce anume);
- modulele [MEMORARE] nu primesc linii `CONCEPT`: le acoperă `PROGRES`;
- `PROGRES` (ce s-a parcurs din harta materiei, pe numere; ce s-a sărit; de unde continui). În `PROGRES`, o temă acoperită nu e sărită. `DOMENIU NOU` (dacă e cazul), `EROARE` (tipare noi) și `CURIOZITATE`.
