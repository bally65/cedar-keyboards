"""Audit every pin, center, via and explicit trace in the tscircuit reference."""

from collections import Counter
import json, sys, re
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


check(not [v for v in j if v["type"].endswith("_error")], "JSON diagnostics")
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
check(len(pads_back) == len(smt) == 42, "21 back-side diodes")
for q, a in zip(pads_back, smt):
    check(
        q["layer"] == "bottom" and at(q) == xy(a) and q["port_hints"] == ["pin" + a["pin"]],
        ("diode pad placement", a["net"], at(q), xy(a)),
    )
    check((q["width"], q["height"]) == (0.90, 0.95), "land dimensions")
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
    "component holes, 42 SMD pads,",
    len(d["vias"]),
    "vias and",
    len(d["traces"]),
    "trace paths verified.",
)
