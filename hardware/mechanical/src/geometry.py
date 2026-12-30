"""Cedar enclosure parts, mm. Origin of the PCB is the lower-left in CAD.
Board drawing y increases downwards; convert exactly once when entering CAD.
"""

from cadgen import build123d as bd
from cadgen import declare_input
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent


def params(name):
    p = HERE.parent.parent / "electrical" / "projects" / name / "profile.json"
    return json.loads(declare_input(p).read_text())


def key_centers(c):
    if c.get("keys"):
        return [(k["x"], c["height_mm"] - k["y"]) for k in c["keys"]]
    return [
        (
            c["first_center"][0] + col * c["unit_mm"],
            c["height_mm"] - c["first_center"][1] - r * c["unit_mm"],
        )
        for r in range(c["rows"])
        for col in range(c["columns"])
    ]


def screws(c):
    return [(x, c["height_mm"] - y) for x, y in c["mounts"]]


def outline(c):
    if c.get("ergokeys"):
        return hand_plate(c)
    w, h = c["width_mm"], c["height_mm"]
    a, b = c["plate_notch"]
    with bd.BuildSketch() as plan:
        with bd.Locations((w / 2, h / 2)):
            bd.RectangleRounded(w, h, c["corner_mm"])
        with bd.Locations(((w + a + 2) / 2, h - (b - 2) / 2)):
            bd.Rectangle(w - a + 2, b + 2, mode=bd.Mode.SUBTRACT)
        if c.get("half") == "R":
            with bd.Locations((6.5, h - 17.5)):
                bd.Rectangle(17, 39, mode=bd.Mode.SUBTRACT)
        with bd.Locations(*key_centers(c)):
            bd.Rectangle(c["mx_cutout_mm"], c["mx_cutout_mm"], mode=bd.Mode.SUBTRACT)
        if c.get("stabilizer_window"):
            width, height, offset = c["stabilizer_window"]
            stabs = []
            for k in c["keys"]:
                if k["u"] < 2:
                    continue
                d = 50 if k["u"] == 6.25 else 11.9
                stabs.extend([(k["x"] + dx, h - k["y"] - offset) for dx in [-d, d]])
            with bd.Locations(*stabs):
                bd.Rectangle(width, height, mode=bd.Mode.SUBTRACT)
        with bd.Locations(*screws(c)):
            bd.Circle(c["hole_mm"] / 2, mode=bd.Mode.SUBTRACT)
    return plan.sketch


def plate(name):
    c = params(name)
    model = bd.extrude(outline(c), amount=c["plate_mm"])
    model.label = "Cedar switch plate"
    model.color = bd.Color("#BD8353")
    return model


def tray(name, side="full"):
    c = params(name)
    if c.get("ergokeys"):
        return hand_tray(c)
    w, h = c["width_mm"], c["height_mm"]
    clear = c["clearance_mm"]
    wall = c["wall_mm"]
    lip = clear + wall
    floor = c["floor_mm"]
    below = c["below_mm"]
    rim = 12.0
    with bd.BuildPart() as case:
        with bd.BuildSketch():
            with bd.Locations((w / 2, h / 2)):
                bd.RectangleRounded(w + 2 * lip, h + 2 * lip, c["corner_mm"] + lip)
        bd.extrude(amount=rim)
        with bd.BuildSketch(bd.Plane.XY.offset(floor)):
            with bd.Locations((w / 2, h / 2)):
                bd.RectangleRounded(w + 2 * clear, h + 2 * clear, c["corner_mm"] + clear)
        bd.extrude(amount=rim - floor + 1, mode=bd.Mode.SUBTRACT)
        with bd.BuildSketch(bd.Plane.XY.offset(floor)):
            with bd.Locations(*screws(c)):
                bd.Circle(3.5)
            if c.get("supports"):
                with bd.Locations(*[(x, h - y) for x, y in c["supports"]]):
                    bd.Circle(2.5)
        bd.extrude(amount=below)
        with bd.BuildSketch():
            with bd.Locations(*screws(c)):
                bd.Circle(c["hole_mm"] / 2)
        bd.extrude(amount=floor + below + 1, mode=bd.Mode.SUBTRACT)
        # Open-top USB pocket, centerline 251 mm on the 12-column models.
        if c.get("half") != "L":
            with bd.Locations((c["controller_center_x"], h + 1.2, 11)):
                bd.Box(20, 8, 8, mode=bd.Mode.SUBTRACT)
        # Optional flat butt joints, captured by the continuous PCB.
        if side != "full" and c.get("keys"):
            fraction = 0.31 if c["key_count"] == 104 else 0.29
            a, b = w * fraction, w * (1 - fraction)
            if min(abs(x - cut) for x, y in c["mounts"] + c["supports"] for cut in [a, b]) < 5.5:
                raise ValueError("tray seam hits a support")
            l, r = {"left": (-10, a), "middle": (a, b), "right": (b, w + 10)}[side]
            with bd.Locations(((l + r) / 2, h / 2, 6)):
                bd.Box(r - l, h + 20, 16, mode=bd.Mode.INTERSECT)
        elif side != "full":
            seam = w / 2
            with bd.Locations((seam + (-w / 2 if side == "left" else w / 2), h / 2, 6)):
                bd.Box(w, h + 20, 16, mode=bd.Mode.INTERSECT)
    model = case.part
    model.label = "Cedar tray " + side
    model.color = bd.Color("#264D47")
    return model


