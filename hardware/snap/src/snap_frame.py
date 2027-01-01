"""Printed upper retention stops and an insulating socket reaction bed.
Local X points to the right and local Y toward the display in the switch's own frame.
"""

import math
from cadgen import build123d as bd
from snap_board import circuit, f, SLV
from flex_frame import upper, LO, CARRIER, check, cutout, tube, sheet, screws, foot, saddle
from flex_form import core, backed, label
from arc_design import level_box, pose
from arc_layout import xyz

# Nominal assembly drawing. Seat at 0, top of reinforcement at -5.00.
PCB_Z = -6.60
SOCKET_Z = PCB_Z - 0.05
BOTTOM = SOCKET_Z - 1.85
SUPPORT_GAP = 0.15
STOP_GAP = 0.12
DECK_Z = f.SEAT - 5 + STOP_GAP
GRID_Z = 3.0
GRID_H = 5.95
SEAT_PAD = (-0.635, 4.605)
PAD_SIZE = (3.15, 2.69)
# Four positive guards per island, entirely outside the 14 mm switch bore.
GUARDS = [
    (-7.65, 3.75, 1.1, 3.6),
    (-7.55, -3.8, 0.9, 3.4),
    (7.55, -3.8, 0.9, 3.4),
    (7.55, 3.75, 0.9, 3.6),
]


def panel(m):
    b = circuit(m)
    return bd.Compound(label="Snap " + m["side"] + " FPC", children=[core(m, b), *backed(m, b)])


def local(k, shape):
    return shape.moved(pose(k))


def deck(m):
    part = upper(m).moved(bd.Pos(0, 0, CARRIER))
    stops = []
    for k in m["keys"]:
        for x, y, w, d in GUARDS:
            stops.append(local(k, level_box(w, d, -5 + STOP_GAP, -0.94, x, y)))
    part = check(part.fuse(*stops), "capture shoulders")
    return label(part.moved(bd.Pos(0, 0, -DECK_Z)), "Snap " + m["side"] + " capture plate", "#204E42")


def pedestal(k):
    # Project the untwisted bearing face vertically onto the base so the columns
    # back the insulating bridge only. No support under a socket spring or solder tab.
    x, y = SEAT_PAD
    w, d = PAD_SIZE
    coords = [
        xyz(k, x + i * w / 2, y + j * d / 2, BOTTOM - SUPPORT_GAP)
        for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    ]
    top = bd.Wire.make_polygon(coords, close=True)
    bottom = bd.Wire.make_polygon([(a, b, LO + 1.3) for a, b, z in coords], close=True)
    return bd.Solid.make_loft([bottom, top], ruled=True)


def pad_shape():
    return level_box(*PAD_SIZE, BOTTOM - SUPPORT_GAP, BOTTOM, *SEAT_PAD)


def bed(m):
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
        add.extend([foot(k, x) for x in [-5.89, 5.89]])
        add.append(pedestal(k))
    block = check(block.fuse(*add), "socket posts")
    block = check(block.cut(*remove), "carrier bolt holes")
    return label(
        block.moved(bd.Pos(0, 0, -LO)), "Grove42 Snap " + m["side"] + " reaction bed", "#607C77"
    )


# Project-specific approximation of the Rev B body with two open, non-conductive
# sleeve passages. This geometry checks fit; it is not a replacement socket.
# Profile dimensions from the component drawing. The broad end lies at -X.
PROFILE = [
    (-6.085, 0.86),
    (-2.56, 0.86),
    (-2.22, 1.32),
    (-1.72, 2.14),
    (-0.94, 2.61),
    (-0.18, 2.76),
    (4.815, 2.76),
    (4.815, 6.75),
    (-4.04, 6.75),
    (-5.02, 6.51),
    (-5.72, 5.95),
    (-6.085, 4.93),
]


def housing():
    resin = bd.extrude(bd.Polygon(*PROFILE, align=None), amount=1.85).moved(bd.Pos(0, 0, BOTTOM))
    resin = bd.fillet(resin.edges().filter_by(bd.Axis.Z), 0.15)
    for x, y in SLV:
        resin += tube(x, -y, 1.45, SOCKET_Z - 0.09, SOCKET_Z + 1.20)
    for x, y in SLV:
        resin -= level_box(1.70, 1.02, BOTTOM - 0.10, -5.2, x, -y)
        resin -= level_box(3.75, 2.24, BOTTOM - 0.18, BOTTOM + 0.60, x + (1.32 if x > 0 else -1.32), -y)
    return label(check(resin, "socket reference"), "CPG151101S11 body assumption", "#2C3135")


