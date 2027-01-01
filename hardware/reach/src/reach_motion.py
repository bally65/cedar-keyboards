"""Sliding and locking Reach3 cassette. All coordinates relative to home-key flex neutral plane."""

from cadgen import build123d as bd
import math
import reach_fit as rf
from snap_frame import tube, check, label
from arc_design import level_box
from reach_board import (
    FOIL_X,
    ROOT_Y,
    LINK,
    strip,
    islands,
    key_y,
    perimeter,
    STRIP,
)
from shapely import box as clip


def at_key(deg, sg):
    y, z, tilt = rf.frame(deg, sg)
    return bd.Pos(0, y, z) * bd.Rot(X=math.degrees(tilt))


def at_module(h, j, v):
    x, y, rz = rf.location(h, j, v)
    return bd.Pos(x, y, rf.NEUTRAL) * bd.Rot(Z=rz)


def pin(x, y, z, d, w):
    return bd.Cylinder(d / 2, w, rotation=(0, 90, 0)).moved(bd.Pos(x, y, z))


def pocket(x, y, z):
    return bd.Pos(x, y, z)


def plate():
    top = level_box(19.20, 20.8, 5.04, rf.SEAT)
    top = bd.fillet(top.edges().filter_by(bd.Axis.Z), 1.15)
    top = bd.fillet([e for e in top.edges() if e.bounding_box().min.Z > rf.SEAT - 0.001], 0.42)
    top -= level_box(14, 14, 4, 8)
    # Bond to the sled only at four keys beyond the outline of the backed island.
    for s in (-1, 1):
        for t in (-1, 1):
            tab = level_box(3.65, 1.46, 1.66, 5.24, s * 6.98, t * 9.56)
            tab = bd.fillet(tab.edges().filter_by(bd.Axis.Z), 0.25)
            shoulder = level_box(0.94, 3.6, 1.66, 5.24, 7.67 * s, t * 4.6)
            top = top.fuse(tab, shoulder)
    return label(
        check(top, "retention plate").moved(bd.Pos(0, 0, -1.66)), "Reach | MX clip plate", "#205073"
    )


def shelf(main):
    body = level_box(19.2, 20.8, -4.35, -2.60)
    body = bd.fillet(body.edges().filter_by(bd.Axis.Z), 1.15)
    for s in (-1, 1):
        for t in (-1, 1):
            tab = level_box(3.65, 1.46, -2.9, 1.66, s * 6.98, t * 9.56)
            tab = bd.fillet(tab.edges().filter_by(bd.Axis.Z), 0.25)
            x, y, w, d = (s * 6.52, 7.36, 2.1, 1.10) if t == 1 else (s * 8.01, -4.6, 0.94, 3.2)
            body = body.fuse(tab, level_box(w, d, -2.95, -0.06, x, y))
    # A fitting film takes the remaining 0.15 mm at the insulating bridge only.
    body = body.fuse(level_box(3.15, 2.69, -2.8, -2.11, -0.635, 4.605))
    if main:
        body -= level_box(8.35, 4.95, -5, -1, 3.15, -5.55)
    return body


def wing():
    body = shelf(False)
    boss = level_box(8.96, 15.6, -17.85, -4.02)
    boss = bd.fillet([e for e in boss.edges().filter_by(bd.Axis.X) if e.center().Z < -17.8], 1.6)
    for q in rf.GUIDES:
        boss -= pin(0, q, rf.PIN_Z, 2.18, 12)
    body = body.fuse(boss)
    return label(
        check(body, "swinging seat").moved(bd.Pos(0, 0, 17.85)),
        "Reach | symmetric end saddle",
        "#466F78",
    )


def arc_slot(x, d, span, sign, v):
    # Slotted cheek in YZ. End circles on exact end positions. Check the swept shaft separately.
    a, b = rf.guide(rf.LOW, sign, v), rf.guide(rf.HIGH, sign, v)
    dist = math.dist(a, b)
    yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    plane = bd.Plane(
        origin=(x - span / 2, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2), x_dir=(0, 1, 0), z_dir=(1, 0, 0)
    )
    section = bd.SlotCenterToCenter(dist, d, rotation=yaw).moved(plane.location)
    return bd.extrude(section, amount=span)


