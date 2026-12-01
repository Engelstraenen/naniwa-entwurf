#!/bin/zsh
# V3d Schlange (Dreamina Seedance 2.5 720p, 01.12.2026): 4K hochrechnen -> grauer Schleier (Eugen: Stufe 23 "mittel") -> Web-Fassungen
cd "${0:A:h}/.."
W=~/Library/Caches/video-upscale/work/naniwa; C=~/Library/Caches/video-upscale
while pgrep -f "python[^ ]* [^ ]*upscale_vid[.]py --gewichte" >/dev/null; do echo "warte auf fremden Upscale $(date +%H:%M)"; sleep 120; done
echo "Upscale START $(date +%H:%M)"
[ -f $W/v3d-4k.mp4 ] || $C/venv/bin/python $C/upscale_vid.py --gewichte $C/RealESRGAN_x2plus.pth --in $W/v3d-720p.mp4 --out $W/v3d-4k.mp4 --breite 3840 --fps 24 > $W/v3d-up.log 2>&1 || { tail -3 $W/v3d-up.log; exit 1; }
echo "Upscale FERTIG $(date +%H:%M)"
WH=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x $W/v3d-4k.mp4)
# Schleier 23: weniger Farbe, weicher Kontrast, leichte Unschärfe, 38 % kühles Grau darüber
ffmpeg -v error -y -i $W/v3d-4k.mp4 -filter_complex "[0:v]format=rgb24,eq=saturation=0.3:contrast=0.85,gblur=sigma=1.5[a];color=c=0x8a8d90:s=${WH}:r=24[g];[a][g]blend=all_mode=normal:all_opacity=0.38:shortest=1,format=yuv420p" -c:v libx264 -preset slow -crf 12 -an $W/n-schlange-v3d-schleier.mp4 || exit 1
ffmpeg -v error -y -ss 2 -i $W/n-schlange-v3d-schleier.mp4 -frames:v 1 -vf "scale=1920:-2:flags=lanczos" -q:v 3 site/assets/img/n-schlange-v3d.jpg
python3 ~/.claude/tools/web_video.py $W/n-schlange-v3d-schleier.mp4 site/assets/video --name n-schlange-v3d --desk 3840 --handy 1080 > $W/n-schlange-v3d-web.log 2>&1 || { tail -5 $W/n-schlange-v3d-web.log; exit 1; }
sed -n '/^Datei/,/^$/p' $W/n-schlange-v3d-web.log
echo "SCHLANGE FERTIG $(date +%H:%M)"
