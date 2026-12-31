# Entanglement

A frontier map of entanglement: what is proved, what is only partly settled, what is conjectured, claimed or open, and which statements have been refuted. Every entry names its sources.

Published at <https://quantumresearch.center/entanglement/>.

| Path | What it holds |
|---|---|
| `content/entanglement.json` | the main map: its claims, their status, links and papers |
| `content/deep/` | deep maps, each following one idea of the main map further |
| `build.py` | checks the maps and writes every page to `_site/` |
| `frame.py` | the site's bar and shared styles, read from the site's checkout beside this one or from the live site |
| `assets/` | the maps' scripts and styles |
| `project.json` | what this project says about itself on the site's Research pages |

## Editing the map

Each node carries a status: `established`, `partial`, `conjectured`, `open`, `claimed` (a recent result without independent confirmation), or `refuted` (the statement shown is false). A reader's own notes and trail stay in their browser and can be exported.

The build fails if a node has no source, cites an unknown paper, links to a missing node, or sits on the frontier without saying what is unknown. Check each new source against its own text, and update the top-level `checked` date when you recheck the map.

A deep map is one page. Add `content/deep/<map>.json`, with the same node and paper fields, and the builder writes `<map>/index.html` and links it from the main map. Its nodes can reuse the main map's papers by key, and a node's `map` list links to main map nodes. The tree can go to any depth, and the page shows the same content as an outline for readers without JavaScript.

The pages are a pilot and carry `noindex`, so search engines leave them out. To list them, remove the robots tag from `head()` in `build.py` and the test that expects it.

## Building and publishing

```sh
python3 build.py
python3 -m unittest discover -s tests
```

It needs only Python's standard library. Every push to `main` builds, tests and publishes the pages with GitHub Pages (Settings › Pages › Source: **GitHub Actions**).

To see the pages with the site's styles, build the site beside this checkout, then link this build into it and serve it:

```sh
ln -s "$PWD/_site" ../quantumresearchcenter/_site/entanglement
python3 -m http.server -d ../quantumresearchcenter/_site
```

Code is under the Apache License 2.0 (`LICENSE`).
