"""Inspectable three-switch module, with the actual laminate profile and locking gauges."""

from cadgen import step, build123d as bd
from reach_motion import at_key, pin
from reach_rail import reach_rail
from reach_flex import reach_flex
from reach_wing import reach_wing
from reach_plate import reach_plate
from reach_board import JX, JY
import reach_fit as f
from snap_frame import housing, pad_shape, solder_tab, label
from arc_design import mx_envelope, level_box
from arc_cap120 import arc_cap120


def bolt(y, z):
    metal = "#D7AA62"
    p = pin(0.95, y, z, 2.0, 16)
    p = p.fuse(pin(-7.91, y, z, 3.80, 1.72), pin(-6.80, y, z, 4.55, 0.50), pin(7.66, y, z, 4.60, 2.22))
    return label(p, "M2 cross-lock gauge", metal)


def entry():
    return label(level_box(7.2, 3.4, -6.36, -0.06, JX, -JY), "SH5 front clearance", "#D6C9AD")


@step(out="../CAD/STEP/reach_unit.step")
def reach_unit():
    group = [reach_rail().moved(bd.Pos(0, 0, -24)), reach_flex(), entry()]
    top = reach_plate()
    mover = reach_wing()
    cap = arc_cap120()
    sw = mx_envelope()
    sock = housing()
    film = pad_shape()
    diode = level_box(4.12, 1.95, -1.52, -0.06, -4.55, -4.50)
    contacts = [solder_tab(sign) for sign in [-1, 1]]
    for i, (angle, sign) in enumerate([(14, 1), (0, 0), (12, -1)]):
        here = at_key(angle, sign)
        mount = bd.Pos(0, 0, f.SEAT)
        parts = [
            top.moved(bd.Pos(0, 0, 1.66)),
            label(
                cap.moved(bd.Pos(0, 0, f.SEAT + 5.70)),
                "Dished cap " + str(i + 1),
                "#FFEFCC" if sign else "#99D6BE",
            ),
            label(sw.moved(mount), "MX fit volume", "#233445"),
            label(sock.moved(mount), "Kailh body reference", "#453633"),
            label(film.moved(mount), "Post film", "#DE9747"),
            label(diode.moved(bd.Pos(0, 0, 0)), "Diode check envelope", "#182531"),
        ]
        parts.extend(label(c.moved(mount), "Contact tab", "#B9C5C2") for c in contacts)
        if sign:
            parts.append(mover.moved(bd.Pos(0, 0, -17.85)))
            group.extend(bolt(*f.guide(angle, sign, p)) for p in f.GUIDES)
        group.append(bd.Compound(label="Seat " + str(i + 1), children=parts).moved(here))
    return bd.Compound(label="Reach3 with two adjustable ends", children=group)


if __name__ == "__main__":
    reach_unit()
