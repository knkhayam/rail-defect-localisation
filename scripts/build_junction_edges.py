"""Build OSM-backed junction edges from Derby throat (needs data/overpass-data.json locally)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from geometry import DATA, metres  # noqa: E402
from osm_stitch import save_edge, stitch_route  # noqa: E402

THROAT = (-1.4629357, 52.9161463)
MAX_M = 14000

# Local (east, north) metres axes from Derby throat.
ROUTES = [
    (
        "E2",
        "edge-e2-chesterfield.geojson",
        "Derby to Chesterfield",
        "St Pancras to Chesterfield Line",
        (0.0, 1.0),
    ),
    (
        "E3",
        "edge-e3-nottingham.geojson",
        "Derby to Nottingham (via Long Eaton)",
        "Midland Main Line",
        (1.0, 0.0),
    ),
    (
        "E4",
        "edge-e4-burton.geojson",
        "Derby to Burton-on-Trent",
        "Derby to Birmingham (Proof House Junction) Line",
        (0.0, -1.0),
    ),
]


def main():
    for edge_id, filename, label, osm_name, axis in ROUTES:
        coords = stitch_route(THROAT, osm_name, axis, MAX_M)
        if len(coords) < 2:
            raise SystemExit(f"No geometry stitched for {label}")
        length = sum(metres(a, b) for a, b in zip(coords, coords[1:]))
        print(f"{edge_id} {label}: {len(coords)} points, {length:.0f} m")
        save_edge(DATA / filename, edge_id, label, coords)


if __name__ == "__main__":
    main()