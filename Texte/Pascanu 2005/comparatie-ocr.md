# Pașcanu 2005 · comparație OCR

## Reperul vizual

Am confruntat imaginile paginilor tipărite 23, 41 și 134 (filele PDF 26, 44 și 137) cu extragerile și cu rândurile corespunzătoare din `Semnalari.tsv`. Am randat zona vizibilă a fiecărei file la 300 dpi și am mărit pasajele cu exponenți și etichete.

- **P. 23.** Cele patru valori urmărite sunt 10–20 minute, 16–20 metafaze, minimum 30 metafaze și 2–3 metafaze. Sublinierea din „Tehnica de uscare la aer” a produs caractere `_` în OCR. Scanul mărit arată „medode” chiar în tipar, deci această formă din PDF24 reproduce sursa.
- **P. 41.** Valorile sunt 10⁻²/diviziune, 10⁻⁴/diviziune și 10⁻⁶/locus/generație. Cele patru formule de ploidie sunt n=23, 2n=46, 3n=69 și 4n=92. Subsolul este 41.
- **P. 134.** Legenda este „Figura nr. 37. Tehnica Southern blotting”. Am urmărit nouă etichete distincte („ADN + enzime de restricție”, „Fragmente de restricție”, „Hârtie de filtru”, „Nitroceluloză”, „Gel”, „Burete”, „Soluție alcalină”, „Film”, „Hibridizarea cu proba ADN”) și cele patru grupuri de marcaje 1–3. Subsolul este 134.
- Cele trei pagini nu conțin tabele. Am tratat etichetele amestecate între zone ca nerecuperate și am tolerat lipsa diacriticelor în scorul etichetelor.

## Rezultatele pe unelte

Timpii sunt secunde pe pagină, în ordinea 23 / 41 / 134, pentru câte o trecere. Pentru Python am cronometrat prelucrarea după import, cu PDF-ul deja deschis unde a fost cazul. Pentru OCRmyPDF am cronometrat întregul proces CLI pe fiecare pagină. Randarea pentru inspecție și pregătirea copiilor raster au fost în afara acestor timpi.

| Unealtă și mod | Cifre corecte | Exponenți, p. 41 | Tabele | Etichetele figurii, p. 134 | Paginarea tipărită | Timp pe pagină |
|---|---|---|---|---|---|---|
| PDF24, stratul actual citit cu PyMuPDF 2.2 | 4/4 la p. 23, 4/4 formule la p. 41, legenda 37 corectă | 0/3. A produs `1072`, `10`, `10“` | Fără probă | 3/9. Hârtie de filtru, Nitroceluloză și Burete. Primele două etichete se amestecă, iar „Gel” devine `Gal`. Niciun grup 1–3 complet | 23, `4l`, 134. Fișierele existente sunt deja indexate după paginile tipărite | 0,006 / 0,002 / 0,0006 pentru citirea stratului. Timpul OCR inițial PDF24 este necunoscut |
| ocrmac 1.0.1, Apple Vision | Fără text | Fără text | Fără probă | Fără text | Fără text | Fără timp de conversie. Apelurile la 300 dpi în modul precis au revenit goale în 0,19 / 0,12 / 0,08 s |
| Docling 2.157.0 | — | — | Fără probă | — | — | Blocată inițializarea fără modelul local de layout |
| Marker 2.2.1, Surya | — | — | Fără probă | — | — | Conversie nelansată după verificarea modelelor și a backendului local |
| pymupdf4llm 2.2, stratul existent | 4/4 la p. 23, cu rânduri reordonate. Omite toate cele patru formule de la p. 41. Legenda 37 corectă | 0/3. Omite paragraful cu frecvențele | Fără probă | 3/9. Păstrează `Gal` și amestecă primele două etichete. Niciun grup 1–3 complet | Livrează metadatele PDF 26/44/137. În text apar 23 și 134, iar subsolul 41 lipsește | 0,33 / 0,058 / 0,041, cu OCR dezactivat |
| pymupdf4llm 2.2, OCR forțat pe imaginea zonei vizibile, `eng` | 4/4 la p. 23, 4/4 formule la p. 41, legenda 37 corectă. Pasaje reordonate pe pp. 23 și 41 | 0/3. A produs `107`, `10%`, `10~°` în ordine amestecată în paragraf | Fără probă | 6/9 lizibile cu zgomot de OCR. Recuperează „Gel”, soluția alcalină și hibridizarea. „Film” este deformat. Primele două etichete se amestecă. Niciun grup 1–3 complet | 23, `41]` înglobat în paragraf, 134. În metadate, fiecare copie individuală are pagina 1 | 2,13 / 1,52 / 0,59 |
| OCRmyPDF 17.15.1, Tesseract `eng`, pe imaginea zonei vizibile | 4/4 la p. 23, 4/4 formule la p. 41, legenda 37 corectă. Apar și confuzii literă–cifră, de pildă `0 flacara` la p. 23 | 0/3. A produs `107`, `10%`, `10~°` | Fără probă | 6/9. Recuperează „Gel”, soluția alcalină și hibridizarea. Omite „Film” și amestecă primele două etichete. Apare `1 2`, fără vreun grup 1–3 complet | 23, `4l`, 134. Legătura cu fila din carte vine din copia de intrare | 3,35 / 2,66 / 1,79 |