def solder_tab(sign):
    x = -6.985 if sign < 0 else 5.715
    y = 2.54 if sign < 0 else 5.08
    return label(level_box(1.80, 1.65, PCB_Z - 0.66, PCB_Z, x, y), "SMD contact tab", "#C4C6B8")


def load_points(m):
    # Projection under each seat. A continuous web carries the upright's load to the tray.
    return {k["sw"]: xyz(k, *SEAT_PAD, BOTTOM - SUPPORT_GAP)[:2] for k in m["keys"]}


def grid_plan(m):
    from shapely import Point, LineString, union_all

    pts = load_points(m)
    cols = {}
    for k in m["keys"]:
        cols.setdefault(k["c"], {})[k["r"]] = k["sw"]
    regions = [Point(v).buffer(4.05, quad_segs=9) for v in pts.values()]

    def beam(a, b):
        regions.append(LineString([a, b]).buffer(1.35, quad_segs=4))

    for j, col in cols.items():
        for row in range(3):
            if (row + 1) in col:
                beam(pts[col[row]], pts[col[row + 1]])
    for row in range(4):
        cells = [pts[col[row]] for j, col in sorted(cols.items()) if row in col]
        for a, b in zip(cells, cells[1:]):
            beam(a, b)
    mounts = screws(m["base"])
    guides = [mounts[i] for i in [1, 3, 4]]
    for v in guides:
        beam(v, min(pts.values(), key=lambda q: math.dist(q, v)))
        regions.append(Point(v).buffer(5.16, quad_segs=10))
    profile = union_all(regions)
    profile = (
        profile.buffer(0.64, quad_segs=4).buffer(-0.64, quad_segs=4, join_style="mitre").simplify(0.02)
    )
    for v in mounts:
        profile -= Point(v).buffer(3.86, quad_segs=24)
    if profile.geom_type != "Polygon" or not profile.is_valid:
        raise ValueError("grid connectivity")
    return profile


def grid(m):
    shape = grid_plan(m)

    def path(c):
        return bd.Wire.make_polygon([(x, y, 0) for x, y in list(c.coords)[:-1]], close=True)

    face = bd.Face(path(shape.exterior), [path(q) for q in shape.interiors])
    q = bd.Solid.extrude(face, (0, 0, GRID_H))
    return label(check(q, "load web"), "Snap " + m["side"] + " tray insert", "#DD9852")


def lid(m):
    """Blind cover fixed from below into four tapped M2 x 0.4 bosses.
    +Z begins at the switch plate. The rear opening accepts a slim molded Type-C boot.
    """
    # Mirror just this symmetric shell and relief, never the controller footprint.
    lo, hi = 0.65, 37.43
    a, b = -3.5, 40.08
    c = level_box(hi - lo, b - a, 0, 6.15, (hi + lo) / 2, f.H - (a + b) / 2)
    c = bd.fillet(c.edges().filter_by(bd.Axis.Z), 2.65)
    c = bd.fillet([e for e in c.edges() if e.bounding_box().min.Z > 6.14], 1.70)
    pocket = level_box(19.05, 35.4, -1, 4.40, 23.8, f.H - 16.85)
    c -= bd.fillet(pocket.edges().filter_by(bd.Axis.Z), 0.68)
    mouth = level_box(13.6, 7.2, -4, 4.40, 23.8, f.H + 2)
    c -= bd.fillet([e for e in mouth.edges().filter_by(bd.Axis.Y) if e.center().Z > 4], 0.55)
    for x in f.BOLT_X:
        for y in f.BOLT_Y:
            # 1.60 pilot, blind. Tap to at least 3.4 full mm in solid stock.
            c -= tube(x, f.H - y, 0.80, -1, 4.55)
    if m["side"] == "L":
        c = c.mirror(bd.Plane.YZ).moved(bd.Pos(f.W, 0, 0))
    return label(check(c, "USB cover"), "Snap " + m["side"] + " concealed controller", "#285247")
