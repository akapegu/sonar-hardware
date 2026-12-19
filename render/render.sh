#!/bin/bash
# Regenerates the README images in docs/media/.
#   glasses_*.png : the v2.1 frame (v2/cad/concepts/viewer_v21/glasses_v21.glb) rendered by render/glasses.html
#                   in headless Chrome (three.js)
#   board_*.png   : KiCad 3D renders of the three v2 boards (kicad-cli pcb render)
# usage: render/render.sh   (needs Google Chrome, KiCad 8+ and Pillow; run v2/cad/concepts/parts_v21.py <ref STL>
#          and glb_parts_v21.py first)
set -e
cd "$(dirname "$0")/.."
OUT=docs/media
mkdir -p $OUT
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
KC=${KICAD_CLI:-~/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli}

PORT=8765
python3 -m http.server $PORT --bind 127.0.0.1 >/dev/null 2>&1 &
SRV=$!
trap 'kill $SRV' EXIT
sleep 1
for v in hero xray exploded front; do
  "$CHROME" --headless=new --disable-gpu-sandbox --use-angle=metal --hide-scrollbars \
    --window-size=1600,900 --force-device-scale-factor=1.5 --virtual-time-budget=20000 \
    --screenshot="$PWD/$OUT/glasses_$v.png" "http://127.0.0.1:$PORT/render/glasses.html?view=$v" 2>/dev/null
  echo "glasses_$v.png"
done

for b in main:1.0 mic:0.8 speaker:0.8; do
  n=${b%%:*}; z=${b##*:}
  $KC pcb render --quality high --background transparent --preset follow_pcb_editor -w 1600 -h 900 \
    --rotate '-38,0,28' --zoom $z -o $OUT/board_$n.png v2/pcb/$n/$n.kicad_pcb >/dev/null
  echo "board_$n.png"
done

# crop empty margins (needs Pillow; the repo's .venv has it)
${PY:-.venv/bin/python} render/trim.py $OUT/glasses_*.png $OUT/board_*.png
