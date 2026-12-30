"""Independent geometry and matrix checks. Read generated geometry, never invoke a router."""

import itertools, json, math, collections
from pathlib import Path
from shapely import Point, box, LineString, STRtree

HERE = Path(__file__).resolve().parent


def check(b):
    f = b["config"]

    def require(ok, msg):
        if not ok:
            raise ValueError(msg)

    elt = {x["ref"]: x for x in b["parts"]}
    nr = f["rows"]
    nc = f["columns"]
    count = nr * nc
    delta = 264 - f["width_mm"]
    require(len(elt) == 1 + 2 * count + len(f["mounts"]), "expected 104 parts")
    u = elt["U1"]["pads"]
    labels = "D+ D0 D1 GND1 GND2 D2 D3 D4 D5 D6 D7 D8 D9 D- RAW GND3 RESET 3V3 A3 A2 A1 A0 SCK MISO MOSI D10".split()
    for i, p in enumerate(u):
        require(p["label"] == labels[i] and p["pin"] == str(i + 1), "wrong header assignment")
        require(
            abs(p["x"] + delta - (243.38 if i < 13 else 258.62)) < 1e-5
            and abs(p["y"] - (1.90 + i % 13 * 2.54)) < 1e-5,
            "header position",
        )
    nets = collections.defaultdict(set)
    for ref, p in elt.items():
        for pad in p["pads"]:
            if pad["net"]:
                nets[pad["net"]].add((ref, pad["pin"]))
    for r, i in enumerate([21, 22, 23, 24, 25, 26][-nr:]):
        require(
            nets[f"R{r}"] == {("U1", str(i))} | {("D" + str(nc * r + c + 1), "2") for c in range(nc)},
            f"row {r}",
        )
    for c, i in enumerate([2, 3, 19, 20, 6, 7, 8, 9, 10, 11, 12, 13][:nc]):
        require(
            nets[f"C{c}"] == {("U1", str(i))} | {("SW" + str(nc * r + c + 1), "1") for r in range(nr)},
            f"col {c}",
        )
    for i in range(1, count + 1):
        require(nets["K%02d" % i] == {(f"SW{i}", "2"), (f"D{i}", "1")}, f"key {i}")
        require(elt[f"D{i}"]["pads"][1]["label"] == "K", "diode direction")
        r, c = divmod(i - 1, nc)
        require(
            math.dist(elt[f"SW{i}"]["center"], [14.2 + c * 19.05, 25 + r * 19.05]) < 1e-5, f"pitch {i}"
        )
    require(
        len(nets) == count + nr + nc and sum(map(len, nets.values())) == 4 * count + nr + nc,
        "unexpected matrix connection",
    )
    board = box(3, 3, f["width_mm"] - 3, f["height_mm"] - 3).buffer(3)
    return geometry_checks(b, board, elt, count)


def geometry_checks(b, board, elt, count):
    def require(ok, msg):
        if not ok:
            raise ValueError(msg)

    nets = {pad["net"] for p in elt.values() for pad in p["pads"] if pad["net"]}
    contacts = sum(1 for p in elt.values() for pad in p["pads"] if pad["net"])
    items = []
    holes = []
    plated = 0

    def add(name, net, layers, shape):
        require(board.contains(shape), name + " outside board")
        items.append((name, net or name, layers, shape))

    for ref, p in elt.items():
        for pad in p["pads"]:
            x, y = pad["x"], pad["y"]
            r = pad["od"] / 2
            shape = (
                box(x - r, y - r, x + r, y + r)
                if pad["shape"] == "rect"
                else Point(x, y).buffer(r, quad_segs=48)
            )
            if p.get("angle") and pad["shape"] == "rect":
                from shapely.affinity import rotate

                shape = rotate(shape, p["angle"], origin=(x, y))
            name = f"{ref}.{pad['pin'] or (str(x) + ',' + str(y))}"
            add(name, pad["net"], "FB", shape)
            holes.append((name, Point(x, y).buffer(pad["drill"] / 2)))
            if pad["pin"]:
                require(r - pad["drill"] / 2 >= 0.15, "annular ring")
                plated += 1
    for v in b["vias"]:
        name = "V" + v["net"]
        add(name, v["net"], "FB", Point(v["x"], v["y"]).buffer(v["od"] / 2))
        holes.append((name, Point(v["x"], v["y"]).buffer(v["drill"] / 2)))
    for i, t in enumerate(b["traces"]):
        add("T" + str(i), t["net"], t["layer"], LineString(t["points"]).buffer(t["width"] / 2))
        require(t["width"] >= 0.2, "narrow trace")
    parents = list(range(len(items)))

    def leader(i):
        while parents[i] != i:
            i = parents[i]
        return i

    tree = STRtree([x[3] for x in items])
    minimum = (999, "", "")
    edge = 99
    for i, (name, net, layers, shape) in enumerate(items):
        edge = min(edge, board.boundary.distance(shape))
        for j in tree.query(shape, predicate="dwithin", distance=1.0):
            if j <= i:
                continue
            name2, net2, layers2, shape2 = items[j]
            if not set(layers) & set(layers2):
                continue
            gap = shape.distance(shape2)
            if net == net2:
                if gap < 1e-7:
                    parents[leader(i)] = leader(j)
            else:
                if gap < minimum[0]:
                    minimum = (gap, name, name2)
                require(gap >= 0.20 - 1e-6, f"{name} {net} / {name2} {net2}: {gap}")
    require(edge >= 0.30, f"edge {edge}")
    for net in nets:
        require(len({leader(i) for i, n in enumerate(items) if n[1] == net}) == 1, net + " open")
    hd = min(a.distance(b) for (_, a), (_, b) in itertools.combinations(holes, 2))
    require(hd >= 0.25, "hole spacing")
    return {
        "matrix": "PASS",
        "connected_nets": len(nets),
        "matrix_contacts": contacts,
        "switches": count,
        "diodes": count,
        "plated_component_pads": plated,
        "vias": len(b["vias"]),
        "unplated_holes": len(holes) - plated - len(b["vias"]),
        "min_gap_mm": round(minimum[0], 4),
        "closest_pair": minimum[1:],
        "min_edge_mm": round(edge, 4),
        "min_drill_gap_mm": round(hd, 4),
    }


if __name__ == "__main__":
    result = check(json.loads((HERE / "design.json").read_text()))
    (HERE / "verified").mkdir(exist_ok=True)
    (HERE / "verified/geometry.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result)
