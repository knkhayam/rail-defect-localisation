"""Rules-based defect decision twin for the demo corridor."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from geometry import DATA  # noqa: E402

FUSE = DATA / "fuse-result.json"
GRAPH = DATA / "graph-result.json"
SNAP = DATA / "snap-result.geojson"
OUT = DATA / "twin-result.json"

SIGNAL_HIGH = 0.75
SIGNAL_MEDIUM = 0.5
PRIORITY_ORDER = {"high": 3, "medium": 2, "low": 1, "none": 0}


def inside_defect(chainage_m, defect):
    return defect["from_m"] <= chainage_m <= defect["to_m"]


def decide_observation(row, defect, edge_id):
    chainage = row["chainage_m"]
    in_band = inside_defect(chainage, defect)
    aligned = row.get("aligned", True)
    signal = row.get("signal_value")
    reasons = []

    if edge_id != defect["edge_id"]:
        return {
            "priority": "none",
            "action": "No action — record is not on the modelled defect edge.",
            "reasons": [f"Chainage is not assigned to {defect['edge_id']}."],
        }

    if not in_band:
        return {
            "priority": "none",
            "action": "No action — outside the planted defect span.",
            "reasons": [
                f"Chainage {chainage} m is outside {defect['from_m']}–{defect['to_m']} m on {defect['edge_id']}."
            ],
        }

    if not aligned:
        reasons.append("Fusion clocks or timestamps need a check before acting.")

    if signal is None:
        action = "Locate on track — position falls inside the defect span."
        priority = "medium" if aligned else "low"
        if not aligned:
            action = "Confirm fusion, then locate on track inside the defect span."
        return {"priority": priority, "action": action, "reasons": reasons or ["GPS or snap inside planted band."]}

    if signal >= SIGNAL_HIGH:
        priority = "high"
        action = "Prioritise verification — high sensor response inside the defect span."
    elif signal >= SIGNAL_MEDIUM:
        priority = "medium"
        action = "Monitor — moderate sensor response inside the defect span."
    else:
        priority = "low"
        action = "Log only — low sensor response inside the defect span."

    if not aligned:
        priority = "medium" if priority == "high" else "low"
        action = f"{action} Reconcile fusion timing first."

    reasons.append(f"Signal {signal} on {row.get('signal_channel', 'sensor')} at {chainage} m.")
    reasons.append(f"Inside planted defect on {defect['edge_id']} ({defect['edge_label']}).")
    return {"priority": priority, "action": action, "reasons": reasons}


def main():
    fuse = json.loads(FUSE.read_text(encoding="utf-8"))
    graph = json.loads(GRAPH.read_text(encoding="utf-8"))
    snap = json.loads(SNAP.read_text(encoding="utf-8"))
    defect = graph["defect_on_edge"]

    observations = []
    for row in fuse["rows"]:
        decision = decide_observation(row, defect, defect["edge_id"])
        observations.append(
            {
                "record": row["image_id"],
                "chainage_m": row["chainage_m"],
                "signal_value": row.get("signal_value"),
                "aligned": row.get("aligned", True),
                **decision,
            }
        )

    best = max(observations, key=lambda item: PRIORITY_ORDER[item["priority"]])
    peak = max(
        (o for o in observations if o["signal_value"] is not None and inside_defect(o["chainage_m"], defect)),
        key=lambda o: o["signal_value"],
        default=None,
    )

    summary = {
        "defect": defect["defect"],
        "edge_id": defect["edge_id"],
        "edge_label": defect["edge_label"],
        "span_m": [defect["from_m"], defect["to_m"]],
        "priority": best["priority"],
        "action": best["action"],
        "driving_record": best["record"],
        "peak_signal_record": peak["record"] if peak else None,
        "peak_signal_value": peak["signal_value"] if peak else None,
        "gps_inside_defect": snap["report"]["inside_defect"],
    }

    payload = {
        "note": "Demo rules only — not operational railway policy.",
        "rules": {
            "signal_high": SIGNAL_HIGH,
            "signal_medium": SIGNAL_MEDIUM,
            "logic": (
                "If chainage is inside the planted defect on E1, escalate with sensor amplitude; "
                "downgrade when fusion is not aligned."
            ),
        },
        "summary": summary,
        "observations": observations,
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"Defect {summary['defect']} twin priority: {summary['priority']}.")
    print(f"Action: {summary['action']}")
    print(f"Wrote {OUT.relative_to(DATA.parent)}")


if __name__ == "__main__":
    main()