Lucrător: codex
Efort: medium
Dosar: ~/Desktop/Medicina/Cognito
Depinde de: 9

# Sarcina 9b: producția capitolului VI din Pașcanu (pp. 58–78), într-o singură sesiune

Excepție de la regulile comune: nu citești nimic altceva decât ce scrie aici și pachetul.

1. Verifici limitele capitolului în cuprins. Rulezi `python3 Sistem/pregateste.py --sursa pascanu2005 --capitol 58-78` (cu limitele corecte) și citești doar `instructiune.md` și `pachet.md` (imaginile din `pagini/`, cât îți trebuie). Dacă pachetul trece de ~30.000 de tokeni, împarți capitolul în două pachete de secțiuni consecutive și le lucrezi unul după altul, în aceeași sesiune.
2. Scrii `capitol.json`, rulezi `python3 Sistem/importa.py --proba` până trece, apoi îl aplici cu `python3 Sistem/importa.py capitol.json`. Grilele intră ca nesigure.
3. Raportul: același format ca la sarcina 9.
