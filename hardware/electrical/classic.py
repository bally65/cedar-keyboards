"""ANSI-size, five-pin PCB-mount MX. Pico RP2040. 6 physical rows split into two scan banks."""

from collections import defaultdict
import math
from math import floor
from board import dog, point
from options import plated, hole, tr

P = 19.05
PICO_L = "GP0 GP1 GND3 GP2 GP3 GP4 GP5 GND8 GP6 GP7 GP8 GP9 GND13 GP10 GP11 GP12 GP13 GND18 GP14 GP15".split()
PICO_R = "VBUS VSYS GND38 EN 3V3 VREF GP28 AGND GP27 GP26 RUN GP22 GND28 GP21 GP20 GP19 GP18 GND23 GP17 GP16".split()
Y_PINS = "GP28 GP27 GP26 GP22 GP21 GP20 GP19 GP11 GP12 GP13 GP14 GP15".split()
X_PINS = ["GP" + str(v) for v in range(11)]


def layout(n):
    assert n in (61, 87, 104)
    keys = []

    def row(y, origin, items):
        x = origin
        for item in items.split():
            parts = item.split(":")
            width = float(parts[1]) if len(parts) > 1 else 1
            height = float(parts[2]) if len(parts) > 2 else 1
            col = floor(x + width / 2 - 0.001)
            r = int(y + 0.01)
            keys.append(
                dict(
                    code=parts[0],
                    u=width,
                    v=height,
                    x=round(5 + P * (x + width / 2), 4),
                    y=round(27 + P * (y + (height - 1) / 2), 4),
                    r=r,
                    c=col,
                    scan=(r * 2 + col // 11) * 11 + col % 11,
                )
            )
            x += width

    top = 0 if n == 61 else 1.5
    if n != 61:
        row(0, 0, "ESC")
        row(0, 2, "F1 F2 F3 F4")
        row(0, 6.5, "F5 F6 F7 F8")
        row(0, 11, "F9 F10 F11 F12")
        row(0, 15.25, "PRT SCROLL PAUSE")
    row(top, 0, ("ESC" if n == 61 else "GRAVE") + " 1 2 3 4 5 6 7 8 9 0 MINUS EQUAL BSP:2")
    row(top + 1, 0, "TAB:1.5 Q W E R T Y U I O P LB RB BSL:1.5")
    row(top + 2, 0, "CAPS:1.75 A S D F G H J K L SEMI QUOTE ENTER:2.25")
    row(top + 3, 0, "SHIFT:2.25 Z X C V B N M COMMA DOT SLASH RSHIFT:2.75")
    row(top + 4, 0, "CTRL:1.25 GUI:1.25 ALT:1.25 SPACE:6.25 RALT:1.25 FN1:1.25 FN2:1.25 RCTRL:1.25")
    if n != 61:
        row(top, 15.25, "INS HOME PGUP")
        row(top + 1, 15.25, "DEL END PGDN")
        row(top + 3, 16.25, "UP")
        row(top + 4, 15.25, "LEFT DOWN RIGHT")
    if n == 104:
        row(top, 18.5, "NUM NDIV NMUL NSUB")
        row(top + 1, 18.5, "N7 N8 N9 NADD:1:2")
        row(top + 2, 18.5, "N4 N5 N6")
        row(top + 3, 18.5, "N1 N2 N3 NENTER:1:2")
        row(top + 4, 18.5, "N0:2 NDOT")
    keys.sort(key=lambda p: (p["r"], p["x"]))
    assert len(keys) == n and len({k["scan"] for k in keys}) == n
    return keys


def classic_profile(tag):
    n = int(tag[7:])
    top = 0 if n == 61 else 1.5
    w = round(47 + P * {61: 15, 87: 18.25, 104: 22.5}[n], 4)
    h = round(27 + P * (top + 4.5) + 8, 4)
    keys = layout(n)
    mounts = [
        [round(x, 4), round(y, 4)]
        for y in [4.5, h - 4.5]
        for x in [5, (w - 46) * 0.365, (w - 46) * 0.69, w - 47]
    ]
    mounts.append([w - 6.0, round(h - 4.5, 4)])
    # Additional insulated floor supports are located BETWEEN switches, never under contacts.
    support = []
    for k in keys:
        x = k["x"] + P / 2
        y = k["y"]
        if k["u"] != 1 or k["v"] != 1 or k["r"] % 2 == 0:
            continue
        if not any(
            abs(q["x"] - x - P / 2) < 0.001 and q["y"] == y and q["u"] == 1 and q["v"] == 1
            for q in keys
        ):
            continue
        if not any(abs(a - x) < 58 and abs(b - y) < 25 for a, b in support):
            support.append([round(x, 4), y])
    return {
        "id": tag.lower() + "-revB",
        "family": "Classic",
        "analog": False,
        "rows": 5 if n == 61 else 6,
        "columns": {61: 15, 87: 18.25, 104: 22.5}[n],
        "scan_cols": 11,
        "key_count": n,
        "keys": keys,
        "width_mm": w,
        "height_mm": h,
        "unit_mm": P,
        "corner_mm": 3,
        "header_start_y": 1.9,
        "controller_center_x": round(w - 14.5, 4),
        "first_center": [14.525, 27],
        "mounts": mounts,
        "supports": support,
        "hole_mm": 3.4,
        "pcb_mm": 1.6,
        "plate_mm": 0,
        "plate_gap_mm": 0,
        "plate_notch": [round(w - 31, 4), 55],
        "floor_mm": 3.0,
        "below_mm": 6.0,
        "wall_mm": 2.5,
        "clearance_mm": 0.5,
        "column_pins": X_PINS,
        "row_pins": Y_PINS[: 10 if n == 61 else 12],
    }


def physical(cfg):
    w = cfg["width_mm"]
    parts = []
    pads = []
    vias = []
    traces = []
    for side, names in enumerate([PICO_L, PICO_R]):
        for j, p in enumerate(names):
            x = w - 14.5 + (-8.89 if not side else 8.89)
            y = 1.90 + j * 2.54
            net = (
                "C" + str(X_PINS.index(p))
                if p in X_PINS
                else "R" + str(Y_PINS.index(p))
                if p in cfg["row_pins"]
                else ""
            )
            pads.append(plated(40 - j if side else 1 + j, x, y, p, net, 1.70, 1.0, not side and j == 0))
    parts.append(
        dict(ref="U1", kind="Pico", value="Pico RP2040", center=point(w - 14.5, 26.03), pads=pads)
    )
    for i, k in enumerate(cfg["keys"], 1):
        x, y = k["x"], k["y"]
        r, c = divmod(k["scan"], 11)
        pad = [
            plated(1, x + 2.54, y - 5.08, "COL", "C" + str(c), 2.2, 1.5),
            plated(2, x - 3.81, y - 2.54, "SW", "K%03d" % i, 2.2, 1.5),
            hole(x, y, 4.0),
            hole(x - 5.08, y, 1.7),
            hole(x + 5.08, y, 1.7),
        ]
        fp = "MX"
        if k["u"] >= 2:
            d = 50 if k["u"] == 6.25 else 11.9
            for dx in [-d, d]:
                pad.extend([hole(x + dx, y - 7, 3.05), hole(x + dx, y + 8.24, 4.0)])
            fp = "MX625" if d == 50 else "MX200"
        if k["v"] == 2:
            for dy in [-11.9, 11.9]:
                pad.extend([hole(x - 7, y + dy, 3.05), hole(x + 8.24, y + dy, 4.0)])
            fp = "MX2V"
        parts.append(dict(ref=f"SW{i}", kind="MX", value="MX", fp=fp, center=[x, y], pads=pad))
        # Diodes on the back. Large and vertical keys use the same pitch and polarity.
        parts.append(
            dict(
                ref=f"D{i}",
                kind="D35",
                value="1N4148",
                center=point(x, y + 6.35),
                pads=[
                    plated(1, x - 3.81, y + 6.35, "A", "K%03d" % i, 1.65, 0.9),
                    plated(2, x + 3.81, y + 6.35, "K", "R" + str(r), 1.65, 0.9, True),
                ],
            )
        )
        traces.append(tr("K%03d" % i, "F", (x - 3.81, y - 2.54), (x - 3.81, y + 6.35)))
    for i, (x, y) in enumerate(cfg["mounts"], 1):
        parts.append(
            dict(ref="H" + str(i), kind="Mount", value="M3", center=[x, y], pads=[hole(x, y, 3.4)])
        )
    return dict(config=cfg, parts=parts, vias=vias, traces=traces, signal_inner=True)


def fanout(b):
    cfg = b["config"]
    w = cfg["width_mm"]
    ports = {p["net"]: (p["x"], p["y"]) for p in b["parts"][0]["pads"] if p["net"]}
    for i in range(11):
        id = "C" + str(i)
        # The same inner bus accepts two separate rear tracks in the two banks.
        taps = [5 + P * (0.5 + j) + 2.54 for j in (i, i + 11) if any(k["c"] == j for k in cfg["keys"])]
        if not taps:
            continue
        y = 8.40 + i * 0.84
        px, py = ports[id]
        for x in taps:
            b["vias"].append(dict(x=round(x, 4), y=round(y, 4), drill=0.3, od=0.7, net=id))
        lane = w - ([29.7, 28.2, 26.6][i] if i < 3 else 26.6 + (i - 3) * 1.4)
        b["traces"].append(
            tr(
                id,
                "In2",
                *[(x, y) for x in taps[:-1]],
                *dog([(taps[-1], y), (lane, y), (lane, py), (px, py)], 0.45),
            )
        )
    for i in range(len(cfg["row_pins"])):
        id = "R" + str(i)
        rr = i // 2
        ky = 27 + 19.05 * (rr + (0.5 if cfg["key_count"] != 61 and rr > 0 else 0))
        y = ky + (3.15 if i % 2 == 0 else 4.10)
        px, py = ports[id]
        lane = w - 38.5 + 0.99 * i
        xr = w - 40
        if i < 7:
            gy = 1.9 + (4.5 + i) * 2.54
            z = w - 8.1 - 1.9 * i
            b["traces"].append(
                tr(id, "In1", *dog([(xr, y), (lane, y), (lane, gy), (z, gy), (z, py), (px, py)], 0.55))
            )
        else:
            b["traces"].append(tr(id, "In1", *dog([(xr, y), (lane, y), (lane, py), (px, py)], 0.45)))
    return b


def gridroute(b):
    """Route around drill obstacles on a local 0.10 mm grid and keep rows on In1.
    Fixed landmarks preserve wire ordering. KiCad performs the final clearance check.
    """
    import numpy as np
    from skimage.graph import route_through_array
    from skimage.measure import approximate_polygon

    cfg = b["config"]
    W = cfg["width_mm"]
    H = cfg["height_mm"]
    holes = []
    for p in b["parts"]:
        for j, d in enumerate(p["pads"]):
            size = d["od"] / 2
            if d["shape"] == "rect":
                size *= 1.42
            if p["kind"] == "MX" and j >= 5:
                size = max(size, 2.34)
            holes.append((d["x"], d["y"], size, d["net"]))
    holes.extend((v["x"], v["y"], v["od"] / 2, v["net"]) for v in b["vias"])
    existing = defaultdict(list)

    def cache(t):
        pts = t["points"]
        for a, end in zip(pts, pts[1:]):
            existing[t["layer"]].append((a, end, t["net"]))

    for t in b["traces"]:
        cache(t)

    def connect(layer, net, a, end, margin=4):
        x0, y0 = a
        x1, y1 = end
        if a == end:
            return
        lo = max(0.6, math.floor(min(x0, x1) - margin))
        le = max(0.6, math.floor(min(y0, y1) - margin))
        hi = min(W - 0.6, math.ceil(max(x0, x1) + margin))
        ri = min(H - 0.6, math.ceil(max(y0, y1) + margin))
        scale = 10
        nx = int(round((hi - lo) * scale)) + 1
        ny = int(round((ri - le) * scale)) + 1
        cost = np.ones((ny, nx), dtype=np.float64)

        def grid(x, y):
            return (round((y - le) * scale), round((x - lo) * scale))

        def apply(xa, ya, xb, yb, d):
            if (
                max(xa, xb) + d + 0.25 < lo
                or min(xa, xb) - d - 0.25 > hi
                or max(ya, yb) + d + 0.25 < le
                or min(ya, yb) - d - 0.25 > ri
            ):
                return
            iy, ix = grid(min(xa, xb) - d - 0.27, min(ya, yb) - d - 0.27)
            jy, jx = grid(max(xa, xb) + d + 0.27, max(ya, yb) + d + 0.27)
            sy = slice(max(0, iy), min(ny, jy + 1))
            sx = slice(max(0, ix), min(nx, jx + 1))
            if sy.start >= sy.stop or sx.start >= sx.stop:
                return
            y, x = np.ogrid[sy, sx]
            dy = y / scale + le - ya
            dx = x / scale + lo - xa
            u, v = xb - xa, yb - ya
            if abs(u) + abs(v) > 1e-6:
                p = np.clip((u * dx + v * dy) / (u * u + v * v), 0, 1)
                radius = (dx - p * u) ** 2 + (dy - p * v) ** 2
            else:
                radius = dx**2 + dy**2
            sub = cost[sy, sx]
            sub[radius < (d + 0.20) ** 2] += 0.5
            sub[radius < d * d] = np.inf

        for x, y, r, dest in holes:
            if dest == net:
                continue
            apply(x, y, x, y, r + 0.455)
        for m, p, dest in existing[layer]:
            if dest != net:
                apply(*m, *p, 0.59)
        start, stop = grid(*a), grid(*end)
        if layer == "In1":
            # Preserve the two separate channels in the narrow space under each key.
            center = (y0 - le) * scale
            cost += 0.018 * np.abs(np.arange(ny)[:, None] - center)
        try:
            path, costval = route_through_array(cost, start, stop, fully_connected=True, geometric=True)
        except ValueError as err:
            if margin < 8:
                return connect(layer, net, a, end, 8)
            raise ValueError((layer, net, a, end, cost[start], cost[stop])) from err
        if not np.isfinite(costval):
            raise ValueError((layer, net, a, end, "blocked"))
        path = approximate_polygon(np.asarray(path, dtype=float), tolerance=0.55)
        pts = [a] + [point(lo + px / scale, le + py / scale) for py, px in path[1:-1]] + [end]
        t = tr(net, layer, *pts)
        b["traces"].append(t)
        cache(t)

    for c in range(22):
        ids = [k for k in cfg["keys"] if k["c"] == c]
        if not ids:
            continue
        x = 5 + P * (c + 0.5) + 2.54
        y = 8.40 + (c % 11) * 0.84
        for k in ids:
            dest = point(k["x"] + 2.54, k["y"] - 5.08)
            connect("B", "C" + str(c % 11), point(x, y), dest)
            x, y = dest
    for r in range(len(cfg["row_pins"])):
        keys = [k for k in cfg["keys"] if k["scan"] // 11 == r]
        n = "R" + str(r)
        normal = [k for k in keys if k["v"] == 1]
        ky = normal[0]["y"]
        base = ky + (3.15 if r % 2 == 0 else 4.1)
        starts = []
        for k in normal:
            x = k["x"] + 3.81
            starts.append(point(x, base))
            t = tr(n, "In1", (x, base), (x, ky + 6.35))
            b["traces"].append(t)
            cache(t)
        # Straight buses reach all upright switches. Route the final span around
        # the stabilizers of a vertical two-unit numpad key.
        if len(starts) > 1:
            t = tr(n, "In1", *starts)
            b["traces"].append(t)
            cache(t)
        tail = starts[-1]
        for k in keys:
            if k["v"] == 2:
                target = point(k["x"] + 3.81, k["y"] + 6.35)
                connect("In1", n, tail, target, 6)
                tail = target
        connect("In1", n, tail, point(W - 40, base))
    return b


def classic(tag):
    return gridroute(fanout(physical(classic_profile(tag))))


def verify_classic(b, *, routed=True):
    """Check pin numbers, row-bank fanout, key envelopes and the actual standoff keepouts."""

    def need(test, message):
        if not test:
            raise ValueError(message)

    c = b["config"]
    n = c["key_count"]
    parts = {i["ref"]: i for i in b["parts"]}
    need(len(parts) == len(b["parts"]) == 1 + 2 * n + 9, "part count")
    # Physical Pico header numbers, independently from the pin labels used in the router.
    columns = [1, 2, 4, 5, 6, 7, 9, 10, 11, 12, 14]
    rows = [34, 32, 31, 29, 27, 26, 25, 15, 16, 17, 19, 20][: 2 * c["rows"]]
    target = {
        str(pin): kind + str(i)
        for kind, numbers in [("R", rows), ("C", columns)]
        for i, pin in enumerate(numbers)
    }
    pads = parts["U1"]["pads"]
    need({p["pin"]: p["net"] for p in pads if p["net"]} == target and len(pads) == 40, "Pico pinout")
    need(len(c["keys"]) == n and len({p["scan"] for p in c["keys"]}) == n, "scan aliases")
    need(len(c["column_pins"]) == 11 and len(c["row_pins"]) == len(rows), "scan size")
    stab = []
    cap = []
    for i, k in enumerate(c["keys"], 1):
        r, col = divmod(k["scan"], 11)
        need(
            r == 2 * k["r"] + k["c"] // 11 and col == k["c"] % 11 and r < len(rows), "matrix allocation"
        )
        sw, diode = parts["SW" + str(i)], parts["D" + str(i)]
        need([p["net"] for p in sw["pads"][:2]] == [f"C{col}", f"K{i:03d}"], "switch wiring")
        need([p["net"] for p in diode["pads"]] == [f"K{i:03d}", f"R{r}"], "diode wiring")
        need([p["drill"] for p in sw["pads"][:5]] == [1.5, 1.5, 4, 1.7, 1.7], "five-pin MX")
        x, y = k["x"], k["y"]
        need(sw["center"] == [x, y], "switch location")
        w, h = k["u"] * 19.05 / 2, k["v"] * 19.05 / 2
        need(
            x - w > 3
            and x + w < c["controller_center_x"] - 11
            and y - h > 6
            and y + h < c["height_mm"] - 6,
            "envelope",
        )
        for xx, yy, ww, hh in cap:
            need(abs(x - xx) >= w + ww - 0.001 or abs(y - yy) >= h + hh - 0.001, "key overlap")
        cap.append((x, y, w, h))
        holes = sw["pads"][5:]
        if k["u"] >= 2 or k["v"] == 2:
            stab.append(k["code"])
            offsets = {(round(p["x"] - x, 3), round(p["y"] - y, 3), p["drill"]) for p in holes}
            span = 50 if k["code"] == "SPACE" else 11.9
            expected = {(dx, dy, dia) for dx in [-span, span] for dy, dia in [(-7, 3.05), (8.24, 4)]}
            if k["code"] in ("NADD", "NENTER"):
                expected = {(y, x, d) for x, y, d in expected}
            need(offsets == expected and len(holes) == 4, "stabilizer holes " + k["code"])
        else:
            need(not holes, "unexpected holes")
    need(len(stab) == (8 if n == 104 else 5), "stabilizer count")
    obstacles = [p for ref, item in parts.items() if not ref.startswith("H") for p in item["pads"]] + b[
        "vias"
    ]
    margins = []
    for posts, radius in [(c["mounts"], 3.5), (c["supports"], 2.5)]:
        for a in posts:
            margins.extend(math.dist(a, [p["x"], p["y"]]) - radius - p["od"] / 2 for p in obstacles)
            for ref, part in parts.items():
                if ref.startswith("D"):
                    x, y = part["center"]
                    margins.append(
                        math.hypot(max(abs(x - a[0]) - 3.81, 0), max(abs(y - a[1]) - 1.2, 0)) - radius
                    )
    need(min(margins) > 0.4, "standoffs, pads or diode bodies")
    if routed:
        need({t["layer"] for t in b["traces"]} == {"F", "B", "In1", "In2"}, "four signal layers")
    return dict(
        matrix="PASS",
        switches=n,
        stabilizers=stab,
        posts=len(c["supports"]),
        post_margin_mm=round(min(margins), 3),
        physical_measurements=False,
    )
