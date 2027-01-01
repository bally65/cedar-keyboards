"""Removable illuminated cover for Grove42. Millimetres in local right-hand coordinates:
+X toward keys, -Y toward operator, +Z out of the deck. Only the shell mirrors.
"""

from pathlib import Path
import sys, math

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
for name in (
    "hardware/snap/src",
    "hardware/mechanical/src",
    "hardware/electrical",
    "tools",
    "firmware/reach",
):
    sys.path.insert(0, str(ROOT / name))
from cadgen import build123d as bd
from snap_frame import tube, label, check, DECK_Z
from snap_board import f
from arc_design import level_box
from snap_l_deck import snap_l_deck
from snap_r_deck import snap_r_deck

# QT-version Eagle board coordinates. Face-up flips horizontal handedness.
XC = 20.50
FRONT = 37.90
REAR = FRONT - 31.75
YC = FRONT - 12.573 - (12.26 + 1.396) / 2
PIXEL = (21.744 / 128, 10.864 / 64)
MOUNT = [(XC + i * 12.065, FRONT - y) for i in (-1, 1) for y in (2.54, 29.21)]
X0, X1 = -4.50, 37.43
Y0, Y1 = -3.50, 44.10
FRAME = 12.90
LENS = 15.0
PCB_Z = 9.30
# Tolerance envelopes, all examples subject to incoming measurement.
ARM_Z = 0.48
END_Z = 7.78
WIRE_R = 1.25


def block(x0, x1, y0, y1, z0, z1, r=0):
    b = level_box(x1 - x0, y1 - y0, z0, z1, (x0 + x1) / 2, -(y1 + y0) / 2)
    return bd.fillet(b.edges().filter_by(bd.Axis.Z), r) if r else b


def orient(obj, side):
    return obj if side == "R" else obj.mirror(bd.Plane.YZ)


def at_deck(obj, side, width=158, height=124, z=20.60):
    return orient(obj, side).moved(bd.Pos(0 if side == "R" else width, height, z))


def slot():
    # The end plug and first 90 degree turn occupy the recessed channel.
    return block(13.1, 29.4, 32.95, 42.68, -2.10, 7.1, 1.2)


def carrier():
    c = block(X0, X1, Y0, Y1, 0, FRAME, 2.75)
    c = bd.fillet([e for e in c.edges() if e.bounding_box().max.Z < 0.001], 0.45)
    # U1 and plug clearances. None of these entry walls bear on the USB shell.
    c -= block(14.12, 33.48, -1.14, 34.68, -2, 4.4, 0.63)
    c -= block(17.0, 30.6, -5, 5.60, -3, 4.45, 0.4)
    c -= block(5.28, 35.65, 5.55, 38.50, 5.62, 14, 1.2)
    # Passage for the inward QT entry and a single factory-made four-pin lead.
    c -= block(-3.25, 8.55, 17.40, 42.40, 5.14, 14, 1.21)
    c -= block(-0.70, 28.90, 38.10, 42.51, 5.14, 14, 0.58)
    c -= block(11.50, 30.00, 31.75, 42.50, 2.0, 15, 0.83)
    c -= block(6.60, 15.20, 39.18, 42.55, 0.72, 15, 0.50)
    c -= slot()
    # Floor and isolated alignment bosses. Rear and front tabs sit on four
    # lands. Two loose pilots locate it. Moment is reacted by the bonded bezel.
    for j, (x, y) in enumerate(MOUNT):
        c = c.fuse(tube(x, -y, 2.05, 4.90, PCB_Z))
        if j in (0, 3):
            c = c.fuse(tube(x, -y, 1.0, PCB_Z - 0.05, PCB_Z + 1.20))
    for x in f.BOLT_X:
        for y in f.BOLT_Y:
            c -= tube(x, -y, 0.8, -1, 4.55)
    return label(check(c, "screen chassis"), "Display | QT carrier", "#164360")


def bezel():
    t = block(X0, X1, Y0, Y1, 0, LENS - FRAME, 2.75)
    t = bd.fillet([e for e in t.edges() if e.bounding_box().min.Z > LENS - FRAME - 0.01], 1.42)
    t -= block(XC - 11.87, XC + 11.87, YC - 6.43, YC + 6.43, -1, 3, 0.66)
    t -= block(XC - 14.70, XC + 14.70, YC - 9.83, YC + 9.83, 1.1, 4, 1.96)
    return label(check(t, "display trim"), "Display | opaque mask", "#164360")


def lens():
    return label(
        block(XC - 14.50, XC + 14.50, YC - 9.63, YC + 9.63, 0, 0.85, 1.8),
        "Display | smoked window",
        "#172832",
    )


def updated(side):
    # Leave the Rev G switch coordinates, bottom supports and through holes intact.
    p = snap_l_deck() if side == "L" else snap_r_deck()
    relief = at_deck(slot(), side, z=20.6 - DECK_Z)
    return label(check(p - relief, "QT plug relief"), "Display deck " + side, "#164360")


