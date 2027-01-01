"""Audit every pin, center, via and explicit trace in the tscircuit reference."""

from collections import Counter
import json, sys, re, math
from pathlib import Path

d = json.loads(Path("design.json").read_text())
j = json.loads(Path("dist/index/circuit.json").read_text())


def pick(k):
    return [r for r in j if r["type"] == k]


def xy(p):
    return round(p["x"], 4), round(p["y"], 4)


def at(r):
    return round(r["x"] + d["config"]["width_mm"] / 2, 4), round(
        d["config"]["height_mm"] / 2 - r["y"], 4
    )


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


# Keep every diagnostic. A pair of rotated round drills can have intersecting
# axis-aligned bounding boxes while the two circles are disjoint. Require proof.
circles = {v["pcb_hole_id"]: v for v in pick("pcb_hole")}
alerts = []
for v in j:
    if not v["type"].endswith("_error"):
        continue
    check(v["type"] == "pcb_footprint_overlap_error" and len(v.get("pcb_hole_ids", [])) == 2, v)
    a, b = [circles[k] for k in v["pcb_hole_ids"]]
    check(a["hole_shape"] == b["hole_shape"] == "circle", "Unexpected non-round hole")
    r = (a["hole_diameter"] + b["hole_diameter"]) / 2
    delta = [abs(a[z] - b[z]) for z in ("x", "y")]
    gap = math.hypot(*delta) - r
    check(max(delta) < r and gap > 0.30, (v, gap))
    alerts.append(
        dict(
            message=v["message"],
            hole_centers_mm=[at(a), at(b)],
            circle_gap_mm=round(gap, 6),
            projected_boxes_intersect=True,
        )
    )
Path("geometry-notes.json").write_text(json.dumps(alerts, indent=2) + "\n")
print(len(alerts), "bounding box alerts retained, every actual round hole separated")
n = Path(sys.argv[1]).read_text()
check("Errors: 0" in n and "Warnings: 0" in n, "netlist warnings")
for p in d["parts"]:
    if p["kind"] == "Mount":
        continue
    section = re.search("^" + p["ref"] + r"(?: \([^\n]*\))?\n((?:- pin[^\n]*\n?)+)", n, re.M)
    check(section, p["ref"])
    for pad in p["pads"]:
        if not pad["pin"]:
            continue
        key = pad["pin"]
        s = re.search("^- pin" + key + r"(?:\([^\n]*\))?: (.*)$", section[1], re.M)
        wanted = "NETS(" + pad["net"] + ")" if pad["net"] else "NOT_CONNECTED"
        check(s and s[1] == wanted, (p["ref"], key, wanted, s and s[1]))
pads = [p for item in d["parts"] for p in item["pads"]]
for k, pp in [
    ("pcb_hole", [x for x in pads if not x["pin"]]),
    ("pcb_plated_hole", [x for x in pads if x["pin"] and "drill" in x]),
    ("pcb_via", d["vias"]),
]:
    actual = Counter(
        (*at(x), x["hole_diameter"], x.get("outer_diameter", x["hole_diameter"])) for x in pick(k)
    )
    expected = Counter((*xy(x), x["drill"], x["od"]) for x in pp)
    check(expected == actual, (k, (expected - actual).most_common(3)))
smt = [pt for p in d["parts"] for pt in p["pads"] if "w" in pt]
pads_back = pick("pcb_smtpad")
check(len(pads_back) == len(smt) == (19 if d["config"]["id"] == "Reach3" else 49), "pad total")
for q, a in zip(pads_back, smt):
    check(
        q["layer"] == ("bottom" if d["config"]["id"] == "Reach3" else "top")
        and at(q) == xy(a)
        and q["port_hints"] == ["pin" + a["pin"]],
        ("SMD pad placement", a["net"], at(q), xy(a)),
    )
    check((q["width"], q["height"]) == (a["w"], a["h"]), "land dimensions")
traces = {x["source_trace_id"]: x for x in pick("source_trace")}
nets = {x["source_net_id"]: x["name"] for x in pick("source_net")}
check(len(pick("pcb_trace")) == len(d["traces"]), "trace count")
for a, b in zip(pick("pcb_trace"), d["traces"]):
    check(nets[traces[a["source_trace_id"]]["connected_source_net_ids"][0]] == b["net"], b["net"])
    check([at(x) for x in a["route"]] == [tuple(x) for x in b["points"]], b["net"] + " position")
    check(
        all(
            x["layer"] == {"F": "top", "B": "bottom"}[b["layer"]] and x["width"] == b["width"]
            for x in a["route"]
        ),
        b["net"] + " layer",
    )
print(
    "All component pins,",
    len(pads) - len(smt),
    "component holes,",
    len(smt),
    "SMD pads,",
    len(d["vias"]),
    "vias and",
    len(d["traces"]),
    "trace paths verified.",
)
