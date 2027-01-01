"""Grove42 Flex. Coordinates in mm in the top view of the unformed FPC.
x right, y toward the user. z is measured up from the outside bottom of the tray.
Refold with a cylindrical neutral surface between each pair of tangent planes.
"""

import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
for p in (ROOT / "hardware/electrical", ROOT / "hardware/mechanical/src", ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
from arc_profile import factory, validate, radii
from grove import profile

W, H = 158.0, 124.0
SEAT = 20.6
STIFF = 1.20
THICK = 0.12
CLIP = 1.50
CONTACT = 12.8
BOARD_OFFSET = 5.0
Z0 = SEAT - BOARD_OFFSET - STIFF - THICK / 2
DEPTH = SEAT + CONTACT - Z0
RB = 8.0
PITCH = 19.05
HALF_NECK = 3.90
BOLT_X = (3.85, 35.35)
BOLT_Y = (3.75, 36.7)
USB_X = 23.8
PORT_X = 9.40


def xy(o, u, v, angle):
    a = math.radians(angle)
    return o[0] + u * math.cos(a) - v * math.sin(a), o[1] + u * math.sin(a) + v * math.cos(a)


def point(o, d, s=0, l=0):
    return (o[0] + s * d[0] - l * d[1], o[1] + s * d[1] + l * d[0])


def frame(b, p):
    dx, dy = p[0] - b["root"][0], p[1] - b["root"][1]
    u, v = b["d"]
    return dx * u + dy * v, dy * u - dx * v


def formed(b, along, across=0, off=0, progress=1):
    """An isometric bend, including partial forming. off is normal to the flex."""
    if not b:
        return along, across, Z0 + off
    t = b["t"]
    span = b["arc"]
    theta = b["rad"] * progress
    angle = theta * min(1, max(0, (along - t) / span))
    if along <= t or progress == 0:
        run, h = along, 0.0
    else:
        radius = span / theta
        straight = max(0, along - t - span)
        run = t + radius * math.sin(angle) + straight * math.cos(angle)
        h = radius * (1 - math.cos(angle)) + straight * math.sin(angle)
    x, y = point(b["root"], b["d"], run - off * math.sin(angle), across)
    return x, y, Z0 - b.get("drop", 0) + h + off * math.cos(angle)


def place(k, dx=0, dy=0, off=0, progress=1):
    p = xy(k["center"], dx, dy, k["angle"])
    b = k["bend"]
    if b:
        return formed(b, *frame(b, p), off, progress)
    return p[0], p[1], Z0 - k.get("drop", 0) + off


def position(k):
    depth = DEPTH + k.get("drop", 0)
    seat = place(k, off=depth - CONTACT)
    axes = []
    for args in [(1, 0, 0), (0, -1, 0), (0, 0, 1)]:
        v = [p - q for p, q in zip(place(k, *args), place(k))]
        axes.append([v[0], -v[1], v[2]])

    def cad(z):
        return [z[0], H - z[1], z[2]]

    return dict(seat=cad(seat), contact=cad(place(k, off=depth)), axis=axes[2], u=axes[0], v=axes[1])


def pose(c, fit, drop=0):
    side = c["half"]
    sign = 1 if side == "L" else -1
    rs = radii(fit, side)

    def contact(k):
        j = k["c"] if side == "L" else 11 - k["c"]
        x, y = k["x"], k["y"]
        if k["r"] == 3:
            x -= sign * 3.0
            y += 3.2
        elif j == 0:
            y -= 1.8
        return x, y

    cells = {(k["r"], k["c"]): k for k in c["ergokeys"]}
    keys = []
    for k in cells.values():
        j = k["c"] if side == "L" else 11 - k["c"]
        r = k["r"]
        center = target = contact(k)
        b = None
        if (r < 3 and r != 1) or (r == 3 and j != 4):
            h = cells[(1, k["c"]) if r != 3 else (3, 4 if side == "L" else 7)]
            root = contact(h)
            length = math.dist(root, target)
            d = tuple((x - y) / length for x, y in zip(target, root))
            theta = math.asin(PITCH / rs[j]) if r != 3 else math.radians(fit[side]["thumb"])
            # End center projected onto the unbent chord, measured at the neutral surface.
            proj = length + (DEPTH + drop) * math.sin(theta)
            t = (proj - RB * math.sin(theta)) / (1 + math.cos(theta))
            arc = RB * theta
            blank = 2 * t + arc
            center = point(root, d, blank)
            b = dict(
                id="SW" + str(k["index"] + 1),
                anchor="SW" + str(h["index"] + 1),
                root=root,
                d=d,
                rad=theta,
                deg=math.degrees(theta),
                chord=length,
                t=t,
                arc=arc,
                blank=blank,
                radius=RB,
                half_width=HALF_NECK,
            )
        item = dict(k, sw=k["index"] + 1, center=center, bend=b, target=target)
        if drop:
            item["drop"] = drop
            if b:
                b["drop"] = drop
        item.update(position(item))
        assert math.dist(place(item, off=DEPTH + drop)[:2], target) < 1e-6
        keys.append(item)
    return keys


def design(side, fit=None, *, socket=False):
    if side not in ("L", "R"):
        raise ValueError(side)
    fit = validate(fit if fit is not None else factory())
    c = profile("Grove42" + side)
    keys = pose(c, fit, 0.28 if socket else 0)

    def x(t):
        return t if side == "R" else W - t

    bolts = [(x(t), y) for t in BOLT_X for y in BOLT_Y]
    model = dict(side=side, fit=fit, base=c, keys=keys, bolts=bolts, port=x(PORT_X))
    if socket:
        model.update(socket=True, stiff=1.48)
    return model


def rect(center, w, h, angle=0):
    from shapely import Polygon

    return Polygon(
        [xy(center, w * i / 2, h * j / 2, angle) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    )


def bar(b, s0, s1, w):
    from shapely import Polygon

    return Polygon(
        [point(b["root"], b["d"], s, y * w / 2) for s, y in ((s0, -1), (s1, -1), (s1, 1), (s0, 1))]
    )


def io_corner(m, region, inset=0.0):
    from shapely import Point, box
    from shapely.affinity import scale

    # The tray pocket has a 6.5 mm inside radius. Keep the corner off the tray wall.
    relief = box(-4, -4, 6.05, 5.20).difference(Point(6.05, 5.20).buffer(5.20 - inset, quad_segs=22))
    if m["side"] == "L":
        relief = scale(relief, -1, 1, origin=(W / 2, 0))
    return region.difference(relief)


def outline(m):
    """The shell is cut as one connected piece, with isolated strips for the 14 bends."""
    from shapely import Polygon, box, union_all
    from shapely.affinity import scale

    left = m["side"] == "L"

    def reflect(p):
        return p if left else scale(p, -1, 1, origin=(W / 2, 0))

    parts = [
        reflect(box(120.35, 0, 157.15, 41.5)),
        reflect(box(115.75, 42.80, 135.0, 61.30)),
        reflect(
            Polygon(
                [
                    (121.0, 34),
                    (148, 34),
                    (148, 63),
                    (131, 80),
                    (131, 89.7),
                    (119.0, 97.9),
                    (119, 99.7),
                    (112.0, 99.7),
                    (110.6, 92.2),
                    (116.3, 90.4),
                    (120.8, 87.4),
                    (120.8, 67.3),
                    (121.0, 60.0),
                ]
            )
        ),
    ]
    for k in m["keys"]:
        b = k["bend"]
        hot = m.get("socket", False)
        center = xy(k["center"], -0.635, 0, k["angle"]) if hot else k["center"]
        if b:
            parts.append(rect(center, 17.24 if hot else 16.35, 16.50, k["angle"]))
            parts.append(bar(b, 3.6, b["blank"] - 3.6, 2 * HALF_NECK))
        elif k["r"] == 3:
            parts.append(rect(center, 17.24 if hot else 16.50, 16.50, k["angle"]))
        else:
            parts.append(rect(center, 18.45 if hot else 17.0, 18.5))
    middle = [q["center"] for q in m["keys"] if q["r"] == 1]
    for a, b in zip(middle, middle[1:]):
        parts.append(
            Polygon(
                [
                    (a[0] + 5.45, a[1] - 9.25),
                    (b[0] - 5.45, b[1] - 9.25),
                    (b[0] - 5.45, b[1] + 9.25),
                    (a[0] + 5.45, a[1] + 9.25),
                ]
            )
        )
        # Carry the lower row bus around each stagger with a continuous laser margin.
        from shapely import LineString

        mid = (a[0] + b[0]) / 2 - (1 if b[1] > a[1] else -1) * 0.95
        dh = abs(a[1] - b[1]) / 2
        path = LineString(
            [
                (a[0] + 5, a[1] + 8.68),
                (mid - dh, a[1] + 8.68),
                (mid + dh, b[1] + 8.68),
                (b[0] - 5, b[1] + 8.68),
            ]
        )
        parts.append(path.buffer(0.68, join_style="mitre"))
    rough = union_all(parts)
    assert rough.geom_type == "Polygon" and not rough.interiors
    # Round the inside of the fingers before rounding the outside corners.
    fillet = 0.40 if m.get("socket") else 1.04
    shape = rough.buffer(fillet, quad_segs=7, join_style="mitre").buffer(-fillet, quad_segs=7)
    # Include actual tear relief at the re-entrant notches.
    inside = 0.40 if m.get("socket") else 1.0
    shape = shape.buffer(inside, quad_segs=7).buffer(-inside, quad_segs=7, join_style="mitre")
    shape = io_corner(m, shape).simplify(0.002, preserve_topology=True)
    assert shape.is_valid and shape.geom_type == "Polygon" and not shape.interiors, (
        "Unwanted bridge or inner cutout"
    )
    return shape


def islands(m):
    from shapely import box

    def rr(region, r):
        return region.buffer(-r, join_style="mitre").buffer(r, quad_segs=6)

    items = {f"SW{k['sw']}": rr(rect(k["center"], 14.60, 14.60, k["angle"]), 0.82) for k in m["keys"]}
    if m.get("socket"):
        # The left-side solder tab projects beyond the shell. Recess the opposite corner
        # near the thumb's fan hinge, while supporting the entire land and both fixing pegs.
        from shapely import Polygon

        vertices = [
            (-8.885, -7.4),
            (7.615, -7.4),
            (7.615, 7.4),
            (-7.615, 7.4),
            (-7.615, 1.25),
            (-8.885, -0.02),
        ]
        for k in m["keys"]:
            p = Polygon([xy(k["center"], x, y, k["angle"]) for x, y in vertices])
            items[f"SW{k['sw']}"] = rr(p, 0.62)
    control = box(1.20, 0.30, 37.28, 40.0) if m["side"] == "R" else box(W - 37.28, 0.30, W - 1.20, 40.0)
    from shapely import Polygon
    from shapely.affinity import scale

    body = Polygon(
        [
            (121.5, 34.0),
            (146.8, 34.0),
            (146.8, 61.8),
            (129.6, 79.0),
            (129.6, 85.4),
            (122.25, 85.4),
            (122.25, 65.0),
            (121.5, 64.0),
        ]
    )
    if m["side"] == "R":
        body = scale(body, -1, 1, origin=(W / 2, 0))
    support = control.union(body)
    items["IO"] = rr(
        support.buffer(1.15, join_style="round", quad_segs=6).buffer(-1.15, join_style="mitre"), 1.0
    )
    items["IO"] = io_corner(m, items["IO"], 0.35).simplify(0.001, preserve_topology=True)
    return items


def region(b, extent=0):
    return bar(b, b["t"] - extent, b["t"] + b["arc"] + extent, 2 * HALF_NECK)


def segments(m):
    return [k["bend"] for k in m["keys"] if k["bend"]]