def module():
    # QT assembly envelope based on Rev 326. Keep-out across both receptacles.
    pcb = block(XC - 14.605, XC + 14.605, REAR, FRONT, PCB_Z, PCB_Z + 1.6, 2.54)
    pcb -= block(XC - 9.525, XC + 9.525, FRONT - 5.08, FRONT + 2, PCB_Z - 0.2, PCB_Z + 2)
    for x, y in MOUNT:
        pcb -= tube(x, -y, 1.25, 9, 12)
    parts = [label(pcb, "QT board 29.21 x 31.75 incl ears", "#265D57")]
    glass = block(XC - 13.35, XC + 13.35, FRONT - 26.933, FRONT - 7.673, PCB_Z + 1.60, PCB_Z + 3.1, 0.5)
    parts.append(label(glass, "OLED glass envelope", "#232937"))
    for sign in [-1, 1]:
        x = XC + sign * 12.065
        parts.append(
            label(
                block(x - 2.14, x + 2.14, FRONT - 19.61, FRONT - 13.41, 6.20, PCB_Z, 0.12),
                "JST SH receptacle",
                "#303D44",
            )
        )
    parts.append(
        label(block(6.3, 34.70, 11.1, 15.7, 7.5, PCB_Z), "Regulator and level shifting", "#64706C")
    )
    parts.append(label(block(11.5, 29.5, 17.7, 27.5, 7.60, PCB_Z), "Back components", "#4B574E"))
    return bd.Compound(label="Adafruit 326 QT fit envelopes", children=parts)


def wire_path(steps=24):
    # One smooth rise between two perpendicular keyed connectors, no tight fold.
    pts = []
    for j in range(steps + 1):
        a = j * math.pi / 2 / steps
        pts.append((18.8 + 5 * math.cos(a), -(35.9 + 5 * math.sin(a)), ARM_Z))
    for j in range(1, steps + 1):
        u = j / steps
        pts.append((18.8 - 14.8 * u, -40.9, ARM_Z + (END_Z - ARM_Z) * u * u * (3 - 2 * u)))
    for j in range(1, steps + 1):
        a = j * math.pi / 2 / steps
        pts.append((4 - 5.7 * math.sin(a), -(35.2 + 5.7 * math.cos(a)), END_Z))
    pts.append((-1.7, -26.39, END_Z))
    for j in range(1, steps + 1):
        a = j * math.pi / 2 / steps
        pts.append((3.3 - 5 * math.cos(a), -(26.39 - 5 * math.sin(a)), END_Z))
    return pts


def cord():
    pts = wire_path(14)
    # Piecewise path follows circular arcs and a cubic axial rise.
    wire = bd.Wire(
        [
            bd.Edge.make_three_point_arc(pts[0], pts[7], pts[14]),
            bd.Edge.make_bezier(
                pts[14], (18.8 - 14.8 / 3, -40.9, ARM_Z), (4 + 14.8 / 3, -40.9, END_Z), pts[28]
            ),
            bd.Edge.make_three_point_arc(pts[28], pts[35], pts[42]),
            bd.Edge.make_line(pts[42], pts[43]),
            bd.Edge.make_three_point_arc(pts[43], pts[50], pts[57]),
        ]
    )
    section = bd.Circle(WIRE_R).moved(
        bd.Plane(origin=pts[0], x_dir=(1, 0, 0), z_dir=(0, -1, 0)).location
    )
    return label(bd.sweep(section, path=wire), "4-core QT lead, routing gauge", "#493B47")


def connectors():
    return [
        label(block(20.84, 26.76, 33.65, 35.90, -0.80, 1.76, 0.25), "KB QT plug", "#E5E4DB"),
        label(block(3.3, 6.295, 18.425, 24.355, 6.46, 9.10, 0.12), "OLED QT plug", "#D3DDDE"),
    ]


def cpu():
    return [
        label(block(14.91, 32.69, 0.63, 33.65, -2.57, -1.13, 0.24), "KB2040 PCB", "#24323E"),
        label(block(19.30, 28.30, -0.52, 7.08, -1.13, 2.02, 0.42), "USB C receptacle", "#B7C4CC"),
        label(block(20.64, 26.96, 29.06, 33.65, -1.13, 1.87, 0.15), "STEMMA port", "#384044"),
        label(block(15.20, 32.40, 8.2, 28.95, -1.13, 3.02), "Buttons and chip envelope", "#404545"),
    ]


def gasket():
    rings = [tube(x, -y, 2.1, 10.9, 12.90) - tube(x, -y, 1.32, 10.70, 13.20) for x, y in MOUNT]
    return bd.Compound(label="Silicone retainer nominal installed thickness", children=rings)


def screen_components():
    return {
        "carrier": carrier(),
        "trim": bezel().moved(bd.Pos(0, 0, FRAME)),
        "lens": lens().moved(bd.Pos(0, 0, 14.15)),
        "board": module(),
        "lead": cord(),
        "collars": gasket(),
        "qtA": connectors()[0],
        "qtB": connectors()[1],
        **{"kb" + str(i): c for i, c in enumerate(cpu())},
    }


def mirror_mount(obj):
    return label(orient(obj, "L"), "Display | left QT carrier", "#164360")


def turn_trim(obj):
    return label(orient(obj, "L"), "Display | left trim", "#164360")
