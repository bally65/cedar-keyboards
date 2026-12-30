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
