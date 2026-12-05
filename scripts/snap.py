"""Snap one GPS point onto the Peartree–Derby rail and report its chainage."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from geometry import DATA, feature, snap  # noqa: E402

SOURCE = DATA / "defect-band.geojson"
RESULT = DATA / "snap-result.geojson"


def main():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    line = feature(data, "Peartree to Derby, one rail")["geometry"]["coordinates"]
    band = feature(data, "planted defect")["properties"]
    gps = feature(data, "gps point")["geometry"]["coordinates"]
    true = feature(data, "true point on the rail")["geometry"]["coordinates"]

    off_m, chainage_m, snapped = snap(gps, line)
    true_off_m, true_chainage_m, _ = snap(true, line)
    off_m = round(off_m, 1)
    chainage_m = round(chainage_m, 1)
    true_chainage_m = round(true_chainage_m, 1)
    band_from = band["chainage_from_m"]
    band_to = band["chainage_to_m"]
    inside = band_from <= chainage_m <= band_to
    chainage_error_m = round(chainage_m - true_chainage_m, 1)

    report = {
        "off_rail_m": off_m,
        "chainage_m": chainage_m,
        "chainage_zero": "Peartree end of the centreline",
        "defect_from_m": band_from,
        "defect_to_m": band_to,
        "inside_defect": inside,
        "true_chainage_m": true_chainage_m,
        "true_off_rail_m": round(true_off_m, 1),
        "chainage_error_m": chainage_error_m,
    }

    snapped_feature = {
        "type": "Feature",
        "properties": {
            "name": "snapped point",
            "marker-color": "#ea580c",
            "marker-size": "medium",
            **report,
        },
        "geometry": {"type": "Point", "coordinates": [snapped[0], snapped[1]]},
    }
    correction = {
        "type": "Feature",
        "properties": {
            "name": "snap correction",
            "stroke": "#ea580c",
            "stroke-width": 2,
        },
        "geometry": {
            "type": "LineString",
            "coordinates": [gps, [snapped[0], snapped[1]]],
        },
    }
    result = {
        "type": "FeatureCollection",
        "copyright": data.get("copyright"),
        "report": report,
        "features": data["features"] + [snapped_feature, correction],
    }
    RESULT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    print(f"GPS is {report['off_rail_m']} m off the rail.")
    print(f"Snapped chainage is {report['chainage_m']} m from Peartree.")
    print(f"The planted defect runs from {band_from} m to {band_to} m.")
    print("The snapped point is inside the defect." if inside else "The snapped point is outside the defect.")
    print(f"The known point on the rail is at {report['true_chainage_m']} m.")
    print(f"Chainage error is {report['chainage_error_m']} m.")
    print(f"Wrote {RESULT.relative_to(DATA.parent)}")


if __name__ == "__main__":
    main()