#!/usr/bin/env python3
"""GLOBALE Web-Video-Komprimierung (Masterfile V2.96): klein + schnell, Qualität messbar erhalten.

Start:
  python3 ~/.claude/tools/web_video.py <master.mp4> <ausgabeordner> [--typ loop|scroll] [--name hero]
         [--desk 2560] [--handy 1080] [--hoch 0.5] [--vmaf 93]

Erzeugt aus dem (4K-)Master:
  <name>-d.av1.mp4   Desktop AV1  (kleinste Datei: Chrome, Edge, Firefox, Safari mit AV1-Hardware)
  <name>-d.hevc.mp4  Desktop HEVC (hvc1: alle iPhones/Macs mit Safari ohne AV1)
  <name>-d.mp4       Desktop H.264 Notnagel (feste CRF, läuft überall)
  <name>-m.*         dasselbe fürs Handy (Breite --handy; mit --hoch X als 9:16-Hochformat-Ausschnitt,
                     X = waagerechte Bildmitte 0..1)
  --typ scroll: nur H.264 ALL-INTRA (-g 1, jedes Bild eigenständig, sauberes Spulen), Desktop + Handy
  <name>-poster-d.webp / -m.webp   Startbild (gehört als poster + preload ins HTML)
Alles ohne Ton (-an), yuv420p, faststart, Bildrate der Quelle (avg_frame_rate, nicht r_frame_rate).
Qualität: VMAF gegen den Master in gleicher Größe (Handy-Datei mit VMAF-Handy-Modell), gemessen an einem
5-s-Ausschnitt aus der Mitte. Absolute Werte taugen bei hochgerechneten/nachgeschärften Filmen nicht (deren
Kornrauschen drückt selbst nahezu verlustfreie Dateien auf VMAF ~83, gemessen NEANDERTAL 01.12.2026). Darum
RELATIV: Anker = nahezu verlustfreie Fassung (H.264 CRF 12). Ziel = min(--vmaf, Anker - --abstand)
(Standard 93 bzw. Abstand 3 Punkte = kein sichtbarer Unterschied). Start mit sparsamem CRF, dann
schrittweise besser, bis das Ziel erreicht ist -> kleinste Datei ohne sichtbaren Verlust.
Am Ende Tabelle (Pixel, CRF, VMAF, Anker, MB, MB/10 s) + fertiger HTML-Code.
"""
import json
import os
import subprocess
import sys

a = sys.argv[1:]


def opt(n, d):
    if n in a:
        i = a.index(n)
        v = a[i + 1]
        del a[i:i + 2]
        return v
    return d


TYP = opt("--typ", "loop")
NAME = opt("--name", None)
DESK = int(opt("--desk", 2560))
HANDY = int(opt("--handy", 1080))
HOCH = opt("--hoch", None)
ZIEL = float(opt("--vmaf", 93))
ABST = float(opt("--abstand", 3 if TYP == "loop" else 4))
if len(a) < 2:
    print(__doc__)
    sys.exit(2)
SRC, OUT = a[0], a[1].rstrip("/") + "/"
os.makedirs(OUT, exist_ok=True)
NAME = NAME or os.path.splitext(os.path.basename(SRC))[0]


def probe():
    r = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                            "stream=width,height,avg_frame_rate:format=duration", "-of", "json", SRC]))
    s = r["streams"][0]
    n, d = s["avg_frame_rate"].split("/")
    fps = round(float(n) / float(d), 3)
    return s["width"], s["height"], fps, float(r["format"]["duration"])


W, H, FPS, DUR = probe()
FPS_S = str(24 if abs(FPS - 24) < .2 else 25 if abs(FPS - 25) < .2 else 30 if abs(FPS - 30) < .3 else 60 if abs(FPS - 60) < .5 else FPS)


