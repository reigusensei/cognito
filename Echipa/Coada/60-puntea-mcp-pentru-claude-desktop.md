Lucrător: claude
Efort: high
Dosar: ~/Desktop/Medicina/Cognito
Prioritate: sistem
Depinde de: 58, 61

# Sarcina 60: puntea MCP pentru Claude Desktop — serverul pornește fără să citească din Desktop

Citești: `Echipa/mcp_cognito.py`; din `Echipa/dirijor.py`, `panou`, `asigura_panou` și `do_POST`; `Lucru/mcp-server-cognito.log` (jurnalul real al eșecului). Dacă la sfârșitul acestui fișier există secțiunea „Observațiile celui de-al doilea cititor”, ții cont de ele unde nu contrazic sarcina și spui în raport ce ai făcut cu fiecare.

**De ce.** MCP Cognito merge din Claude Code (`claude mcp list`: conectat), dar nu din Claude Desktop: `/usr/bin/python3: can't open file '…/Desktop/Medicina/Cognito/Echipa/mcp_cognito.py': [Errno 1] Operation not permitted`. Claude Desktop pornește serverele MCP ca procese care nu moștenesc permisiunea aplicației pentru folderele protejate de macOS (Desktop, Documents, Downloads); aplicația are deja „Carpeta Escritorio” activată și tot nu merge. Cognito rămâne în Desktop. Panoul rulează însă pornit din Terminal, cu acces la tot.

1. **Puntea:** un script mic, doar cu biblioteca standard, care stă în afara folderelor protejate (de exemplu `~/.cognito/`) și nu citește nimic din Desktop. Vorbește MCP prin stdio cu Claude Desktop și trimite fiecare apel de unealtă procesului panoului, care îl execută cu același cod ca `mcp_cognito.py` (fără logică dublată) și întoarce răspunsul.
2. **Legătura punte–panou** rămâne doar pe acest Mac și doar pentru utilizatorul lui Andrei: un socket Unix într-un folder cu drepturi doar pentru el sau 127.0.0.1 cu un secret ținut într-un fișier cu drepturi 600, în afara Desktopului. Alegi varianta mai simplă de probat și o motivezi în raport. Regulile de pază ale panoului (lista fixă de comenzi, refuzurile lui `sarcina_noua`) rămân neschimbate.
3. **Puntea pornește mereu:** răspunde singură la `initialize` și la `tools/list` (lista uneltelor o primește de la dirijor, la instalare). Dacă panoul nu rulează, un apel de unealtă întoarce un mesaj clar („Coada e oprită; pornește-o din panou sau din Terminal”), nu o eroare de transport.
4. **Instalarea:** dirijorul pune și ține la zi copia punții în afara Desktopului, la pornirea panoului. Nu modifică fișierul de configurare al lui Claude Desktop: în raport dai o singură comandă, gata de copiat, care schimbă intrarea `cognito` din `claude_desktop_config.json` pe punte și păstrează restul fișierului.
5. Claude Code rămâne legat direct la `mcp_cognito.py`.

**Ce nu intră:** acces mai larg pentru Claude Desktop (fără „Acceso total al disco”), mutarea lui Cognito din Desktop, unelte noi.

Teste: puntea pornită ca proces cu `HOME` de probă și fără acces la dosarul Cognito (dosarul de probă făcut necitibil pentru ea sau mutat), `initialize`, `tools/list`, un apel de citire și unul de acțiune prin panoul de probă, refuzul fără secret sau cu secret greșit, mesajul când panoul e oprit. Testele vechi trec. Lucrezi într-un worktree și aduci schimbările pe `main` după `_comun.md`. Raportul în jurnal.
