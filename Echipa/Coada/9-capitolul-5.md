Lucrător: codex
Efort: medium
Dosar: ~/Desktop/Medicina/Cognito

# Sarcina 9: producția capitolului V din Pașcanu (pp. 51–57), într-o singură sesiune

Excepție de la regulile comune: nu citești nimic altceva decât ce scrie aici și pachetul.

1. Rulezi `python3 Sistem/pregateste.py --sursa pascanu2005 --capitol 51-57` și citești doar `instructiune.md` și `pachet.md` din folderul creat (imaginile din `pagini/`, cât îți trebuie).
2. Partea pp. 51–53 există deja, neaplicată, în `Lucru/pascanu2005-p51-53/sectiune.json`, verificată prin `--proba`: o preiei în `capitol.json` cu aceleași ID-uri și completezi pp. 54–57.
3. Scrii un singur `capitol.json`, rulezi `python3 Sistem/importa.py --proba` până trece, apoi îl aplici cu `python3 Sistem/importa.py capitol.json` (face singur copia de siguranță). Grilele intră ca nesigure.
4. Raportul: grilele pe rang, distribuția cheilor, cerințele, termenii, datele, câte rulări `--proba` și ce a lipsit din pachet.