def vf_for(variant):
    if variant == "d":
        w = min(DESK, W)
        return "scale=%d:-2:flags=lanczos,fps=%s,format=yuv420p" % (w, FPS_S)
    if HOCH is not None:  # 9:16 Ausschnitt aus Querformat
        cw = int(H * 9 / 16) // 2 * 2
        x = max(0, min(W - cw, int(float(HOCH) * W - cw / 2)))
        return "crop=%d:%d:%d:0,scale=%d:-2:flags=lanczos,fps=%s,format=yuv420p" % (cw, H, x, HANDY, FPS_S)
    return "scale=%d:-2:flags=lanczos,fps=%s,format=yuv420p" % (min(HANDY, W), FPS_S)


SS = max(0.0, DUR / 2 - 2.5)
TT = min(5.0, DUR)


def ref_for(variant):
    """Referenz = 5-s-Ausschnitt des Masters, gleich zugeschnitten, verlustfrei."""
    fn = OUT + ".ref-%s-%s.mkv" % (NAME, variant)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(SS), "-t", str(TT), "-i", SRC, "-vf", vf_for(variant), "-an",
                    "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", fn], check=True)
    return fn


def vmaf(dist, ref, variant):
    log = OUT + ".vmaf.json"
    model = ":model='version=vmaf_v0.6.1\\:enable_transform=true'" if variant == "m" else ""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", dist, "-i", ref, "-lavfi",
                    "[0:v]setpts=PTS-STARTPTS[d];[1:v]setpts=PTS-STARTPTS[r];[d][r]libvmaf=n_subsample=2:n_threads=8:log_fmt=json:log_path=%s%s" % (log, model),
                    "-f", "null", "-"], check=True)
    return json.load(open(log))["pooled_metrics"]["vmaf"]["mean"]


def encode(variant, codec, crf, fn, src=None):
    vf = vf_for(variant)
    src = src or SRC
    base = ["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", vf if src == SRC else "null", "-an", "-movflags", "+faststart"]
    if codec == "av1":
        cmd = base + ["-c:v", "libsvtav1", "-crf", str(crf), "-preset", "5", "-g", str(int(float(FPS_S) * 2)), "-svtav1-params", "tune=0:svt-log-level=0", fn]
    elif codec == "hevc":
        cmd = base + ["-c:v", "libx265", "-crf", str(crf), "-preset", "slow", "-tag:v", "hvc1", "-x265-params", "log-level=error:keyint=%d" % int(float(FPS_S) * 2), fn]
    elif TYP == "scroll":
        cmd = base + ["-c:v", "libx264", "-crf", str(crf), "-preset", "slow", "-g", "1", "-bf", "0", "-profile:v", "high", fn]
    else:
        cmd = base + ["-c:v", "libx264", "-crf", str(crf), "-preset", "slow", "-g", str(int(float(FPS_S) * 2)), "-profile:v", "high", "-tune", "film", fn]
    subprocess.run(cmd, check=True)


# Start-CRF (sparsam), Notnagel-H.264 fest
START = {("av1", "d"): 40, ("av1", "m"): 42, ("hevc", "d"): 30, ("hevc", "m"): 31}
FEST = {"d": 27, "m": 28}
if TYP == "scroll":
    START = {("h264", "d"): 28, ("h264", "m"): 30}
codecs = ["av1", "hevc", "h264"] if TYP == "loop" else ["h264"]
MINCRF = {"av1": 20, "hevc": 16, "h264": 14}

