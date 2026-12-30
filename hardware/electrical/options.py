"""Retrofit the passive key grid for SMD sockets, a touch pad or two passive-wired halves."""

from board import generate, point, dog


def plated(i, x, y, name, net, od=1.7, drill=1.0, rect=False):
    return dict(
        pin=str(i),
        label=name,
        net=net,
        x=round(x, 4),
        y=round(y, 4),
        od=od,
        drill=drill,
        shape="rect" if rect else "circle",
    )


def hole(x, y, drill):
    return plated("", x, y, "", "", drill, drill)


def sm(i, x, y, w, h, label, net):
    return dict(pin=str(i), label=label, net=net, x=round(x, 4), y=round(y, 4), w=w, h=h)


def tr(net, layer, *xy):
    return dict(net=net, layer=layer, width=0.25, points=[point(*p) for p in xy])


def hot(cfg):
    b = generate("Cedar" + str(cfg["rows"] * cfg["columns"]))
    b["config"] = cfg
    k = cfg["columns"]
    b["traces"] = [e for e in b["traces"] if e["net"].startswith("R")]
    for item in b["parts"]:
        if item["kind"] != "MX":
            continue
        x, y = item["center"]
        a, z, *holes = item["pads"]
        item.update(
            kind="Socket",
            back=True,
            smd=True,
            value="MX socket",
            pads=[
                sm(1, x + 5.842, y - 5.08, 2.55, 2.5, "COL", a["net"]),
                sm(2, x - 7.085, y - 2.54, 2.55, 2.5, "SW", z["net"]),
                *holes,
                hole(a["x"], a["y"], 3.05),
                hole(z["x"], z["y"], 3.05),
            ],
        )
        b["traces"].append(
            tr(
                z["net"],
                "B",
                (x - 7.085, y - 2.54),
                (x - 7.085, y + 2.25),
                (x - 3.81, y + 5.525),
                (x - 3.81, y + 6.35),
            )
        )
        b["traces"].append(tr(a["net"], "B", (x + 5.842, y - 5.08), (x + 6.65, y - 5.08)))
    parent = generate("Cedar" + str(k * cfg["rows"]))
    for v in b["vias"]:
        col = v["net"]
        v["x"] = round(v["x"] + 6.65 - 2.54, 4)
        for t in parent["traces"]:
            if t["net"] != col:
                continue
            t["points"] = [
                point(v["x"] if t["layer"] == "B" or j == 0 else x, y)
                for j, (x, y) in enumerate(t["points"])
            ]
            if k == 12 and col == "C11" and t["layer"] == "F":
                hx, hy = t["points"][-1]
                t = tr(
                    col, "F", *dog([(v["x"], v["y"]), (230.99, v["y"]), (230.99, hy), (hx, hy)], 0.25)
                )
            b["traces"].append(t)
    return b


def touch(cfg):
    base = generate("Cedar12")
    u = base["parts"][0]
    ids = cfg["touch_pins"]
    for p in u["pads"]:
        l = p["label"]
        p["net"] = "T" + str(ids.index(l)) if l in ids else "GND" if l.startswith("GND") else ""
    parts = [u] + [t for t in base["parts"] if t["kind"] == "Mount"]
    vias = []
    traces = []

    # Traces go below each 13.5 mm insulated electrode. The rear resistor goes to
    # the horizontal ground rail on the front via its own grounded via.
    def via(net, x, y):
        vias.append(dict(net=net, x=round(x, 4), y=round(y, 4), drill=0.30, od=0.70))

    for r in range(3):
        rail = []
        for c in range(4):
            i = r * 4 + c
            net = "T" + str(i)
            j = 3 * c + r
            x = 14.2 + 19.05 * c
            y = 25 + 19.05 * r
            sx = x + (-3.55, 0, 3.55)[r]
            # Stagger the individual sense buses and fan them out at the top.
            by = 8.4 + 0.79 * j
            target = next(a for a in u["pads"] if a["net"] == net)
            parts.append(
                dict(
                    ref="TP" + str(i + 1),
                    value="Touch",
                    kind="Electrode",
                    smd=True,
                    center=point(x, y),
                    pads=[sm(1, x, y, 13.5, 13.5, "TOUCH", net)],
                )
            )
            parts.append(
                dict(
                    ref="R" + str(i + 1),
                    value="1M",
                    kind="SenseR",
                    smd=True,
                    back=True,
                    center=point(sx, y + 4.2),
                    pads=[
                        sm(1, sx, y + 3.4, 0.90, 0.90, "1", net),
                        sm(2, sx, y + 5.0, 0.90, 0.90, "2", "GND"),
                    ],
                )
            )
            via(net, sx, y)
            via(net, sx, by)
            via("GND", sx, y + 8.58)
            traces.append(tr(net, "B", (sx, by), (sx, y), (sx, y + 3.4)))
            traces.append(tr("GND", "B", (sx, y + 5.0), (sx, y + 8.58)))
            rail.append((sx, y + 8.58))
            # Connector order follows the same indirect fanout as a full-width board.
            lane = [85.8, 87.7, 88.6, 87.4, 86.2, 85, 83.8, 82.6, 81.4, 80.5, 79.6, 78.75][j]
            xx, yy = target["x"], target["y"]
            if j in (2, 3):
                gap = yy - 3.81
                traces.append(
                    tr(
                        net,
                        "F",
                        *dog([(sx, by), (lane, by), (lane, gap), (92.55, gap)]),
                        (96.36, yy),
                        (xx, yy),
                    )
                )
            else:
                traces.append(tr(net, "F", *dog([(sx, by), (lane, by), (lane, yy), (xx, yy)])))
        traces.append(tr("GND", "F", *rail, (109.6, y + 8.58)))
    traces += [
        tr("GND", "F", (106.22, 6.98), (109.6, 6.98), (109.6, 33.58), (109.6, 52.63), (109.6, 71.68)),
        tr("GND", "B", (90.98, 9.52), (90.98, 12.06)),
        tr("GND", "B", (90.98, 9.52), (93.52, 6.98), (106.22, 6.98)),
    ]
    return dict(schema="cedar48-board-v1", config=cfg, parts=parts, traces=traces, vias=vias)