## Probe și dependențe locale

- **PDF24 și pymupdf4llm.** Am folosit `~/.cognito-venv/bin/python`. Extragerile `pymupdf` cu `doc[pagina_tiparita + 2].get_text()` coincid cu cele trei fișiere existente după normalizarea spațiilor. Pe PDF-ul original, `pymupdf4llm.to_markdown(doc, pages=[pagina_tiparita + 2], page_chunks=True)` a produs același text în toate cele trei configurații încercate (OCR oprit, automat și forțat). Pe PDF-urile raster din zona vizibilă, `force_ocr=True, ocr_language="eng"` a rulat efectiv OCR.
- **OCRmyPDF.** Am rulat `ocrmypdf -l eng -j 1 --output-type pdf -O 0 --sidecar text.txt pagina-vizibila.pdf rezultat.pdf`, cu un PDF raster separat pentru fiecare pagină. Proba inițială cu `--mode force` pe copii PDF care păstrau CropBox-ul a inclus și paginile vecine 22, 40 și 135. La p. 134 a amestecat textul vecin cu figura. Randarea zonei vizibile cu `get_pixmap(dpi=300)` înainte de OCR a eliminat acest amestec. Tesseract are local `eng` și `osd`. Pentru o probă ulterioară în română, pachetul lipsă se instalează cu `brew install tesseract-lang`, apoi se poate rula cu `-l ron+eng`.
- **ocrmac.** `ocrmac.OCR(imagine, language_preference=["ro-RO", "en-US"]).recognize()` a returnat zero rezultate pe toate paginile, inclusiv la 110 dpi și, la 300 dpi, fără limbi explicite. Apelul direct Vision pe p. 41 a returnat `False` în modul precis și eroarea CoreVideo `-6662` la crearea unui buffer în modul rapid cu `en-US`. Pachetul este instalat. Retestarea cere o sesiune macOS în care Vision pornește.
- **Docling.** Proba offline a eșuat înainte de prima conversie, inclusiv cu OCR dezactivat. Lipsește modelul `docling-project/docling-layout-heron` din cache. Comandă pentru pregătirea ulterioară a modelelor de layout și tabele: `~/.cognito-venv/bin/docling-tools models download layout tableformer`.
- **Marker.** Pachetul este instalat. Verificarea offline a găsit lipsă cele două fișiere GGUF Surya, executabilul `llama-server` și fontul implicit. Pentru pregătirea ulterioară: `brew install llama.cpp`, `~/.cognito-venv/bin/hf download datalab-to/surya-ocr-2.5-gguf surya-2.5.gguf surya-2.5-mmproj.gguf` și `mkdir -p "$HOME/.cache/datalab/marker/fonts" && curl -fL https://models.datalab.to/artifacts/GoNotoCurrent-Regular.ttf -o "$HOME/.cache/datalab/marker/fonts/GoNotoCurrent-Regular.ttf"`.

Toate probele au folosit instalările existente și copii în `/tmp`. Comenzile de pregătire ulterioară sunt consemnate pentru o altă rulare.

## Recomandare

**Pentru Pașcanu 2005**, păstrează PDF24 ca text de bază pentru toată cartea și folosește numerotarea din `p-NNN.txt`. Confruntă cu scanul cifrele, formulele și celulele citate în pachete, pornind de la `Semnalari.tsv`. OCRmyPDF pe zona vizibilă poate furniza o a doua citire pentru etichetele omise, dar asocierile din desen și valorile cu exponenți cer verificare pe imagine. La p. 41, preia frecvențele 10⁻², 10⁻⁴ și 10⁻⁶ direct din scan. Pentru figura 37, folosește imaginea pentru etichete și poziția grupurilor 1–3.

**Pentru cărțile următoare**, compară stratul existent cu OCR pe câteva pagini care includ efectiv tabele, formule, cifre și figuri. Alege extragerea după valorile păstrate împreună cu unitățile, celulele asociate corect cu rândul și coloana, ordinea de lectură și corespondența cu pagina tipărită. Încearcă OCRmyPDF cu `ron+eng` pe zona vizibilă pentru scanuri în română. Retestează Docling și Marker pe tabele după pregătirea modelelor, iar Vision după confirmarea că poate produce text în sesiunea de lucru. Eșantionul curent nu permite alegerea unei unelte pentru tabele.