def rail():
    q = shelf(True)
    for sign in [-1, 1]:
        # Bottom tie, slot and two parallel faces retain the square M3 nut.
        bar = level_box(19.20, 21.4, -24, -21, 0, sign * 29.15)
        bar = bd.fillet(bar.edges().filter_by(bd.Axis.Z), 0.80)
        slot = bd.SlotCenterToCenter(10, 3.60, rotation=90)
        bar -= bd.extrude(slot, amount=6).moved(bd.Pos(0, sign * rf.CLAMP, -25))
        for sx in [-1, 1]:
            wall = level_box(5.0, 21.1, -23.72, -4.90, 7.1 * sx, sign * 29.10)
            wall = wall.fuse(level_box(1.97, 20.6, -21.20, -19.05, 3.89 * sx, sign * 29.10))
            # Overhead bridge leaves room for the plug rising from the hub.
            arm = level_box(5.0, 13.0, -6.40, -4.90, sx * 7.1, sign * 15.30)
            foot = level_box(5.0, 1.50, -6.30, -3.65, sx * 7.1, sign * 9.56)
            bar = bar.fuse(wall, arm, foot)
        for y in rf.GUIDES:
            bar -= arc_slot(0, 2.60, 24, sign, y)
            for sx in (-1, 1):
                bar -= arc_slot(sx * 8.25, 5.7, 3.40, sign, y)
        shield = level_box(17.75, 1.08, -21.40, -5.32, 0, sign * 39.23)
        shield = bd.fillet(
            [e for e in shield.edges().filter_by(bd.Axis.X) if e.center().Z > -5.4], 0.32
        )
        bar = bar.fuse(shield)
        q = q.fuse(bar)
    return label(check(q, "carriage").moved(bd.Pos(0, 0, 24)), "Reach | adjustable rail", "#316579")


def skin(face, holes, z, thick):
    points = [(x - FOIL_X, y, 0) for x, y in face.exterior.coords[:-1]]
    profile = bd.Face(bd.Wire.make_polygon(points, close=True))
    part = bd.Solid.extrude(profile, (0, 0, thick)).moved(bd.Pos(0, 0, z))
    tools = [tube(x - FOIL_X, y, r / 2, z - 1, z + thick + 1) for x, y, r in holes]
    return part.cut(*tools) if tools else part


def swept_strip(deg, sign):
    t = math.radians(deg)
    r = LINK / t

    def sample(beta, z):
        return (-4, sign * (ROOT_Y + (r - z) * math.sin(beta)), r - (r - z) * math.cos(beta))

    def edge(z):
        return bd.Edge.make_three_point_arc(sample(0, z), sample(t * 0.5, z), sample(t, z))

    seq = [
        edge(-0.06),
        bd.Edge.make_line(sample(t, -0.06), sample(t, 0.06)),
        edge(0.06).reversed(),
        bd.Edge.make_line(sample(0, 0.06), sample(0, -0.06)),
    ]
    return bd.Solid.extrude(bd.Face(bd.Wire(seq)), (8, 0, 0))


def flat_panels():
    from shapely.affinity import scale, translate

    raw = strip()
    body = perimeter(STRIP)
    holes = [
        (p["x"], p["y"], p["drill"]) for part in raw["parts"] for p in part["pads"] if "drill" in p
    ]
    vias = [(v["x"], v["y"], v["drill"]) for v in raw["vias"]]
    cells = []
    for j in range(3):
        yc = key_y(j)

        def local(poly):
            return scale(translate(poly, yoff=-yc), 1, -1, origin=(0, 0))

        def select(pts):
            return [(x, yc - y, d) for x, y, d in pts if abs(yc - y) < 9]

        shape = body.intersection(clip(-1, yc - ROOT_Y, 22, yc + ROOT_Y))
        film = skin(local(shape), select(holes + vias), -0.06, 0.12)
        back = skin(local(islands()[j]), select(holes), 0.06, 1.48)
        cells.append((film, back))
    return cells


def formed(t0, t1, panels=None):
    panels = panels if panels is not None else flat_panels()
    pi = []
    plates = []
    for i, (sheet, back) in enumerate(panels):
        tilt = at_key(t0 if i == 0 else t1, 1 - i)
        pi.append(sheet.moved(tilt))
        plates.append(label(back.moved(tilt), "Stiffener " + str(i + 1), "#32735D"))
    q = pi[1].fuse(*[swept_strip(a, s) for a, s in [(t0, 1), (t1, -1)]], pi[0], pi[2])
    core = label(check(q, "continuous PI"), "Bendable core", "#F0AE3D")
    return bd.Compound(label="Reach3 formed", children=[core, *plates])
