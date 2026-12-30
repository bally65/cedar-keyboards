"""Arc review assembly. The curved decks and the dished cap use their printable solids."""

from math import sin, cos, radians
from cadgen import step, build123d as bd
from geometry import params, hand_shape
from grove42_assembly import slab, finish
from arc_design import mx_envelope, pose
from arc_layout import locations, BOTTOM
from arc_cap120 import arc_cap120
from grove42l_arc import grove42l_arc
from grove42r_arc import grove42r_arc
from grove42l_tray import grove42l_tray
from grove42r_tray import grove42r_tray
from grove42l_rise05 import grove42l_rise05
from grove42r_rise05 import grove42r_rise05


@step(out="../Arc/Review/grove42_arc_view.step")
def grove42_arc_view():
    halves = []
    key = arc_cap120()
    housing = mx_envelope()
    for side, sign, tray, support, deck in [
        ("L", 1, grove42l_tray, grove42l_rise05, grove42l_arc),
        ("R", -1, grove42r_tray, grove42r_rise05, grove42r_arc),
    ]:
        c = params("Grove42" + side)
        w, h = c["width_mm"], c["height_mm"]
        rise = 8 + (w * sin(radians(5)) if side == "R" else 0)
        world = (
            bd.Pos(-sign * 126, 0, 0)
            * bd.Rot(Z=-10 * sign)
            * bd.Pos(-w * cos(radians(5)) / 2, -h / 2, 0)
        )
        seat = bd.Pos(0, 0, rise) * bd.Rot(Y=-sign * 5)
        pcb = bd.extrude(hand_shape(c), amount=1.6)
        parts = [
            tray(),
            finish(pcb.moved(bd.Pos(0, 0, 9)), "PCB envelope", "#274A44"),
            deck().moved(bd.Pos(0, 0, BOTTOM)),
        ]
        if side == "R":
            parts += [
                finish(
                    slab((17.78, 33.02, 1.4), 0.5).moved(bd.Pos(28, h - 17.14, 13.25)),
                    "KB2040 envelope",
                    "#1A2230",
                ),
                finish(
                    slab((9, 7.6, 3.1), 0.45).moved(bd.Pos(28, h - 3.28, 14.65)),
                    "USB C envelope",
                    "#BCC2B9",
                ),
            ]
        parts.append(
            finish(
                slab((4, 26, 13), 0.55).moved(bd.Pos(c["link_x"], h - 17.43, 10.6)),
                "J1 envelope",
                "#182D29",
            )
        )
        for k in locations(c):
            i = k["sw"]
            location = pose(k)
            color = (
                "#FF9150"
                if i in [13, 38, 41]
                else "#243833"
                if i in [39, 40]
                else "#F2ECD8"
                if len(k["code"]) == 1
                else "#B4CBBE"
            )
            parts.append(finish(housing.moved(location), f"SW{i} MX envelope", "#1D2B2D"))
            parts.append(finish(key.moved(location * bd.Pos(0, 0, 5.7)), f"SW{i} {k['code']}", color))
        top = bd.Compound(children=parts, label="Keywell " + side).moved(seat)
        halves.append(bd.Compound(children=[support(), top], label="Grove42 Arc " + side).moved(world))
    return bd.Compound(children=halves, label="Grove42 Arc | 5 deg | review only")


if __name__ == "__main__":
    grove42_arc_view()
