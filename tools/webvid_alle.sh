#!/bin/zsh
# Alle Seitenvideos regelkonform (Masterfile V2.96) aus den 4K-Mastern: nachschärfen, dann ~/.claude/tools/web_video.py
# Desktop 3840 (Eugens Wunsch 4K) + Handy 1080, je AV1 + HEVC + H.264, VMAF-gemessen. Aufruf: tools/webvid_alle.sh [name ...]
cd "${0:A:h}/.."
W=~/Library/Caches/video-upscale/work/naniwa
typeset -A M
M=(n-anrichten originale/noodle.mp4 s-original originale/sushi.mp4 n-vorspeisen $W/n-vorspeisen.mp4 n-tantan $W/n-tantan.mp4
   n-tokusei $W/n-tokusei.mp4 s-nigiri $W/s-nigiri.mp4 s-teller-v5b $W/s-teller-v5b.mp4 n-schlange-v3c $W/n-schlange-v3c.mp4)
if (( $# )); then LISTE=($@); else LISTE=(n-anrichten s-original n-vorspeisen n-tantan n-tokusei s-nigiri s-teller-v5b n-schlange-v3c); fi
for n in $LISTE; do
  echo "== $n START $(date +%H:%M)"
  ffmpeg -v error -y -i ${M[$n]} -vf "scale=3840:-2:flags=lanczos,unsharp=5:5:${SCHAERFE:-0.5}" -c:v libx264 -preset slow -crf 12 -pix_fmt yuv420p -an $W/$n-scharf.mp4 || exit 1
  mkdir -p $W/web-$n && python3 ~/.claude/tools/web_video.py $W/$n-scharf.mp4 $W/web-$n --name $n --desk 3840 --handy 1080 > $W/$n-web.log 2>&1 || { tail -5 $W/$n-web.log; exit 1; }
  cp $W/web-$n/$n-* site/assets/video/ && rm -rf $W/web-$n
  sed -n '/^Datei/,/^$/p' $W/$n-web.log
  echo "== $n FERTIG $(date +%H:%M)"
done
echo "ALLE WEB FERTIG $(date +%H:%M)"
