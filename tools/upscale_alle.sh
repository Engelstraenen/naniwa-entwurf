#!/bin/zsh
# Alle KI-Videos der Seite nacheinander auf 4K: Real-ESRGAN x2plus (Apple-GPU) -> Master im Cache -> tools/vid4k.sh
# Nie zwei Upscales gleichzeitig: wartet, solange ein fremder upscale_vid.py laeuft.
# Aufruf: tools/upscale_alle.sh   (Format je Zeile: name|quelle|vorher-breite)
cd "${0:A:h}/.."
C=~/Library/Caches/video-upscale; W=$C/work/naniwa; mkdir -p $W
LISTE=(
  "n-tantan|vorschau/7b-tantan.mp4|0"
  "n-schlange-v3c|vorschau/3c-schlange.mp4|0"
  "s-nigiri|vorschau/4-nigiri.mp4|0"
  "s-teller-v5b|vorschau/5b-sushiteller.mp4|0"
  "n-vorspeisen|vorschau/6-vorspeisen-2k.mp4|1600"
  "n-tokusei|vorschau/8b-tokusei-miso-2k.mp4|1600"
)
for z in $LISTE; do
  n=${z%%|*}; r=${z#*|}; q=${r%%|*}; v=${r##*|}
  [[ -s $W/$n.mp4 ]] && { echo "== $n schon da"; continue; }
  while pgrep -f upscale_vid.py >/dev/null; do echo "warte auf fremden Upscale $(date +%H:%M)"; sleep 120; done
  echo "== $n START $(date +%H:%M)"
  $C/venv/bin/python tools/upscale_vid.py --gewichte $C/RealESRGAN_x2plus.pth --in $q --out $W/$n.tmp.mp4 --breite 3840 --vorher $v > $W/$n.log 2>&1 || { tail -3 $W/$n.log; exit 1; }
  mv $W/$n.tmp.mp4 $W/$n.mp4
  tools/vid4k.sh $W/$n.mp4 $n
  echo "== $n FERTIG $(date +%H:%M)"
done
echo "ALLE FERTIG $(date +%H:%M)"
