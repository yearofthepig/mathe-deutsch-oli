#!/usr/bin/env python3
"""Builds offline single files and installable web app folders for both apps.

Run:  python3 mathquest-build/build.py [--out DIR] [--docs]
  --out DIR  write results to DIR instead of next to the sources
  --docs     also create docs/ in the project root for GitHub Pages (landing page + /math + /german)

Per app it writes (next to the source file):
  <name>-offline.html   one self-contained file, works by double-click
  <name>-webapp/        folder to host (GitHub Pages, Netlify, school server...)
  <name>-webapp.zip     the same folder, zipped for sending

Apps (see APPS below):
  mathquest.html     -> /math/     (all maths: basic, intermediate, advanced)
  deutschquest.html  -> /german/   (German language and grammar)
  geoquest.html      -> /geo/
  sciencequest.html  -> /science/
  frenchquest.html   -> /french/
  spacequest.html    -> /space/
  opticsquest.html   -> /optics/
  /math-plus/ only redirects to /math/ (MathQuest Plus was merged into MathQuest).
"""
import hashlib
import json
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
VERSION = "v6"


def arg_value(flag, default):
    if flag in sys.argv:
        i = sys.argv.index(flag)
        if i + 1 < len(sys.argv):
            return os.path.abspath(sys.argv[i + 1])
    return default


OUT = arg_value("--out", ROOT)

