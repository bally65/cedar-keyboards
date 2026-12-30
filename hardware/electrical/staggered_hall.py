"""Flux61. A staggered 3 x 21 magnetic scan on a first-generation Raspberry Pi Pico."""

from board import dog, point
from classic import classic_profile, physical
from magnetic import sensor
from options import sm, tr


def flux_profile():
    p = classic_profile("Classic61")
    p.update(
        id="flux61-revB",
        family="Hall",
        analog=True,
        column_pins=["GP" + str(i) for i in range(21)],
        row_pins=["GP28", "GP27", "GP26"],
        scan_cols=21,
        plate_mm=1.5,
        plate_gap_mm=3.5,
        pcb_mm=1.2,
        mx_cutout_mm=14.0,
        stabilizer_window=[7, 16.5, 0.4],
    )
    # Depth includes an extra 7 mm for the second bank's seven enable lines.
    for _, a in enumerate(p["mounts"]):
        if a[1] > 100:
            a[1] += 7
    p["height_mm"] = round(p["height_mm"] + 7, 4)
    index = [0] * 5
    for k in p["keys"]:
        r = k["r"]
        j = index[r]
        index[r] += 1
        if r < 3:
            channel, enable = r, j
        elif r == 3:
            channel, enable = (0, j + 14) if j < 7 else (1, j + 7)
        else:
            channel, enable = (2, j + 14) if j < 7 else (1, 19)
        k["scan"] = channel * 21 + enable
    if sorted(set(k["scan"] for k in p["keys"])) != [i for i in range(63) if i not in (41, 55)]:
        raise ValueError("unexpected scan map")
    return p


