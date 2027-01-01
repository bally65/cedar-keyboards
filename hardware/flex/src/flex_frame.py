"""Two custom structural parts per hand. The upper part takes keystroke loads.
The lower supports edge of backers, limits the bend radius and has solder access.
"""

from cadgen import build123d as bd
import math
import flex_layout as f
from flex_form import label, axis_pt, across, arc, cad
from geometry import hand_shape, screws
from arc_design import axial, level_box

LO = 9.0
CARRIER = 17.60
GAP = 0.18


def need(q, why):
    if not q:
        raise ValueError(why)


def check(q, name):
    need(q.is_valid and len(q.solids()) == 1, (name, len(q.solids()), q.is_valid))
    return q


def sheet(c, h, z):
    return bd.extrude(hand_shape(c), amount=h).moved(bd.Pos(0, 0, z))


def tube(x, y, r, low, high):
    return bd.Cylinder(r, high - low).moved(bd.Pos(x, y, (high + low) / 2))


def cutout(m, low, high, x0, x1, y0, y1, r=0.0):
    mid = (x0 + x1) / 2
    block = level_box(
        x1 - x0, y1 - y0, low, high, mid if m["side"] == "R" else f.W - mid, f.H - (y0 + y1) / 2
    )
    if r:
        block = bd.fillet(block.edges().filter_by(bd.Axis.Z), r)
    return block


def prism(b, width, pts):
    section = bd.Wire.make_polygon([axis_pt(b, x, -width / 2, z) for x, z in pts], close=True)
    return bd.Solid.extrude(bd.Face(section), across(b) * width)


def upper(m):
    c = m["base"]
    block = sheet(c, f.SEAT - CARRIER, CARRIER)
    # Round exposed perimeter before the inclined switch beds are added.
    loop = [e for e in block.edges() if e.bounding_box().min.Z > f.SEAT - 0.0001]
    block = bd.fillet(loop, 0.52)
    block -= cutout(m, 11, 28, 6.45, 33.35, -4, 34.25, 0.95)
    bumps = []
    cuts = []
    fast = []
    for x, y in m["bolts"]:
        fast.append(tube(x, f.H - y, 1.15, 12, 25))
    for x, y in screws(c):
        fast.append(tube(x, y, 1.70, 12, 30))
    for k in m["keys"]:
        b = k["bend"]
        if b:
            a = b["rad"]
            center = f.frame(b, f.place(k, off=f.DEPTH + k.get("drop", 0) - f.CONTACT))[0]
            meet = center / (1 + math.cos(a))

            def z(u):
                return f.SEAT + (u - meet) * math.tan(a)

            thumb = k["r"] == 3
            hot = m.get("socket", False)
            width = 21.30 if thumb else 18.80 if hot else 18.55
            clear = 19.80 if thumb else 17.90 if hot else 17.48
            # The hot-swap solder tabs are offset toward local -X on both hands.
            shift = bd.Pos(-0.635 if hot and not thumb else 0, 0, 0)
            top_end = center + (9.80 if thumb else 9.32)
            pocket_end = center + ((11.95 if hot else 11.30) if thumb else 10.73)
            start = meet - 0.70
            hump = prism(
                b,
                width,
                [
                    (start, CARRIER + 0.1),
                    (top_end, CARRIER + 0.1),
                    (top_end, z(top_end)),
                    (start, z(start)),
                ],
            )
            # Small radii keep the exposed high edges smooth.
            at_max = max(hump.edges(), key=lambda e: e.center().Z)
            hump = bd.fillet([at_max], 0.62)
            bumps.append(hump.moved(shift))
            drop = 2.90 / math.cos(a)
            cuts.append(
                prism(
                    b,
                    clear,
                    [
                        (start, 10),
                        (pocket_end, 10),
                        (pocket_end, z(pocket_end) - drop),
                        (start, z(start) - drop),
                    ],
                ).moved(shift)
            )
    block = check(block.fuse(*bumps), "raised beds")
    block = check(block.cut(*cuts), "underpasses")
    punches = []
    for k in m["keys"]:
        punches.append(axial(k, bd.Box(14.0, 14.0, 6), 1.47))
    block = check(block.cut(*punches), "switch apertures")
    seats = []
    for k in m["keys"]:
        seats.append(axial(k, bd.Box(16.10, 16.10, 7.5), -f.CLIP - 3.75))
    block = check(block.cut(*seats, *fast), "retainers")
    return label(
        block.moved(bd.Pos(0, 0, -CARRIER)),
        ("Grove42 Snap " if m.get("socket") else "Grove42 Flex ") + m["side"] + " upper deck",
        "#285247",
    )


