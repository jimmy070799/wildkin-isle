# Wildkin Isle · 野伴岛

A 3D survival and creature-befriending adventure that runs in the browser. Wash ashore on a wild island, gather and craft, survive cold nights, befriend five kinds of wild kin, relight the five Spark Shrines and bring the Heart Tree back to bloom.

**Play:** https://jimmy070799.github.io/wildkin-isle/

- Keyboard and mouse, or touch on phones and tablets
- English and 简体中文
- Progress saves in your browser

## How it is built

- `index.html` – the game, using three.js from the jsDelivr CDN
- `js/audio.js` – music, ambience, creature voices and effects
- `assets/high`, `assets/low` – models for the two graphics settings; `assets/music` – the soundtrack
- `tools/` – everything needed to rebuild and test the assets:
  - `build_kin.py`, `build_hero.py`, `build_nature.py`, `build_land.py` – models, e.g. `blender -b --python tools/build_kin.py` (add `-- low` for the light set)
  - `music.mjs` – renders the original score (needs Node and ffmpeg)
  - `check.sh`, `playthrough.mjs`, `touch.mjs`, `verify.mjs` – syntax check and browser tests (Playwright)

All models and music are original. If a model cannot be loaded, the game draws a simpler built-in version.

To run it locally, serve the folder with any static server, e.g. `npx serve .`.
