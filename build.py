#!/usr/bin/env python3
"""Baut die drei Seiten des NANIWA-Entwurfs nach site/. Aufruf: python3 build.py"""
import json
import pathlib

ROOT = pathlib.Path(__file__).parent / "site"

BRUSH = """<svg width="0" height="0" style="position:absolute" aria-hidden="true"><filter id="brush" x="-5%" y="-40%" width="110%" height="180%"><feTurbulence type="fractalNoise" baseFrequency="0.012 0.09" numOctaves="3" seed="7"/><feDisplacementMap in="SourceGraphic" scale="46"/></filter></svg>"""


def head(title, desc, r, cls=""):
    return f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="noindex">
<meta name="theme-color" content="#000000">
<link rel="icon" href="{r}assets/img/naniwa-logo.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}assets/style.css?v={VV}">
</head>
<body class="{cls}">
{BRUSH}
"""


def top(r, nav):
    return f"""<header class="top">
  <a class="logo" href="{r}" aria-label="NANIWA Startseite"><img src="{r}assets/img/naniwa-logo.svg" alt="NANIWA" width="200" height="213"></a>
  <nav class="nav" aria-label="Hauptnavigation">{nav}</nav>
</header>
"""


VV = "4k8"  # Video-Version: bei neuen Videodateien hochzählen


def vdata(video, r):
    """Video-Quellen ohne festes src (sonst startet Safari das Video nicht, wenn das Skript tauscht); app.js wählt und startet.
    tools/web_kette.sh (web_video.py, Masterfile V2.96): data-vm = Handy hochkant 1080×1920 (9:16-Ausschnitt auf die Handlung),
    data-vd = Desktop 3840; Dateien <basis>[.av1|.hevc].mp4. Rückfall: data-h = 1920 H.264, data-k = altes 4K H.264."""
    vd = ROOT / "assets" / "video"
    # Standbild als CSS-Hintergrund (Desktop/Handy getrennt, im ersten Bildaufbau richtig, = erstes Bild der jeweiligen Datei)
    pd = f"{r}assets/img/{video}.jpg?v={VV}"
    pm = f"{r}assets/video/{video}-poster-m.webp?v={VV}" if (vd / f"{video}-poster-m.webp").exists() else pd
    a = f'id="v-{video}"'
    if (vd / f"{video}-m.mp4").exists():
        a += f' data-vm="{r}assets/video/{video}-m"'
    if (vd / f"{video}-d.mp4").exists():
        a += f' data-vd="{r}assets/video/{video}-d"'
    if (vd / f"{video}-h.mp4").exists():
        a += f' data-h="{r}assets/video/{video}-h.mp4?v={VV}"'
    if (vd / f"{video}.mp4").exists() and (vd / f"{video}.mp4").stat().st_size < 20e6:  # Masterfile V2.96: keine Datei > 20 MB
        a += f' data-k="{r}assets/video/{video}.mp4?v={VV}"'
    return a + f' data-q="?v={VV}"'


def vstyle(video, r):
    """Standbild je Video als <style> im Dokument (url() relativ zur Seite, in allen Browsern gleich); Handy = erstes Bild der 9:16-Datei."""
    vd = ROOT / "assets" / "video"
    pd = f"{r}assets/img/{video}.jpg?v={VV}"
    pm = f"{r}assets/video/{video}-poster-m.webp?v={VV}" if (vd / f"{video}-poster-m.webp").exists() else pd
    return (f"<style>#v-{video}{{background-image:url('{pd}')}}"
            f"@media (max-width:820px) and (orientation:portrait){{#v-{video}{{background-image:url('{pm}')}}}}</style>")


def vsec(video, cls, inner, r, eager=False):
    # 01.12.2026: Handy hochkant bildschirmfüllend wie Desktop, eigene 9:16-Datei auf der Handlung (data-vm); Datei wählt app.js
    return f"""<section class="vsec {cls}">
  {vstyle(video, r)}
  <video data-bg{' data-eager autoplay' if eager else ''} muted loop playsinline preload="none" {vdata(video, r)}></video>
  <div class="txt rv">{inner}</div>
  <button class="pause" type="button" aria-pressed="false" aria-label="Video anhalten"></button>
</section>
"""


def vstill(img, alt, cls, inner, r):
    """Abschnitt mit echtem Foto (langsamer Zoom), solange es kein passendes Video gibt."""
    return f"""<section class="vsec {cls}">
  <img class="still kb" src="{r}assets/img/{img}" srcset="{r}assets/img/{img.replace('.jpg', '-m.jpg')} 1800w, {r}assets/img/{img} 3840w" sizes="100vw" alt="{alt}" loading="lazy" decoding="async">
  <div class="txt rv">{inner}</div>
