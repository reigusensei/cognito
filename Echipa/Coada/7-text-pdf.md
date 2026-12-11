Efort: medium
Dosar: ~/Desktop/Medicina/Cognito

# Sarcina 7: cel mai bun text din PDF (comparație de unelte)

**Scopul:** pachetele se bazează pe `Texte/`, deci textul trebuie să fie bun la cifre, exponenți, tabele și etichete. Textul actual vine din stratul PDF24.

Citești: `Texte/Pascanu 2005/README.md` și liniile din `Semnalari.tsv` pentru p. 23, 41 și 134.

Compari, pe paginile tipărite 23, 41 și 134 din `../Biblioteca/Anul II/Genetica/Pascanu 2005 - Aplicatii practice in genetica umana.pdf` (PDF = tipărit + 3): PDF24 (actual), `ocrmac` (Apple Vision), Docling, Marker, `pymupdf4llm` și OCRmyPDF. Uneltele Python sunt în mediul `~/.cognito-venv` (rulezi cu `~/.cognito-venv/bin/python`), iar OCRmyPDF prin Homebrew. Folosești doar ce e deja instalat; nu instalezi nimic și nu descarci modele. Pe cele lipsă le notezi, cu comanda de instalare. Reperul e imaginea paginii: o privești tu.

Rezultatul: `Texte/Pascanu 2005/comparatie-ocr.md`, cu un tabel pe unealtă (cifre corecte, exponenți, tabele, etichetele figurii, paginarea, timpul pe pagină) și recomandarea pentru toată cartea și pentru cărțile următoare. **Nu înlocuiești** textele existente.
