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


def hand_outer(c, d=0):
    from palm import polygon, FRONT_CORNER, EDGE

    with bd.BuildSketch() as plan:
        bd.Polygon(*polygon(c), align=None)
        bd.fillet([v for v in plan.vertices() if v.Y < 50], FRONT_CORNER)
        bd.fillet([v for v in plan.vertices() if v.Y > 80], c["corner_mm"] + EDGE)
        if d:
            bd.offset(amount=d)
    return plan.sketch


def palm_blank(c):
    """Trim an outer blank with two curvature-continuous, degree-five Beziers."""
    from palm import point, spans, DX, DY, START, BOTTOM, END, TOP, FLOOR, LIP

    def pt(t, z):
        return point(c, -70, t, z)

    def seg(a, b):
        return bd.Edge.make_line(pt(*a), pt(*b))

    def curve(*args):
        return [bd.Edge.make_bezier(*[pt(*q) for q in pts]) for pts in spans(*args)]

    edges = [
        seg((-235, TOP), (START, TOP)),
        *curve(START, TOP, BOTTOM, FLOOR),
        *curve(BOTTOM, FLOOR, END, LIP),
        seg((END, LIP), (70, LIP)),
        seg((70, LIP), (70, -10)),
        seg((70, -10), (-235, -10)),
        seg((-235, -10), (-235, TOP)),
    ]
    face = bd.Face(bd.Wire(edges))
    limit = bd.extrude(face, amount=330, dir=(DX if c["half"] == "L" else -DX, DY, 0))
    return (bd.extrude(hand_outer(c), amount=25) & limit).solids()[0]


def hand_tray(c):
    """Rev D protects the switch plate without moving its screws or the PCB."""
    from palm import TOP, OUTER_ROLL, INNER_ROLL

    h = c["height_mm"]
    floor = c["floor_mm"]
    case = palm_blank(c)
    outer = [
        e
        for e in case.edges()
        if e.bounding_box().min.Z > TOP - 0.001 and e.center().Y > h + 1 and e.length > 60
    ]
    case = bd.fillet(outer, OUTER_ROLL)
    case -= bd.extrude(hand_shape(c, c["clearance_mm"]), amount=22).moved(bd.Pos(0, 0, floor))
    inner = [
        e
        for e in case.edges()
        if e.bounding_box().min.Z > TOP - 0.001
        and abs(e.center().Y - h - c["clearance_mm"]) < 0.01
        and e.length > 36
    ]
    case = bd.fillet(inner, INNER_ROLL)
    if c["half"] == "R":
        # Round the base of the open USB-C pocket and both sides of its mouth.
        tool = bd.Box(22, 16, 22).moved(bd.Pos(c["controller_center_x"], h + 2, 17.5))
        tool = bd.fillet([e for e in tool.edges().filter_by(bd.Axis.Y) if e.center().Z < 7], 1.7)
        case -= tool
        usb = [
            e
            for e in case.edges()
            if abs(e.center().Z - 6.5) < 0.001 and e.length > 16 and e.center().Y > h - 4
        ]
        case = bd.fillet(usb, 0.65)
    for x, y in screws(c):
        case += bd.Cylinder(3.5, c["below_mm"] + 0.25).moved(
            bd.Pos(x, y, floor + c["below_mm"] / 2 - 0.125)
        )
        case -= bd.Cylinder(c["hole_mm"] / 2, 11).moved(bd.Pos(x, y, 4.5))
    bottom = [
        e
        for e in case.edges()
        if e.bounding_box().max.Z < 0.01 and e.length > 60 and e.center().Y > h - 1
    ]
    case = bd.fillet(bottom, 0.55)
    case.label = "Grove42 " + c["half"] + " palm tray"
    case.color = bd.Color("#23443D")
    return case


def sample():
    """Free-standing test piece. A central section duplicates the production tray."""
    import math
    import palm as g

    def pt(t, z):
        return (-g.SAMPLE_WIDTH / 2, 21 - t, z)

    def seg(a, b):
        return bd.Edge.make_line(pt(*a), pt(*b))

    def curve(*args):
        return [bd.Edge.make_bezier(*[pt(*pair) for pair in control]) for control in g.spans(*args)]

    def arc(cx, cz, r, a, b):
        def on(deg):
            return pt(cx + r * math.cos(math.radians(deg)), cz + r * math.sin(math.radians(deg)))

        return bd.Edge.make_three_point_arc(on(a), on((a + b) / 2), on(b))

    near = 0.5
    a = near + g.INNER_ROLL
    b = g.FRONT - g.OUTER_ROLL
    z1 = g.TOP - g.INNER_ROLL
    z2 = g.LIP - g.OUTER_ROLL
    edges = [
        seg((near, 0), (near, z1)),
        arc(a, z1, g.INNER_ROLL, 180, 90),
        seg((a, g.TOP), (g.START, g.TOP)),
        *curve(g.START, g.TOP, g.BOTTOM, g.FLOOR),
        *curve(g.BOTTOM, g.FLOOR, g.END, g.LIP),
        seg((g.END, g.LIP), (b, g.LIP)),
        arc(b, z2, g.OUTER_ROLL, 90, 0),
        seg((g.FRONT, z2), (g.FRONT, 0)),
        seg((g.FRONT, 0), (near, 0)),
    ]
    block = bd.extrude(bd.Face(bd.Wire(edges)), amount=g.SAMPLE_WIDTH, dir=(1, 0, 0))
    sides = [
        e
        for e in block.edges()
        if abs(abs(e.center().X) - g.SAMPLE_WIDTH / 2) < 0.001 and e.center().Y > 20.4 and e.length > 12
    ]
    block = bd.fillet(sides, 0.95)
    rim = [
        e for e in block.edges() if abs(e.center().Z) < 0.0001 and e.length > 44 and e.center().Y < 0
    ]
    block = bd.fillet(rim, 0.4)
    block.label = "Grove42 palm profile test"
    block.color = bd.Color("#346659")
    return block


def cradle(name, degrees):
    """Slip-on open frame with a rounded locating rim. Its underside rests flat."""
    from math import radians, sin

    c = params(name)
    if degrees not in (5, 10) or c.get("family") != "Ergo":
        raise ValueError("Grove42 only")
    # The tray is the datum. Bearing ledge overlaps its underside by 3.3 mm.
    stand = bd.extrude(hand_outer(c, 3.3), amount=55.8).moved(bd.Pos(0, 0, -52))
    stand -= bd.extrude(hand_outer(c, -3.3), amount=59).moved(bd.Pos(0, 0, -53))
    stand -= bd.extrude(hand_outer(c, 0.6), amount=5)
    # The opening has 0.6 mm of clearance and 3.8 mm of capture above the seat.
    crest = [
        e
        for e in stand.edges()
        if e.bounding_box().min.Z > 3.799 and e.center().Y > 120 and e.length > 60
    ]
    stand = bd.fillet(crest, 1.05)
    side = 1 if c["half"] == "L" else -1
    z = 8 + (c["width_mm"] * sin(radians(degrees)) if side == -1 else 0)
    shape = stand.rotate(bd.Axis.Y, -side * degrees).moved(bd.Pos(0, 0, z))
    slab = bd.Box(600, 600, 90, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    support = shape & slab
    support.label = f"Grove42 {c['half']} {degrees} deg base"
    support.color = bd.Color("#BE693D")
    return support
