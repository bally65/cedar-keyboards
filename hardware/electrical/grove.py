"""Grove42. Board coordinates in mm, viewed from above. Positive angles turn clockwise.

Left J1 carries the six left columns and four common rows. Only the right PCB
has a KB2040. Preserve switch handedness when placing the mirrored key centers.
"""

import math
from board import dog, point
from options import plated, hole, tr

WIDTH, HEIGHT = 158.0, 124.0
PITCH = 19.05
PROFILE = [[0, 12], [55, 0], [WIDTH, 0], [WIDTH, HEIGHT], [114, HEIGHT], [0, 92]]
TOP = [37.0, 35.0, 29.0, 26.0, 29.0, 33.0]
THUMB_CENTER = (92.65, 179.45)
RADIUS = 86.0
BOLTS = [[6, 17], [72, 5.2], [112, 5.2], [20, 91.5], [65, 102.2], [152, 118]]
COLUMNS = "D0 D1 D2 D3 D4 D5 MISO SCK A0 A1 A2 A3".split()
ROWS = "D6 D7 D8 D9".split()
BRIDGE = ["C" + str(i) for i in range(6)] + ["R" + str(i) for i in range(4)]
LEGENDS = """TAB Q W E R T    Y U I O P GUI
ESC A S D F G    H J K L SEMI QUOTE
SHIFT Z X C V B  N M COMMA DOT SLASH ALT
CTRL SPACE FN1   FN2 BSP ENTER""".split()


def rotate(center, a, x, y):
    theta = math.radians(a)
    c, s = math.cos(theta), math.sin(theta)
    return point(center[0] + x * c - y * s, center[1] + x * s + y * c)


def profile(tag):
    if tag not in ("Grove42", "Grove42L", "Grove42R"):
        raise ValueError(tag)
    both = tag == "Grove42"
    side = None if both else tag[-1]

    def mx(x):
        return round(WIDTH - x if side == "R" else x, 4)

    keys = []
    for i, code in enumerate(LEGENDS):
        if i < 36:
            r, c = divmod(i, 12)
            j = c if c < 6 else 11 - c
            x, y = 14.8 + PITCH * j, TOP[j] + r * PITCH
            a = 0
        else:
            r, c = 3, i - 33
            j = c - 3 if c < 6 else 8 - c
            a = j * 15
            x, y = rotate(THUMB_CENTER, a, 0, -RADIUS)
        hand = "L" if c < 6 else "R"
        if side and hand != side:
            continue
        if hand == "R":
            x, a = WIDTH - x, -a
        keys.append(
            dict(
                index=i,
                code=code,
                side=hand,
                r=r,
                c=c,
                scan=r * 12 + c,
                x=round(x, 4),
                y=round(y, 4),
                angle=a,
                u=1,
                v=1,
            )
        )
    return dict(
        id=tag.lower() + "-revC",
        family="Ergo",
        half=side,
        analog=False,
        width_mm=WIDTH,
        height_mm=HEIGHT,
        corner_mm=6,
        unit_mm=PITCH,
        columns=12 if both else 6,
        rows=4,
        key_count=len(keys),
        ergokeys=keys,
        outline=[[mx(x), y] for x, y in PROFILE],
        first_center=[mx(14.8), TOP[0]],
        header_start_y=1.90,
        controller_center_x=28,
        link_x=mx(150),
        mounts=[[mx(x), y] for x, y in BOLTS],
        hole_mm=3.4,
        pcb_mm=1.6,
        plate_mm=1.5,
        plate_gap_mm=3.5,
        plate_notch=[39.0 if side == "R" else 15, 38.5],
        mx_cutout_mm=14.0,
        floor_mm=3.0,
        below_mm=6.0,
        wall_mm=2.5,
        clearance_mm=0.5,
        column_pins=COLUMNS,
        row_pins=ROWS,
        tent_deg=[0, 5, 10],
        thumb_radius_mm=RADIUS,
    )


def rounds(c):
    """Return tangent points for a constant-radius fillet at each polygon vertex."""
    v = c["outline"]
    r = c["corner_mm"]
    result = []
    for i, p in enumerate(v):

        def along(q):
            d = math.dist(p, q)
            return [(q[j] - p[j]) / d for j in range(2)]

        u = along(v[i - 1])
        w = along(v[(i + 1) % len(v)])
        half = math.acos(sum(a * b for a, b in zip(u, w))) / 2
        advance = r / math.tan(half)
        bisector = [u[j] + w[j] for j in range(2)]
        mid = (r / math.sin(half) - r) / math.hypot(*bisector)
        result.append(
            [
                [round(p[j] + scale * vec[j], 6) for j in range(2)]
                for scale, vec in ((advance, u), (mid, bisector), (advance, w))
            ]
        )
    return result


def outline_kicad(c):
    from kicad import coords, line

    nodes = rounds(c)
    edges = []
    for i, (a, m, b) in enumerate(nodes):
        edges.append(line(nodes[i - 1][2], a, "Edge.Cuts", 0.05, "gr_line"))
        edges.append(
            f'(gr_arc (start {coords(a)}) (mid {coords(m)}) (end {coords(b)}) (stroke (width 0.05) (type default)) (layer "Edge.Cuts"))'
        )
    return edges


