Lucrător: claude
Efort: medium
Dosar: ~/Desktop/Medicina/Cognito
Prioritate: sistem
Depinde de: 148

# Sarcina 149: verificarea discuției în trei, de la alt furnizor

Citești: `Echipa/Coada/148-discutia-in-trei-si-intrebarea-directa.md`; raportul sarcinii 148 din `Echipa/Jurnal.md`; `git show` pe commitul ei; `Echipa/discutie.py`, `Echipa/discutie.html` și legăturile ei din `Echipa/dirijor.py` și `Echipa/mcp_cognito.py`.

**De ce.** Pagina și uneltele noi pornesc asistenți cu text scris de Andrei sau de alt asistent. Codul l-a scris GPT; îl verifică alt furnizor înainte ca Andrei să se bazeze pe el.

**Ce verifici**, fiecare cu o probă pe o copie (`/tmp`), nu din citit:
1. Textul nu ajunge niciodată în linia de comandă sau într-un shell; agenții pornesc doar pentru citire; un fir nu poate scrie în afara `Echipa/Discutii/`.
2. Pazele paginii (gazda, originea, codul, mărimea) sunt cele de la `/actiune`; răspunsurile nu se afișează ca HTML.
3. Răspunsul afișat e cel întreg al agentului, netăiat și nerezumat; runda dă fiecăruia textul celuilalt, o singură dată.
4. O discuție nu oprește coada, nu ține banda de lucru și nu trimite altă sarcină la „De decis”.
5. Pe Mac (tu nu ești în sandboxul lui Codex): o întrebare adevărată la `codex exec` și una la `claude -p`, scurte, prin `discutie.py`; spui ce a mers și cât a costat.

Defectele mici le repari (proba care pică, apoi reparația cea mai mică); cele mari le descrii și le lași. Raportul în jurnal, pe puncte, cu „dovedit / infirmat / neverificat”. Lucrezi după `_comun.md`.
