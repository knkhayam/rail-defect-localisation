# Rail defect localisation

A small research demo on a real **Peartree–Derby** rail corridor in OpenStreetMap. It shows how a noisy GPS reading can be snapped to a track centreline, how a defect can be marked along that line as chainage, and how GPS, camera frames, and sensor samples can be lined up on one timeline.

[![Demo tour of map, fusion, signal, and vision tabs](assets/demo.gif)](https://knkhayam.github.io/rail-defect-localisation/)

**Live demo:** [https://knkhayam.github.io/rail-defect-localisation/](https://knkhayam.github.io/rail-defect-localisation/)

## What you can explore

The static site has seven tabs:

- **Map** — one rail centreline, a hand-marked defect band, a GPS point off the rail, and the snapped position on the track. Select **Defect 1** to zoom to that stretch.
- **Defect table** — chainage range, snap distance, and whether the demo point falls inside the planted defect.
- **Fusion** — synthetic inspection run: each image row is joined to the nearest GPS fix and sensor sample by time, then written as chainage from Peartree. Rules and mismatches are shown when a timestamp is missing or clocks disagree.
- **Graph** — network edges at Peartree and Derby: **E1** centreline plus OSM legs toward Chesterfield, Nottingham, and Burton.
- **Twin** — rule-based recommended action from defect span, fusion alignment, and sensor level on E1.
- **Signal** — synthetic trace along chainage, peak detection inside the defect band, chart of amplitude vs chainage.
- **Vision** — placeholder rail-surface crops, labelling manifest, and stand-in defect scores (no model weights trained in this repo).

See [PIPELINE.md](PIPELINE.md) for how the six stages connect.

## How it works (summary)

1. **Centreline** — a single main line between Peartree and Derby, derived from OSM (parallel lines and depot tracks removed).
2. **Snap** — the nearest point on that polyline gives metres along the line from Peartree and metres off the rail.
3. **Fusion** — `observations.json` holds a toy pass through defect 1; `fuse.py` picks GPS and signal rows per image and records chainage, signal amplitude, and alignment flags.
4. **Graph** — `track-graph.json` defines the network; **E2–E4** are OSM centreline legs from Derby throat (Chesterfield, Nottingham, Burton). `graph.py` maps demo chainages to **E1**.
5. **Twin** — `twin.py` reads fusion and graph outputs and writes recommended actions to `twin-result.json` (demo rules only).
6. **Signal** — `signal.py` builds a synthetic trace and detects the peak inside the defect span.
7. **Vision** — `vision.py` writes placeholder crops, `vision-manifest.json`, and stand-in predictions (`vision-result.json`).

Defects in this repo are **planted for demonstration**, not reported railway faults.

## Repository layout

| Path | Role |
| --- | --- |
| `index.html` | Map, tables, fusion, graph, twin, signal, and vision UI |
| `data/centreline.geojson`, `data/defect-band.geojson` | Track and demo geometry |
| `data/observations.json` | Synthetic GPS, image, and sensor times |
| `data/snap-result.geojson`, `data/fuse-result.json`, `data/graph-result.json`, `data/graph-overlay.geojson`, `data/twin-result.json`, `data/signal-trace.json`, `data/signal-result.json`, `data/vision-manifest.json`, `data/vision-result.json`, `data/vision/*.svg` | Outputs used by the site |
| `data/track-graph.json` | Network nodes and edges |
| `data/edge-e2-chesterfield.geojson`, `edge-e3-nottingham.geojson`, `edge-e4-burton.geojson` | OSM junction legs from Derby |
| `scripts/snap.py`, `scripts/fuse.py`, `scripts/graph.py`, `scripts/twin.py`, `scripts/signal.py`, `scripts/vision.py` | Regenerate outputs |
| `scripts/build_junction_edges.py` | Rebuild E2–E4 from local `overpass-data.json` (optional) |
| `assets/demo.gif`, `assets/og-image.png` | README animation and social preview image |
| `scripts/build_media.py` | Regenerate GIF/OG from `assets/frames/*.png` |

To reproduce the numbers locally after cloning:

```bash
python scripts/snap.py
python scripts/fuse.py
python scripts/graph.py
python scripts/twin.py
python scripts/signal.py
python scripts/vision.py
python -m http.server 8888
```

Then open `http://127.0.0.1:8888/`.

## Attribution

Map data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors (ODbL).