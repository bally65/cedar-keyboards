"""Analog magnetic boards. Use TI TMAG5253BA4IQDMRR, DMR X2SON on the BACK.
Four-layer stack F (EN), In1 (GND), In2 (3V3), B (analog and local power).
The EP is soldered but isolated. A separate 0603 bypass is provided at each IC.
"""

from board import point, dog, left, right


def magnetic(cfg):
    parts = []
    vias = []
    traces = []
    nc, nr = cfg["columns"], cfg["rows"]
    delta = 264 - cfg["width_mm"]
    pitch = cfg["unit_mm"]

    def route(net, layer, *coords, width=0.22):
        traces.append(dict(net=net, layer=layer, width=width, points=[point(*p) for p in coords]))

    def via(net, x, y):
        x, y = point(x, y)
        vias.append(dict(net=net, x=x, y=y, od=0.65, drill=0.30))

    def th(i, x, y, name, net):
        return dict(
            pin=str(i),
            label=name,
            x=round(x, 4),
            y=round(y, 4),
            net=net,
            drill=1.0,
            od=1.7,
            shape="rect" if i == 1 else "circle",
        )

    def hole(x, y, d):
        return dict(
            pin="", label="", net="", x=round(x, 4), y=round(y, 4), drill=d, od=d, shape="circle"
        )

    def sm(i, x, y, w, h, lab, n):
        return dict(pin=str(i), label=lab, net=n, x=round(x, 4), y=round(y, 4), w=w, h=h)

    def nets(pin):
        if pin.startswith("GND"):
            return "GND"
        if pin == "3V3":
            return "VCC"
        if pin in cfg["column_pins"]:
            return "E" + str(cfg["column_pins"].index(pin))
        if pin in cfg["row_pins"]:
            return "Y" + str(cfg["row_pins"].index(pin))
        return ""

    cx = cfg["controller_center_x"]
    pads = [
        th(
            1 + j + side * 13,
            cx + (-7.62 if not side else 7.62),
            cfg["header_start_y"] + j * 2.54,
            n,
            nets(n),
        )
        for side, lst in enumerate([left, right])
        for j, n in enumerate(lst)
    ]
    parts.append(dict(ref="U1", value="KB2040", kind="Module", center=point(cx, 17.14), pads=pads))
    headers = {p["net"]: (p["x"], p["y"]) for p in pads if p["net"]}
    for r in range(nr):
        line = []
        for c in range(nc):
            i = r * nc + c + 1
            x, y = point(cfg["first_center"][0] + pitch * c, cfg["first_center"][1] + pitch * r)
            en = "E" + str(c)
            adc = "Y" + str(r)
            parts.append(
                dict(
                    ref=f"SW{i}",
                    kind="Magnetic",
                    value="KS-20T",
                    center=[x, y],
                    pads=[hole(x - 5.08, y, 1.7), hole(x + 5.08, y, 1.7)],
                )
            )
            # Device top view (looking at back of board): pin 1 top left.
            # Coordinates are from FRONT, so pin 1 is to the right in the PCB file.
            parts.append(
                dict(
                    ref="U" + str(i + 1),
                    kind="Hall",
                    value="TMAG5253BA4",
                    smd=True,
                    back=True,
                    center=[x, y],
                    pads=[
                        sm(1, x + 0.25, y - 0.70, 0.22, 0.4, "VCC", "VCC"),
                        sm(2, x + 0.25, y + 0.70, 0.22, 0.4, "GND", "GND"),
                        sm(3, x - 0.25, y + 0.70, 0.22, 0.4, "EN", en),
                        sm(4, x - 0.25, y - 0.70, 0.22, 0.4, "OUT", adc),
                        sm(5, x, y, 0.8, 0.6, "EP", ""),
                    ],
                )
            )
            parts.append(
                dict(
                    ref="C" + str(i),
                    kind="Cap",
                    value="100n",
                    smd=True,
                    back=True,
                    center=point(x + 2.18, y),
                    pads=[
                        sm(1, x + 2.18, y - 0.8, 0.9, 0.9, "1", "VCC"),
                        sm(2, x + 2.18, y + 0.8, 0.9, 0.9, "2", "GND"),
                    ],
                )
            )
            for net, sign in [("GND", 1), ("VCC", -1)]:
                via(net, x + 3.32, y + sign * 0.80)
                route(
                    net,
                    "B",
                    (x + 0.25, y + sign * 0.7),
                    (x + 0.35, y + sign * 0.8),
                    (x + 2.18, y + sign * 0.8),
                    (x + 3.32, y + sign * 0.8),
                    width=0.20,
                )
            route(en, "B", (x - 0.25, y + 0.70), (x - 0.25, y + 1.65), (x - 1.7, y + 3.1), width=0.20)
            via(en, x - 1.7, y + 3.1)
            route(
                adc,
                "B",
                (x - 0.25, y - 0.7),
                (x - 0.25, y - 1.8),
                (x - 1.6, y - 3.15),
                (x - 1.6, y - 4.4),
                width=0.2,
            )
            line.append(point(x - 1.60, y - 4.4))
            if r == 0:
                parts.append(
                    dict(
                        ref="R" + str(c + 1),
                        kind="Pull",
                        value="10k",
                        smd=True,
                        back=True,
                        center=point(x - 3.65, y + 3.1),
                        pads=[
                            sm(1, x - 2.85, y + 3.1, 0.9, 0.9, "1", en),
                            sm(2, x - 4.45, y + 3.1, 0.9, 0.9, "2", "GND"),
                        ],
                    )
                )
                route(en, "B", (x - 1.7, y + 3.1), (x - 2.85, y + 3.1))
                route("GND", "B", (x - 4.45, y + 3.1), (x - 5.65, y + 3.1))
                via("GND", x - 5.65, y + 3.1)
        ax = [226.5, 230.6, 232.45, 234.3][r] - delta
        ay = y - 4.4
        route(adc, "B", *line, (ax, ay))
        via(adc, ax, ay)
        hx, hy = headers[adc]
        gap = hy - 1.27
        route(
            adc,
            "F",
            *dog([(ax, ay), (ax, gap), (244.95 - delta, gap)], 0.55),
            (246.22 - delta, hy),
            (hx, hy),
        )
    for c in range(nc):
        en = "E" + str(c)
        x = cfg["first_center"][0] + pitch * c - 1.7
        by = round(8.4 + 0.82 * c, 4)
        via(en, x, by)
        route(en, "F", (x, by), *[(x, cfg["first_center"][1] + pitch * r + 3.1) for r in range(nr)])
        tx, ty = headers[en]
        lane = [238.2, 240.1, 241, 239.8, 238.6, 237.4, 236.2, 235, 233.8, 232.6, 231.4, 230.2][
            c
        ] - delta
        if c < 10:
            route(en, "B", *dog([(x, by), (lane, by), (lane, ty), (tx, ty)]))
        else:
            y = 34.2 + (c - 10) * 1.0
            turn = 249 + 2.5 * (c - 10) - delta
            route(en, "B", *dog([(x, by), (lane, by), (lane, y), (turn, y), (turn, ty), (tx, ty)]))
    x, y = headers["VCC"]
    parts.append(
        dict(
            ref="C" + str(nc * nr + 1),
            kind="Bulk",
            smd=True,
            back=True,
            center=point(x - 4.3, y),
            value="4u7",
            pads=[sm(1, x - 3.3, y, 1.0, 1.35, "1", "VCC"), sm(2, x - 5.3, y, 1.0, 1.35, "2", "GND")],
        )
    )
    route("VCC", "B", (x, y), (x - 3.3, y), width=0.5)
    via("GND", x - 6.57, y)
    route("GND", "B", (x - 5.3, y), (x - 6.57, y), width=0.5)
    for i, (mx, my) in enumerate(cfg["mounts"], 1):
        parts.append(
            dict(
                ref=f"H{i}",
                kind="Mount",
                value="M3",
                center=[mx, my],
                pads=[hole(mx, my, cfg["hole_mm"])],
            )
        )
    return dict(
        schema="cedar48-board-v1",
        config=cfg,
        parts=parts,
        traces=traces,
        vias=vias,
        planes={"In1.Cu": "GND", "In2.Cu": "VCC"},
    )
