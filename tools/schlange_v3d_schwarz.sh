#!/bin/zsh
# V3d Schlange mit schwarzem Schleier Stufe 29 (Eugen 01.12.2026) aus dem 4K-Upscale -> Web-Fassungen (eigener Arbeitsordner)
cd "${0:A:h}/.."
W=~/Library/Caches/video-upscale/work/naniwa
WH=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x $W/v3d-4k.mp4)
echo "Schleier START $(date +%H:%M) $WH"
ffmpeg -v error -y -i $W/v3d-4k.mp4 -filter_complex "[0:v]format=rgb24,eq=saturation=0.25:contrast=0.9,gblur=sigma=1.5[a];color=c=0x0e0e0e:s=${WH}:r=24[g];[a][g]blend=all_mode=normal:all_opacity=0.5:shortest=1,format=yuv420p" -c:v libx264 -preset slow -crf 12 -an $W/n-schlange-v3d-schleier.mp4 || exit 1
ffmpeg -v error -y -ss 2 -i $W/n-schlange-v3d-schleier.mp4 -frames:v 1 -vf "scale=1920:-2:flags=lanczos" -q:v 3 site/assets/img/n-schlange-v3d.jpg
rm -rf $W/web-n-schlange-v3d; mkdir -p $W/web-n-schlange-v3d
python3 ~/.claude/tools/web_video.py $W/n-schlange-v3d-schleier.mp4 $W/web-n-schlange-v3d --name n-schlange-v3d --desk 3840 --handy 1080 > $W/n-schlange-v3d-web.log 2>&1 || { tail -5 $W/n-schlange-v3d-web.log; exit 1; }
cp $W/web-n-schlange-v3d/n-schlange-v3d-* site/assets/video/ && rm -rf $W/web-n-schlange-v3d
sed -n '/^Datei/,/^$/p' $W/n-schlange-v3d-web.log
echo "== n-schlange-v3d FERTIG $(date +%H:%M)"
