# Physics Lab site

The landing page for [Physics Lab](https://github.com/CITROMOSEPER/Physics-Lab), the free physics sandbox (mechanics, optics, space, thermodynamics, fields and fluidics) that runs in your browser. The app itself lives at **https://citromoseper.github.io/Physics-Lab/**; this repository is only the page that introduces it, published at **https://citromoseper.github.io/Physics-Lab-site/**. It is kept separate, so an installed copy of the app always opens on the board, never on this page.

It looks and works like the [Whiteboard](https://citromoseper.github.io/Whiteboard-site/) and [Circuit Lab](https://citromoseper.github.io/Circuit-Lab-site/) sites: the same generator, styles, script and fonts. A plain static site: no trackers, nothing loaded from other servers. Every page exists in each of the app's 14 languages as real HTML, so search engines can read all of them.

- `content/`: the text, in 14 languages (`strings.json`, `strings-pages.json`) and the list of tutorials (`site.json`, with the ones the home page shows in `teasers`). Menu names in the tutorials match the app's own wording in each language. The general texts (navigation, support, footer) are the sister sites'.
- `tools/build.py`: writes the pages from `content/`. Home, Features, Tutorials, Support and Privacy, English at the top level and the other languages under `hu/`, `de/`, and so on, plus `sitemap.xml`. Run `python tools/build.py` after changing any text, and commit the result.
- The privacy policy (`privacy/`) is written in English, which is the version that applies, and translated. Keep it true to what the app does: change it in `content/strings-pages.json` (`privLead`, `pv1t`…) whenever the app starts sending data anywhere new.
- `css/site.css`, `js/site.js`: styles, languages, light and dark, and the tutorials (`tutorials/#tutWater` opens a topic directly).
- `img/hero-*.webp`, `img/shots/`: the home page's clip and the tutorials' clips, in light and dark versions.
- `fonts/`: Bricolage Grotesque, Inter and Caveat, self-hosted (SIL Open Font License, see `fonts/OFL.txt`).

## Remaking the clips

The clips are short recordings of the real app, made by a script: it opens the app in headless Chrome (or Edge), sets up each scene, then uses the app with a real mouse and keyboard while the browser's own screencast records it. A visible cursor shows each tap and drag. The result is animated WebP (it plays like a GIF, but is smaller and sharper), in light and dark versions.

```
pip install playwright pillow
python tools/clips.py                                          # every clip, from the published app
python tools/clips.py http://localhost:8768/ light hero wa-pour   # a local copy, some clips, light only
python tools/clips.py "../Physics Lab app" sv-share li-people  # the app's folder, shown at its published address
```

With the app's folder, a version that isn't published yet is recorded with its real links and QR codes. A clip plays in real time, so record at most two at once, and `hero` alone, or the simulations in them slow down.

The scenes are in `tools/clip_scenes.py`, and their helpers in `tools/clips.js`. `SHEET=<folder>` also writes a strip of each clip's frames there, to look at a clip without playing it. `img/og.png`, the picture shown when the site is shared, is a frame of `img/hero-light.webp`.

## Trying it locally

```
python -m http.server 5174
```

Then open http://localhost:5174/.

## Licence

MIT, see `LICENSE`. The fonts keep their own licence (`fonts/OFL.txt`).
