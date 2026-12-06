"""Stitch OpenStreetMap rail ways into one line leaving a junction."""

import json
import math

from geometry import DATA, metres, to_xy  # noqa: E402

OVERPASS = DATA / "overpass-data.json"
JOIN_M = 15.0
SNAP_M = 35.0


def load_segments(route_name):
    if not OVERPASS.exists():
        raise FileNotFoundError(f"Missing {OVERPASS} for junction edge extraction.")
    data = json.loads(OVERPASS.read_text(encoding="utf-8"))
    segments = []
    for feature in data["features"]:
        props = feature["properties"]
        if props.get("name") != route_name:
            continue
        if props.get("service") in ("yard", "siding", "spur", "crossover"):
            continue
        coords = feature["geometry"]["coordinates"]
        if len(coords) >= 2:
            segments.append({"id": feature["id"], "coords": coords})
    return segments


def axis_score(throat, coord, axis):
    x, y = to_xy(coord[0], coord[1], throat[1])
    tx, ty = to_xy(throat[0], throat[1], throat[1])
    return (x - tx) * axis[0] + (y - ty) * axis[1]


def normalize_axis(axis):
    length = math.hypot(axis[0], axis[1]) or 1.0
    return (axis[0] / length, axis[1] / length)


def outward_orient(throat, coords, axis):
    forward = list(coords)
    reverse = list(reversed(coords))
    if axis_score(throat, forward[-1], axis) >= axis_score(throat, forward[0], axis):
        return forward
    return reverse


def connect_from_throat(throat, segments, axis):
    axis = normalize_axis(axis)
    line = [list(throat)]
    used = set()

    while True:
        tail = line[-1]
        tail_score = axis_score(throat, tail, axis)
        best = None
        for segment in segments:
            if segment["id"] in used:
                continue
            oriented = outward_orient(throat, segment["coords"], axis)
            for attach in (oriented, list(reversed(oriented))):
                gap = metres(tail, attach[0])
                if gap > JOIN_M:
                    continue
                end_score = axis_score(throat, attach[-1], axis)
                if end_score <= tail_score + 0.5:
                    continue
                pick = (gap, -end_score, segment["id"], attach)
                if best is None or pick < best:
                    best = pick
        if best is None:
            break
        attach = best[3]
        if metres(tail, attach[0]) > 0.2:
            line.extend(attach)
        else:
            line.extend(attach[1:])
        used.add(best[2])

    return line


def trim_length(line, max_length_m):
    if len(line) < 2:
        return line
    trimmed = [line[0]]
    walked = 0.0
    for start, end in zip(line, line[1:]):
        seg = metres(start, end)
        if walked + seg >= max_length_m:
            t = (max_length_m - walked) / seg if seg else 0.0
            trimmed.append((start[0] + t * (end[0] - start[0]), start[1] + t * (end[1] - start[1])))
            return trimmed
        trimmed.append(end)
        walked += seg
    return trimmed


def snap_throat(throat, segments):
    best = list(throat)
    best_d = SNAP_M
    for segment in segments:
        for coord in segment["coords"]:
            dist = metres(throat, coord)
            if dist < best_d:
                best_d = dist
                best = list(coord)
    return tuple(best)


def axis_walk(throat, segments, axis, max_length_m):
    """Fallback when the throat is not within one hop of a way endpoint."""
    axis = normalize_axis(axis)
    best_line = []
    for segment in segments:
        oriented = outward_orient(throat, segment["coords"], axis)
        for candidate in (oriented, list(reversed(oriented))):
            line = list(candidate)
            used = {segment["id"]}
            while True:
                tail = line[-1]
                tail_score = axis_score(throat, tail, axis)
                pick = None
                for other in segments:
                    if other["id"] in used:
                        continue
                    for attach in (
                        outward_orient(throat, other["coords"], axis),
                        list(reversed(outward_orient(throat, other["coords"], axis))),
                    ):
                        if metres(tail, attach[0]) > JOIN_M:
                            continue
                        end_score = axis_score(throat, attach[-1], axis)
                        if end_score <= tail_score + 0.5:
                            continue
                        option = (metres(tail, attach[0]), -end_score, other["id"], attach)
                        if pick is None or option < pick:
                            pick = option
                if pick is None:
                    break
                attach = pick[3]
                line.extend(attach[1:] if metres(tail, attach[0]) < 0.2 else attach)
                used.add(pick[2])
            if sum(metres(a, b) for a, b in zip(line, line[1:])) > sum(
                metres(a, b) for a, b in zip(best_line, best_line[1:])
            ):
                best_line = line
    if len(best_line) < 2:
        return best_line
    origin = snap_throat(throat, segments)
    pivot = min(range(len(best_line)), key=lambda i: metres(origin, best_line[i]))
    if pivot < len(best_line) - 1 and axis_score(throat, best_line[pivot + 1], axis) >= axis_score(
        throat, best_line[pivot], axis
    ):
        line = best_line[pivot:]
    else:
        line = list(reversed(best_line[: pivot + 1]))
    return trim_length(line, max_length_m)


def stitch_route(throat, route_name, axis, max_length_m=14000):
    segments = load_segments(route_name)
    if not segments:
        return []
    origin = snap_throat(throat, segments)
    line = connect_from_throat(origin, segments, axis)
    if len(line) < 2:
        line = axis_walk(throat, segments, axis, max_length_m)
    else:
        line = trim_length(line, max_length_m)
    if len(line) < 2:
        return []
    if metres(throat, line[0]) > 3:
        line = [list(throat), *line]
    elif metres(throat, line[0]) > 0.5:
        line[0] = list(throat)
    return line


def save_edge(path, edge_id, label, coordinates):
    feature = {
        "type": "FeatureCollection",
        "copyright": "OpenStreetMap contributors (ODbL)",
        "features": [
            {
                "type": "Feature",
                "properties": {"edge_id": edge_id, "label": label, "source": "OpenStreetMap"},
                "geometry": {"type": "LineString", "coordinates": coordinates},
            }
        ],
    }
    path.write_text(json.dumps(feature, indent=2) + "\n", encoding="utf-8")