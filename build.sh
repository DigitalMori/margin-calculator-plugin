#!/usr/bin/env sh
# Crea dist/margin_calculator.zip firmato, da caricare in ZenShop > Plugin.
# uso: ./build.sh /percorso/ZenShop [/percorso/chiave_privata.pem]
set -eu
zenshop="${1:?uso: ./build.sh /percorso/ZenShop [chiave.pem]}"
key="${2:-$HOME/.zenshop-keys/plugin_signing_key.pem}"
here="$(cd "$(dirname "$0")" && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
cp -r "$here/margin_calculator" "$work/margin_calculator"
find "$work" -name __pycache__ -prune -exec rm -rf {} +
(cd "$zenshop" && uv run python manage.py plugins sign "$work/margin_calculator" --key "$key")
mkdir -p "$here/dist"
rm -f "$here/dist/margin_calculator.zip"
(cd "$work" && python3 -m zipfile -c "$here/dist/margin_calculator.zip" margin_calculator)
echo "Creato $here/dist/margin_calculator.zip"
