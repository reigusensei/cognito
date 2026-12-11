PARTEA 1: verificarea celor 90 de grile din profilul „Genetică, capitolul 1 Pașcanu” (generate de Claude, toate „nesigure”).
- Pentru fiecare grilă verifici: verdictul fiecăreia dintre cele 5 variante, față de pagină; justificarea și pagina fiecărei variante; că rangul se potrivește cu ce cere grila; regulile de construcție din Tyto §3 (NBME), inclusiv că enunțul cere exact ce verifică variantele; pasul decisiv.
- Rezultatul, numai prin registru.py:
  a) grila e corectă: o marchezi verificată (item verifica);
  b) grila are o greșeală reparabilă: o corectezi sau o înlocuiești (item inlocuieste) cu motivul scris. Grila modificată rămâne nesigură, pentru verificarea lui Claude;
  c) nu poți decide: rămâne nesigură, cu motivul notat.
- g069: enunțul întreabă „de ce depinde de tată sexul copilului”, dar varianta A („se stabilește la fecundare”) e adevărată fără să răspundă la „de ce”. Repar-o.
- Cerința pascanu2005:c1:r04 cuprinde homogametic și heterogametic, dar are legătură doar la t:homogametic. Adaugă legătura la termenul pentru heterogametic, dacă există în registru_apis.json. Dacă nu există, doar notezi.
- Distribuția variantelor corecte e dezechilibrată (23 de grile cu una, 19 cu două, 38 cu trei, 10 cu patru). Unde poți schimba o variantă fără să faci grila mai slabă, apropie distribuția de una echilibrată. Fiecare grilă schimbată rămâne nesigură.
- La final, `registru.py verifica` și `PRAGMA quick_check` trebuie să treacă.
Raportul: câte grile ai verificat, câte ai corectat sau înlocuit (lista și motivul), câte au rămas nesigure (cu motiv), distribuția nouă și ce ai făcut la g069 și r04.
