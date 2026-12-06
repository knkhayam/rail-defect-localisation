"""Place chainages on track-graph edges and build map overlay."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from geometry import DATA, feature, load_geojson, metres  # noqa: E402

GRAPH = DATA / "track-graph.json"
FUSE = DATA / "fuse-result.json"
SNAP = DATA / "snap-result.geojson"
OUT = DATA / "graph-result.json"
OVERLAY = DATA / "graph-overlay.geojson"

JUNCTION_EDGES = [
    ("edge-e2-chesterfield.geojson", "#7c3aed"),
    ("edge-e3-nottingham.geojson", "#2563eb"),
    ("edge-e4-burton.geojson", "#9333ea"),
]


def line_length(line):
    return sum(metres(a, b) for a, b in zip(line, line[1:]))


def locate(chainage_m, main_edge):
    lo = main_edge["chainage_from_m"]
    hi = main_edge["chainage_to_m"]
    if lo <= chainage_m <= hi:
        return {
            "edge_id": main_edge["id"],
            "edge_label": main_edge["label"],
            "local_chainage_m": round(chainage_m, 1),
            "node_from": main_edge["from"],
            "node_to": main_edge["to"],
        }
    return None


def load_edge_line(filename):
    path = DATA / filename
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}. Run scripts/build_junction_edges.py locally.")
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["features"][0]["geometry"]["coordinates"]


def main():
    graph = json.loads(GRAPH.read_text(encoding="utf-8"))
    band = load_geojson("defect-band.geojson")
    line = feature(band, "Peartree to Derby, one rail")["geometry"]["coordinates"]
    length_m = round(line_length(line), 1)

    main_edge = next(edge for edge in graph["edges"] if edge["id"] == "E1")
    main_edge["chainage_to_m"] = length_m

    snap = json.loads(SNAP.read_text(encoding="utf-8"))
    fuse = json.loads(FUSE.read_text(encoding="utf-8"))
    defect = feature(band, "planted defect")["properties"]

    placements = []
    for row in fuse["rows"]:
        place = locate(row["chainage_m"], main_edge)
        if not place:
            continue
        placements.append(
            {
                "source": "fusion",
                "record": row["image_id"],
                "chainage_m": row["chainage_m"],
                **place,
            }
        )

    placements.append(
        {
            "source": "snap",
            "record": "gps-snap",
            "chainage_m": snap["report"]["chainage_m"],
            **locate(snap["report"]["chainage_m"], main_edge),
        }
    )

    junction_meta = []
    for filename, colour in JUNCTION_EDGES:
        coords = load_edge_line(filename)
        junction_meta.append(
            {
                "file": filename,
                "length_m": round(line_length(coords), 1),
                "colour": colour,
            }
        )

    result = {
        "network": graph["network"],
        "main_edge_length_m": length_m,
        "edges": graph["edges"],
        "nodes": graph["nodes"],
        "junction_edges": junction_meta,
        "defect_on_edge": {
            "defect": 1,
            "edge_id": "E1",
            "edge_label": main_edge["label"],
            "from_m": defect["chainage_from_m"],
            "to_m": defect["chainage_to_m"],
        },
        "placements": placements,
        "rule": (
            "E1 uses the Peartree–Derby centreline and chainage axis. "
            "E2–E4 are OpenStreetMap centreline geometry from Derby throat "
            "(Chesterfield, Nottingham/Long Eaton, Burton-on-Trent directions). "
            "Fusion and defect placements in this demo remain on E1."
        ),
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    throat = line[-1]
    features = [
        {
            "type": "Feature",
            "properties": {
                "name": "graph node",
                "node_id": "peartree",
                "label": "Peartree",
                "marker-color": "#4338ca",
            },
            "geometry": {"type": "Point", "coordinates": line[0]},
        },
        {
            "type": "Feature",
            "properties": {
                "name": "graph node",
                "node_id": "derby-throat",
                "label": "Derby throat",
                "marker-color": "#4338ca",
            },
            "geometry": {"type": "Point", "coordinates": throat},
        },
    ]

    for filename, colour in JUNCTION_EDGES:
        edge = json.loads((DATA / filename).read_text(encoding="utf-8"))["features"][0]
        props = edge["properties"]
        features.append(
            {
                "type": "Feature",
                "properties": {
                    "name": "graph edge",
                    "edge_id": props["edge_id"],
                    "edge_label": props["label"],
                    "stroke": colour,
                    "stroke-width": 5,
                },
                "geometry": edge["geometry"],
            }
        )

    OVERLAY.write_text(
        json.dumps({"type": "FeatureCollection", "features": features}, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Main edge E1 length {length_m} m.")
    for item in junction_meta:
        print(f"  {item['file']}: {item['length_m']} m")
    print(f"Placed {len(placements)} records on E1.")
    print(f"Wrote {OUT.relative_to(DATA.parent)} and {OVERLAY.relative_to(DATA.parent)}")


if __name__ == "__main__":
    main()