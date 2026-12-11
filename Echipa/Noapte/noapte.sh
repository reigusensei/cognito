#!/bin/bash
# Lucrarea de noapte: o copie de siguranță, apoi patru sesiuni Codex, una după alta.
# Pornire: caffeinate -i bash ~/Desktop/Medicina/Cognito/Echipa/Noapte/noapte.sh
COG="$HOME/Desktop/Medicina/Cognito"; N="$COG/Echipa/Noapte"; LOG="$N/noapte.log"
cd "$COG" || exit 1
verifica_pauza() {
  if [ -f "$COG/Echipa/PAUZA" ]; then
    echo "Producția Cognito este în pauză. Vezi Echipa/PAUZA." >&2
    exit 75
  fi
}
verifica_pauza
mkdir -p "$HOME/Desktop/Medicina/Cognito_copii"
Z="$HOME/Desktop/Medicina/Cognito_copii/Cognito-$(date +%Y-%m-%d-%H%M).zip"
echo "== copia $(date)" >> "$LOG"
( cd "$COG/.." && zip -qr "$Z" Cognito -x '*/node_modules/*' ) && unzip -tq "$Z" >> "$LOG" 2>&1 || { echo "COPIA A EȘUAT, nu pornesc nimic" >> "$LOG"; exit 1; }
for f in 1-verificare.md 2-capitolul-2.md 3-capitolul-3.md 4-capitolul-4.md 5-capitolul-5.md 6-capitolul-6.md 9-reluare.md; do
  verifica_pauza
  echo "== $f $(date)" >> "$LOG"
  codex exec --skip-git-repo-check -s workspace-write -c approval_policy='"never"' -c model_reasoning_effort='"high"' -C "$COG" -o "$N/raspuns-${f%.md}.txt" "$(cat "$N/_comun.md" "$N/$f")" < /dev/null >> "$LOG" 2>&1
  echo "== gata $f, cod $? $(date)" >> "$LOG"
done
echo "== sfârșit $(date)" >> "$LOG"
