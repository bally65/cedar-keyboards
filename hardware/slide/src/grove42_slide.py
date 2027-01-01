"""Adjustable mounting assembly with the Snap decks and actual concave keys.
FPC, interior circuitry, thin films, plug leads and screw threads omitted here.
For the fully populated boards see the separate grove42_snap.step assembly.
"""

from cadgen import step, build123d as bd
from slide_design import orient, placement, pad_at, turn, label, tube, mirror, ARC_R, SEAT, TOWERS
from slide_base import slide_base
from slide_anchor import slide_anchor
from slide_l_tray import slide_l_tray
from slide_r_tray import slide_r_tray
from slide_l_foot10 import slide_l_foot10
from slide_r_foot05 import slide_r_foot05
from slide_saddle import slide_saddle
from snap_l_lid import snap_l_lid
from snap_r_lid import snap_r_lid
from snap_l_deck import snap_l_deck
from snap_r_deck import snap_r_deck
from snap_l_bed import snap_l_bed
from snap_r_bed import snap_r_bed
from snap_l_grid import snap_l_grid
from snap_r_grid import snap_r_grid
from snap_board import design
from snap_frame import DECK_Z
from arc_cap120 import arc_cap120
from arc_design import axial, mx_envelope, level_box

DEFAULT = {"L": [143, 12, 10, 24, -6], "R": [135, 9, 5, 20, 0]}
STEEL = "#AFBFC5"


def closure(x, y):
    body = tube(x, y, 2.50, 0, 7.6)
    ring = tube(x, y, 5.0, 6.6, 7.6) - tube(x, y, 2.65, 6.4, 8)
    head = tube(x, y, 4.80, 7.6, 10.35)
    head = bd.fillet([e for e in head.edges() if e.center().Z > 10.34], 1.4)
    head -= bd.extrude(bd.RegularPolygon(1.5, 6, major_radius=False), amount=3).moved(bd.Pos(x, y, 8.8))
    return label(body.fuse(ring, head), "M5 clamp and washer above nut bar", STEEL)


def pad_locks(hand, t):
    for u in TOWERS:
        screw = (
            tube(0, 0, 1.5, 3.6, SEAT)
            .fuse(tube(0, 0, 2.9, 1.75, 3.6), tube(0, 0, 3.45, 3.6, 4.2))
            .moved(turn(u, t, 0))
        )
        yield label(screw if hand == "L" else mirror(screw), "M3 underside palm lock", STEEL)


@step(out="../CAD/STEP/grove42_slide.step")
def grove42_slide():
    pair = [slide_base()]
    for y in (-170, -24, 24, 90):
        pair.append(label(level_box(570, 12, -7, 0, 0, y), "Anti-slip runner", "#30363B"))
    cap = arc_cap120()
    switch = mx_envelope()
    for h, side, base, tray, deck, lid, bed, grid in [
        ("L", -1, slide_l_foot10, slide_l_tray, snap_l_deck, snap_l_lid, snap_l_bed, snap_l_grid),
        ("R", 1, slide_r_foot05, slide_r_tray, snap_r_deck, snap_r_lid, snap_r_bed, snap_r_grid),
    ]:
        c, yaw, tilt, t, u = DEFAULT[h]
        rot = orient(h, c, yaw, tilt)
        on = rot * placement(h, tilt)
        group = [
            tray(),
            pad_at(slide_saddle(), h, t, u),
            *pad_locks(h, t),
            deck().moved(bd.Pos(0, 0, DECK_Z)),
            lid().moved(bd.Pos(0, 0, 20.6)),
            bed().moved(bd.Pos(0, 0, 9)),
            grid().moved(bd.Pos(0, 0, 3)),
        ]
        for k in design(h)["keys"]:
            name = "SW" + str(k["sw"])
            color = (
                "#F1A25F"
                if k["sw"] in (38, 41)
                else "#81BAAB"
                if k["r"] == 3
                else "#DDEACF"
                if k["r"] == 1
                else "#FFF1CF"
            )
            group.append(label(axial(k, cap, 5.7), name + " dish", color))
            group.append(label(axial(k, switch), name + " actuator", "#203C34"))
        pair.append(bd.Compound(label="Slide keys " + h, children=group).moved(on))
        pair.append(base().moved(rot))
        pair.append(slide_anchor().moved(bd.Pos(side * (c + ARC_R / 2), 0, -5.5)))
        for x in [c, c + ARC_R]:
            pair.append(closure(side * x, 0))
    return bd.Compound(label="Grove42 Slide on two independent locks", children=pair)


if __name__ == "__main__":
    grove42_slide()