APPS = [
    {
        "src": "mathquest.html", "offline": "mathquest-offline.html",
        "dir": "mathquest-webapp", "slug": "mathquest", "sub": "math",
        "name": "MathQuest – Mathe-Tresor", "short": "MathQuest",
        "desc": "Maths for ages 8 to 13 in one app: basic arithmetic to algebra, geometry and data, with Shop Till and City Planner games. Works offline. EN | DE.",
    },
    {
        "src": "deutschquest.html", "offline": "deutschquest-offline.html",
        "dir": "deutschquest-webapp", "slug": "deutschquest", "sub": "german", "old": ["learnquest"],
        "name": "DeutschQuest – Deutsch-Tresor", "short": "DeutschQuest",
        "desc": "German language and grammar from greetings to the passive voice, with real-world examples. Works offline. EN | DE.",
    },
    {
        "src": "geoquest.html", "offline": "geoquest-offline.html",
        "dir": "geoquest-webapp", "slug": "geoquest", "sub": "geo",
        "name": "GeoQuest – Geo-Tresor", "short": "GeoQuest",
        "desc": "Geography for ages 9 to 13: maps, compass, climate, Germany, Europe and an explorer expedition. Works offline. EN | DE.",
    },
    {
        "src": "sciencequest.html", "offline": "sciencequest-offline.html",
        "dir": "sciencequest-webapp", "slug": "sciencequest", "sub": "science",
        "name": "ScienceQuest – Forscher-Tresor", "short": "ScienceQuest",
        "desc": "Physics and science for ages 9 to 13: matter, forces, circuits, light, sound, space, ecosystems and a lab challenge. Works offline. EN | DE.",
    },
    {
        "src": "frenchquest.html", "offline": "frenchquest-offline.html",
        "dir": "frenchquest-webapp", "slug": "frenchquest", "sub": "french",
        "name": "FrenchQuest – Französisch-Tresor", "short": "FrenchQuest",
        "desc": "French for ages 9 to 13: greetings and numbers to the passé composé, with a Café in Paris game. Works offline. EN | DE.",
    },
    {
        "src": "spacequest.html", "offline": "spacequest-offline.html",
        "dir": "spacequest-webapp", "slug": "spacequest", "sub": "space",
        "name": "SpaceQuest – Weltraum-Tresor", "short": "SpaceQuest",
        "desc": "Space and astronomy for ages 9 to 13: Sun, Moon and planets, light-years, stars, galaxies, black holes and a Mission Control game. Works offline. EN | DE.",
    },
    {
        "src": "opticsquest.html", "offline": "opticsquest-offline.html",
        "dir": "opticsquest-webapp", "slug": "opticsquest", "sub": "optics",
        "name": "OpticsQuest – Optik-Tresor", "short": "OpticsQuest",
        "desc": "Light and optics for ages 9 to 13: shadows, mirrors, refraction, lenses, the eye, rainbows and colour, with a ray-traced Laser Maze. Works offline. EN | DE.",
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
const OLD = %(old)s; // caches of retired apps that used this address
const FILES = ['./', './index.html', './manifest.webmanifest', './icon-192.png', './icon-512.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => (k.indexOf('%(slug)s-') === 0 || OLD.indexOf(k.split('-')[0]) !== -1) && k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  // Own cache first, then the network, then any other cache (for example the site-wide one)
  e.respondWith(
    caches.open(CACHE).then(c => c.match(e.request, { ignoreSearch: true }))
      .then(hit => hit || fetch(e.request).catch(() => caches.match(e.request, { ignoreSearch: true })))
  );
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


EXTERNAL_PATTERNS = [r'<script[^>]+src="https?:', r'<link[^>]+href="https?:', r"@import url\(", r"fonts\.googleapis\.com", r'<img[^>]+src="https?:']


def check_offline(name, html):
    for pat in EXTERNAL_PATTERNS:
        if re.search(pat, html):
            sys.exit("NOT OFFLINE: %s still loads something from the internet (%s)" % (name, pat))


def make_webapp(cfg):
    os.makedirs(OUT, exist_ok=True)
    app_dir = os.path.join(OUT, cfg["dir"])
    app_zip = os.path.join(OUT, cfg["dir"] + ".zip")
    html = make_offline_html(cfg)
    check_offline(cfg["src"], html)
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
    fmt = {"name": cfg["name"], "short": cfg["short"], "desc": cfg["desc"], "slug": cfg["slug"],
           "version": VERSION + "-" + hashlib.sha1(html.encode("utf-8")).hexdigest()[:8], "old": json.dumps(cfg.get("old", []))}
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
    .downloads { list-style: none; padding: 0; display: grid; gap: 8px; }
    .downloads a { display: inline-block; padding: 10px 14px; border-radius: 12px; background: #1e293b; border: 1px solid #334155; color: #e2e8f0; text-decoration: none; min-height: 44px; box-sizing: border-box; }
    .downloads a:hover, .downloads a:focus { border-color: #22d3ee; }
  </style>
</head>
<body>
  <main>
    <h1>🧭 LearnQuest Vault</h1>
    <p>Learn with real-world examples. Works offline once opened. English | Deutsch.</p>
    <div class="cards">
      <a class="card" href="math/"><div class="icon">➗</div><div class="title">MathQuest</div><div>All maths in one app, ages 8 to 13: the four operations, fractions, decimals, percentages, angles, algebra, equations, statistics and probability, plus the Shop Till and City Planner games.</div></a>
      <a class="card" href="german/"><div class="icon">🇩🇪</div><div class="title">DeutschQuest</div><div>German language and grammar: greetings, articles, verbs, word order, cases, separable verbs, Konjunktiv II, passive and relative clauses.</div></a>
      <a class="card" href="french/"><div class="icon">🇫🇷</div><div class="title">FrenchQuest</div><div>French from greetings, numbers and articles to the passé composé, imparfait and object pronouns, with French speech, an accent keyboard and the Café in Paris game.</div></a>
      <a class="card" href="geo/"><div class="icon">🌍</div><div class="title">GeoQuest</div><div>Geography for ages 9 to 13: continents, compass and map scale, Germany and Europe, climate, seasons, plate tectonics and a route-tracing expedition.</div></a>
      <a class="card" href="science/"><div class="icon">🔬</div><div class="title">ScienceQuest</div><div>Physics and science for ages 9 to 13: states of matter, forces and simple machines, circuits, magnets, light and sound, energy, space, ecosystems and a lab challenge.</div></a>
      <a class="card" href="space/"><div class="icon">🪐</div><div class="title">SpaceQuest</div><div>Space and astronomy for ages 9 to 13: Sun, Earth and Moon, planets, gravity, the speed of light, light-years, stars, galaxies, black holes and the Mission Control game.</div></a>
      <a class="card" href="optics/"><div class="icon">🔦</div><div class="title">OpticsQuest</div><div>Light and optics for ages 9 to 13: shadows, mirrors, refraction, lenses, the eye and glasses, rainbows and colour mixing, with a ray-traced Laser Maze.</div></a>
    </div>
    <p class="small">📶 Open this page once while online: all apps are then saved on this device and also work without internet. To install an app, open it and use "Install app" (Chrome / Edge) or Share, then "Add to Home Screen" (iPhone / iPad).<br />📶 Öffne diese Seite einmal mit Internet: Danach sind alle Apps auf diesem Gerät gespeichert und funktionieren auch offline.</p>
    <p id="offline-status" class="small"></p>
    <h2 style="font-size:1.1rem;margin-top:28px">💾 Offline files for a computer / Offline-Dateien für den Computer</h2>
    <p>Each file is a complete app. Download it, then double-click it to open, even with no internet. Progress is saved in that browser.<br />Jede Datei ist eine komplette App: herunterladen und doppelklicken, auch ohne Internet.</p>
    <ul class="downloads">
%(downloads)s
    </ul>
  </main>
  <script>
    if ('serviceWorker' in navigator && location.protocol.indexOf('http') === 0) {
      navigator.serviceWorker.register('sw.js').then(function (reg) {
        var el = document.getElementById('offline-status');
        var done = function () { el.textContent = '✅ All apps are saved for offline use on this device. / Alle Apps sind offline gespeichert.'; };
        if (reg.active) done(); else navigator.serviceWorker.addEventListener('controllerchange', done);
        navigator.serviceWorker.ready.then(done);
      }).catch(function () {});
    }
  </script>
</body>
</html>
"""

SITE_SW = """// Site-wide offline cache: the landing page and every app, stored on the first visit.
const CACHE = 'site-%(version)s';
const FILES = %(files)s;

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k.indexOf('site-') === 0 && k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  e.respondWith(
    caches.open(CACHE).then(c => c.match(e.request, { ignoreSearch: true }))
      .then(hit => hit || fetch(e.request).catch(() => (e.request.mode === 'navigate' ? caches.match('./index.html') : undefined)))
  );
});
"""


MOVED_HTML = """<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />
<meta http-equiv="refresh" content="0; url=../math/" /><title>MathQuest has moved</title>
<style>body{background:#0b1120;color:#f8fafc;font-family:system-ui,sans-serif;padding:24px}a{color:#22d3ee}</style></head>
<body><p>MathQuest Plus is now part of <a href="../math/">MathQuest</a>. Your progress is kept.<br />MathQuest Plus ist jetzt Teil von <a href="../math/">MathQuest</a>. Dein Fortschritt bleibt erhalten.</p>
<script>
  if ('serviceWorker' in navigator) { navigator.serviceWorker.getRegistrations().then(function (rs) { rs.forEach(function (r) { if (r.scope.indexOf('/math-plus/') !== -1) r.unregister(); }); }); }
  location.replace('../math/');
</script></body></html>
"""

# Replaces the old MathQuest Plus service worker: clears its cache and steps aside.
MOVED_SW = """self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k.indexOf('mathquestplus') === 0; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.registration.unregister(); }).then(function () { return self.clients.matchAll(); })
    .then(function (cs) { cs.forEach(function (c) { c.navigate('../math/'); }); }));
});
"""


def make_docs():
    docs = os.path.join(ROOT, "docs")
    if os.path.isdir(docs):
        shutil.rmtree(docs)
    os.makedirs(docs)
    for cfg in APPS:
        shutil.copytree(os.path.join(OUT, cfg["dir"]), os.path.join(docs, cfg["sub"]))
    downloads = os.path.join(docs, "downloads")
    os.makedirs(downloads)
    links = []
    for cfg in APPS:
        shutil.copy(os.path.join(OUT, cfg["offline"]), os.path.join(downloads, cfg["offline"]))
        size_kb = os.path.getsize(os.path.join(downloads, cfg["offline"])) // 1024
        links.append('      <li><a href="downloads/%s" download>⬇️ %s (%d KB)</a></li>' % (cfg["offline"], cfg["name"], size_kb))
    landing = LANDING % {"downloads": "\n".join(links)}
    write(os.path.join(docs, "index.html"), landing)
    files = ["./", "./index.html"]
    for cfg in APPS:
        for f in ("", "index.html", "manifest.webmanifest", "icon-192.png", "icon-512.png"):
            files.append("./%s/%s" % (cfg["sub"], f))
    site_version = hashlib.sha1("".join(read(os.path.join(docs, c["sub"], "index.html")) for c in APPS).encode("utf-8") + landing.encode("utf-8")).hexdigest()[:10]
    write(os.path.join(docs, "sw.js"), SITE_SW % {"version": site_version, "files": json.dumps(files, indent=2)})
    write(os.path.join(docs, ".nojekyll"), "")
    moved = os.path.join(docs, "math-plus")
    os.makedirs(moved, exist_ok=True)
    write(os.path.join(moved, "index.html"), MOVED_HTML)
    write(os.path.join(moved, "sw.js"), MOVED_SW)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for cfg in APPS:
        write(os.path.join(OUT, cfg["offline"]), make_offline_html(cfg))
        make_webapp(cfg)
        print("Built:", cfg["offline"], cfg["dir"] + "/", cfg["dir"] + ".zip")
    if "--docs" in sys.argv:
        make_docs()
        print("Built: docs/ (GitHub Pages)")
