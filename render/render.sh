#!/bin/bash
# Rebuild the README from the v2.5 inspector using Chrome and Three.js.
# Use render/render.sh --glasses-only to skip the separate KiCad board renders.
set -euo pipefail
cd "$(dirname "$0")/.."
OUT=docs/media
mkdir -p "$OUT"
CHROME=${CHROME:-"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"}
KC=${KICAD_CLI:-"$HOME/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"}
PY=${PY:-.venv/bin/python}
PORT=${PORT:-8765}
# Only expose the two render inputs to the local web server.
WORK=$(mktemp -d)
mkdir -p "$WORK/www/render" "$WORK/www/v2/cad/concepts/viewer_v25"
cp render/glasses.html "$WORK/www/render/"
cp v2/cad/concepts/viewer_v25/index.html "$WORK/www/v2/cad/concepts/viewer_v25/"
python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$WORK/www" >/dev/null 2>&1 &
SRV=$!
trap 'kill "$SRV" 2>/dev/null || true; rm -rf "$WORK"' EXIT
sleep 1
kill -0 "$SRV"
for v in hero xray exploded front; do
  "$CHROME" --headless=new --user-data-dir="$WORK/profile" --use-angle=metal --hide-scrollbars \
    --window-size=1600,900 --force-device-scale-factor=1.5 --virtual-time-budget=20000 \
    --screenshot="$WORK/glasses_$v.png" --dump-dom "http://127.0.0.1:$PORT/render/glasses.html?view=$v" \
    > "$WORK/page.html"
  grep -q '<title>done</title>' "$WORK/page.html" || { echo "Render failed for $v" >&2; exit 1; }
done
"$PY" render/trim.py "$WORK"/glasses_*.png
cp "$WORK"/glasses_*.png "$OUT/"
if [[ ${1:-} == --glasses-only ]]; then exit 0; fi

for b in main:1.0 mic:0.8 speaker:0.8; do
  n=${b%%:*}; z=${b##*:}
  "$KC" pcb render --quality high --background transparent --preset follow_pcb_editor -w 1600 -h 900 \
    --rotate '-38,0,28' --zoom "$z" -o "$OUT/board_$n.png" "v2/pcb/$n/$n.kicad_pcb" >/dev/null
  echo "board_$n.png"
done
"$PY" render/trim.py "$OUT"/board_*.png
