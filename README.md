# LearnQuest Vault | Lern-Tresor

Offline-first learning web apps for ages 8 to 13 (Grades 3 to 7). Everything is bilingual (EN | DE), earns XP, Perk Coins and badges that are shared between the apps, and works without an internet connection once opened.

- **MathQuest** (`mathquest.html`, `/math/`): all maths in one app with 26 topics in three levels. Basic: the four operations, place value, written methods, order of operations, measures, rounding, decimals, fractions, factors and multiples. Intermediate: negative numbers, ratios, fraction operations, percentages, proportion, angles, area, coordinates. Advanced: algebra, equations, sequences, volume, statistics, probability. Games: Shop Till and City Planner.
- **DeutschQuest** (`deutschquest.html`, `/german/`): 14 German topics from greetings to separable verbs, the dative case, Konjunktiv II and the passive voice.
- **GeoQuest** (`geoquest.html`, `/geo/`): geography with schematic maps, a field guide and an explorer expedition game.
- **ScienceQuest** (`sciencequest.html`, `/science/`): physics and science with simulations and a lab challenge game.
- **FrenchQuest** (`frenchquest.html`, `/french/`): French for beginners (numbers, articles, verbs, past and future tenses) with a Café game where you understand an order and give the total in French.
- **SpaceQuest** (`spacequest.html`, `/space/`): 16 space topics from Sun, Earth and Moon to galaxies, black holes and starlight spectra, with to-scale views and a Mission Control game (choose destinations, set probe speeds, signal delays and landing thrust).
- **OpticsQuest** (`opticsquest.html`, `/optics/`): 16 optics topics from light sources and shadows to lenses, the eye, prisms and colour mixing, with ray-traced visuals and a Laser Maze game (mirrors and a glass block, always solvable).

Older versions (MathQuest Vault, MathQuest Plus, the combined Math & German app) are no longer part of this repository. The old `/math-plus/` address redirects to `/math/`.

## Use it

Live version: https://yearofthepig.github.io/mathe-deutsch-oli/.

- Open the link once while online. Then use **Install app** (Chrome or Edge) or **Share, Add to Home Screen** (iPhone and iPad). After that it works offline.
- Opening the start page once while online saves all apps for offline use. The start page then shows "All apps are saved".
- Single offline files are in `docs/downloads/` (also linked on the start page). Copy one to a device and open it in a browser, no internet needed.
- Progress is saved in the browser. Use the passport button to copy a code and move progress to another device.

## Run locally

No install needed. Open `docs/index.html` in a browser, or run a tiny server (needed to test installing as an app):

```bash
python3 -m http.server 8080 --directory docs
# then open http://localhost:8080
```

## Edit and rebuild

The `.html` files in the project root are the editable sources. They load Tailwind and Google Fonts from the internet. The build script turns them into fully offline versions.

```bash
python3 tools/build.py --out dist --docs
```

This creates:

- `dist/` with the offline single files and zips (not committed to git).
- `docs/` with the installable web apps for GitHub Pages (committed to git).

Commit and push the updated `docs/` folder to publish changes.

## Notes

- The build stops with an error if any app would still load something from the internet.
- Tailwind CSS (Play CDN build, MIT license) is embedded in the offline builds. The copy in `tools/tailwind-play.js` can be refreshed from https://cdn.tailwindcss.com.
- Prices, rewards and answers are teaching content. Science facts, German and French examples should be reviewed by a teacher or native speaker before classroom use.
- Add a license file (for example MIT) before sharing so others know how they may reuse the code.
