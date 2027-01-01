"""Lightweight view-only geometry from the production drawings. No network calls."""

import json, base64, math
import numpy as np
import shapely as sh
import trimesh
from pathlib import Path
import flex_layout as f
from flex_form import split
from flex_board import circuit
from flex_kicad import stiff_holes

BASE = Path(__file__).resolve().parents[1]
WEB = f.ROOT / "docs"


def enc(array, dtype):
    return base64.b64encode(np.asarray(array, dtype=dtype).tobytes()).decode("ascii")


def pack(verts, indices, control=None):
    a = np.asarray(verts)
    q = np.rint(a * 200)
    assert np.max(np.abs(q)) < 32767 and len(q) < 65535
    result = [enc(q, "<i2"), enc(indices, "<u2")]
    if control is not None:
        result.append(enc(control, "u1"))
    return result


def facet(mesh, goal, offset=(0, 0, 0)):
    q = trimesh.load_mesh(mesh)
    if len(q.faces) > goal:
        q = q.simplify_quadric_decimation(face_count=goal)
    return pack(q.vertices + np.asarray(offset), q.faces)


def sheet(m, regions, holes, lo, hi, indices, bridges=False):
    bodies = sh.union_all([sh.Point(x, y).buffer(d / 2, quad_segs=7) for x, y, d in holes])
    pts = []
    tags = []
    faces = []

    def append(x, y, z, i):
        pts.append((x, f.H - y, z))
        tags.append(i)
        return len(pts) - 1

    for key, region in regions.items():
        n = indices.get(key, 0)
        g = region.difference(bodies).simplify(0.003)
        lookup = {}

        def pair(p):
            if p not in lookup:
                lookup[p] = [append(*p, z, n) for z in (lo, hi)]
            return lookup[p]

        for tri in sh.constrained_delaunay_triangles(g).geoms:
            a, b, c = [pair(p) for p in list(tri.exterior.coords)[:3]]
            if tri.exterior.is_ccw:
                b, c = c, b
            faces.extend([(a[1], b[1], c[1]), (c[0], b[0], a[0])])
        for j, loop in enumerate((g.exterior, *g.interiors)):
            line = list(loop.coords)
            if loop.is_ccw == (j == 0):
                line = line[::-1]
            for p, q in zip(line, line[1:]):
                a, b = pair(p), pair(q)
                faces.extend([(a[0], b[0], b[1]), (a[0], b[1], a[1])])
    if bridges:
        for b in f.segments(m):
            n = indices[b["id"]]
            prev = None
            for i in range(19):
                row = [
                    append(*f.point(b["root"], b["d"], b["t"] + b["arc"] * i / 18, l), z, n)
                    for l in (-f.HALF_NECK, f.HALF_NECK)
                    for z in (lo, hi)
                ]
                if prev:
                    for a, c in [(0, 1), (1, 3), (3, 2), (2, 0)]:
                        faces.extend([(prev[a], prev[c], row[c]), (prev[a], row[c], row[a])])
                prev = row
    return pack(pts, faces, tags)


def assets(hand, *, variant=None):
    m = variant.design(hand) if variant else f.design(hand)
    model = variant.circuit(m) if variant else circuit(m)
    flat = split(m)
    indices = {seg["id"]: i + 1 for i, seg in enumerate(f.segments(m))}
    phys = [(a["x"], a["y"], a["drill"]) for p in model["parts"] for a in p["pads"] if "drill" in a]
    hole = phys + [(a["x"], a["y"], a["drill"]) for a in model["vias"]]
    geom = sheet(m, flat, hole, -0.06, 0.06, indices, True)
    hard = sheet(
        m, f.islands(m), list(stiff_holes(model)), 0.06, 0.06 + m.get("stiff", f.STIFF), indices
    )
    ms = f.ROOT / "hardware/mechanical"
    root = "grove42" + hand.lower()
    folds = f.segments(m)
    strip = [f.region(r).buffer(0.0002) for r in folds]
    lookup = sh.STRtree([g for g in flat.values()] + strip)
    ids = [indices.get(n, 0) for n in flat] + [i + 1 for i in range(14)]

    def owner(x, y):
        px = sh.Point(x, y)
        ii = lookup.query(px, predicate="intersects")
        if not len(ii):
            raise ValueError(("missing panel", x, y))
        return ids[ii[0]]

    def pp(x, y):
        return [round(x, 5), round(f.H - y, 5), owner(x, y)]

    traces = []
    for t in model["traces"]:
        result = []
        for start, end in zip(t["points"], t["points"][1:]):
            if not result:
                result.append(pp(*start))
            if pp(*start)[2] != pp(*end)[2]:
                samples = math.ceil(math.dist(start, end) / 0.20)
                result.extend(
                    [
                        pp(*(a + (b - a) * i / samples for a, b in zip(start, end)))
                        for i in range(1, samples)
                    ]
                )
            result.append(pp(*end))
        traces.append([t["net"], t["layer"], result])
    keys = []
    for v in m["keys"]:
        k = {n: v[n] for n in ("sw", "code", "r", "c", "angle", "axis", "seat", "contact", "u", "v")}
        k["row"] = v["r"]
        k["flat"] = pp(*v["center"])
        keys.append(k)
    pads = []
    for p in model["parts"]:
        for a in p["pads"]:
            if a.get("pin"):
                pads.append(
                    [
                        p["ref"],
                        a["pin"],
                        a["net"],
                        *pp(a["x"], a["y"]),
                        a.get("od", 0),
                        a.get("drill", 0),
                        p.get("angle", 0),
                    ]
                )
    vias = [[a["net"], *pp(a["x"], a["y"])] for a in model["vias"]]
    return dict(
        flex=geom,
        stiff=hard,
        parts=(
            {
                n: facet(variant.BASE / "CAD/STL" / ("snap_" + hand.lower() + "_" + n + ".stl"), goal)
                for n, goal in [("deck", 26100), ("bed", 11800), ("grid", 10700), ("lid", 5200)]
            }
            if variant
            else {
                n: facet(BASE / "CAD/STL" / (root + "_" + n + ".stl"), 20500)
                for n in ("upper", "lower")
            }
        ),
        tray=facet(ms / "STL" / (root + "_tray.stl"), 9000),
        switches=keys,
        folds=[
            [
                b["root"][0],
                f.H - b["root"][1],
                b["d"][0],
                -b["d"][1],
                b["t"],
                b["arc"],
                b["rad"],
                b["id"],
            ]
            for b in folds
        ],
        traces=traces,
        pads=pads,
        vias=vias,
        port=m["port"],
        bolts=m["bolts"],
        mounts=m["base"]["mounts"],
    )


def export():
    data = dict(
        L=assets("L"),
        R=assets("R"),
        z0=f.Z0,
        cap=facet(f.ROOT / "hardware/mechanical/Arc/STL/arc_cap120.stl", 5700),
        shim=facet(BASE / "CAD/STL/flex_shim.stl", 2500),
    )
    (WEB / "flex-data.js").write_text("const FLEX=" + json.dumps(data, separators=(",", ":")) + ";\n")
    print("FPC preview generated", [(h, len(data[h]["traces"]), len(data[h]["pads"])) for h in "LR"])


if __name__ == "__main__":
    export()