def generate(tag):
    from board import left, right

    c = profile(tag)
    L = c["half"] == "L"
    if not c["half"]:
        raise ValueError("Select Grove42L or Grove42R for physical output")
    parts = []
    vias = []
    traces = []

    def add(net, layer, *points):
        traces.append(tr(net, layer, *points))

    def corner(net, layer, *points):
        add(net, layer, *dog([p for i, p in enumerate(points) if not i or p != points[i - 1]], 0.45))

    cpu = {}
    if not L:
        pads = []
        for i, n in enumerate(left + right):
            net = (
                "C" + str(COLUMNS.index(n))
                if n in COLUMNS
                else "R" + str(ROWS.index(n))
                if n in ROWS
                else ""
            )
            x, y = point(28 + (-7.62 if i < 13 else 7.62), 1.9 + (i % 13) * 2.54)
            pads.append(plated(i + 1, x, y, n, net, rect=i == 0))
            if net:
                cpu[net] = (x, y)
        parts.append(dict(ref="U1", kind="Module", center=[28, 17.14], value="KB2040", pads=pads))
    jx = c["link_x"]
    link = {n: point(jx, 6 + 2.54 * i) for i, n in enumerate(BRIDGE)}
    parts.append(
        dict(
            ref="J1",
            kind="Link",
            center=[jx, 17.43],
            value="LINK",
            pads=[plated(i + 1, *link[n], n, n, rect=i == 0) for i, n in enumerate(BRIDGE)],
        )
    )
    if not L:
        for net, p in link.items():
            q = cpu[net]
            add(net, "F", p, (10.2, p[1]), (16.9, q[1]), q)
    switches = {}
    for k in c["ergokeys"]:
        i = k["index"] + 1
        x, y = k["x"], k["y"]
        a = k["angle"]

        def xy(dx, dy):
            return rotate((x, y), a, dx, dy)

        col, row = "C" + str(k["c"]), "R" + str(k["r"])
        net = "K%02d" % i
        swloc = [(2.54, -5.08), (-3.81, -2.54), (0, 0), (-5.08, 0), (5.08, 0)]
        dloc = [(-3.81, 0), (3.81, 0)]
        sw = [
            plated(1, *xy(*swloc[0]), "COL", col, 2.2, 1.5),
            plated(2, *xy(*swloc[1]), "SW", net, 2.2, 1.5),
        ]
        sw.extend(hole(*xy(*p), d) for p, d in zip(swloc[2:], [4.0, 1.7, 1.7]))
        parts.append(
            dict(ref=f"SW{i}", kind="MX", value="MX", center=[x, y], angle=a, local=swloc, pads=sw)
        )
        da = xy(-3.81, 6.35)
        dc = xy(3.81, 6.35)
        parts.append(
            dict(
                ref=f"D{i}",
                kind="D35",
                value="1N4148",
                center=xy(0, 6.35),
                angle=a,
                local=dloc,
                pads=[plated(1, *da, "A", net, 1.65, 0.90), plated(2, *dc, "K", row, 1.65, 0.90, True)],
            )
        )
        station = xy(3.81, 9.0)
        add(net, "F", xy(-3.81, -2.54), da)
        add(row, "F", dc, station)
        switches[(k["r"], k["c"])] = (xy(*swloc[0]), station, k)
    for i, (x, y) in enumerate(c["mounts"], 1):
        parts.append(dict(ref=f"H{i}", kind="Mount", value="M3", center=[x, y], pads=[hole(x, y, 3.4)]))
    # Six vertical column trunks per half. All thumb returns stay on the rear copper.
    for j in range(6):
        col = j if L else 11 - j
        net = f"C{col}"
        contacts = [switches[r, col][0] for r in range(3)]
        x = contacts[0][0]
        y = round(14.6 + 0.82 * j, 4)
        vias.append(dict(net=net, x=x, y=y, drill=0.3, od=0.70))
        add(net, "B", (x, y), *contacts)
        if j >= 3:
            dest = switches[3, col][0]
            sy = switches[2, col][2]["y"] + 10.0
            corner(net, "B", contacts[-1], (x, sy), (dest[0], dest[1] - 3.3), dest)
        if L:
            z = 129 + 1.9 * j
            corner(net, "F", (x, y), (z, y), (z, link[net][1]), link[net])
        elif j == 0:
            add(net, "F", (x, y), cpu[net])
        else:
            z = 37.8 + 0.95 * j
            corner(net, "F", (x, y), (z, y), (z, cpu[net][1]), cpu[net])
    # Each horizontal rail changes heights between switch bodies. Route the lower
    # rail around the thumb fan, leaving an uninterrupted center for each stem.
    for r in range(4):
        net = f"R{r}"
        ids = sorted(cc for rr, cc in switches if rr == r)
        rail = [switches[r, cc][1] for cc in ids]
        if r < 3:
            for i in range(len(rail) - 1):
                a, z = rail[i], rail[i + 1]
                mid = (a[0] + z[0]) / 2 - 3.81
                half = abs(z[1] - a[1]) / 2
                if half:
                    corner(net, "F", a, (mid - half, a[1]), (mid + half, z[1]), z)
                else:
                    add(net, "F", a, z)
        else:
            add(net, "F", *rail)
        k = rail[-1] if L else rail[0]
        if L:
            sx = [119, 122, 125, 146.8][r]
            corner(net, "F", k, (sx, k[1]), (sx, link[net][1]), link[net])
        else:
            sx = [31, 28, 25, 22.8][r]
            src = cpu[net]
            if r != 3:
                corner(net, "F", src, (sx, src[1]), (sx, k[1]), k)
            else:
                thumb = switches[3, 6][2]
                pre = rotate((thumb["x"], thumb["y"]), thumb["angle"], -9, 9)
                corner(net, "F", src, (sx, src[1]), (sx, 38), (13.2, 38), (13.2, pre[1]), pre, k)
    return dict(config=c, parts=parts, traces=traces, vias=vias)
