#!/usr/bin/env python3
"""Handy-Hochkant mit Kamerafahrt (01.12.2026, Eugen: „Ramen in der Mitte“): Ein fester 9:16-Ausschnitt reicht nicht,
weil die Handlung wandert. Misst die Bewegung je Zeitpunkt, legt einen geglätteten Kameraweg x(t) darauf und rendert
den 9:16-Ausschnitt mit diesem Weg aus dem 4K-Master.
  python3 tools/reframe.py pfad <master> <name> [--fest t:x ...]   -> data/reframe/<name>.json + Bilderstreifen
  python3 tools/reframe.py render <master> <name> <out.mp4>         -> 9:16 1080x1920 Master (crf 12)"""
import sys, json, subprocess, pathlib
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "data/reframe"; D.mkdir(parents=True, exist_ok=True)

def probe(f):
    r = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=width,height,avg_frame_rate:format=duration", "-of", "json", f]))
    s = r["streams"][0]; n, d = s["avg_frame_rate"].split("/")
    return s["width"], s["height"], float(n) / float(d), float(r["format"]["duration"])

def pfad(master, name, fest):
    W, H, fps, dur = probe(master)
    aw, ah, rate = 320, int(320 * H / W) // 2 * 2, 6
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", master, "-vf", f"fps={rate},scale={aw}:{ah},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, ah, aw).astype(np.float32)
    e = np.abs(np.diff(f, axis=0)).sum(axis=1)            # Bewegung je Spalte und Zeitpunkt
    cw = ah * 9 / 16 / aw                                   # Ausschnittbreite relativ
    k = int(rate * 0.75); xs = []
    for i in range(len(e)):
        w = e[max(0, i - k): i + k + 1].sum(axis=0)
        w = np.convolve(w, np.ones(int(cw * aw)) / (cw * aw), mode="same")
        xs.append((float(w.argmax()) / aw, float(w.max())))
    x = np.array([v for v, _ in xs]); en = np.array([m for _, m in xs])
    x[en < np.percentile(en, 15)] = np.nan                   # ruhige Stellen: Position halten
    if np.all(np.isnan(x)): x[:] = .5
    idx = np.arange(len(x)); ok = ~np.isnan(x); x = np.interp(idx, idx[ok], x[ok])
    t = (idx + 1) / rate
    for ft, fx in fest:                                      # manuelle Stützpunkte überstimmen die Messung (±0,6 s)
        m = np.abs(t - ft) < .6; x[m] = fx
    sig = rate * 0.9; g = np.exp(-0.5 * (np.arange(-3 * sig, 3 * sig + 1) / sig) ** 2); g /= g.sum()
    xp = np.pad(x, len(g) // 2, mode="edge"); x = np.convolve(xp, g, mode="valid")[:len(t)]
    x = np.clip(x, cw / 2, 1 - cw / 2)
    json.dump({"t": [0.0] + t.tolist(), "x": [float(x[0])] + x.tolist(), "dur": dur}, open(D / f"{name}.json", "w"))
    return t, x

def bild(master, name, out):
    from PIL import Image, ImageDraw
    p = json.load(open(D / f"{name}.json")); W, H, fps, dur = probe(master)
    ts = np.arange(0, dur - .1, 1.5); ims = []
    for tt in ts:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{tt:.2f}", "-i", master, "-frames:v", "1", "-vf", "scale=640:-2", f"/tmp/_rf_{name}.png"], check=True)
        im = Image.open(f"/tmp/_rf_{name}.png").convert("RGB"); w, h = im.size; cw = int(h * 9 / 16)
        xc = float(np.interp(tt, p["t"], p["x"])); l = int(min(max(xc * w - cw / 2, 0), w - cw))
        c = im.crop((l, 0, l + cw, h)).resize((110, 196)); d = ImageDraw.Draw(c); d.rectangle((0, 0, 44, 12), fill="black"); d.text((2, 0), f"{tt:.1f}s", fill="white"); ims.append(c)
    o = Image.new("RGB", (len(ims) * 114 + 4, 200), "white")
    for i, c in enumerate(ims): o.paste(c, (4 + i * 114, 2))
    o.save(out, quality=85)

def render(master, name, out):
    p = json.load(open(D / f"{name}.json")); W, H, fps, dur = probe(master)
    cw = int(H * 9 / 16) // 2 * 2
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", master, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{cw}x{H}", "-r", f"{fps:.5f}", "-i", "-",
                            "-vf", "scale=1080:-2:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-an", out], stdin=subprocess.PIPE)
    n, fb = 0, W * H * 3
    while True:
        b = dec.stdout.read(fb)
        if len(b) < fb: break
        xc = float(np.interp(n / fps, p["t"], p["x"])); l = int(min(max(round(xc * W - cw / 2), 0), W - cw))
        enc.stdin.write(np.frombuffer(b, np.uint8).reshape(H, W, 3)[:, l:l + cw].tobytes()); n += 1
    enc.stdin.close(); enc.wait(); dec.wait(); print(name, n, "Bilder", out)

if __name__ == "__main__":
    cmd, master, name = sys.argv[1:4]
    if cmd == "pfad":
        fest = [tuple(map(float, a.split(":"))) for a in sys.argv[4:] if ":" in a]
        pfad(master, name, fest); bild(master, name, str(D / f"{name}.jpg")); print(D / f"{name}.jpg")
    else:
        render(master, name, sys.argv[4])
