# Idei pentru Cognito

## 2026-12-09 — Apis local pentru terminologie

**De probat.** Andrei vrea să folosească un model local pentru terminologie, cu un capitol per cerere, ca să păstreze mai mult din cotele Claude și OpenAI pentru explicații, evaluare și dezvoltare.

- Începem pe Mac-ul cu 16 GB, cu Qwen3.5 4B în Ollama. Încercăm 9B pe aceleași pagini dacă merită comparat timpul de lucru și calitatea.
- Andrei trimite un capitol o singură dată. Apis îl procesează pe secțiuni scurte și întoarce o singură listă cu propuneri. Fiecare propunere păstrează termenul, definiția propusă, fragmentul care o susține și pagina din ediția folosită. Pentru PDF păstrăm și indexul paginii când diferă de numărul tipărit.
- Comparăm propunerile cu registrul Apis. Marcăm suprapunerile și cazurile ambigue pentru revizie. Importul se face după validare, prin fluxul existent Apis.
- Prima probă pe un capitol de Genetică măsoară fidelitatea definițiilor, corectitudinea paginilor, termenii relevanți omişi, dublurile semnalate, timpul de corectare și câte cereri către modelele online s-ar economisi.
