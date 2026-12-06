# Pipeline

Six stages on one Peartree–Derby corridor. All six are in the live demo.

| Stage | Status | Question |
| --- | --- | --- |
| 1 GPS → chainage | Live | Where on the track is this GPS point? |
| 2 Fuse GPS, image, signal | Live | Do position, picture, and sensor sample refer to the same place? |
| 3 Track topology graph | Live | Which network edge contains that place? |
| 4 Defect decision twin | Live | Given the located defect, what should happen next? |
| 5 Ultrasonic peak detection | Live | Where in a raw trace is the defect? |
| 6 Fine-tune rail surface model | Live | Can a pretrained vision model adapt to rail images? |

## Regenerate

```bash
python scripts/snap.py
python scripts/fuse.py
python scripts/graph.py
python scripts/twin.py
python scripts/signal.py
python scripts/vision.py
```

Optional: `python scripts/build_junction_edges.py` if you have local `data/overpass-data.json` to refresh E2–E4 geometry.