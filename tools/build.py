#!/usr/bin/env python3
"""Builds offline single files and installable web app folders for both apps.

Run:  python3 mathquest-build/build.py [--out DIR] [--docs]
  --out DIR  write results to DIR instead of next to the sources
  --docs     also create docs/ in the project root for GitHub Pages (landing page + /math + /german)

Per app it writes (next to the source file):
  <name>-offline.html   one self-contained file, works by double-click
  <name>-webapp/        folder to host (GitHub Pages, Netlify, school server...)
  <name>-webapp.zip     the same folder, zipped for sending

Apps:
  mathquest-vault.html    -> mathquest-vault-offline.html,  mathquest-webapp/,  mathquest-webapp.zip
  learnquest-german.html  -> learnquest-german-offline.html, learnquest-webapp/, learnquest-webapp.zip
"""
import os
import re
import shutil
import struct
import sys
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TAILWIND = os.path.join(HERE, "tailwind-play.js")
VERSION = "v5"


def arg_value(flag, default):
    if flag in sys.argv:
        i = sys.argv.index(flag)
        if i + 1 < len(sys.argv):
            return os.path.abspath(sys.argv[i + 1])
    return default


OUT = arg_value("--out", ROOT)

APPS = [
    {
        "src": "mathquest-vault.html", "offline": "mathquest-vault-offline.html",
        "dir": "mathquest-webapp", "slug": "mathquest", "sub": "math",
        "name": "MathQuest Vault – Mathe-Tresor", "short": "MathQuest",
        "desc": "Learn arithmetic with real-world examples. Works offline. EN | DE.",
    },
    {
        "src": "learnquest-german.html", "offline": "learnquest-german-offline.html",
        "dir": "learnquest-webapp", "slug": "learnquest", "sub": "german",
        "name": "LearnQuest Vault – Math & German | Lern-Tresor", "short": "LearnQuest",
        "desc": "Math plus German language and grammar with real-world examples. Works offline. EN | DE.",
    },
    {
        "src": "mathquest-plus.html", "offline": "mathquest-plus-offline.html",
        "dir": "mathquest-plus-webapp", "slug": "mathquestplus", "sub": "math-plus",
        "name": "MathQuest Plus – Mathe-Tresor Plus", "short": "MathQuest+",
        "desc": "Intermediate maths for ages 9 to 13: algebra, geometry, data and a city planner game. Works offline. EN | DE.",
    },
]


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def make_offline_html(cfg):
    src = read(os.path.join(ROOT, cfg["src"]))
    tw = read(TAILWIND)
    out = src.replace('<script src="https://cdn.tailwindcss.com"></script>', "<script>\n" + tw + "\n</script>")
    out = re.sub(r"\s*@import url\('https://fonts\.googleapis\.com[^']*'\);", "", out)
    out = out.replace("'Fredoka', sans-serif", "'Trebuchet MS', 'Segoe UI', system-ui, sans-serif")
    out = out.replace("font-family: 'Nunito', sans-serif;", "font-family: system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;")
    out = out.replace("'JetBrains Mono', monospace;", "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;")
    return out


def png(size):
    """Simple app icon: dark tile, cyan-to-green disc, white plus sign. Pure Python, no libraries."""
    rows = []
    c = size / 2
    r = size * 0.40
    arm = size * 0.07
    length = size * 0.20
    for y in range(size):
        row = bytearray([0])
        for x in range(size):
            dx, dy = x - c, y - c
            px = (11, 17, 32)
            if dx * dx + dy * dy <= r * r:
                t = (x + y) / (2 * size)
                px = (int(34 + 20 * t), int(211 - 20 * t), int(238 - 100 * t))
                if (abs(dx) <= arm and abs(dy) <= length) or (abs(dy) <= arm and abs(dx) <= length):
                    px = (255, 255, 255)
            row.extend(px)
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    header = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