def saddle(b):
    # Match the outside radius of the PI ribbon, including a small normal fit allowance.
    off = -f.THICK / 2 - GAP
    w = 7.30
    l = -w / 2
    e = arc(b, l, off)
    rise = 2.50
    a = cad(f.formed(b, b["t"] - rise, l, off))
    d = cad(f.formed(b, b["t"] + b["arc"] + rise, l, off))
    base = LO + 1.40
    p = (*d[:2], base)
    q = (*a[:2], base)
    ln = bd.Edge.make_line
    face = bd.Face(bd.Wire([ln(a, e @ 0), e, ln(e @ 1, d), ln(d, p), ln(p, q), ln(q, a)]))
    return bd.Solid.extrude(face, across(b) * w)


def foot(k, dx):
    # Stand-off below one unpopulated edge of each FR4 land.
    pts = [
        cad(f.place(k, dx + du, 4.32 + dv, -f.THICK / 2 - GAP))
        for du, dv in [(-0.70, -1.46), (0.70, -1.46), (0.70, 1.46), (-0.70, 1.46)]
    ]
    face = bd.Face(bd.Wire.make_polygon(pts, close=True))
    side = bd.Solid.extrude(face, (0, 0, -18))
    return side & level_box(20, 20, LO + 1.35, 28, *pts[0][:2])


def lower(m):
    c = m["base"]
    block = sheet(c, 2.0, LO)
    block -= cutout(m, 1, 17, -3, 38.18, -3, 40.10, 1.6)
    block = bd.fillet([e for e in block.edges() if e.bounding_box().min.Z > LO + 1.99], 0.50)
    add = []
    remove = []
    for x, y in screws(c):
        add.append(tube(x, y, 2.78, LO + 1.50, CARRIER))
        remove.append(tube(x, y, 1.7, LO - 1, CARRIER + 1))
    for k in m["keys"]:
        b = k["bend"]
        if b:
            add.append(saddle(b))
        add.extend([foot(k, x) for x in [-6.56, 6.35]])
        # Face-normal access for iron and inspection. The base is flat on the print bed.
        remove.append(
            axial(k, bd.Box(10.30, 12.35, 26), -17.0).moved(
                bd.Pos(*[-0.635 * v + 0.90 * w for v, w in zip(k["u"], k["v"])])
            )
        )
    block = check(block.fuse(*add), "lower posts")
    block = check(block.cut(*remove), "access windows")
    return label(
        block.moved(bd.Pos(0, 0, -LO)), "Grove42 Flex " + m["side"] + " forming bed", "#547A6E"
    )


def shim():
    # One reversible U-shaped spacer. Its own bottom is the print datum.
    w, h = f.BOLT_X[1] - f.BOLT_X[0], f.BOLT_Y[1] - f.BOLT_Y[0]
    plate = level_box(w + 4.0, h + 4.0, 0, CARRIER - (f.SEAT - 5))
    plate = bd.fillet(plate.edges().filter_by(bd.Axis.Z), 1.90)
    cut = level_box(w - 4.0, h + 2.0, -0.5, 2.5, 0, 3.0)
    cut = bd.fillet(cut.edges().filter_by(bd.Axis.Z), 0.85)
    plate -= cut
    for x in [-w / 2, w / 2]:
        for y in [-h / 2, h / 2]:
            plate -= tube(x, y, 1.15, -0.50, 2.50)
    return label(check(plate, "IO shim"), "IO load spreader 2 mm", "#8CAD91")


def shim_placement(m):
    x = sum(f.BOLT_X) / 2
    return bd.Pos(x if m["side"] == "R" else f.W - x, f.H - sum(f.BOLT_Y) / 2, f.SEAT - 5)
