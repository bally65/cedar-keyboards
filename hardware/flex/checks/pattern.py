"""Check bend keep-outs, stiffeners, fitted holes and the electrical contract."""

from pathlib import Path
from itertools import combinations
import sys, math

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from shapely import Point, LineString, union_all, STRtree
from flex_board import circuit, f
from flex_kicad import stiff_holes
from copper import validate as verify_copper


def need(ok, why):
    if not ok:
        raise ValueError(why)


def net_checks(m, b):
    p = {c["ref"]: c for c in b["parts"]}
    side = m["side"]

    def nets(name):
        return [v["net"] for v in p[name]["pads"] if v["pin"]]

    if m.get("socket"):
        need("U1" in p and "J1" not in p, "one USB module and no raw interconnect")
        if side == "L":
            expected = {6 + i: f"C{i}" for i in range(6)}
            expected.update({23 + i: f"R{i}" for i in range(4)})
            x0 = 134.2
        else:
            expected = {24 - i: f"C{6 + i}" for i in range(6)}
            expected.update({10 + i: f"R{i}" for i in range(4)})
            x0 = 23.8
        pins = p["U1"]["pads"]
        need(
            len(pins) == 26 and {int(a["pin"]): a["net"] for a in pins if a["net"]} == expected,
            "local matrix",
        )
        for i, a in enumerate(pins):
            need(
                math.dist((a["x"], a["y"]), (x0 + (-7.62 if i < 13 else 7.62), 1.90 + 2.54 * (i % 13)))
                < 0.0001,
                "USB-C module centers",
            )
    else:
        expect = [f"C{i}" for i in range(6)] + [f"R{i}" for i in range(4)]
        need(nets("J1") == expect, "link")
        need(("U1" in p) == (side == "R"), "controller count")
        if side == "R":
            expected = {
                pin: f"C{n}" for n, pin in enumerate((2, 3, 6, 7, 8, 9, 24, 23, 22, 21, 20, 19))
            }
            expected.update({10 + n: f"R{n}" for n in range(4)})
            need({int(x["pin"]): x["net"] for x in p["U1"]["pads"] if x["net"]} == expected, "CPU")
            for i, a in enumerate(p["U1"]["pads"]):
                need(
                    math.dist((a["x"], a["y"]), (16.18 if i < 13 else 31.42, 1.90 + 2.54 * (i % 13)))
                    < 0.0001,
                    "KB2040 pitch",
                )
    slots = set()
    for k in m["keys"]:
        sw = k["sw"]
        r, c = divmod(sw - 1, 12) if sw <= 36 else (3, sw - 34)
        need(r * 12 + c == k["scan"] and (c < 6) == (side == "L"), ("position", sw))
        slots.add(k["scan"])
        local = f"K{sw:02d}"
        switch = "SW" + str(sw)
        diode = "D" + str(sw)
        need(nets(switch) == [f"C{c}", local] and nets(diode) == [local, f"R{r}"], ("matrix", sw))
        need([pad["label"] for pad in p[diode]["pads"]] == ["A", "K"] and p[diode]["back"], "band")
        for rec in [p[switch], p[diode]]:
            for pin, loc in zip(rec["pads"], rec["local"]):
                need(
                    math.dist([pin["x"], pin["y"]], f.xy(rec["center"], *loc, rec["angle"])) < 0.0001,
                    ("placement", rec["ref"]),
                )
    need(len(slots) == 21, "scan positions")
    return sorted(slots)


def survey(m, b):
    shape = f.outline(m)
    areas = f.islands(m)
    support = union_all(list(areas.values()))
    need(
        support.geom_type == "MultiPolygon" and len(support.geoms) == 22, "one island per key plus I/O"
    )
    need(shape.covers(support) and support.distance(shape.exterior) > 0.29, "FR4 edge")
    flex = union_all([f.region(q) for q in f.segments(m)])
    pads = [Point(a["x"], a["y"]) for p in b["parts"] for a in p["pads"]]
    vias = [Point(a["x"], a["y"]) for a in b["vias"]]
    need(all(support.contains(p) for p in [*pads, *vias]), "unbacked component or via")
    need(min(v.distance(support.boundary) for v in vias) > 0.9, "via near edge of backer")
    cuts = [Point(x, y).buffer(d / 2, quad_segs=36) for x, y, d in stiff_holes(b)]
    wall = min(
        min(h.distance(support.boundary) for h in cuts),
        min(a.distance(d) for a, d in combinations(cuts, 2)),
    )
    need(wall >= 0.42, ("backer web", wall))
    need(all(support.covers(p) for p in cuts), "open FR4 drill")
    need(min(a.distance(h) for a in vias for h in cuts) > 0.55, "stiffener hole by via")
    need(support.distance(flex) > 2.5, "stiffener at bend")
    need(min(x.distance(flex) for x in vias) > 3.5, "via at bend")
    records = []
    traces = [LineString(t["points"]) for t in b["traces"]]
    tree = STRtree(traces)
    for seg in f.segments(m):
        z = f.region(seg)
        ang = seg["rad"]
        need(abs(seg["arc"] / ang - f.RB) < 1e-8, "arc length")
        need(z.difference(shape).area < 0.0005, "truncated ribbon")
        near = shape.intersection(f.bar(seg, seg["t"], seg["t"] + seg["arc"], 2 * f.HALF_NECK + 0.3))
        need(near.symmetric_difference(z).area < 0.0006, ("neck width", seg["id"], near.area, z.area))
        wires = []
        coordinates = []
        for j in tree.query(z, predicate="intersects"):
            t = b["traces"][j]
            clips = [
                (a, b) for a, b in zip(t["points"], t["points"][1:]) if LineString([a, b]).intersects(z)
            ]
            need(len(clips) == 1, ("direction change", seg["id"]))
            a0, a1 = sorted(f.frame(seg, x) for x in clips[0])
            need(
                a0[0] < seg["t"] - 1.4 and a1[0] > seg["t"] + seg["arc"] + 1.4,
                ("short runout", seg["id"], a0, a1),
            )
            need(
                abs(a0[1] - a1[1]) < 0.00021 and abs(a0[1]) + 0.4 < seg["half_width"],
                "bend parallelism",
            )
            wires.append((t["layer"], t["net"], t["width"]))
            coordinates.append(a0[1])
        need(
            len(wires) == 2
            and {w[0] for w in wires} == {"F", "B"}
            and abs(coordinates[0] - coordinates[1]) > 2.5,
            "opposed copper",
        )
        records.append(
            dict(
                switch=seg["id"],
                nets=sorted(wires),
                rise_mm=round(seg["chord"] * math.tan(ang / 2), 5),
                flat_pitch_mm=round(seg["blank"], 6),
                angle_deg=round(math.degrees(ang), 6),
                arc_length_mm=round(seg["arc"], 6),
            )
        )
    return dict(
        areas=len(areas),
        stiffener_holes=len(cuts),
        stiffener_web_mm=round(wall, 5),
        min_island_to_bend_mm=round(support.distance(flex), 5),
        min_via_center_to_bend_mm=round(min(x.distance(flex) for x in vias), 5),
        radius_mm=f.RB,
        thickness_mm=f.THICK,
        bend_ratio=round(f.RB / f.THICK, 2),
        zones=records,
    )


if __name__ == "__main__":
    for s in "LR":
        m = f.design(s)
        b = circuit(m)
        print(s, len(net_checks(m, b)), verify_copper(m, b)["nets"])
        print({k: v for k, v in survey(m, b).items() if k != "zones"})