</section>
"""


def footer(r):
    return f"""<footer>
  <span>© K &amp; M Restaurant GmbH · Düsseldorf</span>
  <nav aria-label="Fußnavigation">
    <a href="{r}noodles/">Noodles &amp; Soups</a><a href="{r}sushi/">Sushi &amp; More</a>
    <a href="https://naniwa.de/impressum">Impressum</a><a href="https://naniwa.de/datenschutzerklaerung">Datenschutz</a>
    <a href="https://sushi.naniwa.de/allergien">Allergien</a>
  </nav>
</footer>
"""


def tail(r, menu=True):
    m = f'<script src="{r}assets/menu-data.js?v={VV}"></script>\n' if menu else ""
    return f"""{m}<script src="{r}assets/app.js?v={VV}"></script>
</body>
</html>
"""


def menu(shop, lead, note):
    return f"""<section class="menu" id="karte" data-menu="{shop}">
  <div class="in">
    <span class="jp" lang="ja">メニュー</span>
    <h2>Speisekarte</h2>
    <p class="lead">{lead}</p>
    <div class="cats" role="tablist" aria-label="Kategorien"></div>
    <div class="dishes"></div>
    <p class="note">{note}</p>
  </div>
</section>
"""


REVIEWS = {
    "noodles": {
        "google": ("4,5", 4.5, 5288, "https://www.google.com/maps/search/?api=1&query=Naniwa+Noodles+%26+Soups+Oststra%C3%9Fe+55+D%C3%BCsseldorf"),
        "trip": ("4,3", 4.3, 949, "https://www.tripadvisor.de/Restaurant_Review-g187373-d3345259-Reviews-Naniwa_Noodles_Soups-Dusseldorf_North_Rhine_Westphalia.html", "Platz 30 von 1.990 Restaurants in Düsseldorf"),
        "themes": [("Nudelsuppen", 139), ("Brühe", 84), ("Warteschlange", 81), ("Menüs", 29)],
    },
    "sushi": {
        "google": ("4,6", 4.6, 530, "https://www.google.com/maps/search/?api=1&query=Naniwa+Sushi+%26+More+Klosterstra%C3%9Fe+68A+D%C3%BCsseldorf"),
        "trip": ("4,0", 4.0, 223, "https://www.tripadvisor.de/Restaurant_Review-g187373-d1976176-Reviews-Naniwa_Sushi_More-Dusseldorf_North_Rhine_Westphalia.html", ""),
        "themes": [("Reservieren", 17), ("Chef", 12), ("Lokal", 10), ("Udon", 9)],
    },
}


# Beispieltexte (selbst geschrieben, sichtbar als Beispiel markiert), bis die echten Google-Bewertungen per Schnittstelle kommen
SAMPLES = {
    "noodles": [
        "Die Brühe schmeckt, als hätte sie den ganzen Tag gezogen, und die Nudeln haben genau den richtigen Biss.",
        "Kurz gewartet, schnell bedient und richtig satt geworden. Miso Ramen mit Gyoza ist mein Standard.",
        "Seit Jahren unser fester Platz im japanischen Viertel. Jeder Besuch fühlt sich an wie ein kleiner Abstecher nach Japan.",
        "Faire Preise, große Schalen und ein Team, das auch bei vollem Haus ruhig und freundlich bleibt.",
        "Die Tantan Men hatte genau die Schärfe, die ich mag. Beim nächsten Mal ist die Tokusei Miso dran.",
        "Take-away funktioniert prima: Nudeln und Suppe kommen getrennt, zuhause schmeckt es wie im Lokal.",
    ],
    "sushi": [
        "Kleines, ruhiges Lokal mit sehr frischem Fisch. Die Nigiri waren butterzart.",
        "Herzlicher Service und eine Karte, bei der man immer wieder etwas Neues entdeckt.",
        "Neben dem Sushi haben uns vor allem die Udon begeistert. Ehrliche, feine japanische Küche.",
        "Liebevoll angerichtet, entspannte Stimmung, faire Preise. Ideal für einen Abend zu zweit.",
        "Riesige Maki-Auswahl, alles frisch gerollt. Am Wochenende lieber vorher anrufen.",
        "Wir kommen immer wieder: gleichbleibend gute Qualität und ein Team, das sich Zeit nimmt.",
    ],
}


def tsd(n):
    return f"{n:,}".replace(",", ".")


def reviews(shop):
    d = REVIEWS[shop]
    g, t = d["google"], d["trip"]
    rank = f'<span class="rank">{t[4]}</span>' if t[4] else ""

    def card(name, v, note):
        return f"""<a class="rcard rv" href="{v[3]}" target="_blank" rel="noopener">
        <span class="plat">{name}</span>
        <span class="score"><b data-to="{v[1]}" data-dec="1">{v[0]}</b><small> / 5</small></span>
        <span class="stars" style="--r:{v[1]}" role="img" aria-label="{v[0]} von 5"></span>
        <span class="cnt"><b data-to="{v[2]}">{tsd(v[2])}</b> Bewertungen</span>{note}
        <span class="go">Bewertungen lesen →</span>
      </a>"""

    star = '<i class="st">★★★★★</i>'
    row1 = [f'<span class="chip"><b>Google</b> {g[0]} {star} {tsd(g[2])} Bewertungen</span>',
            f'<span class="chip"><b>Tripadvisor</b> {t[0]} {star} {tsd(t[2])} Bewertungen</span>']
    if t[4]:
        row1.append(f'<span class="chip"><b>Tripadvisor</b> {t[4]}</span>')
    row2 = [f'<span class="chip">„{w}“ <b>{n}× erwähnt</b> auf Google</span>' for w, n in d["themes"]]
    def track(items):
        one = "".join(items * max(2, 8 // len(items)))
        return f'<div class="track">{one}{one}</div>'
    return f"""<section class="reviews" id="bewertungen">
  <div class="in">
    <span class="jp" lang="ja">お客様の声</span>
    <h2>Das sagen unsere Gäste</h2>
    <div class="rgrid">
      {card("Google", g, "")}
      {card("Tripadvisor", t, rank)}
    </div>
  </div>
  <div class="ticker" aria-hidden="true">
    <div class="band">{track(row1)}</div>
    <div class="band rev">{track(row2)}</div>
  </div>
  <div class="in"><p class="stand">Stand: 21.11.2026 · Werte von Google Maps und Tripadvisor</p></div>
