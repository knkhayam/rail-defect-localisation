"""Fuse GPS, track images and sensor samples onto one chainage timeline."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from geometry import DATA  # noqa: E402

OBS = DATA / "observations.json"
SNAP = DATA / "snap-result.geojson"
OUT = DATA / "fuse-result.json"

TIME_MATCH_S = 0.5
CHAINAGE_DISAGREE_M = 3.0


def nearest_by_time(events, t, key="t"):
    best = None
    for item in events:
        dt = abs(item[key] - t)
        if best is None or dt < best[0]:
            best = (dt, item)
    return best


def main():
    observations = json.loads(OBS.read_text(encoding="utf-8"))
    snap = json.loads(SNAP.read_text(encoding="utf-8"))
    gps_fixes = observations["gps_fixes"]
    signals = observations["signals"]
    rules = {
        "time_match_s": TIME_MATCH_S,
        "chainage_disagree_m": CHAINAGE_DISAGREE_M,
        "missing_image_time": "Use the GPS fix whose snapped chainage is nearest to the image hint.",
    }

    rows = []
    for image in observations["images"]:
        notes = []
        img_t = image.get("t")
        hint = image.get("chainage_hint_m")

        if img_t is None:
            gps_pick = min(gps_fixes, key=lambda g: abs(g["chainage_snapped_m"] - hint))
            img_t = gps_pick["t"]
            notes.append(rules["missing_image_time"])

        gps_dt, gps = nearest_by_time(gps_fixes, img_t)
        sig_dt, sig = nearest_by_time(signals, img_t)

        if gps_dt > TIME_MATCH_S:
            notes.append(f"GPS is {gps_dt:.2f} s from the image clock (limit {TIME_MATCH_S} s).")
        if sig_dt > TIME_MATCH_S:
            notes.append(f"Signal is {sig_dt:.2f} s from the image clock (limit {TIME_MATCH_S} s).")

        chainage_m = round(gps["chainage_snapped_m"], 1)
        if hint is not None and abs(chainage_m - hint) > CHAINAGE_DISAGREE_M:
            notes.append(
                f"Snapped GPS chainage differs from image hint by "
                f"{abs(chainage_m - hint):.1f} m (limit {CHAINAGE_DISAGREE_M} m)."
            )

        rows.append(
            {
                "image_id": image["id"],
                "image_t_s": round(img_t, 2),
                "chainage_m": chainage_m,
                "signal_value": round(sig["amplitude"], 2),
                "signal_channel": sig["channel"],
                "aligned": not notes,
                "notes": " ".join(notes),
            }
        )

    primary = snap["report"]
    rows.append(
        {
            "image_id": "demo-gps-snap",
            "image_t_s": None,
            "chainage_m": primary["chainage_m"],
            "signal_value": None,
            "signal_channel": None,
            "aligned": primary["inside_defect"],
            "notes": "From step 1 snap of the blue GPS point against planted defect 1.",
        }
    )

    payload = {
        "run_id": observations["run_id"],
        "rules": rules,
        "rows": rows,
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"Fused {len(rows) - 1} image rows for run {observations['run_id']}.")
    for row in rows:
        flag = "aligned" if row["aligned"] else "check"
        signal = "" if row["signal_value"] is None else f", signal {row['signal_value']}"
        print(f"  {row['image_id']}: chainage {row['chainage_m']} m{signal} ({flag})")
    print(f"Wrote {OUT.relative_to(DATA.parent)}")


if __name__ == "__main__":
    main()