def flux61():
    c = flux_profile()
    template = physical(c)
    controller = template["parts"][0]
    parts = [controller]
    traces = []
    vias = []
    for p in controller["pads"]:
        name = p["label"]
        if name.startswith("GND"):
            p["net"] = "GND"
        elif name == "3V3":
            p["net"] = "VCC"
        elif name in c["row_pins"]:
            p["net"] = "Y" + str(c["row_pins"].index(name))
        elif name in c["column_pins"]:
            p["net"] = "E" + str(c["column_pins"].index(name))
        else:
            p["net"] = ""
    header = {p["net"]: (p["x"], p["y"]) for p in controller["pads"] if p["net"]}

    def route(net, layer, *coords, width=0.22):
        t = tr(net, layer, *coords)
        t["width"] = width
        traces.append(t)

    def via(net, x, y):
        x, y = point(x, y)
        vias.append(dict(net=net, x=x, y=y, drill=0.30, od=0.65))
        return (x, y)

    def path(net, layer, *pts):
        route(net, layer, *dog(pts, 0.43))

    groups = [[] for _ in range(5)]
    switches = {p["ref"]: p for p in template["parts"] if p["kind"] == "MX"}
    used = set()
    for i, k in enumerate(c["keys"], 1):
        row, en = divmod(k["scan"], 21)
        x, y = k["x"], k["y"]
        start = len(parts)
        sensor(
            parts, via, route, i, x, y, "E" + str(en), "Y" + str(row), en + 1 if en not in used else 0
        )
        used.add(en)
        sw = switches["SW" + str(i)]
        if len(sw["pads"]) > 5:
            parts[start]["fp"] = "Hall" + sw["fp"][2:]
            parts[start]["pads"].extend(sw["pads"][5:])
        groups[k["r"]].append(
            (point(x - 1.6, y - 4.4), point(x - 1.7, y + 3.1), "Y" + str(row), "E" + str(en), k["code"])
        )
    # The first three rows occupy three continuous analogue rails.
    for row in range(3):
        key = "Y" + str(row)
        pts = [t[0] for t in groups[row]]
        av = via(key, 293 + 1.2 * row, pts[-1][1])
        route(key, "B", *pts, av)
        tx, ty = header[key]
        path(key, "F", av, (av[0], ty - 1.27), (311.0, ty - 1.27), (312.27, ty), (tx, ty))
    # Join the bottom keys to their analogue rails outside the sensor cells.
    for row, start, stop, x in [(0, 0, 7, 2.8), (2, 0, 7, 4.1)]:
        pts = [k[0] for k in groups[3 if row == 0 else 4][start:stop]]
        a = groups[row][0][0]
        if row == 2:
            top = via("Y2", x, 76.6)
            bottom = via("Y2", x, 82.4)
            path("Y2", "B", a, (x, a[1]), top)
            route("Y2", "F", top, bottom)
            path("Y2", "B", bottom, (x, pts[0][1]), *pts)
        else:
            path("Y0", "B", a, (x, a[1]), (x, pts[0][1]), *pts)
    tail = groups[3][7:]
    rest = groups[4][-1][0]
    x = 291.1
    route("Y1", "B", *[t[0] for t in tail], (x, tail[-1][0][1]))
    upper = via("Y1", x, 57.6)
    lower = via("Y1", x, 64.1)
    route("Y1", "B", (x, groups[1][-1][0][1]), upper)
    route("Y1", "F", upper, lower)
    path("Y1", "B", lower, (x, rest[1]), rest)
    # Direct enable runs for the top three physical rows.
    for e in range(14):
        key = "E" + str(e)
        pts = [g[e][1] for g in groups[:3] if len(g) > e]
        y = 8.30 + 0.74 * e
        start = via(key, pts[0][0], y)
        route(key, "F", start, pts[0])
        for a, b in zip(pts, pts[1:]):
            path(key, "F", a, (a[0], a[1] + 3), (b[0], a[1] + 3), b)
        tx, ty = header[key]
        lane = 304.3 + 1.02 * e if e < 3 else 306.9 - 0.82 * (e - 3)
        path(key, "B", start, (lane, y), (lane, ty), (tx, ty))
    # Keep lower enable fanout below the spacebar and return to the Pico along the right edge.
    for e in range(14, 21):
        key = "E" + str(e)
        j = e - 14
        y = 114.85 + 0.73 * j
        taps = []
        for _, a, _, en, code in groups[3] + groups[4]:
            if key != en:
                continue
            x = {"B": 128.2, "SLASH": 223.9}.get(code, a[0])
            end = via(key, x, y)
            taps.append(end)
            if x != a[0]:
                path(key, "F", a, (a[0], a[1] + 3), (x, a[1] + 3), end)
            else:
                route(key, "F", a, end)
        lane = 297 + 1.13 * j
        end = via(key, lane, y)
        route(key, "B", *sorted(taps), end)
        tx, ty = header[key]
        if j < 2:
            path(key, "F", end, (lane, ty), (tx, ty))
        else:
            turn = tx if j == 2 else 328.60 + (j - 3) * 0.62
            bend = 55 + 1.28 * (j - 2)
            corners = [end, (lane, bend), (turn, bend), (turn, ty)]
            if turn != tx:
                corners.append((tx, ty))
            path(key, "F", *corners)
    x, y = header["VCC"]
    parts.append(
        dict(
            ref="C62",
            kind="Bulk",
            smd=True,
            back=True,
            center=point(x - 4.3, y),
            value="4u7",
            pads=[sm(1, x - 3.3, y, 1, 1.35, "1", "VCC"), sm(2, x - 5.3, y, 1, 1.35, "2", "GND")],
        )
    )
    route("VCC", "B", (x, y), (x - 3.3, y), width=0.5)
    route("GND", "B", (x - 5.3, y), via("GND", x - 6.57, y), width=0.5)
    parts.extend(p for p in template["parts"] if p["kind"] == "Mount")
    return dict(
        config=c, parts=parts, traces=traces, vias=vias, planes={"In1.Cu": "GND", "In2.Cu": "VCC"}
    )