zeilen = []
for variant in tuple(os.environ.get("NUR", "dm")):
    ref = ref_for(variant)
    anker_fn = OUT + ".anker.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ref, "-an", "-c:v", "libx264", "-crf", "12", "-preset", "slow", anker_fn], check=True)
    anker = vmaf(anker_fn, ref, variant)
    ziel = min(ZIEL, anker - ABST)
    print("[%s] Anker %.1f -> Ziel %.1f" % (variant, anker, ziel), flush=True)
    for c in codecs:
        fn = OUT + "%s-%s%s.mp4" % (NAME, variant, {"av1": ".av1", "hevc": ".hevc"}.get(c, ""))
        probe_fn = OUT + ".probe.mp4"
        if (c, variant) in START:
            crf = START[(c, variant)]
            MAXCRF = {"av1": 55, "hevc": 40, "h264": 36}[c]

            def test(k):
                encode(variant, c, k, probe_fn, src=ref)
                vv = vmaf(probe_fn, ref, variant)
                print("   %s crf %d: VMAF %.1f  %.2f MB/5s" % (c, k, vv, os.path.getsize(probe_fn) / 1e6), flush=True)
                return vv
            v = test(crf)
            if v >= ziel + 2:  # deutlich besser als nötig -> sparsamer werden, letzte gute behalten
                while crf + 3 <= MAXCRF:
                    v2 = test(crf + 3)
                    if v2 < ziel:
                        break
                    crf, v = crf + 3, v2
            else:
                while v < ziel and crf > MINCRF[c]:
                    crf -= 4 if v < ziel - 4 else 2
                    v = test(crf)
        else:
            crf = FEST[variant]
            encode(variant, c, crf, probe_fn, src=ref)
            v = vmaf(probe_fn, ref, variant)
        encode(variant, c, crf, fn)
        mb = os.path.getsize(fn) / 1e6
        info = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", fn]).decode().strip()
        zeilen.append((os.path.basename(fn), info, crf, v, anker, mb, mb / DUR * 10, ziel))
    # Poster (ffmpeg hat hier keinen WebP-Encoder -> PNG + Pillow)
    png = OUT + ".poster.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-vf", vf_for(variant), "-frames:v", "1", png], check=True)
    from PIL import Image, ImageFilter
    Image.open(png).filter(ImageFilter.UnsharpMask(radius=1.6, percent=60, threshold=2)).save(
        OUT + "%s-poster-%s.webp" % (NAME, variant), "WEBP", quality=80, method=6)
    for f in (ref, anker_fn, probe_fn, png):
        try:
            os.remove(f)
        except OSError:
            pass
try:
    os.remove(OUT + ".vmaf.json")
except OSError:
    pass

mb_src = os.path.getsize(SRC) / 1e6
print("\nMaster: %s  %dx%d  %s fps  %.1f s  %.1f MB" % (os.path.basename(SRC), W, H, FPS_S, DUR, mb_src))
print("%-24s %-10s %4s %6s %6s %7s %7s" % ("Datei", "Pixel", "CRF", "VMAF", "Anker", "MB", "MB/10s"))
for z in zeilen:
    print("%-24s %-10s %4d %6.1f %6.1f %7.2f %7.2f" % z[:7])
warn = [z for z in zeilen if z[3] < z[7] and not z[0].endswith(("-d.mp4", "-m.mp4")) or (TYP == "scroll" and z[3] < z[7])]
if warn:
    print("\nACHTUNG: Ziel nicht erreicht bei: %s" % ", ".join(z[0] for z in warn))

if TYP == "loop":
    print("""
HTML (Handy eigene Datei; Browser nimmt die erste Quelle, die er kann: AV1 -> HEVC -> H.264):
<video class="bg" muted playsinline loop autoplay preload="metadata"
       poster="assets/{n}-poster-d.webp" data-poster-m="assets/{n}-poster-m.webp">
  <source media="(max-width: 767px)" src="assets/{n}-m.av1.mp4" type='video/mp4; codecs="av01.0.08M.08"'>
  <source media="(max-width: 767px)" src="assets/{n}-m.hevc.mp4" type='video/mp4; codecs="hvc1"'>
  <source media="(max-width: 767px)" src="assets/{n}-m.mp4" type="video/mp4">
  <source src="assets/{n}-d.av1.mp4" type='video/mp4; codecs="av01.0.12M.08"'>
  <source src="assets/{n}-d.hevc.mp4" type='video/mp4; codecs="hvc1"'>
  <source src="assets/{n}-d.mp4" type="video/mp4">
</video>
(Videos unterhalb des ersten Bildschirms: preload="none" + per IntersectionObserver erst kurz vor Sichtbarkeit play();
 Datei-URLs mit ?v=<Version>.)""".format(n=NAME))
else:
    print("""
Scroll-Film: Handy lädt {n}-m.mp4, Desktop {n}-d.mp4 (per matchMedia('(max-width:767px)') wählen, als Blob laden,
nur aktuelle + nächste Station im Speicher).""".format(n=NAME))
