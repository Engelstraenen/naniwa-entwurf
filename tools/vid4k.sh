#!/bin/zsh
# 4K-Master -> Web-Fassungen fuer die Seite (Loop-Videos, -g 30):
#   site/assets/video/<n>.mp4    3840 breit (Desktop)
#   site/assets/video/<n>-h.mp4  1920 breit (kleine Bildschirme quer)
#   site/assets/video/<n>-m.mp4  1440x1920 Hochkant-Ausschnitt in voller Hoehe (Handy hochkant)
#   site/assets/img/<n>.jpg      Startbild (Poster) 1920 breit
# Aufruf: tools/vid4k.sh <master.mp4> <name> [schaerfe=0.5]
cd "${0:A:h}/.."
src=$1; n=$2; s=${3:-0.5}; out=site/assets/video/$n
enc=(-c:v libx264 -preset slow -g 30 -pix_fmt yuv420p -movflags +faststart -an)
ffmpeg -v error -y -i $src -vf "scale=3840:-2:flags=lanczos,unsharp=5:5:$s" $enc -crf ${CRF:-22} $out.mp4 &&
ffmpeg -v error -y -i $src -vf "scale=1920:-2:flags=lanczos,unsharp=5:5:$s" $enc -crf 23 $out-h.mp4 &&
ffmpeg -v error -y -i $src -vf "crop=trunc(ih*3/8)*2:ih,scale=1440:1920:flags=lanczos,unsharp=5:5:$s" $enc -crf 23 $out-m.mp4 &&
ffmpeg -v error -y -i $out.mp4 -frames:v 1 -vf "scale=1920:-2:flags=lanczos" -q:v 3 site/assets/img/$n.jpg &&
ls -la $out.mp4 $out-h.mp4 $out-m.mp4 | awk '{printf "%.1f MB %s\n", $5/1048576, $9}'
