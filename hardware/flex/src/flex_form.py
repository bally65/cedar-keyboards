"""Make the actual cylindrical hinges and stiffeners from the same regions as the FPC artwork."""

import math
from cadgen import build123d as bd
import flex_layout as f
from flex_board import circuit
from flex_kicad import stiff_holes


def split(m):
    from shapely import union_all, Point

    o = f.outline(m)
    branches = f.segments(m)
    strips = [f.region(b) for b in branches]
    removed = union_all([f.bar(b, b["t"], b["t"] + b["arc"], 2 * f.HALF_NECK + 0.12) for b in branches])
    pieces = o.difference(removed)
    assert len(pieces.geoms) == 15, ("split", len(pieces.geoms))
    out = {}
    for piece in pieces.geoms:
        candidates = [k for k in m["keys"] if k["bend"] and piece.contains(Point(k["center"]))]
        assert len(candidates) <= 1
        out[candidates[0]["bend"]["id"] if candidates else "root"] = piece
    assert (
        len(out) == 15
        and abs(sum(r.area for r in out.values()) + sum(r.area for r in strips) - o.area) < 0.0001
    )
    return out


def cad(p):
    return (p[0], f.H - p[1], p[2])


def pnt(seg, x, y, z=0):
    return cad(f.formed(seg, *f.frame(seg, (x, y)), z)) if seg else (x, f.H - y, f.Z0 + z)


def normal(seg):
    if not seg:
        return bd.Vector(0, 0, 1)
    x, y = seg["d"]
    a = seg["rad"]
    return bd.Vector(-x * math.sin(a), y * math.sin(a), math.cos(a))


def skin(region, seg, holes, h0, h1):
    from shapely import Point

    G = region.simplify(0.0001)
    norm = normal(seg)
    xyz = [pnt(seg, x, y, h0) for x, y in list(G.exterior.coords)[:-1]]
    outer = bd.Wire.make_polygon(xyz, close=True)
    inner = []
    for x, y, d in holes:
        if region.contains(Point(x, y)):
            plane = bd.Plane(origin=pnt(seg, x, y, h0), z_dir=norm)
            inner.append(bd.Wire.make_circle(d / 2, plane))
    face = bd.Face(outer, inner)
    result = bd.Solid.extrude(face, norm * (h1 - h0))
    if not result.is_valid:
        raise ValueError("bad FPC flat panel")
    return result


def axis_pt(seg, s, lat, z):
    x, y = f.point(seg["root"], seg["d"], s, lat)
    return (x, f.H - y, z)


def arc(seg, l, off, reverse=False):
    pts = [cad(f.formed(seg, seg["t"] + v * seg["arc"], l, off)) for v in (0, 0.5, 1)]
    return bd.Edge.make_three_point_arc(*(pts[::-1] if reverse else pts))


def across(seg):
    dx, dy = seg["d"]
    return bd.Vector(-dy, -dx, 0)


def hinge(b):
    w = f.HALF_NECK
    a = arc(b, -w, -f.THICK / 2)
    c = arc(b, -w, f.THICK / 2, True)
    connect = bd.Edge.make_line
    curve = bd.Wire([a, connect(a @ 1, c @ 0), c, connect(c @ 1, a @ 0)])
    return bd.Solid.extrude(bd.Face(curve), across(b) * (2 * w))


def label(q, n, col):
    q.label = n
    q.color = bd.Color(col)
    return q


def core(m, b):
    flat = split(m)
    arcs = f.segments(m)
    holes = [(a["x"], a["y"], a["drill"]) for p in b["parts"] for a in p["pads"] if "drill" in a]
    holes += [(v["x"], v["y"], v["drill"]) for v in b["vias"]]
    shift = f.STIFF - m.get("stiff", f.STIFF)
    g = skin(flat["root"], None, holes, -f.THICK / 2 + shift, f.THICK / 2 + shift)
    extras = []
    for seg in arcs:
        extras += [hinge(seg), skin(flat[seg["id"]], seg, holes, -f.THICK / 2, f.THICK / 2)]
    pi = g.fuse(*extras)
    area = f.outline(m).area - sum(math.pi * (d / 2) ** 2 for x, y, d in holes)
    if not pi.is_valid or len(pi.solids()) != 1 or abs(pi.volume - area * f.THICK) > 0.005:
        raise ValueError(("FPC continuity", len(pi.solids()), pi.volume, area * f.THICK))
    return label(pi, "Continuous 0.12 mm flex substrate", "#E4A545")


def backed(m, b):
    holes = list(stiff_holes(b))
    st = f.islands(m)
    parts = []
    lookup = {q["id"]: q for q in f.segments(m)}
    for name, r in st.items():
        height = m.get("stiff", f.STIFF)
        start = f.THICK / 2 + (f.STIFF - height if name not in lookup else 0.0)
        patch = skin(r, lookup.get(name), holes, start, start + height)
        parts.append(label(patch, "Backer " + name, "#4C8371"))
    return parts


def populated(m):
    b = circuit(m)
    pi = core(m, b)
    backs = backed(m, b)
    return bd.Compound(label="Grove42 Flex " + m["side"] + "  formed FPC + FR4", children=[pi, *backs])


if __name__ == "__main__":
    for side in ["L", "R"]:
        a = populated(f.design(side))
        print(side, a.is_valid, len(a.solids()), a.bounding_box(), flush=True)
