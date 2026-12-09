#!/bin/bash
# Rendert eine Weihnachts-Softbody-Variante komplett. Aufruf: bash werkzeug/render.sh <variante> <ausgabeordner>
# Braucht: python mit bpy (pip install bpy), ffmpeg, numpy, Schrift Anton in werkzeug/Anton-Regular.ttf
set -e
W=$(cd "$(dirname "$0")" && pwd); V=$1; O=$(mkdir -p "$2" && cd "$2" && pwd)
PY=${PY:-python3}
$PY $W/soft_v.py $W/varianten.json "$V" "$O" all > "$O/log.txt" 2>&1
ffmpeg -v error -y -framerate 30 -i "$O/f_%04d.jpg" -vf scale=720:1280 -c:v libx264 -crf 16 -preset veryfast -pix_fmt yuv420p "$O/roh.mp4"
TITEL=$(python3 -c "import json;print(json.load(open('$W/varianten.json'))['$V']['titel'])")
SCHLUSS=$(python3 -c "import json;print(json.load(open('$W/varianten.json'))['$V']['schluss'])")
ZEITEN=$(python3 -c "import json;print(' '.join(str(t) for t in sorted(json.load(open('$O/zeiten.json')).values())))")
python3 $W/fertig_soft.py "$O/roh.mp4" "$O/$V.mp4" "$TITEL" "$SCHLUSS" $ZEITEN
rm -f "$O"/f_*.jpg
echo "FERTIG $O/$V.mp4"
