Tip: apis-local
Lucrător: ollama
Dosar: .
Text OCR: Texte/Pascanu 2005
Pagini: 51-57

# Sarcina 8 — candidați Apis pentru capitolul V din Pașcanu

Se folosește modelul `apis-local-v2` creat din `Sistem/local/apis-local.Modelfile`.
Paginile `p-NNN.txt` folosesc numerele tipărite. Modelul propune termenul, tipul,
pagina și fragmentul OCR. Se verifică fragmentul și se caută potriviri în registru.
Apelul scrie raportul și candidații în starea sarcinii pentru revizie înainte de Apis.

Proba pe copie folosește `Sistem/local/apis_local.py --text-ocr DOSAR --pagini 51-57
--registru COPIE`. Citești rezultatul JSON pentru timpul pe pagină, candidați,
potriviri și respingeri. Formele fără potrivire exactă pot fi flexiuni sau sinonime.
