"""Open Grove42 Flex hand-routed matrix. The only through vias sit in flat regions.
All angles, including the thumb ports, derive from the same unfolded mechanical model.
"""

import math
import flex_layout as f
from options import plated, hole, sm
from grove import COLUMNS, ROWS, BRIDGE
from board import left, right, point, dog

D_Y = 3.65
D_X = 1.575
RAIL = 3.15
OFFSET = 2.95
VIA = 0.60
TRACK = 0.20


def circuit(m, socket=None):
    if bool(m.get("socket")) != bool(socket):
        raise ValueError("Choose matching board and routing profile")
    side = m["side"]
    s = 1 if side == "L" else -1

    shared = side == "L" and not socket

    def X(x):
        return x if s == 1 else f.W - x

    def col(j):
        return "C" + str(j if s == 1 else 11 - j)

    def u(p):
        return (X(p[0]), p[1])

    def axis(k, x, y):
        return f.xy(k["center"], x, y, k["angle"])

    def sig(j):
        return "R" + str(j)

    paths = []
    via = []
    parts = []

    def wire(n, l, *pts, bevel=0):
        ps = []
        for p in pts:
            if not ps or math.dist(p, ps[-1]) > 0.0001:
                ps.append(p)
        if bevel:
            ps = dog(ps, bevel)
        if len(ps) > 1:
            paths.append(dict(net=n, layer=l, width=TRACK, points=[point(*p) for p in ps]))

    def line(n, l, *pts, bevel=0):
        wire(n, l, *map(u, pts), bevel=bevel)

    def jump(net, x, y):
        via.append(dict(net=net, x=round(X(x), 4), y=round(y, 4), od=VIA, drill=0.30))

    def mount(ref, pos):
        parts.append(
            dict(
                ref=ref,
                kind="Mount",
                fp="FlexMount",
                value="M2",
                center=list(pos),
                pads=[hole(*pos, 2.30)],
            )
        )

    for i, p in enumerate(m["bolts"]):
        mount(f"H{i + 1}", p)
    centers = {}
    for k in m["keys"]:
        i = k["sw"]
        x, y = k["center"]
        a = k["angle"]

        def at(dx, dy):
            return axis(k, dx, dy)

        cn = "C" + str(k["c"])
        rn = "R" + str(k["r"])
        kn = f"K{i:02d}"
        loc = [(2.54, -5.08), (-3.81, -2.54), (0, 0), (-5.08, 0), (5.08, 0)]
        pads = [
            plated(1, *at(*loc[0]), "COL", cn, 2.2, 1.50),
            plated(2, *at(*loc[1]), "SW", kn, 2.2, 1.50),
        ]
        pads.extend(hole(*at(*p), d) for p, d in zip(loc[2:], (4.10, 1.80, 1.80)))
        parts.append(
            dict(
                ref=f"SW{i}",
                kind="MX",
                fp="Flex_MX",
                value="MX",
                center=k["center"],
                angle=a,
                local=loc,
                pads=pads,
            )
        )
        dp = [sm(1, *at(-D_X, D_Y), 0.9, 0.95, "A", kn), sm(2, *at(D_X, D_Y), 0.9, 0.95, "K", rn)]
        parts.append(
            dict(
                ref=f"D{i}",
                kind="D35",
                value="1N4148W",
                fp="Flex_SOD123_A1_K2",
                smd=True,
                back=True,
                angle=a,
                center=at(0, D_Y),
                local=[(-D_X, 0), (D_X, 0)],
                pads=dp,
            )
        )
        if socket:
            socket.connect(k, parts[-2], wire, via, cn, kn)
        else:
            wire(kn, "B", at(*loc[1]), at(-3.40, -2.13), at(-3.40, D_Y - 1.825), at(-D_X, D_Y))
        if k["r"] == 1:
            j = k["c"] if s == 1 else 11 - k["c"]
            centers[j] = (X(x), y)
            if socket:
                socket.column(k, wire, cn, 0)
            else:
                wire(
                    cn,
                    "F",
                    at(RAIL, -7.8),
                    at(RAIL, -5.69),
                    at(*loc[0]),
                    at(RAIL, -4.47),
                    at(RAIL, 5.32),
                    at(RAIL, 7.8),
                )
            jump(cn, X(x) + s * RAIL, y + 5.32)
            wire("R1", "B", at(D_X, D_Y), at(D_X, 4.65))
    # Interconnect each finger satellite with a straight pair in the neutral strip.
    for k in m["keys"]:
        if not k["bend"] or k["r"] == 3:
            continue
        b = k["bend"]
        x, y = k["center"]
        sign = 1 if k["r"] == 0 else -1
        cn = "C" + str(k["c"])
        r = sig(k["r"])
        wire(cn, "F", (x + RAIL, b["root"][1] - sign * 7.8), (x + RAIL, y + sign * 7.8))
        wire(
            r,
            "B",
            (x, b["root"][1] - sign * ((7.86 if socket else 7.38) if sign == 1 else 8.68)),
            (x, y + sign * 7.8),
        )

        def branch(n, l, *pts):
            wire(n, l, *[(x + a, y + z) for a, z in pts])

        if sign == 1:
            if socket:
                socket.column(k, wire, cn, 1)
            else:
                branch(cn, "F", (2.54, -5.08), (RAIL, -4.47), (RAIL, 7.8))
            branch(r, "B", (D_X, D_Y), (D_X, 5.0), (0, 6.575), (0, 7.8))
        else:
            if socket:
                socket.column(k, wire, cn, -1)
            else:
                branch(cn, "F", (2.54, -5.08), (RAIL, -5.69), (RAIL, -7.8))
            branch(r, "B", (D_X, D_Y), (3.22, 2.005), (3.22, -1.20), (0, -4.42), (0, -7.8))
    # The six vertical source tracks cross nine back-side buses. Every via is under FR4.
    row_h = [-7.86 if socket else -7.38, 4.65, 8.68]

    def transit(off, j, shift):
        (x0, h), (x1, g) = centers[j], centers[j + 1]
        x = (x0 + x1) / 2 - (1 if g > h else -1) * shift
        d = abs(h - g) * 0.5
        return [(x - d, h + off), (x + d, g + off)]

    last = centers[5][1]
    for row, y0 in enumerate(row_h):
        x0, yh = centers[0]
        pts = [(x0 + (s * D_X if row == 1 else 0), yh + y0)]
        for j in range(5):
            pts.extend(transit(y0, j, (-0.1, -1.1, 0.95)[row]))
            xx, yy = centers[j + 1]
            pts.append((xx + (s * D_X if row == 1 else 0), yy + y0))
        if row == 1:
            pts.extend([(114.70, last + y0), (114.70 + last + y0 - 52.0, 52.0)])
        y = 52.0 if row == 1 else last + y0
        lane = [136.25, 137.65, 139.05][row]
        line(sig(row), "B", *pts, (lane, y))
        jump(sig(row), lane, y)
    for j in range(6):
        n = col(j)
        cx, cy = centers[j]
        x = cx + s * RAIL
        h = 8.10 - 0.52 * j
        pts = [(x, cy + 5.32)]
        if h > 5.4:
            pts.append((x, cy + h))
        for jj in range(j, 5):
            pts.extend(transit(h, jj, 0.20 * (2.5 - j)))
        xa = 116.15 + 0.29 * (5 - j)
        end = 58.7 - j
        pts.extend([(xa, last + h), (xa + (last + h - end), end)])
        lane = 127.3 + 1.42 * j if shared else 134.60 - 1.32 * j
        line(n, "B", *pts, (lane, end), bevel=0.27)
        jump(n, lane, end)
        dest = (
            (f.W - f.PORT_X, 6 + j * 2.54) if shared else (f.W - f.USB_X - 7.62, 1.90 + (5 + j) * 2.54)
        )
        line(n, "F", (lane, end), (lane, dest[1]), dest, bevel=0.64)
        if j >= 3:
            ux = 141.0 + (j - 3) * 1.23
            uy = 62.3 + (j - 3) * 0.50
            xp = 123.45 + (j - 3) * 1.65
            line(n, "B", (lane, end), (ux, end), (ux, uy), (xp, ux + uy - xp), (xp, 83.5), bevel=0.55)
            jump(n, xp, 83.50)
    for j, x in enumerate([136.25, 137.65, 139.05]):
        target = (
            (f.W - f.PORT_X, 6 + (6 + j) * 2.54)
            if shared
            else (f.W - f.USB_X + 7.62, 1.90 + (9 + j) * 2.54)
        )
        line(
            sig(j),
            "F",
            (x, [last + row_h[0], 52.0, last + row_h[2]][j]),
            (x, target[1]),
            target,
            bevel=0.64,
        )
    if socket:
        socket.controller(m, parts)
    else:
        # One ribbon. Pin for pin with the original controller pin map.
        j1 = [plated(i + 1, m["port"], 6 + 2.54 * i, n, n, rect=i == 0) for i, n in enumerate(BRIDGE)]
        parts.append(dict(ref="J1", kind="Link", value="LINK", center=[m["port"], 17.43], pads=j1))
        if side == "R":
            pads = []
            for i, n in enumerate(left + right):
                net = (
                    "C" + str(COLUMNS.index(n))
                    if n in COLUMNS
                    else "R" + str(ROWS.index(n))
                    if n in ROWS
                    else ""
                )
                px = f.USB_X + (-7.62 if i < 13 else 7.62)
                py = 1.90 + 2.54 * (i % 13)
                pads.append(plated(i + 1, px, py, n, net, rect=i == 0))
                if net in BRIDGE:
                    q = j1[BRIDGE.index(net)]
                    wire(net, "B", (q["x"], q["y"]), (q["x"] + 1.25, q["y"]), (px - 1.25, py), (px, py))
            parts.append(
                dict(ref="U1", kind="Module", value="KB2040", center=[f.USB_X, 17.14], pads=pads)
            )
    p = (f.W - f.PORT_X, 6 + 9 * 2.54) if shared else (f.W - f.USB_X + 7.62, 1.9 + 12 * 2.54)
    line("R3", "F", p, (p[0], 39.2), (144.75, 42.13), (144.75, 47))
    jump("R3", 144.75, 47)
    line("R3", "B", (144.75, 47), (144.75, 64), (128.75, 80), (128.75, 89.4), bevel=0.7)
    # The thumb hinges run along the actual chords. Positive local y points toward the palm.
    middle = next(k for k in m["keys"] if k["r"] == 3 and not k["bend"])

    def center(x, y):
        return axis(middle, s * x, y)

    for k in m["keys"]:
        if k["r"] != 3 or not k["bend"]:
            continue
        b = k["bend"]
        d = b["d"]
        sg = 1 if d[0] > 0 else -1
        j = k["c"] if s == 1 else 11 - k["c"]
        sn = 1 if j == 5 else -1

        def tip(x, y):
            return axis(k, x, y)

        def port(t, l):
            return f.point(b["root"], d, t, l * sg)

        def near(l):
            return port(7.7, l)

        def far(l):
            return port(b["blank"] - 7.7, l)

        n = col(j)
        wire(n, "F", near(-OFFSET), far(-OFFSET))
        wire("R3", "B", near(OFFSET), far(OFFSET))
        if socket:
            socket.thumb_end(k, wire, n, sg, far(-OFFSET))
        else:
            wire(n, "F", tip(2.54, -5.08), tip(-sg * 4.9, -5.08), far(-OFFSET))
        wire("R3", "B", tip(D_X, D_Y), tip(D_X, 5.36), tip(-sg * 5.52, 5.36), far(OFFSET), bevel=0.27)
        if socket:
            socket.thumb_fan(middle, wire, n, sn * s, near(-OFFSET))
        else:
            wire(n, "F", near(-OFFSET), center(sn * 6.3, -5.45))
        wire("R3", "B", near(OFFSET), center(sn * 5.22, 5.44), center(s * D_X, 5.44), bevel=0.23)
    wire("R3", "B", center(s * D_X, D_Y), center(s * D_X, 5.44))
    if socket:
        socket.row3(middle, wire, u((128.75, 89.4)))
    else:
        wire(
            "R3",
            "B",
            u((128.75, 89.4)),
            center(6.72, -6.45),
            center(6.72, 2.35),
            center(5.22, 5.44),
            bevel=0.22,
        )
    for j, x in enumerate([123.45, 125.1, 126.75]):
        end = [(-6.3, -5.45), (s * 2.54, -5.08), (6.3, -5.45)][j]
        if socket and j == 1:
            end = (0, -5.08)
        target = center(*end)
        ctl = [
            [(123.45, 87.6), (116.55, 91.36), (112.8, 92.12), (108.2, 92.12)],
            [(125.1, 88.0), (117, 92.40), (X(target[0]), 93.5)],
            [(126.75, 88.7), (119.48, 93.92)],
        ][j]
        wire(col(j + 3), "F", u((x, 83.5)), *map(u, ctl), target, bevel=0.32)
    if socket:
        socket.thumb_middle(middle, wire, col(4))
    conf = dict(
        m["base"],
        id=("Grove42Snap" if socket else "Grove42Flex") + side,
        pcb_mm=f.THICK,
        controller_center_x=m["usb_x"] if socket else f.USB_X,
        link_x=None if socket else m["port"],
        mounts=m["bolts"],
    )
    return dict(config=conf, parts=parts, vias=via, traces=paths)
