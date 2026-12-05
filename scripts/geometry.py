"""Shared rail geometry helpers for the localisation demo."""

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def metres(a, b):
    radius = 6_371_000.0
    lat1, lon1 = math.radians(a[1]), math.radians(a[0])
    lat2, lon2 = math.radians(b[1]), math.radians(b[0])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * radius * math.asin(math.sqrt(h))


def to_xy(lon, lat, lat0):
    return (
        lon * 111_320.0 * math.cos(math.radians(lat0)),
        lat * 111_132.0,
    )


def snap(point, line):
    """Return metres off rail, chainage from Peartree end, and snapped lon/lat."""
    px, py = to_xy(point[0], point[1], point[1])
    best = None
    walked = 0.0
    for start, end in zip(line, line[1:]):
        length = metres(start, end)
        ax, ay = to_xy(start[0], start[1], point[1])
        bx, by = to_xy(end[0], end[1], point[1])
        vx, vy = bx - ax, by - ay
        span = vx * vx + vy * vy
        t = 0.0 if span == 0 else ((px - ax) * vx + (py - ay) * vy) / span
        t = min(1.0, max(0.0, t))
        qx, qy = ax + t * vx, ay + t * vy
        off = math.hypot(px - qx, py - qy)
        if best is None or off < best[0]:
            lon = qx / (111_320.0 * math.cos(math.radians(point[1])))
            lat = qy / 111_132.0
            best = (off, walked + length * t, (lon, lat))
        walked += length
    return best


def feature(collection, name):
    for item in collection["features"]:
        if item["properties"]["name"] == name:
            return item
    raise KeyError(name)


def load_geojson(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))