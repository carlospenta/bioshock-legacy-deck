#!/usr/bin/env bash
# BioShock Legacy PT-BR + Steam Deck - instalador rapido
# Uso no Konsole do Steam Deck:
#   bash <(curl -fsSL https://raw.githubusercontent.com/carlospenta/bioshock-legacy-deck/main/instalar.sh)
set -euo pipefail
REPO="carlospenta/bioshock-legacy-deck"
ASSET="pacote.tar.gz"
DEST="$HOME/.local/share/bioshock-legacy-deck"
rm -rf "$HOME/.local/share/bioshock-ptbr"  # pasta da versao anterior do instalador
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

echo "== BioShock Legacy PT-BR + Steam Deck =="
for c in curl tar python3; do command -v "$c" >/dev/null || { echo "Falta o comando / Missing command: $c"; exit 1; }; done

TOKEN="${GH_TOKEN:-${GITHUB_TOKEN:-}}"
BRANCH="${BS_BRANCH:-main}"
echo "Baixando a versao mais recente / Downloading the latest version (~110 MB)..."
if [ -n "$TOKEN" ]; then
  curl -fL --progress-bar -H "Authorization: Bearer $TOKEN" -o "$TMP/$ASSET" "https://api.github.com/repos/$REPO/tarball/$BRANCH"
else
  curl -fL --progress-bar -o "$TMP/$ASSET" "https://codeload.github.com/$REPO/tar.gz/refs/heads/$BRANCH"
fi

mkdir -p "$TMP/x"; tar -xzf "$TMP/$ASSET" -C "$TMP/x" --strip-components=1
rm -rf "$DEST.old"; [ -d "$DEST" ] && mv "$DEST" "$DEST.old"
mkdir -p "$(dirname "$DEST")"; mv "$TMP/x" "$DEST"; rm -rf "$DEST.old"
echo "OK: $DEST ($(cat "$DEST/VERSAO"))"
echo
exec python3 "$DEST/bspatch.py" "$@"
