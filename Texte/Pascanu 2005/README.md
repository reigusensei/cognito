# Pașcanu 2005 · text pe pagini

`p-001.txt`–`p-166.txt` folosesc numerotarea cărții. În scanarea bibliotecii, pagina din PDF este pagina cărții + 3. Paginile 1–2 sunt prefața, cu numerotare dedusă din cuprinsul care începe la p. 3. Pagina de titlu și caseta editorială sunt fișiere separate. Multe cadre arată aceeași deschidere de două pagini.

Textele disponibile provin din stratul **PDF24 Tools - OCR** al PDF-ului. `Semnalari.tsv` enumeră rândurile cu cifre, simboluri, exponenți ori alte indicii de citire incertă. Coloana `linie` arată rândul din fișierul text. Valoarea 0 indică o observație pentru toată pagina. Un rând semnalat este un loc de confruntat cu scanul dacă îl folosești. Verifică scanul și când o figură, un tabel sau o formulă apare incomplet în text.

## Confruntarea cu scanul

| Pagina tipărită (PDF) | PDF24 față de imaginea paginii |
|---|---|
| 23 (26) | A păstrat valorile 10–20, 16–20, 30 și 2–3. A introdus un caracter `_` lângă „uscare la aer” și a citit „metode” ca `medode`. |
| 41 (44) | Scanul arată 10⁻², 10⁻⁴ și 10⁻⁶. PDF24 a redat `1072`, `10` și `10“`. A păstrat valorile pentru n, 2n, 3n și 4n. A citit subsolul 41 ca `4l`. |
| 134 (137) | La figura 37, PDF24 a amestecat rândurile primelor două etichete și a citit `Gal` în loc de „Gel”. A omis etichete precum „Soluție alcalină” și „Film”, precum și marcajele numerice din desen. |

## Rulare locală cu Apple Vision

Programul [ocr_pascanu.m](../../../Atelier/Echipa/Import/ocr_pascanu.m) decupează jumătatea paginii, cere recunoaștere în română și engleză și semnalează cifrele, formulele și rândurile cu încredere sub 0,80. Vision a eșuat în mediul de execuție înainte de prima pagină. Proba în modul rapid a indicat eroarea CoreVideo `-6662` la alocarea unui buffer de imagine. Tabelul consemnează verificarea vizuală a PDF24. Comparația Vision–PDF24 rămâne de făcut după o rulare Vision reușită.

De la rădăcina Cognito, folosește un folder gol pentru rezultatele Vision.

```sh
lucru_ocr=$(mktemp -d)
mkdir "$lucru_ocr/vision" "$lucru_ocr/pdf24"
clang -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX15.4.sdk \
  -fobjc-arc -framework Foundation -framework AppKit -framework PDFKit \
  -framework Vision -framework CoreML ../Atelier/Echipa/Import/ocr_pascanu.m -o "$lucru_ocr/ocr_pascanu"
"$lucru_ocr/ocr_pascanu" \
  '../Biblioteca/Anul II/Genetica/Pascanu 2005 - Aplicatii practice in genetica umana.pdf' \
  "$lucru_ocr/vision" "$lucru_ocr/pdf24"
```

Ultimul argument salvează stratul PDF24 pentru pp. 23, 41 și 134, ca să poți compara cele două rezultate cu scanul. Varianta `ocr_pascanu --pdf24 CARTE.pdf FOLDER` extrage stratul PDF24 pentru toată cartea.
