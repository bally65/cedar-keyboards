"""Grove42 spatial review. Display-only key and electronics envelopes. Units are mm."""

from math import cos, sin, radians
from cadgen import build123d as bd, step
from geometry import params, hand_shape
from grove42l_plate import grove42l_plate
from grove42r_plate import grove42r_plate
from grove42l_tray import grove42l_tray
from grove42r_tray import grove42r_tray
from grove42l_rise05 import grove42l_rise05
from grove42r_rise05 import grove42r_rise05


def slab(dims, r):
    with bd.BuildPart() as model:
        bd.Box(*dims, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        bd.fillet(model.edges().filter_by(bd.Axis.Z), r)
    return model.part


def finish(s, label, color):
    s.label = label
    s.color = bd.Color(color)
    return s


@step(out="../Review/grove42_assembly.step")
def grove42_assembly():
    halves = []
    key = slab((17.9, 17.9, 6.4), 1.7)
    housing = slab((13.7, 13.7, 9.7), 0.32)
    header = slab((4, 26, 13), 0.55)
    for side, sign, get_plate, get_tray, get_cradle in [
        ("L", 1, grove42l_plate, grove42l_tray, grove42l_rise05),
        ("R", -1, grove42r_plate, grove42r_tray, grove42r_rise05),
    ]:
        c = params("Grove42" + side)
        w, h = c["width_mm"], c["height_mm"]
        alpha = 5
        rise = 8 + (w * sin(radians(alpha)) if side == "R" else 0)
        to_desk = (
            bd.Pos(-sign * 115, 0, 0)
            * bd.Rot(Z=-10 * sign)
            * bd.Pos(-w * cos(radians(alpha)) / 2, -h / 2, 0)
        )
        pose = bd.Pos(0, 0, rise) * bd.Rot(Y=-sign * alpha)
        parts = []
        board = bd.extrude(hand_shape(c), amount=1.6)
        board = finish(board, "Carrier envelope " + side, "#1F433D")
        plate = get_plate().moved(bd.Pos(0, 0, 14.1))
        plate.color = bd.Color("#507869")
        plate.label = "Switch plate " + side
        parts.extend([get_tray(), board.moved(bd.Pos(0, 0, 9)), plate])
        if side == "R":
            cpu = slab((17.78, 33.02, 1.4), 0.5)
            parts.append(finish(cpu.moved(bd.Pos(28, h - 17.14, 13.25)), "KB2040 envelope", "#1C2E30"))
            usb = slab((9, 7.6, 3.1), 0.45)
            parts.append(finish(usb.moved(bd.Pos(28, h - 3.28, 14.65)), "USB-C envelope", "#ACB6BA"))
        parts.append(
            finish(header.moved(bd.Pos(c["link_x"], h - 17.43, 10.6)), "Link J1 " + side, "#243D38")
        )
        for k in c["ergokeys"]:
            number = k["index"] + 1
            xy = bd.Pos(k["x"], h - k["y"], 0) * bd.Rot(Z=-k["angle"])
            shell = housing.moved(xy * bd.Pos(0, 0, 10.6))
            cap = key.moved(xy * bd.Pos(0, 0, 20.3))
            color = (
                "#F99254"
                if number in (13, 38, 41)
                else "#164C42"
                if number in (39, 40)
                else "#F5EAD5"
                if len(k["code"]) == 1
                else "#B6CFBD"
            )
            parts.append(finish(shell, f"SW{number} housing envelope", "#20352F"))
            parts.append(finish(cap, f"SW{number} {k['code']}", color))
        board_group = bd.Compound(children=parts, label=f"Keyboard {side}").moved(pose)
        halves.append(
            bd.Compound(children=[get_cradle(), board_group], label="Grove42 " + side).moved(to_desk)
        )
    return bd.Compound(label="Grove42 | Preview only | 5 deg", children=halves)


if __name__ == "__main__":
    grove42_assembly()
