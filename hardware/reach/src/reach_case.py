"""Stationary hardware. Each hand is made as a matched unit. Never mirror a switch."""

from cadgen import build123d as bd
import math, sys
import reach_board as r
import reach_fit as rf
from reach_screen import block, orient, slot, ROOT
from snap_frame import check, tube, label
from arc_design import level_box

sys.path.insert(0, str(ROOT / "hardware/slide/src"))

W = 184.0
TOP = 4
PAD_Z = 22.8
WALL = 23.0
SCREEN = rf.SCREEN_Z
PIVOT_Y = 0
TILTS = (0, 5, 10, 15, 20)
RADIUS = 48
Z0 = 8.4
DARK = "#204962"
GREEN = "#448080"


def side_shape(obj, hand):
    return obj if hand == "R" else obj.mirror(bd.Plane.YZ).moved(bd.Pos(W, 0, 0))


def backplane(h):
    b = r.board("ReachHub" + h)
    v = r.perimeter(b["config"]["id"])
    outline = bd.Wire.make_polygon(
        [(x, 60 - y, 0) for x, y in list(v.exterior.coords)[:-1]], close=True
    )
    part = bd.Solid.extrude(bd.Face(outline), (0, 0, 1.6))
    bits = [
        tube(a["x"], 60 - a["y"], a["drill"] / 2, -1, 2.6)
        for p in b["parts"]
        for a in p["pads"]
        if "drill" in a
    ]
    bits.extend(tube(q["x"], 60 - q["y"], q["drill"] / 2, -1, 2.6) for q in b["vias"])
    return label(
        check(part.cut(*bits), "PCB carrier"), "Reach Hub " + h + " drilled reference", "#237460"
    )


def guide_shape():
    body = block(0.20, 37.57, 0.0, 45.20, 0, SCREEN - 7, 2.15)
    nose = block(0.2, 37.57, 42, 107.1, 0, SCREEN - 7, 3.35)
    nose = bd.fillet(
        [e for e in nose.edges() if e.bounding_box().min.Z > SCREEN - 7.01 and e.center().Y < -80], 1.6
    )
    body = body.fuse(nose)
    # Clear the two separate J7 risers and the exposed bus span. Leave
    # insulating lands at the two lower mounting pads.
    body -= block(7, 39, 47.55, 106.3, -1, 10.55, 1)
    body -= block(31.4, 40, 72.6, 100.1, -1, 10.55, 0.6)
    for b in (62, 102.5):
        body -= tube(4, -b, 0.8, -1, 5.70)
    body -= block(13.50, 33.85, -4, 34.76, -2, 19, 0.86)
    body -= slot().moved(bd.Pos(0, 0, SCREEN - 7))
    for x in r.fbolts():
        for y in [3.75, 36.70]:
            body -= tube(x, -y, 1.19, -1, 18)
    return label(check(body, "pod cradle"), "Control plinth", DARK)


def podium(side):
    return orient(guide_shape(), side)


def front_shape(inset=0):
    return bd.RectangleRounded(194 - 2 * inset, 210 - 2 * inset, 12 - inset).moved(
        bd.Pos(W / 2, -40, 0)
    )


def long_slot(dx, dy, travel, w, angle=0, z=-1, h=6):
    return bd.extrude(bd.SlotCenterToCenter(travel, w, rotation=angle), amount=h).moved(
        bd.Pos(dx, dy, z)
    )


