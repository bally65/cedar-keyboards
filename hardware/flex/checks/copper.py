"""Independent clearance and connected-component checks in the flat manufacturing plane."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from shapely import Point, LineString, STRtree
from shapely.ops import nearest_points
from flex_board import circuit, f


def validate(m, b, debug=False, *, outline=None, pad_rule=0.50):
    o = f.outline(m) if outline is None else outline
    defects = []
    items = []
    holes = []
    inspections = {}

    def issue(*a):
        defects.append(a)

    def add(id, net, layers, geom, kind):
        items.append((id, net or id, layers, geom, kind))

    for p in b["parts"]:
        for j, pad in enumerate(p["pads"]):
            x, y = pad["x"], pad["y"]
            name = p["ref"] + "." + (pad["pin"] or "H" + str(j))
            if "drill" in pad:
                r = pad["od"] / 2
                if pad["shape"] == "rect":
                    geom = f.rect((x, y), 2 * r, 2 * r, p.get("angle", 0))
                else:
                    geom = Point(x, y).buffer(r, quad_segs=48)
                add(name, pad["net"], "FB", geom, "P" if pad["pin"] else "H")
                holes.append((name, Point(x, y).buffer(pad["drill"] / 2, quad_segs=40)))
            else:
                geom = f.rect((x, y), pad["w"], pad["h"], p.get("angle", 0))
                add(name, pad["net"], "B" if p.get("back", True) else "F", geom, "S")
    for j, v in enumerate(b["vias"]):
        pt = Point(v["x"], v["y"])
        add("v" + str(j), v["net"], "FB", pt.buffer(v["od"] / 2, quad_segs=48), "V")
        holes.append(("v" + str(j), pt.buffer(v["drill"] / 2, quad_segs=40)))
    for j, t in enumerate(b["traces"]):
        g = LineString(t["points"]).buffer(t["width"] / 2, quad_segs=20)
        add("t" + str(j), t["net"], t["layer"], g, "T")
    links = list(range(len(items)))

    def root(i):
        while links[i] != i:
            links[i] = links[links[i]]
            i = links[i]
        return int(i)

    tree = STRtree([i[3] for i in items])

    def pt(a):
        return tuple(round(i, 3) for i in a.coords[0])

    def minimum(name, d, ident):
        if name not in inspections or d < inspections[name][0]:
            inspections[name] = (round(float(d), 6), ident)

    for i, (name, net, l, g, kind) in enumerate(items):
        id = name + "/" + net
        d = g.distance(o.exterior)
        if not o.covers(g):
            issue("outside", id, pt(g.difference(o).representative_point()))
        else:
            target = 0.5 if kind == "H" else 0.30
            minimum("hole_outline" if kind == "H" else "copper_outline", d, id)
            if d < target - 1e-5:
                issue("edge", id, round(d, 4), pt(nearest_points(g, o.exterior)[0]))
        for j in tree.query(g, predicate="dwithin", distance=1.3):
            if i >= j:
                continue
            nm, nn, ll, geo, ty = items[j]
            if not set(l) & set(ll):
                continue
            d = g.distance(geo)
            pair = [id, nm + "/" + nn]
            if net == nn:
                if d < 1e-6:
                    links[root(i)] = root(j)
                if {kind, ty} in [{"V", "P"}, {"V", "S"}] and d < 0.3 - 1e-5:
                    issue("via near pad", pair, d)
                continue
            rule = 0.20
            if "H" in (kind, ty):
                metric = "npth_clearance"
            elif kind in "PS" and ty in "PS":
                rule = pad_rule
                metric = "pad_clearance"
            elif kind in "PS" or ty in "PS":
                rule = 0.25
                metric = "pad_to_copper"
            else:
                metric = "copper_clearance"
            minimum(metric, d, pair)
            if d < rule - 1e-5:
                issue(metric, pair, round(d, 4), pt(nearest_points(g, geo)[0]))
    hole_tree = STRtree([h[1] for h in holes])
    for i, (name, g) in enumerate(holes):
        for j in hole_tree.query(g, predicate="dwithin", distance=2):
            if j <= i:
                continue
            dist = g.distance(holes[j][1])
            minimum("drill_clearance", dist, [name, holes[j][0]])
            if dist < 0.30:
                issue("drill", name, holes[j][0], dist)
    nets = {}
    for i, (name, net, _, _, _) in enumerate(items):
        if name != net:
            nets.setdefault(net, {}).setdefault(root(i), []).append(name)
    for n, c in nets.items():
        if len(c) != 1:
            issue("open", n, list(c.values()))
    if debug or defects:
        print(m["side"], len(nets), "nets", len(holes), "holes", len(defects), "findings")
        for v in defects[:50]:
            print(*v)
        if debug:
            print(inspections)
    if defects and not debug:
        raise ValueError("Review copper")
    return dict(nets=len(nets), drills=len(holes), minima=inspections, violations=defects)


if __name__ == "__main__":
    for s in "LR":
        m = f.design(s)
        validate(m, circuit(m), True)