def hand_shape(c, distance=0):
    """Rounded perimeter in CAD coordinates, offset along the edge normal."""
    with bd.BuildSketch() as s:
        bd.Polygon(*[(x, c["height_mm"] - y) for x, y in c["outline"]], align=None)
        bd.fillet(s.vertices(), c["corner_mm"])
        if distance:
            bd.offset(amount=distance)
    return s.sketch


def hand_plate(c):
    w, h = c["width_mm"], c["height_mm"]
    shape = hand_shape(c)
    with bd.BuildSketch() as plate:
        bd.add(shape)
        a, b = c["plate_notch"]
        with bd.Locations(((a - 2) / 2 if c["half"] == "R" else w - (a - 2) / 2, h - (b - 2) / 2)):
            bd.Rectangle(a + 2, b + 2, mode=bd.Mode.SUBTRACT)
        for k in c["ergokeys"]:
            with bd.Locations((k["x"], h - k["y"])):
                bd.Rectangle(
                    c["mx_cutout_mm"], c["mx_cutout_mm"], rotation=-k["angle"], mode=bd.Mode.SUBTRACT
                )
        with bd.Locations(*screws(c)):
            bd.Circle(c["hole_mm"] / 2, mode=bd.Mode.SUBTRACT)
    return plate.sketch


def hand_tray(c):
    """PCB underside at Z 9. Six through-bolt bosses rise above a 3 mm floor."""
    outside = hand_shape(c, c["clearance_mm"] + c["wall_mm"])
    inside = hand_shape(c, c["clearance_mm"])
    floor = c["floor_mm"]
    h = c["height_mm"]
    with bd.BuildPart() as body:
        bd.extrude(outside, amount=12)
        bd.extrude(inside.moved(bd.Location((0, 0, floor))), amount=11, mode=bd.Mode.SUBTRACT)
        with bd.BuildSketch(bd.Plane.XY.offset(floor)):
            with bd.Locations(*screws(c)):
                bd.Circle(3.5)
        bd.extrude(amount=c["below_mm"])
        with bd.BuildSketch():
            with bd.Locations(*screws(c)):
                bd.Circle(c["hole_mm"] / 2)
        bd.extrude(amount=10, mode=bd.Mode.SUBTRACT)
        if c["half"] == "R":
            with bd.Locations((c["controller_center_x"], h + 1.2, 11)):
                bd.Box(20, 8, 8, mode=bd.Mode.SUBTRACT)
    case = body.part
    case.label = "Grove42 " + c["half"] + " tray"
    case.color = bd.Color("#23443D")
    return case


def cradle(name, degrees):
    """Slip-on open frame. Tilt in the printed solid, no screws through the wedge."""
    from math import radians, sin

    c = params(name)
    if degrees not in (5, 10) or c.get("family") != "Ergo":
        raise ValueError("Grove42 only")
    # Offsets from the PCB perimeter. The case OD is at +3 mm. A +3.6 mm
    # opening leaves 0.60 mm clearance per edge. A 3.8 mm rim catches the tray.
    outer = hand_shape(c, 6.3)
    inner = hand_shape(c, -0.3)
    nesting = hand_shape(c, 3.6)
    with bd.BuildPart() as stand:
        bd.extrude(outer.moved(bd.Location((0, 0, -52))), amount=55.8)
        bd.extrude(inner.moved(bd.Location((0, 0, -53))), amount=59, mode=bd.Mode.SUBTRACT)
        bd.extrude(nesting, amount=5.0, mode=bd.Mode.SUBTRACT)
    # Rotate the local contact plane and trim the underside to the flat desk.
    side = 1 if c["half"] == "L" else -1
    z = 8 + (c["width_mm"] * sin(radians(degrees)) if side == -1 else 0)
    shape = stand.part.rotate(bd.Axis.Y, -side * degrees).moved(bd.Location((0, 0, z)))
    slab = bd.Box(600, 600, 90, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    support = shape & slab
    support.label = f"Grove42 {c['half']} {degrees} deg base"
    support.color = bd.Color("#BE693D")
    return support
