#!/usr/bin/env sh
# Copia il plugin in una installazione ZenShop: ./install.sh /percorso/ZenShop
# (non un symlink: il loader di ZenShop rifiuta i plugin che risolvono fuori da app/plugins)
set -eu
target="${1:?uso: ./install.sh /percorso/ZenShop}/app/plugins/margin_calculator"
rm -rf "$target"
cp -r "$(dirname "$0")/margin_calculator" "$target"
find "$target" -name __pycache__ -prune -exec rm -rf {} +
echo "Installato in $target"