def split(cfg):
    side = cfg["half"]
    left = side == "L"
    base = generate("Cedar48")
    xdelta = 0 if left else -96.3
    parts = []
    traces = []
    vias = []
    names = [f"C{i}" for i in range(6)] + [f"R{i}" for i in range(4)]
    jx = 128 if left else 8
    if not left:
        u = base["parts"][0]
        u["center"][0] = round(u["center"][0] + xdelta, 4)
        for p in u["pads"]:
            p["x"] = round(p["x"] + xdelta, 4)
        parts.append(u)
    parts.append(
        dict(
            ref="J1",
            value="LINK",
            kind="Link",
            center=[jx, 17.43],
            pads=[
                plated(i + 1, jx, 6 + 2.54 * i, net, net, rect=i == 0) for i, net in enumerate(names)
            ],
        )
    )
    for p in base["parts"]:
        if p["kind"] not in ("MX", "D35"):
            continue
        i = int(p["ref"].lstrip("SWD")) - 1
        if (i % 12 < 6) != left:
            continue
        x, y = p["center"]
        p["center"] = point(x + xdelta, y)
        for pad in p["pads"]:
            pad["x"] = round(pad["x"] + xdelta, 4)
        if p["kind"] == "D35":
            a, b = p["pads"]
            traces.append(tr(a["net"], "F", (a["x"], a["y"] - 8.89), (a["x"], a["y"])))
            traces.append(tr(b["net"], "F", (b["x"], b["y"]), (b["x"], b["y"] + 2.65)))
        parts.append(p)
    for i, (x, y) in enumerate(cfg["mounts"], 1):
        parts.append(
            dict(ref="H" + str(i), kind="Mount", center=[x, y], value="M3", pads=[hole(x, y, 3.4)])
        )
    for c in range(12):
        net = f"C{c}"
        by = 8.4 + 0.82 * c
        t = next(a for a in base["traces"] if a["net"] == net and a["layer"] == "F")
        if (c < 6) == left:
            v = base["vias"][c].copy()
            v["x"] = round(v["x"] + xdelta, 4)
            vias.append(v)
            traces.append(
                tr(net, "B", (v["x"], by), *[(v["x"], 25 + r * 19.05 - 5.08) for r in range(4)])
            )
        if left and c < 6:
            lane = [119, 120.4, 125, 123.7, 122.4, 121.1][c]
            target = 6 + 2.54 * c
            traces.append(tr(net, "F", *dog([(v["x"], by), (lane, by), (lane, target), (jx, target)])))
        if not left:
            tail = [point(x + xdelta, y) for x, y in t["points"]]
            if c < 6:
                lane = [14.4, 12.7, 11.7, 12.9, 14.1, 15.3][c]
                start = 6 + c * 2.54
                tail = dog([(jx, start), (lane, start), (lane, by), (26, by)]) + tail[1:]
            traces.append(tr(net, "F", *tail))
    for r in range(4):
        y = 34 + r * 19.05
        port = 6 + (6 + r) * 2.54
        path = [(cfg["first_center"][0] + 19.05 * c + 3.81, y) for c in range(6)]
        if left:
            lane = 116.5 + 2 * r
            traces.append(
                tr(f"R{r}", "F", *path[:-1], *dog([path[-1], (lane, y), (lane, port), (jx, port)]))
            )
        else:
            lane = 20 - 2.5 * r
            t = next(a for a in base["traces"] if a["net"] == f"R{r}" and len(a["points"]) > 10)
            traces.append(
                tr(
                    f"R{r}",
                    "F",
                    *dog([(jx, port), (lane, port), (lane, y), path[0]]),
                    *[(x + xdelta, yy) for x, yy in t["points"][7:]],
                )
            )
    return dict(schema="cedar48-board-v1", parts=parts, config=cfg, traces=traces, vias=vias)
