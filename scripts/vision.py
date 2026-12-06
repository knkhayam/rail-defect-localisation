"""Rail-surface vision demo: manifest, placeholder crops, stand-in detector scores."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from geometry import DATA  # noqa: E402

FUSE = DATA / "fuse-result.json"
GRAPH = DATA / "graph-result.json"
SIGNAL = DATA / "signal-result.json"
VISION_DIR = DATA / "vision"
MANIFEST = DATA / "vision-manifest.json"
OUT = DATA / "vision-result.json"

DEFECT_THRESHOLD = 0.75


def svg_crop(frame_id, chainage_m, marked):
    defect_rect = (
        '<rect x="88" y="58" width="44" height="22" fill="none" stroke="#dc2626" stroke-width="2" stroke-dasharray="4 3"/>'
        if marked
        else ""
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="220" height="120" viewBox="0 0 220 120">
  <rect width="220" height="120" fill="#374151"/>
  <rect x="0" y="46" width="220" height="28" fill="#6b7280"/>
  <line x1="0" y1="60" x2="220" y2="60" stroke="#e5e7eb" stroke-width="2"/>
  <line x1="20" y1="48" x2="200" y2="48" stroke="#9ca3af" stroke-width="1"/>
  <line x1="20" y1="72" x2="200" y2="72" stroke="#9ca3af" stroke-width="1"/>
  {defect_rect}
  <text x="8" y="14" fill="#f9fafb" font-family="Segoe UI,sans-serif" font-size="11">{frame_id}</text>
  <text x="8" y="112" fill="#d1d5db" font-family="Segoe UI,sans-serif" font-size="10">{chainage_m:.1f} m</text>
</svg>
"""


def main():
    fuse = json.loads(FUSE.read_text(encoding="utf-8"))
    graph = json.loads(GRAPH.read_text(encoding="utf-8"))
    signal = json.loads(SIGNAL.read_text(encoding="utf-8"))
    defect = graph["defect_on_edge"]
    peak_chainage = signal["peak"]["chainage_m"]

    VISION_DIR.mkdir(parents=True, exist_ok=True)
    samples = []
    predictions = []

    for row in fuse["rows"]:
        frame_id = row["image_id"]
        if frame_id == "demo-gps-snap":
            continue
        chainage = row["chainage_m"]
        inside = defect["from_m"] <= chainage <= defect["to_m"]
        amp = row.get("signal_value")
        marked = frame_id == "frame-1840" or (amp is not None and amp >= DEFECT_THRESHOLD)
        filename = f"{frame_id}.svg"
        path = VISION_DIR / filename
        path.write_text(svg_crop(frame_id, chainage, marked), encoding="utf-8")

        label = "surface_defect" if marked and inside else "normal"
        confidence = round(amp if amp is not None else 0.62, 2)
        if label == "normal":
            confidence = round(max(0.55, 1.0 - (amp or 0.4)), 2)

        predictions.append(
            {
                "frame_id": frame_id,
                "chainage_m": chainage,
                "label": label,
                "confidence": confidence,
                "aligned_with_signal_peak": abs(chainage - peak_chainage) <= 5.0,
                "annotation": "planted_box" if marked else "none",
            }
        )
        samples.append(
            {
                "frame_id": frame_id,
                "file": f"vision/{filename}",
                "chainage_m": chainage,
                "inside_defect": inside,
                "label": label,
            }
        )

    manifest = {
        "base_model": "YOLOv8n (pretrained, not retrained in this repository)",
        "task": "Rail surface defect vs normal (demo labels on placeholder crops)",
        "samples": samples,
        "train_val_note": "A real fine-tune would split labelled crops; this demo uses three linked fusion frames only.",
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    result = {
        "note": (
            "Placeholder SVG crops stand in for camera frames. Scores are a stand-in mapping from "
            "fusion sensor level, not output from a trained detector in this repo."
        ),
        "workflow": [
            "Export track-aligned image crops at fused chainage.",
            "Label defects on crops (demo: red box on frame-1840).",
            "Fine-tune a pretrained detector (e.g. YOLOv8n) on train/val splits.",
            "Run inference on new runs and fuse detections with GPS/graph/twin outputs.",
        ],
        "manifest": manifest,
        "predictions": predictions,
        "peak_chainage_m": peak_chainage,
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    print(f"Wrote {len(samples)} placeholder crops under data/vision/")
    print(f"Wrote {MANIFEST.name} and {OUT.name}")


if __name__ == "__main__":
    main()