def verify_flux61(b):
    """Reconstruct channel and select from the placed sensor pins and protect the board supports."""
    from math import dist, hypot
    from collections import Counter

    def require(test, message):
        if not test:
            raise ValueError(message)

    c = b["config"]
    d = {v["ref"]: v for v in b["parts"]}
    counts = Counter(x["kind"] for x in b["parts"])
    require(
        len(d) == len(b["parts"])
        and counts == Counter(Pico=1, Hall=61, Cap=61, Magnetic=61, Bulk=1, Pull=21, Mount=9),
        "Flux61 parts",
    )
    pads = {int(p["pin"]): p["net"] for p in d["U1"]["pads"]}
    selects = [1, 2, 4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 16, 17, 19, 20, 21, 22, 24, 25, 26]
    require([pads[i] for i in selects] == ["E" + str(i) for i in range(21)], "enable pins")
    require([pads[i] for i in (34, 32, 31)] == ["Y0", "Y1", "Y2"], "ADC pins")
    require(pads[36] == "VCC" and all(pads[i] == "GND" for i in (3, 8, 13, 18, 23, 28, 38)), "power")
    require(all(not pads[i] for i in (27, 29, 30, 33, 35, 37, 39, 40)), "other header pads")
    require(b["planes"] == {"In1.Cu": "GND", "In2.Cu": "VCC"}, "internal planes")

    def nets(ref):
        return [p["net"] for p in d[ref]["pads"]]

    for i in range(21):
        require(nets(f"R{i + 1}") == [f"E{i}", "GND"], "enable pulldown")
    require(nets("C62") == ["VCC", "GND"], "bulk")
    occupied = set()
    for i, k in enumerate(c["keys"], 1):
        sw = d[f"SW{i}"]
        u = d[f"U{i + 1}"]
        require(u.get("back") and u["center"] == sw["center"] == [k["x"], k["y"]], "Hall alignment")
        p = u["pads"][0]
        require(p["x"] > k["x"] and p["y"] < k["y"], "sensor orientation")
        require(nets(f"C{i}") == ["VCC", "GND"], "sensor bypass")
        n = nets(f"U{i + 1}")
        require(
            n[:2] == ["VCC", "GND"] and n[4] == "" and n[2][0] == "E" and n[3][0] == "Y",
            "sensor circuit",
        )
        index = int(n[3][1:]) * 21 + int(n[2][1:])
        require(index == k["scan"] and index not in occupied, "duplicate or mismatched sensor")
        occupied.add(index)
        holes = sw["pads"]
        require(len(holes) == (6 if k["u"] >= 2 else 2), "stabilizer drill count")
        require(
            [round(a["x"] - k["x"], 2) for a in holes[:2]] == [-5.08, 5.08], "switch post locations"
        )
        require(all(a["drill"] == 1.7 for a in holes[:2]), "switch holes")
        if len(holes) > 2:
            dx = 50 if k["u"] == 6.25 else 11.9
            require(
                {(round(a["x"] - k["x"], 3), round(a["y"] - k["y"], 3), a["drill"]) for a in holes[2:]}
                == {
                    (side, height, dia) for side in (-dx, dx) for height, dia in [(-7, 3.05), (8.24, 4)]
                },
                "stabilizer spacing",
            )
    require(set(range(63)) - occupied == {41, 55}, "unused channels")
    obstacles = [p for item in b["parts"] if item["kind"] != "Mount" for p in item["pads"]] + b["vias"]
    clearance = min(
        dist(a, (p["x"], p["y"])) - r - p.get("od", hypot(p.get("w", 0), p.get("h", 0))) / 2
        for pts, r in [(c["supports"], 2.5), (c["mounts"], 3.5)]
        for a in pts
        for p in obstacles
    )
    require(clearance > 0.4, "post clearance")
    return dict(
        matrix="PASS",
        sensor_count=61,
        selects=21,
        unused_scan_positions=[41, 55],
        post_margin_mm=round(clearance, 3),
        physical_measurements=False,
    )
