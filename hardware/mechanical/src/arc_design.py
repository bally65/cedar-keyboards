"""Grove42 Arc printed conversion parts. Local +Z is the release direction."""

from cadgen import build123d as bd
from geometry import hand_shape, screws
import arc_layout as a


def pose(k):
    return bd.Plane(origin=tuple(k["seat"]), x_dir=tuple(k["u"]), z_dir=tuple(k["axis"])).location


def placed(k, shape):
    return shape.moved(pose(k))


def axial(k, shape, z=0):
    return shape.moved(pose(k) * bd.Pos(0, 0, z))


def level_box(w, d, bottom, top, x=0, y=0):
    return bd.Box(w, d, top - bottom).moved(bd.Pos(x, y, (top + bottom) / 2))


def shoulder(k, d, corner):
    (x0, x1), (y0, y1) = a.walls(k, d)
    return bd.RectangleRounded(x1 - x0, y1 - y0, corner).moved(
        pose(k) * bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, 0)
    )


def sockets(plate, keys, top):
    """Build separately at each key's datum. Plumb skirts preserve through-bolt access."""
    outside = []
    reliefs = []
    slots = []
    for k in keys:
        sc = shoulder(k, a.BEZEL, 1.30)
        high = bd.extrude(sc, amount=24, dir=(0, 0, -1))
        # Select the top tangent loop before the lower part is cropped to the carrier.
        edge = max(high.edges().filter_by(bd.GeomType.LINE), key=lambda e: e.center().Z)
        high = bd.fillet([edge], 0.48)
        outside.append(high)
        low = shoulder(k, a.POCKET, 0.62).moved(bd.Pos(0, 0, -a.CLIP / k["axis"][2]))
        reliefs.append(bd.extrude(low, amount=32, dir=(0, 0, -1)))
        slots.append(axial(k, bd.Box(a.HOLE, a.HOLE, 4), -0.25))
    # Separate the retaining ledge from the vertical, bottom-accessible wire cavity.
    crop = level_box(440, 440, top - 0.35, 65, 70, 50)
    array = bd.Compound(children=outside)
    ends = (array & crop).solids()
    if len(ends) != len(keys):
        raise ValueError("Socket outlines have merged")
    frame = plate.fuse(*ends)
    result = frame.cut(*reliefs, *slots)
    if not result.is_valid or len(result.solids()) != 1:
        raise ValueError("Invalid curved frame")
    return result


def deck(c, rs=a.RADIUS, thumb=a.THUMB_TILT):
    base = hand_shape(c)
    thickness = a.TOP - a.BOTTOM
    plate = bd.extrude(base, amount=thickness).moved(bd.Pos(0, 0, a.BOTTOM))
    left = c["half"] == "L"
    width = 15 if left else 38.1
    opening = level_box(
        width + 2,
        40.5,
        10,
        28,
        c["width_mm"] - (width - 2) / 2 if left else (width - 2) / 2,
        c["height_mm"] - 18.25,
    )
    plate -= opening
    tops = [e for e in plate.edges() if e.bounding_box().min.Z > a.TOP - 0.001]
    plate = bd.fillet(tops, 0.54)
    for x, y in screws(c):
        plate -= bd.Cylinder(1.7, 10).moved(bd.Pos(x, y, a.BOTTOM))
    shape = sockets(plate, a.locations(c, rs, thumb), a.TOP)
    shape.label = "Grove42 Arc " + c["half"] + " switch deck"
    shape.color = bd.Color("#345D55")
    return shape.moved(bd.Pos(0, 0, -a.BOTTOM))


def trial_layout(c, column, rs=a.RADIUS, thumb=a.THUMB_TILT):
    poses = a.locations(c, rs, thumb)
    if column is None:
        group = [k for k in poses if k["row"] == 3]
        x, y = (112.5 if c["half"] == "L" else 45.5), 18.25
        return group, x, y, 78, 42
    col = column if c["half"] == "L" else 11 - column
    group = [k for k in poses if k["col"] == col and k["row"] < 3]
    x, y, _ = group[1]["seat"]
    return group, x, y, 27, 76


def gauge_plate(c, column=4, rs=a.RADIUS, thumb=a.THUMB_TILT):
    """Three switches on the same datums as the actual deck. None selects the thumb fan."""
    group, x, y, width, depth = trial_layout(c, column, rs, thumb)
    panel = bd.extrude(bd.RectangleRounded(width, depth, 3), amount=3).moved(bd.Pos(x, y, a.BOTTOM))
    panel = bd.fillet([e for e in panel.edges() if e.bounding_box().min.Z > a.TOP - 0.001], 0.7)
    result = sockets(panel, group, a.TOP)
    result = result.moved(bd.Pos(-x, -y, -a.BOTTOM))
    label = (
        f"thumb {c['half']} {thumb:g} deg"
        if column is None
        else f"{rs[column]:g} mm {a.DIGITS[column]}"
    )
    result.label = f"Arc {label} strip"
    result.color = bd.Color("#345D55")
    return result


