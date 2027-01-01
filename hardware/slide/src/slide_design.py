"""Grove42 Slide. Static finger circuit on a movable palm tray and a locking rail.
All dimensions in mm. CAD +Y toward screen. u along the palm, t toward the typist.
"""

import math, sys
from pathlib import Path
from cadgen import build123d as bd

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
for name in ["hardware/snap/src", "hardware/mechanical/src", "hardware/electrical", "tools"]:
    sys.path.insert(0, str(ROOT / name))
import palm
from geometry import hand_tray, hand_outer, params
from arc_design import level_box
from snap_frame import check, tube, label

TILTS = (0, 5, 10, 15, 20)
C_MIN, C_MAX = 94, 188
A_MIN, A_MAX = -4, 20
T_MIN, T_MAX = 11, 33
U = 60
OFFSETS = (-6, 0, 6)
TOWERS = (38, 82)
SPAN = 620
DEPTH = 300
PIVOT = 65
ARC_R = 48
FLOOR = 3.6
H = 8.4
SHEET = 3
SEAT = 10.50
PAD_BASE = 17.60
WEB = (38, 80)
COLOR = "#22455D"


def turn(u, t, z):
    return bd.Pos(*palm.point({"half": "L", "width_mm": 158}, u, t, z)) * bd.Rot(
        Z=math.degrees(math.atan2(palm.DY, palm.DX))
    )


def mirror(obj):
    return obj.mirror(bd.Plane.YZ).moved(bd.Pos(158, 0, 0))


def outline():
    panel = bd.RectangleRounded(SPAN, DEPTH, 15).moved(bd.Pos(0, -40))
    for sign in (-1, 1):
        slot = bd.SlotCenterToCenter(152, 5.65).moved(bd.Pos(sign * 161, 0, 0))
        panel -= slot
    return panel


def base():
    return label(
        check(bd.extrude(outline(), amount=SHEET), "slotted plate"),
        "Lateral rail plate 3 mm",
        "#52656E",
    )


def anchor():
    s = bd.extrude(bd.RectangleRounded(72, 19, 3.0), amount=5.5)
    for dx in [-ARC_R * 0.5, ARC_R * 0.5]:
        s -= tube(dx, 0, 2.1, -1, 7)
    return label(check(s, "clamp"), "Clamp bar M5 pilots 48 mm apart", "#8C999F")


def support_tray(side):
    tray = hand_tray(params("Grove42" + side))
    for x in TOWERS:
        pocket = bd.extrude(bd.RectangleRounded(34.6, 33.4, 2.00), amount=11).moved(
            bd.Pos(x, -22, SEAT)
        )
        bore = bd.extrude(bd.SlotCenterToCenter(T_MAX - T_MIN, 3.50, rotation=90), amount=14).moved(
            bd.Pos(x, -22, -1)
        )
        counter = bd.extrude(bd.SlotCenterToCenter(T_MAX - T_MIN, 8.15, rotation=90), amount=5.2).moved(
            bd.Pos(x, -22, -1)
        )
        for raw in [pocket, bore, counter]:
            cut = raw.moved(turn(0, 0, 0))
            tray -= mirror(cut) if side == "R" else cut
    return label(check(tray, "travel slots"), "Slide " + side + " palm tray", COLOR)


def saddle():
    # The top is one uninterrupted, rounded concave surface.
    s = level_box(84, 36, PAD_BASE, 26.0, 0, -10)
    s = bd.fillet(s.edges().filter_by(bd.Axis.Z), 10)
    cutter = bd.Cylinder(68, 108, rotation=(0, 90, 0)).moved(bd.Pos(0, -10, 21.65 + 68))
    s -= cutter
    s = bd.fillet([e for e in s.edges() if e.bounding_box().min.Z > 21.4], 2.0)
    s = bd.fillet([e for e in s.edges() if e.bounding_box().max.Z < PAD_BASE + 0.001], 1.0)
    for dx in [-22, 22]:
        foot = bd.extrude(bd.RectangleRounded(20, 9, 1.55), amount=7.7).moved(bd.Pos(dx, 0, SEAT))
        s = s.fuse(foot)
        for j in OFFSETS:
            s -= tube(dx + j, 0, 1.25, SEAT - 1, SEAT + 6.55)
    return label(
        check(s, "adjustable palm pad").moved(bd.Pos(0, 0, -SEAT)), "Slide palm saddle R68", "#CF7950"
    )


def pad_at(s, side, t, offset):
    left = s.moved(turn(U + offset, t, SEAT))
    return left if side == "L" else mirror(left)


def piv_x(tent):
    return 79 * math.cos(math.radians(tent))


def placement(side, tent):
    sign = 1 if side == "L" else -1
    return bd.Pos(0, 0, H + (158 * math.sin(math.radians(tent)) if sign < 0 else 0)) * bd.Rot(
        Y=-sign * tent
    )


def foot(side, tent):
    """Locating rim, two locking points and fixed transverse tilt."""
    assert tent in TILTS
    data = params("Grove42" + side)
    transform = placement(side, tent)

    def slab(offset, z0, z1):
        s = bd.extrude(hand_outer(data, offset), amount=z1 - z0).moved(bd.Pos(0, 0, z0))
        return s.moved(transform)

    raw = slab(3.3, -100, 3.8)
    solid = raw & level_box(420, 400, 0, 120, 79, 34)
    hollow = slab(-3.30, -101, 12)
    web = level_box(420, WEB[1] - WEB[0], -1, FLOOR, 79, sum(WEB) / 2)
    body = solid.cut(hollow.cut(web), slab(0.60, 0, 20))
    crest = [e for e in body.edges() if e.center().Y > 124 and e.length > 42 and e.center().Z > H + 1.0]
    upper = sorted(crest, key=lambda e: e.center().Z, reverse=True)[:2]
    if len(upper) == 2:
        body = bd.fillet(upper, 0.85)
    pivot = piv_x(tent)
    arc = bd.CenterArc((pivot, PIVOT), ARC_R, 180 + A_MIN if side == "L" else -A_MAX, A_MAX - A_MIN)
    body -= bd.extrude(bd.SlotArc(arc, height=5.65), amount=9).moved(bd.Pos(0, 0, -2))
    body -= tube(pivot, PIVOT, 2.825, -1, 10)
    return label(check(body, "indexed support"), f"Slide {side} {tent} degree shoe", "#49716D")


def orient(side, c, yaw, tent):
    sign = 1 if side == "L" else -1
    return bd.Pos(-sign * c, 0, SHEET) * bd.Rot(Z=-sign * yaw) * bd.Pos(-piv_x(tent), -PIVOT, 0)


def names():
    return ["slide_anchor", "slide_saddle", "slide_l_tray", "slide_r_tray"] + [
        f"slide_{h}_foot{t:02d}" for t in TILTS for h in "lr"
    ]