</section>
"""


def visit(shop, name, street, tel_show, tel, hint, maps):
    return f"""<section class="visit" id="besuch">
  <div class="in">
    <span class="jp" lang="ja">アクセス</span>
    <h2>Besuch uns</h2>
    <div class="grid">
      <div class="card rv">
        <h3>{name}</h3>
        <address>{street}<br>40211 Düsseldorf</address>
        <p class="hint">{hint}</p>
        <div class="row">
          <a class="pill lime" href="tel:{tel}">{tel_show}</a>
          <a class="pill" href="{maps}" target="_blank" rel="noopener">Route planen</a>
        </div>
      </div>
      <div class="card rv">
        <h3>Öffnungszeiten</h3>
        <table class="hours" data-shop="{shop}"></table>
      </div>
    </div>
  </div>
</section>
<div class="bar"><a href="tel:{tel}">Anrufen</a><a href="{maps}" target="_blank" rel="noopener">Route</a></div>
"""


# ---------- Startseite: Auswahl ----------
index = head("NANIWA Düsseldorf – Ramen & Sushi seit 1986", "Zwei Restaurants im japanischen Viertel von Düsseldorf: NANIWA Noodles & Soups und NANIWA Sushi & More.", "./", "home")
index += top("./", '<a class="switch" href="noodles/">Noodles &amp; Soups</a><a class="switch" href="sushi/">Sushi &amp; More</a>')
index += """<main>
<div class="brandline"><h1>NANIWA</h1><p>Ramen &amp; Sushi im japanischen Viertel, seit 1986</p></div>
<section class="choose" aria-label="Restaurant wählen">
  <a class="side" href="noodles/">
    {VSTYLE_N}<video data-bg data-eager data-start autoplay muted loop playsinline preload="none" {VDATA_N}></video>
    <span class="jp" lang="ja">ラーメン</span>
    <h2>Noodles<br>&amp; Soups</h2>
    <p>Frische, handgemachte Nudelsuppen in einem der ältesten japanischen Noodle-Restaurants in Düsseldorf.</p>
    <div class="row"><span class="pill lime">Zu den Nudeln</span><span class="status" data-status="noodles"></span></div>
  </a>
  <a class="side" href="sushi/">
    {VSTYLE_S}<video data-bg data-eager data-start autoplay muted loop playsinline preload="none" {VDATA_S}></video>
    <span class="jp" lang="ja">寿司</span>
    <h2>Sushi<br>&amp; More</h2>
    <p>Feinste traditionelle Sushi-Qualität und bester Service im Herzen von Düsseldorf.</p>
    <div class="row"><span class="pill lime">Zum Sushi</span><span class="status" data-status="sushi"></span></div>
  </a>