def key_shell():
    """A hollow 1u keycap. z=0 references the switch seating surface at rest."""
    skirt = 5.7
    sections = [
        bd.RectangleRounded(w, w, r).moved(bd.Pos(0, 0, z))
        for z, w, r in [(skirt, 17.6, 1.65), (15, 15.5, 2.5)]
    ]
    key = bd.loft(sections, ruled=True)
    # Keep the sphere pole and seam outside the finger pad for a manifold STL.
    key -= bd.Sphere(a.DISH_RADIUS).rotate(bd.Axis.Y, 90).moved(bd.Pos(0, 0, a.CONTACT + a.DISH_RADIUS))
    lip = [edge for edge in key.edges() if edge.bounding_box().min.Z > 12]
    key = bd.fillet(lip, 0.63)
    key = bd.fillet([e for e in key.edges() if e.bounding_box().max.Z < skirt + 0.001], 0.28)
    cavity = bd.loft(
        [
            bd.RectangleRounded(w, w, r).moved(bd.Pos(0, 0, z))
            for z, w, r in [(5.2, 15.9, 1.15), (11.35, 13.5, 1.7)]
        ],
        ruled=True,
    )
    return key - cavity


def mx_post(arm):
    boss = bd.Cylinder(2.74, 5.10, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(
        bd.Pos(0, 0, 6.45)
    )
    armature = level_box(4.16, arm, 6, 10.20) + level_box(arm, 4.16, 6, 10.20)
    boss -= armature
    mouth = [
        e for e in boss.edges() if e.bounding_box().max.Z < 6.451 and e.geom_type == bd.GeomType.LINE
    ]
    return bd.chamfer(mouth, 0.12)


def keycap(arm=1.20):
    item = key_shell() + mx_post(arm)
    item.label = "Arc 1u dished cap"
    item.color = bd.Color("#F2EACF")
    return item.moved(bd.Pos(0, 0, -5.7))


def stem_gauge():
    """Three cross fits on one test bar. One, two or three marks identify increasing clearance."""
    bar = bd.extrude(bd.RectangleRounded(69, 15, 2), amount=2.4)
    bar = bd.fillet(bar.edges().filter_by(bd.Plane.XY), 0.5)
    for i, arm in enumerate([1.17, 1.20, 1.25]):
        x = (i - 1) * 23
        post = mx_post(arm).rotate(bd.Axis.X, 180).moved(bd.Pos(x, 0, 13.8))
        bar += post
        for j in range(i + 1):
            bar -= bd.Cylinder(0.72, 4).moved(bd.Pos(x + 2.2 * (j - i / 2), 5, 1.2))
    bar.label = "Arc MX stem test 1.17 1.20 1.25"
    bar.color = bd.Color("#F3965B")
    return bar


def mx_envelope():
    """Simplified MX outer shell. Fixed reference housing without visible contact pins."""

    def perimeter(w, z):
        return bd.RectangleRounded(w, w, 0.5).moved(bd.Pos(0, 0, z))

    lower = bd.extrude(perimeter(13.7, -5.0), amount=5.5)
    flange = bd.extrude(perimeter(15.6, 0), amount=1)
    top = bd.loft([perimeter(14.35, 0.98), perimeter(10.5, 6.60)], ruled=True)
    cut = bd.Cylinder(2.95, 5.8).moved(bd.Pos(0, 0, 4.90))
    part = (lower + flange + top) - cut
    part.label = "Simplified MX housing"
    part.color = bd.Color("#20292B")
    return part


def boost():
    """Optional 8 mm palm lift, printed on its short end. The Rev D surface is the mating profile."""
    import palm

    def v(t, z):
        return (t - 2.0, z - 12.8, 0.0)

    def edge(t, a, b):
        return bd.Edge.make_line(v(t, a), v(t, b))

    def surf(dz):
        return (
            [bd.Edge.make_line(v(2, 16.8 + dz), v(4, 16.8 + dz))]
            + [
                bd.Edge.make_bezier(*[v(t, h) for t, h in points])
                for args in [(4, 16.8 + dz, 24, 12.8 + dz), (24, 12.8 + dz, 36, 14.3 + dz)]
                for points in palm.spans(*args)
            ]
            + [bd.Edge.make_line(v(36, 14.3 + dz), v(37.4, 14.3 + dz))]
        )

    edges = (
        surf(0)
        + [edge(37.4, 14.3, 22.3)]
        + [e.reversed() for e in surf(8)[::-1]]
        + [edge(2, 24.8, 16.8)]
    )
    shape = bd.extrude(bd.Face(bd.Wire(edges)), amount=98, dir=(0, 0, 1))
    ends = [
        e
        for e in shape.edges().filter_by(bd.Axis.Z)
        if e.center().Y > 7 and (e.center().X < 0.01 or e.center().X > 35.39)
    ]

    shape = bd.fillet(ends, 3.2)
    faces = [
        e
        for e in shape.edges()
        if e.bounding_box().size.Z < 0.01 and e.bounding_box().size.Y > 3.5 and e.center().X < 0.01
    ]

    shape = bd.fillet(faces, 1.8)
    shape.label = "Arc optional palm lift 8"
    shape.color = bd.Color("#7FA592")
    return shape


def boost_position(c):
    import palm

    sign = 1 if c["half"] == "L" else -1
    return bd.Plane(
        origin=palm.point(c, 134 if sign == 1 else 36, 2.0, 13.2),
        x_dir=(sign * palm.DY, -palm.DX, 0),
        z_dir=(-palm.DX, -sign * palm.DY, 0),
    ).location
