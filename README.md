# Rail defect localisation

A small research demo on a real **Peartree–Derby** rail corridor in OpenStreetMap. It shows how a noisy GPS reading can be snapped to a track centreline, how a defect can be marked along that line as chainage, and how GPS, camera frames, and sensor samples can be lined up on one timeline.

**Live demo:** [https://knkhayam.github.io/rail-defect-localisation/](https://knkhayam.github.io/rail-defect-localisation/)

## What you can explore

The static site has three views:

- **Map** — one rail centreline, a hand-marked defect band, a GPS point off the rail, and the snapped position on the track. Select **Defect 1** to zoom to that stretch.
- **Defect table** — chainage range, snap distance, and whether the demo point falls inside the planted defect.
- **Fusion** — synthetic inspection run: each image row is joined to the nearest GPS fix and sensor sample by time, then written as chainage from Peartree. Rules and mismatches are shown when a timestamp is missing or clocks disagree.

Stages **3–6** (track graph, decision twin, ultrasonic peaks, vision fine-tune) are outlined in [PIPELINE.md](PIPELINE.md) and will extend the same corridor.

## How it works (summary)

1. **Centreline** — a single main line between Peartree and Derby, derived from OSM (parallel lines and depot tracks removed).
2. **Snap** — the nearest point on that polyline gives metres along the line from Peartree and metres off the rail.
3. **Fusion** — `observations.json` holds a toy pass through defect 1; `fuse.py` picks GPS and signal rows per image and records chainage, signal amplitude, and alignment flags.

Defects in this repo are **planted for demonstration**, not reported railway faults.

## Repository layout

| Path | Role |
| --- | --- |
| `index.html` | Map, defect table, and fusion UI |
| `data/centreline.geojson`, `data/defect-band.geojson` | Track and demo geometry |
| `data/observations.json` | Synthetic GPS, image, and sensor times |
| `data/snap-result.geojson`, `data/fuse-result.json` | Outputs used by the site |
| `scripts/snap.py`, `scripts/fuse.py` | Regenerate those outputs |

To reproduce the numbers locally after cloning:

```bash
python scripts/snap.py
python scripts/fuse.py
python -m http.server 8888
```

Then open `http://127.0.0.1:8888/`.

## Attribution

Map data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors (ODbL).