MANIFEST = """{
  "name": "%(name)s",
  "short_name": "%(short)s",
  "description": "%(desc)s",
  "start_url": "./index.html",
  "scope": "./",
  "display": "standalone",
  "orientation": "any",
  "background_color": "#0b1120",
  "theme_color": "#0b1120",
  "icons": [
    { "src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any" },
    { "src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any" }
  ]
}
"""

SERVICE_WORKER = """// Caches the whole app on first visit so it keeps working with no internet.
const CACHE = '%(slug)s-%(version)s';
const FILES = ['./', './index.html', './manifest.webmanifest', './icon-192.png', './icon-512.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  e.respondWith(caches.match(e.request).then(hit => hit || fetch(e.request)));
});
"""

HOWTO = """%(name)s  -  HOW TO USE
=============================================

OPTION A: just open it (easiest, works with no internet)
  1. Unzip this folder.
  2. Double-click index.html. It opens in your browser (Chrome, Edge, Firefox or Safari).
  3. Your progress is saved in that browser on that device.

OPTION B: install it as an app (needs the files put on a website once)
  A web app can only be installed from an https:// address, not from a double-clicked file.
  1. Upload the whole folder to any static host, for example GitHub Pages, Netlify Drop
     (app.netlify.com/drop) or a school/home web server.
  2. Open the address once while online. The app caches itself.
  3. Install it:
       - Chrome / Edge on PC or Android: install icon in the address bar, or menu > "Install app".
       - Safari on iPhone / iPad: Share > "Add to Home Screen".
  4. From then on it starts from the home screen and works with no internet.

MOVING PROGRESS TO ANOTHER DEVICE
  Open the passport button (the passport icon at the top), copy the Passport Code,
  and paste it into the same box on the other device.

QUICK LOCAL TEST OF THE INSTALLABLE VERSION (optional, on a computer with Python)
  Open a terminal in this folder and run:  python3 -m http.server 8080
  Then visit http://localhost:8080 in Chrome or Edge.

---------------------------------------------------------------
ANLEITUNG (Deutsch)
  Variante A: Ordner entpacken und index.html doppelklicken. Funktioniert ohne Internet.
  Variante B: Ordner einmal auf eine Webseite hochladen (z. B. GitHub Pages oder Netlify Drop),
              die Adresse online öffnen und dann "App installieren" bzw. auf dem iPhone
              "Zum Home-Bildschirm" wählen. Danach läuft die App ohne Internet.
  Fortschritt mitnehmen: Reisepass-Symbol oben öffnen, Code kopieren, auf dem anderen Gerät einfügen.
"""