</section>
</main>
"""
index += footer("./") + tail("./", menu=False)

# ---------- Noodles & Soups ----------
nav_n = '<a href="#karte">Speisekarte</a><a href="#bewertungen">Bewertungen</a><a href="#besuch">Besuch</a><a href="#faq">FAQ</a><a class="switch" href="../sushi/">Zu Sushi &amp; More</a>'
noodles = head("NANIWA Noodles & Soups – Ramen in Düsseldorf", "Hausgemachte Ramen seit 1986. Oststraße 55, Düsseldorf. Keine Reservierungen.", "../")
noodles += top("../", nav_n) + "<main>\n"
noodles += vsec("n-anrichten", "", """<span class="status" data-status="noodles"></span>
    <h1>NANIWA</h1>
    <p class="sub">Noodles &amp; Soups. Ramen im japanischen Viertel, seit 1986.</p>
    <div class="row"><a class="pill" href="#karte">Speisekarte</a><a class="pill" href="#besuch">Besuch uns</a></div>""", "../", eager=True)
noodles += vsec("n-vorspeisen", "", """<span class="jp" lang="ja">前菜</span>
    <h2>Vorspeisen,<br>frisch angerichtet.</h2>
    <p class="body">Gyoza direkt aus der Pfanne, Kimchi, Edamame und mehr: Unsere Vorspeisen kommen frisch auf den Teller, perfekt zum Teilen vor der Nudelsuppe.</p>""", "../")
noodles += vsec("n-tantan", "", """<span class="jp" lang="ja">担々麺</span>
    <h2>Tantan Men.<br>Sesam trifft Chili.</h2>
    <p class="body">Cremige Sesam-Brühe, mariniertes Hackfleisch, Pak Choi und feine Chili-Fäden: Unsere Tantan Men ist würzig, nussig und wärmt von innen.</p>""", "../")
noodles += vsec("n-tokusei", "", """<span class="jp" lang="ja">特製味噌</span>
    <h2>Tokusei Miso.<br>Die Spezialität des Hauses.</h2>
    <p class="body">Täglich frisch aufgesetzte Miso-Brühe, wellige Miso-Nudeln und obendrauf frisch im Wok gebratenes Gemüse mit Schweinehack und einer Prise Chili.</p>""", "../")
noodles += vsec("n-schlange-v3d", "brush-bottom oben", """<span class="jp" lang="ja">ようこそ</span>
    <h2>Keine Reservierung.<br>Die Schlange lohnt sich.</h2>
    <p class="body">Nicht selten bildet sich vor unserer Tür eine Warteschlange. Trotz kleiner Wartezeit finden wir bestimmt einen Platz für euch.</p>""", "../")
noodles += """<section class="quote">
  <blockquote class="rv">„Die Suppen, die vermutlich nirgendwo auf der Welt besser schmecken, werden in traditionellem Porzellan serviert. Die Suche nach der perfekten Nudel findet hier täglich statt.“<cite>Düsseldorf geht aus 2012/2013</cite></blockquote>
