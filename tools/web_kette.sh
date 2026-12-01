#!/bin/zsh
# NANIWA Web-Videos (01.12.2026): Phase A = Handy-Dateien (9:16-Ausschnitt auf die Handlung), Phase B = Desktop Schlange, Phase C = restliche Desktop-Dateien
# Aufruf: tools/web_kette.sh [A|B|C ...]   (Standard: A B C)
cd "${0:A:h}/.."
W=~/Library/Caches/video-upscale/work/naniwa
typeset -A M X
M=(n-anrichten originale/noodle.mp4 s-original originale/sushi.mp4 n-vorspeisen $W/n-vorspeisen.mp4 n-tantan $W/n-tantan.mp4
   n-tokusei $W/n-tokusei.mp4 s-nigiri $W/s-nigiri.mp4 s-teller-v5b $W/s-teller-v5b.mp4)
X=(n-anrichten 0.5 s-original 0.42 n-vorspeisen 0.47 n-tantan 0.4 n-tokusei 0.5 s-nigiri 0.5 s-teller-v5b 0.5 n-schlange-v3d 0.5)
master(){  # nachgeschärfter 4K-Master (bzw. Schlange mit schwarzem Schleier 29)
  local n=$1 f=$W/$1-scharf.mp4
  [ $n = n-schlange-v3d ] && f=$W/n-schlange-v3d-schleier.mp4
  if [ ! -s $f.ok ]; then
    if [ $n = n-schlange-v3d ]; then
      local WH=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x $W/v3d-4k.mp4)
      ffmpeg -v error -y -i $W/v3d-4k.mp4 -filter_complex "[0:v]format=rgb24,eq=saturation=0.25:contrast=0.9,gblur=sigma=1.5[a];color=c=0x0e0e0e:s=${WH}:r=24[g];[a][g]blend=all_mode=normal:all_opacity=0.5:shortest=1,format=yuv420p" -c:v libx264 -preset slow -crf 12 -an $f || return 1
      ffmpeg -v error -y -ss 2 -i $f -frames:v 1 -vf "scale=1920:-2:flags=lanczos" -q:v 3 site/assets/img/n-schlange-v3d.jpg
    else
      ffmpeg -v error -y -i ${M[$n]} -vf "scale=3840:-2:flags=lanczos,unsharp=5:5:0.5" -c:v libx264 -preset slow -crf 12 -pix_fmt yuv420p -an $f || return 1
    fi
    echo ok > $f.ok
  fi
  echo $f
}
web(){  # web <name> <d|m>
  local n=$1 v=$2 f; f=$(master $n) || { echo "Master $n FEHLER"; return 1; }
  rm -rf $W/web-$n-$v; mkdir -p $W/web-$n-$v
  NUR=$v python3 tools/web_video_nur.py $f $W/web-$n-$v --name $n --desk 3840 --handy 1080 --hoch ${X[$n]} > $W/$n-$v-web.log 2>&1 || { tail -4 $W/$n-$v-web.log; return 1; }
  cp $W/web-$n-$v/$n-$v* site/assets/video/ && rm -rf $W/web-$n-$v
  grep -E "^$n-$v" $W/$n-$v-web.log
  echo "== $n $v FERTIG $(date +%H:%M)"
}
PH=(${@:-A B C}); (( $# )) || PH=(A B C)
for p in $PH; do
  case $p in
    A) for n in n-schlange-v3d n-anrichten s-original n-vorspeisen n-tantan n-tokusei s-nigiri s-teller-v5b; do web $n m; done; echo "PHASE A FERTIG $(date +%H:%M)";;
    B) web n-schlange-v3d d; echo "PHASE B FERTIG $(date +%H:%M)";;
    C) for n in n-vorspeisen n-tantan n-tokusei s-nigiri s-teller-v5b; do web $n d; done; echo "PHASE C FERTIG $(date +%H:%M)";;
  esac
done
