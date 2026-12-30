"""Shared Arc parameters, per-switch mechanical datums and hand-wire endpoints."""

from pathlib import Path
import json, sys, csv, math

ROOT = Path(__file__).resolve().parents[1]
MECH = ROOT / "hardware/mechanical"
EC = ROOT / "hardware/electrical"
TARGET = MECH / "Arc"
sys.path[:0] = [str(MECH / "src"), str(EC)]
import arc_layout as geom
from grove import generate

FINGERS = ["pinky", "ring", "middle", "index"]


def factory():
    return {
        "model": "Grove42-Arc",
        "version": 1,
        **{s: dict(zip(FINGERS + ["thumb"], [54, 64, 74, 66, 8])) for s in ("L", "R")},
    }


def validate(data):
    if (
        not isinstance(data, dict)
        or set(data) != {"version", "model", "L", "R"}
        or type(data["version"]) is not int
        or data["version"] != 1
        or data["model"] != "Grove42-Arc"
    ):
        raise ValueError("Use a Grove42-Arc version 1 fit file")
    for hand in ("L", "R"):
        x = data[hand]
        if not isinstance(x, dict) or set(x) != set(FINGERS + ["thumb"]):
            raise ValueError("Expected four finger radii and one thumb tilt per side")
        if type(x["thumb"]) is not int or not 4 <= x["thumb"] <= 12:
            raise ValueError("Thumb tilt must be whole degrees from 4 to 12")
        for value in (x[key] for key in FINGERS):
            if type(value) is not int or not 52 <= value <= 90:
                raise ValueError("Radii must be whole mm from 52 to 90")
    return data


def radii(data, hand):
    v = validate(data)[hand]
    return tuple(v[f] for f in ["pinky", "pinky", "ring", "middle", "index", "index"])


def board(hand):
    return json.loads((EC / "projects" / ("Grove42" + hand) / "profile.json").read_text())


def records(data):
    result = []
    for hand in ("L", "R"):
        c = board(hand)
        b = generate("Grove42" + hand)
        parts = {part["ref"]: part for part in b["parts"]}
        for k in geom.locations(c, radii(data, hand), data[hand]["thumb"]):
            sw = k["sw"]
            links = []
            for i, (u, v) in enumerate(((2.54, 5.08), (-3.81, 2.54)), 1):
                pad = parts["SW" + str(sw)]["pads"][i - 1]
                endpoint = geom.xyz(k, u, v, -7.3)
                anchor = (pad["x"], 124 - pad["y"], 10.6)
                if str(i) != pad["pin"] or pad["net"] != (f"C{k['col']}" if i == 1 else f"K{sw:02d}"):
                    raise ValueError("Incorrect switch net")
                links.append(
                    dict(
                        pin=i,
                        net=pad["net"],
                        tail_xyz=endpoint,
                        pad_xyz=anchor,
                        direct_mm=math.dist(endpoint, anchor),
                    )
                )
            result.append(dict(**k, links=links))
    return sorted(result, key=lambda r: r["sw"])


def rounded(obj):
    if isinstance(obj, dict):
        return {s: rounded(v) for s, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [rounded(x) for x in obj]
    return round(obj, 7) if isinstance(obj, float) else obj


def write(data, dest):
    data = validate(data)
    positions = rounded(records(data))
    (dest / "Grove42-Arc-fit.json").write_text(json.dumps(data, indent=2) + "\n")
    (dest / "switches.json").write_text(json.dumps(positions, indent=2) + "\n")
    with (dest / "wire-map.csv").open("w", newline="") as file:
        table = csv.writer(file, lineterminator="\n")
        table.writerow(
            "side reference key contact pcb_pad net diode row column tail_x tail_y tail_z pad_x pad_y pad_z direct_gap_mm".split()
        )
        for k in positions:
            i = k["sw"]
            for link in k["links"]:
                pin = link["pin"]
                table.writerow(
                    [
                        k["side"],
                        f"SW{i}",
                        k["code"],
                        pin,
                        f"SW{i}.{pin}",
                        link["net"],
                        f"D{i}",
                        f"R{k['row']}",
                        f"C{k['col']}",
                        *[round(x, 3) for x in link["tail_xyz"] + link["pad_xyz"]],
                        round(link["direct_mm"], 2),
                    ]
                )
    return positions


if __name__ == "__main__":
    rows = write(factory(), TARGET)
    print(len(rows), "keys", sum(len(e["links"]) for e in rows), "wire assignments")