</section>
"""
noodles += menu("noodles", "Unsere Karte mit allen Ramen, Reisgerichten und Yakisoba.", "L = groß, S = klein. Symbole wie auf der Naniwa-Speisekarte, Erklärung unter „Allergene &amp; Zusatzstoffe“.")
noodles += reviews("noodles")
noodles += visit("noodles", "NANIWA Noodles &amp; Soups", "Oststraße 55", "+49 211 16 17 99", "+49211161799", "Keine Reservierungen. Die Schlange lohnt sich! Take-away telefonisch oder vor Ort.", "https://www.google.com/maps/dir/?api=1&destination=Naniwa+Noodles+%26+Soups+Oststra%C3%9Fe+55+40211+D%C3%BCsseldorf")
noodles += """<section class="faq" id="faq">
  <div class="in">
    <h2>Häufige Fragen</h2>
    <details><summary>Kann ich mit EC- oder Kreditkarte bezahlen?</summary><p>Wir akzeptieren EC, Kreditkarten und Apple Pay. American Express können wir leider nicht annehmen.</p></details>
    <details><summary>Kann man bei euch reservieren?</summary><p>Leider nehmen wir keine Reservierungen an. Trotz kleiner Wartezeiten vor unserem Lokal finden wir bestimmt einen Platz für euch.</p></details>
    <details><summary>Bietet ihr Take-away an?</summary><p>Ja. Bestellt telefonisch unter 0211 16 17 99 oder direkt vor Ort zum Mitnehmen.</p></details>
    <details><summary>Wie wird eine Take-away-Nudelsuppe verpackt?</summary><p>Nudeln und Suppe verpacken wir getrennt voneinander. So haben die Nudeln beim Essen die perfekte Konsistenz.</p></details>
    <details><summary>Woraus ist die Brühe für eure Nudelsuppen?</summary><p>Unsere Ramen-Suppe besteht hauptsächlich aus Schwein und verschiedenem Gemüse.</p></details>
    <details><summary>Gibt es eine vegetarische Nudelsuppe?</summary><p>Ja, wir haben auch eine Nudelsuppe mit Gemüsebrühe.</p></details>
    <details><summary>Gibt es Kinderstühle?</summary><p>Wir haben einige Kinderstühle. Sprecht uns bitte vor Ort an.</p></details>
    <details><summary>Kann man Gutscheine kaufen?</summary><p>Nein, leider bieten wir keine Gutscheine an.</p></details>
  </div>
</section>
</main>
"""
noodles += footer("../") + tail("../")

# ---------- Sushi & More ----------
nav_s = '<a href="#karte">Speisekarte</a><a href="#bewertungen">Bewertungen</a><a href="#besuch">Reservieren</a><a class="switch" href="../noodles/">Zu Noodles &amp; Soups</a>'
sushi = head("NANIWA Sushi & More – Sushi in Düsseldorf", "Sushi & More seit 2004. Klosterstraße 68A, Düsseldorf. Reservierung unter 0211 83 0 22 22.", "../")
sushi += top("../", nav_s) + "<main>\n"
sushi += vsec("s-original", "", """<span class="status" data-status="sushi"></span>
    <h1>NANIWA</h1>
    <p class="sub">Sushi &amp; More. Direkt gegenüber, seit 2004.</p>
    <div class="row"><a class="pill lime" href="tel:+4921183022222">Tisch reservieren</a><a class="pill" href="#karte">Speisekarte</a></div>""", "../", eager=True)
sushi += vsec("s-nigiri", "", """<span class="jp" lang="ja">寿司</span>
    <h2>Immer frisch.<br>Über 70 Kreationen.</h2>
    <p class="body">Unser Sushi bereiten wir immer frisch und mit den besten Zutaten zu. Über 70 Menü-Kreationen zeigen, wie reich und vielfältig die kulinarische Begegnung sein kann.</p>""", "../")
sushi += vsec("s-teller-v5b", "brush-bottom", """<span class="jp" lang="ja">いただきます</span>
    <h2>Nouvelle Cuisine Japonaise.</h2>
    <p class="body">Als wir 2004 eröffneten, war das ein kleines Wagnis: klassische japanische Küche, erweitert um europäische Einflüsse. Heute ist die kleine Schwester von Noodles &amp; Soups ein ruhiger, entspannter Ort auf der Klosterstraße. Itadakimasu!</p>""", "../")
sushi += menu("sushi", "Vorspeisen, Nigiri, Maki, Udon, Soba und Don.", "Hinweise zu Allergenen findest du unter „Allergien“ im Fuß der Seite.")
sushi += reviews("sushi")
sushi += visit("sushi", "NANIWA Sushi &amp; More", "Klosterstraße 68A", "+49 211 83 0 22 22", "+4921183022222", "Reservierung telefonisch", "https://www.google.com/maps/dir/?api=1&destination=Naniwa+Sushi+%26+More+Klosterstra%C3%9Fe+68A+40211+D%C3%BCsseldorf")
sushi += "</main>\n" + footer("../") + tail("../")

(ROOT / "index.html").write_text(index.replace("{VSTYLE_N}", vstyle("n-anrichten", "")).replace("{VSTYLE_S}", vstyle("s-original", "")).replace("{VDATA_N}", vdata("n-anrichten", "")).replace("{VDATA_S}", vdata("s-original", "")).replace("{VV}", VV), encoding="utf-8")
(ROOT / "noodles" / "index.html").write_text(noodles, encoding="utf-8")
(ROOT / "sushi" / "index.html").write_text(sushi, encoding="utf-8")
print("ok")
