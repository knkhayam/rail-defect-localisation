"""Synthetic ultrasonic-style trace and simple peak detection."""

import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from geometry import DATA  # noqa: E402

GRAPH = DATA / "graph-result.json"
TRACE = DATA / "signal-trace.json"
OUT = DATA / "signal-result.json"

STEP_M = 2.0
PEAK_CHAINAGE_M = 1840.0
THRESHOLD = 0.55
CHANNEL = "US-A"


def generate_samples(defect_from, defect_to):
    random.seed(7)
    start = defect_from - 40
    end = defect_to + 40
    samples = []
    chainage = start
    while chainage <= end:
        noise = random.uniform(-0.06, 0.06)
        bump = 0.92 * math.exp(-((chainage - PEAK_CHAINAGE_M) ** 2) / (2 * 12.5**2))
        amplitude = max(0.0, min(1.0, 0.18 + noise + bump))
        samples.append(
            {
                "chainage_m": round(chainage, 1),
                "amplitude": round(amplitude, 3),
                "channel": CHANNEL,
            }
        )
        chainage += STEP_M
    return samples


def detect_peak(samples, defect_from, defect_to):
    candidates = [
        sample
        for sample in samples
        if defect_from <= sample["chainage_m"] <= defect_to
        and sample["amplitude"] >= THRESHOLD
    ]
    if not candidates:
        candidates = [max(samples, key=lambda item: item["amplitude"])]
    peak = max(candidates, key=lambda item: item["amplitude"])
    return peak


def main():
    graph = json.loads(GRAPH.read_text(encoding="utf-8"))
    defect = graph["defect_on_edge"]
    samples = generate_samples(defect["from_m"], defect["to_m"])
    peak = detect_peak(samples, defect["from_m"], defect["to_m"])

    inside = defect["from_m"] <= peak["chainage_m"] <= defect["to_m"]
    error_m = round(peak["chainage_m"] - PEAK_CHAINAGE_M, 1)

    trace = {
        "run_id": "peartree-derby-demo-001",
        "note": "Synthetic A-scan style amplitudes along chainage for demonstration only.",
        "channel": CHANNEL,
        "step_m": STEP_M,
        "samples": samples,
    }
    TRACE.write_text(json.dumps(trace, indent=2) + "\n", encoding="utf-8")

    result = {
        "note": "Peak picked by max amplitude above threshold inside the planted defect span.",
        "rules": {
            "threshold": THRESHOLD,
            "search_span_m": [defect["from_m"], defect["to_m"]],
            "true_peak_chainage_m": PEAK_CHAINAGE_M,
        },
        "peak": {
            **peak,
            "inside_defect": inside,
            "chainage_error_m": error_m,
        },
        "defect": defect,
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    print(f"Trace: {len(samples)} samples, peak at {peak['chainage_m']} m (error {error_m} m).")
    print(f"Wrote {TRACE.relative_to(DATA.parent)} and {OUT.relative_to(DATA.parent)}")


if __name__ == "__main__":
    main()