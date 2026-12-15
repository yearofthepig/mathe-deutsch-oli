# LearnQuest Vault | Lern-Tresor

Two offline-first learning web apps for ages 10 to 12 (Grades 5 and 6). Everything is bilingual (EN | DE), earns XP, Perk Coins and badges, and works without an internet connection once opened.

- **MathQuest Vault** (`mathquest-vault.html`): addition, subtraction, multiplication, division, fractions, rounding, decimals, negative numbers, ratios, factors and multiples, a shop-till game and boss rounds.
- **MathQuest Plus** (`mathquest-plus.html`): intermediate maths for ages 9 to 13, from large numbers and written methods to algebra, equations, statistics and probability, with a city planner game.
- **LearnQuest: Math & German** (`learnquest-german.html`): everything above plus 14 German topics from greetings to separable verbs, the dative case, Konjunktiv II and the passive voice.

## Use it

Live version: https://yearofthepig.github.io/mathe-deutsch-oli/.

- Open the link once while online. Then use **Install app** (Chrome or Edge) or **Share, Add to Home Screen** (iPhone and iPad). After that it works offline.
- Progress is saved in the browser. Use the passport button to copy a code and move progress to another device.

## Run locally

No install needed. Open `docs/index.html` in a browser, or run a tiny server (needed to test installing as an app):

```bash
python3 -m http.server 8080 --directory docs
# then open http://localhost:8080
```

## Edit and rebuild

The two `.html` files in the project root are the editable sources. They load Tailwind and Google Fonts from the internet. The build script turns them into fully offline versions.

```bash
python3 tools/build.py --out dist --docs
```

This creates:

- `dist/` with the offline single files and zips (not committed to git).
- `docs/` with the installable web apps for GitHub Pages (committed to git).

Commit and push the updated `docs/` folder to publish changes.

## Notes

- Tailwind CSS (Play CDN build, MIT license) is embedded in the offline builds. The copy in `tools/tailwind-play.js` can be refreshed from https://cdn.tailwindcss.com.
- Prices, rewards and answers are teaching content. German examples should be reviewed by a German teacher or native speaker before classroom use.
- Add a license file (for example MIT) before sharing so others know how they may reuse the code.