def make_webapp(cfg):
    os.makedirs(OUT, exist_ok=True)
    app_dir = os.path.join(OUT, cfg["dir"])
    app_zip = os.path.join(OUT, cfg["dir"] + ".zip")
    html = make_offline_html(cfg)
    head_extra = (
        '\n  <link rel="manifest" href="manifest.webmanifest" />'
        '\n  <meta name="theme-color" content="#0b1120" />'
        '\n  <link rel="icon" href="icon-192.png" />'
        '\n  <link rel="apple-touch-icon" href="icon-192.png" />'
        '\n  <meta name="mobile-web-app-capable" content="yes" />'
        '\n  <meta name="apple-mobile-web-app-capable" content="yes" />'
        '\n  <meta name="apple-mobile-web-app-title" content="%s" />' % cfg["short"]
    )
    html = html.replace('<meta charset="UTF-8" />', '<meta charset="UTF-8" />' + head_extra, 1)
    register = (
        "<script>\n"
        "  if ('serviceWorker' in navigator && location.protocol.indexOf('http') === 0) {\n"
        "    window.addEventListener('load', function () { navigator.serviceWorker.register('sw.js').catch(function () {}); });\n"
        "  }\n"
        "</script>\n</body>"
    )
    html = html.replace("</body>", register, 1)

    if os.path.isdir(app_dir):
        shutil.rmtree(app_dir)
    os.makedirs(app_dir)
    fmt = {"name": cfg["name"], "short": cfg["short"], "desc": cfg["desc"], "slug": cfg["slug"], "version": VERSION}
    write(os.path.join(app_dir, "index.html"), html)
    write(os.path.join(app_dir, "manifest.webmanifest"), MANIFEST % fmt)
    write(os.path.join(app_dir, "sw.js"), SERVICE_WORKER % fmt)
    write(os.path.join(app_dir, "HOW-TO-USE.txt"), HOWTO % fmt)
    for size in (192, 512):
        with open(os.path.join(app_dir, "icon-%d.png" % size), "wb") as f:
            f.write(png(size))

    if os.path.exists(app_zip):
        os.remove(app_zip)
    with zipfile.ZipFile(app_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(os.listdir(app_dir)):
            z.write(os.path.join(app_dir, name), cfg["dir"] + "/" + name)


LANDING = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="theme-color" content="#0b1120" />
  <title>LearnQuest Vault | Lern-Tresor</title>
  <style>
    body { margin: 0; min-height: 100vh; background: #0b1120; color: #f8fafc; font-family: system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif; display: flex; align-items: center; justify-content: center; padding: 24px; box-sizing: border-box; }
    main { max-width: 720px; width: 100%%; }
    h1 { font-size: 2rem; margin: 0 0 6px; }
    p { color: #94a3b8; line-height: 1.5; }
    .cards { display: grid; gap: 16px; margin-top: 24px; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); }
    a.card { display: block; background: #1e293b; border: 2px solid #334155; border-radius: 20px; padding: 20px; color: inherit; text-decoration: none; min-height: 44px; }
    a.card:hover, a.card:focus { border-color: #22d3ee; }
    .icon { font-size: 2rem; }
    .title { font-weight: 800; font-size: 1.15rem; margin: 8px 0 4px; }
    .small { font-size: 0.8rem; color: #64748b; margin-top: 24px; }
  </style>
</head>
<body>
  <main>
    <h1>🧭 LearnQuest Vault</h1>
    <p>Learn with real-world examples. Works offline once opened. English | Deutsch.</p>
    <div class="cards">
      <a class="card" href="math/"><div class="icon">➗</div><div class="title">MathQuest Vault</div><div>Arithmetic, fractions, decimals, negatives, ratios, a shop-till game and boss rounds. Grades 5 to 6.</div></a>
      <a class="card" href="math-plus/"><div class="icon">📐</div><div class="title">MathQuest Plus</div><div>Intermediate maths for ages 9 to 13: large numbers, fractions, percentages, angles, algebra, equations, statistics, probability and a city planner game.</div></a>
      <a class="card" href="german/"><div class="icon">🇩🇪</div><div class="title">LearnQuest: Math &amp; German</div><div>Everything in MathQuest plus German vocabulary and grammar, from greetings to the passive voice.</div></a>
    </div>
    <p class="small">Tip: open an app once while online, then use "Install app" (Chrome / Edge) or Share, then "Add to Home Screen" (iPhone / iPad).</p>
  </main>
</body>
</html>
"""


def make_docs():
    docs = os.path.join(ROOT, "docs")
    if os.path.isdir(docs):
        shutil.rmtree(docs)
    os.makedirs(docs)
    for cfg in APPS:
        shutil.copytree(os.path.join(OUT, cfg["dir"]), os.path.join(docs, cfg["sub"]))
    write(os.path.join(docs, "index.html"), LANDING % ())
    write(os.path.join(docs, ".nojekyll"), "")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for cfg in APPS:
        write(os.path.join(OUT, cfg["offline"]), make_offline_html(cfg))
        make_webapp(cfg)
        print("Built:", cfg["offline"], cfg["dir"] + "/", cfg["dir"] + ".zip")
    if "--docs" in sys.argv:
        make_docs()
        print("Built: docs/ (GitHub Pages)")
