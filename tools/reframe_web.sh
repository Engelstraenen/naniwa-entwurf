#!/bin/zsh
# Handy-Dateien mit Kamerafahrt: tools/reframe.py render -> web_video (nur Handy, ohne --hoch, Datei ist schon 9:16)
cd "${0:A:h}/.."
W=~/Library/Caches/video-upscale/work/naniwa
for n in $@; do
  src=$W/$n-scharf.mp4; [ $n = n-schlange-v3d ] && src=$W/n-schlange-v3d-schleier.mp4
  python3 tools/reframe.py render $src $n $W/$n-hoch.mp4 > /dev/null || { echo "$n RENDER FEHLER"; continue; }
  rm -rf $W/web-$n-m; mkdir -p $W/web-$n-m
  NUR=m python3 tools/web_video_nur.py $W/$n-hoch.mp4 $W/web-$n-m --name $n --handy 1080 > $W/$n-m-web.log 2>&1 || { echo "$n WEB FEHLER"; tail -3 $W/$n-m-web.log; continue; }
  cp $W/web-$n-m/$n-m* site/assets/video/ && rm -rf $W/web-$n-m
  grep -E "^$n-m" $W/$n-m-web.log | head -3
  echo "== $n FERTIG $(date +%H:%M)"
done