def tray(hand):
    floor = bd.extrude(front_shape(), amount=TOP)
    # Full-length rails stay clear of the arms of the T-shaped electronics.
    for sy in [-1, 1]:
        floor -= long_slot(110, sy * rf.CLAMP, 124, 3.6)
        floor -= long_slot(63 + sy * rf.CLAMP, -69, 8, 3.6, 90)
    b = r.hub("R")
    for p in b["parts"]:
        if p["kind"] != "Mount":
            continue
        x, y = p["center"]
        y = 60 - y
        floor += tube(x, y, 2.38, 3.7, 5.40)
        floor -= tube(x, y, 1.22, -1, 7)
    # Roll the rim of the outer shell. Leave the connector and mounting faces open.
    wall = bd.extrude(front_shape() - front_shape(3.1), amount=WALL - 3.7).moved(bd.Pos(0, 0, 3.7))
    wall = bd.fillet([e for e in wall.edges() if e.bounding_box().min.Z > WALL - 0.01], 1.15)
    wall -= level_box(54, 61, 20.30, 25, 18, 45.03)
    wall -= block(16.60, 31.0, -66, -60, 16.42, 25, 0.75)
    wall -= block(-0.45, 6.2, -60.45, -53.9, 3.2, 20.45, 1.15)
    pad = block(45, 181, 83.7, 144, 3.7, PAD_Z, 8)
    pad = bd.fillet([e for e in pad.edges() if e.bounding_box().min.Z > PAD_Z - 0.01], 2.5)
    # Open underside pockets keep the bolt grip stack the same as Slide.
    for x in (93, 137):
        pad -= long_slot(x, -101, 20, 3.50, 90, 2, 23)
        pad -= long_slot(x, -101, 20, 8.15, 90, 1, 15.5)
        floor -= long_slot(x, -101, 20, 8.15, 90, -1, 6)
    for x in [60, 78.5, 115, 151.5, 169.5]:
        w = 16 if x != 115 else 25
        relief = block(x - w / 2, x + w / 2, 89.6, 136, -1, 19, 3)
        pad -= relief
        floor -= relief
    stop = wall.fuse(pad)
    out = floor.fuse(stop)
    return label(check(side_shape(out, hand), "fixed bed"), "Reach tray " + hand, DARK)


def pad_at(hand, reach=10, offset=0):
    # The same 44 mm two-post saddle as Slide, now parallel to the front edge.
    return bd.Pos(r.hand_x(hand, 115 + offset), -91 - reach, PAD_Z)


def shoe(h, tent):
    sign = 1 if h == "L" else -1
    theta = math.radians(tent)
    start = bd.Pos(0, 0, Z0 + (W * math.sin(theta) if sign < 0 else 0)) * bd.Rot(Y=-sign * tent)

    def slab(expand, z0, z1):
        return bd.extrude(front_shape(-expand), amount=z1 - z0).moved(start * bd.Pos(0, 0, z0))

    s = slab(3.4, -95, 3.8) & level_box(490, 510, 0, 125, 92, -40)
    web = level_box(500, 36.2, -1, 3.60, 92, -5.25)
    s = s.cut(slab(-3.25, -98, 26).cut(web), slab(0.60, 0, 30))
    xp = W * 0.5 * math.cos(theta)
    arc = bd.CenterArc((xp, 0), RADIUS, 176 if h == "L" else -20, 24)
    s -= bd.extrude(bd.SlotArc(arc, height=5.65), amount=8).moved(bd.Pos(0, 0, -1))
    s -= tube(xp, 0, 2.825, -1, 8)
    return label(check(s, "Reach shoe"), "Reach " + h + f" {tent} deg seat", GREEN)


def shoe_plate(h, center, yaw, tent):
    sign = 1 if h == "L" else -1
    return (
        bd.Pos(-sign * center, 0, 3)
        * bd.Rot(Z=-sign * yaw)
        * bd.Pos(-W / 2 * math.cos(math.radians(tent)), 0, 0)
    )


def on_shoe(h, tent):
    s = 1 if h == "L" else -1
    return bd.Pos(0, 0, Z0 + (W * math.sin(math.radians(tent)) if s < 0 else 0)) * bd.Rot(Y=-s * tent)


def fascia(hand):
    # A continuous narrow border remains around the slots and the exposed end of the hub.
    # The thumb window is deliberately open at the palm side.
    base = bd.extrude(front_shape(0.20), amount=1.8)
    base -= level_box(260, 180, -2, 4, 95, -171.7)
    base -= level_box(143.7, 91.3, -2, 4, 109.85, 0)
    base -= level_box(91.20, 39, -2, 4, 63, -74.10)
    base -= level_box(54.15, 70, -2, 4, 11.0, 50.3)
    base = bd.fillet([e for e in base.edges() if e.bounding_box().min.Z > 1.79], 0.47)
    return label(check(side_shape(base, hand), "fascia"), "Reach " + hand + " removable rim", "#164362")
