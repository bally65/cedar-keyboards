"""Grove42 Glide. Top datum at the original display cover. Dimensions in mm.
Right hand reference +X towards keys, +Y towards cable, +Z upwards.
s is distance along the face towards the typist. Mask and lens are reversible between hands.
"""

import math, sys
from pathlib import Path
from cadgen import build123d as bd

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parents[1]
for sub in (
    "hardware/reach/src",
    "hardware/snap/src",
    "hardware/mechanical/src",
    "hardware/slide/src",
    "tools",
):
    sys.path.insert(0, str(ROOT / sub))
import reach_screen as orig
from reach_screen import block, tube, check, label, orient

ANGLES = (12, 18, 24)
REF = 18
X0, X1 = -4.50, 37.43
C = (X0 + X1) / 2
RUN = 51.60
FRONT = 46.65
LIP = 9.55
PANE_W = 37.32
PANE_S = 2.4
PANE_T = 1.00
OLED_S = 5.80
OFFSET_S = OLED_S - orig.REAR
OC = orig.YC + OFFSET_S
PCB = -4.95
PADS = 6
PITCH = 5.0
PAD_W = 4.48
PAD_H = 7.70
PAD_S = 43.5
MOUNT = [(x - orig.XC + C, s + OFFSET_S) for x, s in orig.MOUNT]
SHELL = "#20536C"
INSULATOR = "#213947"
WINDOW = "#10212E"
FOIL = "#CC7540"


def pose(angle, side="R"):
    if angle not in ANGLES:
        raise ValueError("Choose 12, 18 or 24 degrees")
    if side not in ("L", "R"):
        raise ValueError("Choose L or R")
    return bd.Pos(C if side == "R" else -C, -FRONT, LIP) * bd.Rot(X=angle) * bd.Pos(-C, RUN, 0)


def at(s, z, angle):
    a = math.radians(angle)
    return FRONT + (s - RUN) * math.cos(a) + z * math.sin(a), LIP - (s - RUN) * math.sin(
        a
    ) + z * math.cos(a)


def horizontal_fillet(item, z, r):
    return bd.fillet(
        [
            e
            for e in item.edges()
            if abs(e.bounding_box().min.Z - z) < 1e-4 and abs(e.bounding_box().max.Z - z) < 1e-4
        ],
        r,
    )


def pane():
    # Use non-metallised hard coated polymer with a reverse printed dielectric mask.
    a = block(C - PANE_W / 2, C + PANE_W / 2, PANE_S, RUN - PANE_S, -PANE_T, 0, 3.28)
    a = horizontal_fillet(a, 0, 0.33)
    return label(check(a, "shared pane"), "Clear top | dielectric ink underneath", WINDOW)


def pad_x(i):
    return C + (i - (PADS - 1) / 2) * PITCH


def electrode(i):
    x = pad_x(i)
    return label(
        block(x - PAD_W / 2, x + PAD_W / 2, PAD_S - PAD_H / 2, PAD_S + PAD_H / 2, -1.135, -1.100, 0.55),
        "Sense " + str(i + 1),
        FOIL,
    )


def mask():
    # Model the dielectric ink/opening as a separate optical reference.
    m = block(C - 18.55, C + 18.55, 2.53, 49.07, -1.04, -1.00, 3.14)
    m -= block(C - 11.92, C + 11.92, OC - 6.45, OC + 6.45, -1.4, 0.5, 0.76)
    return label(check(m, "ink"), "Non-conductive reverse print", WINDOW)


def display():
    return orig.module().moved(bd.Pos(C - orig.XC, -OFFSET_S, PCB - orig.PCB_Z))


def rings():
    pads = [tube(x, -s, 2.07, PCB + 1.60, -1.04) - tube(x, -s, 1.32, -4, 0.5) for x, s in MOUNT]
    return bd.Compound(label="Four insulating cushions", children=pads)


def recess(angle):
    r = pose(angle)

    def face(*args):
        return block(*args).moved(r)

    y = at(0, 0, angle)[0]
    a = block(X0, X1, y, FRONT, 0, 36, 4.34)
    a -= face(-14, 50, -30, 77, 0, 47)
    # Continuous rolled lip. No exposed fasteners, actuator, slot or fold.
    slope = [e for e in a.edges() if e.bounding_box().min.Z > LIP - 0.001]
    a = bd.fillet(slope, 1.64)
    a = horizontal_fillet(a, 0, 0.75)
    a -= block(-8, 41, 44.17, 55, -1, 5.15)
    # Glass datum and perimeter adhesive. Face offsets use the same inclined coordinates.
    a -= face(C - 18.84, C + 18.84, 2.20, 49.40, -1.16, 4, 3.48)
    a -= face(C - 15.15, C + 15.15, 5.33, 38.03, -6.18, 5, 1.36)
    a -= face(C - 15.22, C + 15.22, 10.15, 32.50, -8.86, 4, 1.40)
    # Pigtail and the five air gaps between the six die-cut electrodes.
    a -= face(C - 15.15, C + 15.15, 39.13, 47.97, -1.73, 4, 0.73)
    a -= face(C - 15.19, C + 15.19, 36.65, 41.84, -4.12, 4, 0.74)
    a -= face(C - 10.00, C + 10.00, 28.6, 40.66, -9.02, 4, 0.72)
    # The JP2 solder lands face down inside this pocket.
    a -= face(C - 10.4, C + 10.4, 6.64, 20, -9.10, 3, 0.5)
    # Host end is unchanged. Preserve the original keyed QT cable relief.
    a -= block(14.12, 33.48, -1.16, 34.68, -2, 4.40, 0.60)
    a -= block(16.9, 30.7, -5.1, 5.60, -3, 4.49, 0.4)
    a -= orig.slot()
    a -= block(12.55, 29.13, 32.95, 42.49, 1.9, 6.85, 0.51)
    # Spacious internal cavity connecting the two shielded wire bays and the CPU.
    a -= block(8.0, 30.30, 5.6, 37.80, 1.8, at(37.8, 0, angle)[1] - 0.25, 1.0)
    # Straight access beneath JP2, an insulated resistor comb and the electrode fan-out.
    a -= block(6.75, 26.20, 2.32, 21.0, 5.18, at(8.34, PCB, angle)[1] + 0.26, 0.46)
    a -= block(7.46, 18.0, 6.10, 37.55, 1.60, 7.38, 0.37)
    a -= block(6.68, 27.30, 31.5, 37.55, 5.65, 8.54, 0.35)
    for i, (x, s) in enumerate(MOUNT):
        # Keep each support behind its 2.50 mm plated hole. Two locate the board.
        seat = tube(x, -s, 2.06, -6.36, PCB)
        if i in (0, 3):
            seat = seat.fuse(tube(x, -s, 1.02, PCB - 0.06, PCB + 1.2))
        a = a.fuse(seat.moved(r))
    for x in orig.f.BOLT_X:
        for d in orig.f.BOLT_Y:
            a -= tube(x, -d, 0.8, -1, 4.55)
    return check(a, "hidden slider base")


def shell(angle, side):
    return label(
        orient(recess(angle), side), "Glide " + side + " | " + str(angle) + " degree wedge", SHELL
    )
