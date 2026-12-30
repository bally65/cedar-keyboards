"""Cedar 48 Rev A. All board-space dimensions are millimetres, origin top left, +y down.
Controller seen from component side, USB at the top. No off-module USB or power traces.
D1..D48 use pin 1=A, pin 2=K; the band points right when viewed from above.
"""

import json
from pathlib import Path
from variants import profile

HERE = Path(__file__).resolve().parent
left = ["D+", "D0", "D1", "GND1", "GND2", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9"]
right = ["D-", "RAW", "GND3", "RESET", "3V3", "A3", "A2", "A1", "A0", "SCK", "MISO", "MOSI", "D10"]


def point(x, y):
    return (round(x, 4), round(y, 4))


def dog(pts, r=0.38):
    """Two 45-degree corners instead of an orthogonal corner."""
    import math

    def length(a, b):
        return math.hypot(a[0] - b[0], a[1] - b[1])

    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        u, v = length(a, b), length(c, b)
        d = min(r, u / 2.1, v / 2.1)
        for dest, dx in [(a, u), (c, v)]:
            out.append(point(b[0] + (dest[0] - b[0]) * d / dx, b[1] + (dest[1] - b[1]) * d / dx))
    return out + [pts[-1]]


def generate(tag="Cedar48", route=True):
    if tag.startswith("Grove42"):
        import grove

        return grove.generate(tag)
    if tag == "Flux61":
        from staggered_hall import flux61

        return flux61()
    if tag.startswith("Classic"):
        from classic import classic, physical

        return classic(tag) if route else physical(profile(tag))
    L = profile(tag)
    if L.get("half"):
        from options import split

        return split(L)
    if L["family"] == "Socket":
        from options import hot

        return hot(L)
    if L["family"] == "Touch":
        from options import touch

        return touch(L)
    if L["analog"]:
        from magnetic import magnetic

        return magnetic(L)
    delta = 264 - L["width_mm"]
    X0, Y0 = L["first_center"]
    P = L["unit_mm"]
    cols = L["column_pins"]
    rows = L["row_pins"]
    nc = len(cols)
    nr = len(rows)
    choc = L["family"] == "Choc"

    def pin_net(name):
        if name in cols:
            return "C" + str(cols.index(name))
        if name in rows:
            return "R" + str(rows.index(name))
        return ""

    def xy(r, c):
        return point(X0 + P * c, Y0 + P * r)

    parts = []
    traces = []
    vias = []

    def route(net, layer, *pts):
        pts = [point(*p) for p in pts]
        traces.append(dict(net=net, layer=layer, width=0.25, points=pts))

    def pin(i, x, y, net, od, drill, label="", shape="circle"):
        return dict(
            pin=str(i),
            x=round(x, 4),
            y=round(y, 4),
            net=net,
            od=od,
            drill=drill,
            label=label,
            shape=shape,
        )

    pads = []
    for side, names in enumerate([left, right]):
        for j, name in enumerate(names):
            pads.append(
                pin(
                    1 + j + 13 * side,
                    L["controller_center_x"] + (-7.62 if not side else 7.62),
                    L["header_start_y"] + 2.54 * j,
                    pin_net(name),
                    1.7,
                    1.0,
                    name,
                    "rect" if not side and j == 0 else "circle",
                )
            )
    parts.append(
        dict(
            ref="U1", value="KB2040", kind="Module", center=[L["controller_center_x"], 17.14], pads=pads
        )
    )
    edges = {p["net"]: (p["x"], p["y"]) for p in pads if p["net"]}
    for r in range(nr):
        for c in range(nc):
            x, y = xy(r, c)
            i = r * nc + c + 1
            node = "K%02d" % i
            parts.append(
                dict(
                    ref=f"SW{i}",
                    kind="MX",
                    value="MX",
                    center=[x, y],
                    pads=[
                        pin(1, x + 2.54, y - 5.08, f"C{c}", 2.2, 1.5, "COL"),
                        pin(2, x - 3.81, y - 2.54, node, 2.2, 1.5, "SW"),
                        pin("", x, y, "", 4, 4),
                        pin("", x - 5.08, y, "", 1.7, 1.7),
                        pin("", x + 5.08, y, "", 1.7, 1.7),
                    ],
                )
            )
            if choc:
                parts[-1].update(
                    kind="Choc",
                    value="PG1350",
                    pads=[
                        pin(1, x, y - 5.9, f"C{c}", 2.05, 1.3, "COL"),
                        pin(2, x + 5, y - 3.8, node, 2.05, 1.3, "SW"),
                        pin("", x, y, "", 3.45, 3.45),
                        pin("", x - 5.5, y, "", 1.9, 1.9),
                        pin("", x + 5.5, y, "", 1.9, 1.9),
                        pin("", x - 5.22, y + 4.2, "", 1.3, 1.3),
                    ],
                )
            offset = -3.81 if choc else 3.81
            parts.append(
                dict(
                    ref=f"D{i}",
                    kind="D35",
                    value="1N4148",
                    center=[x, round(y + 6.35, 4)],
                    pads=[
                        pin(1, x - offset, y + 6.35, node, 1.65, 0.9, "A"),
                        pin(2, x + offset, y + 6.35, f"R{r}", 1.65, 0.9, "K", "rect"),
                    ],
                )
            )
            if choc:
                route(
                    node,
                    "F",
                    (x + 5, y - 3.8),
                    (x + 3.4, y - 2.2),
                    (x + 3.4, y + 5.94),
                    (x + 3.81, y + 6.35),
                )
            else:
                route(node, "F", (x - 3.81, y - 2.54), (x - 3.81, y + 6.35))
            route(f"R{r}", "F", (x + offset, y + 6.35), (x + offset, y + 9))
        row = f"R{r}"
        a, b = edges[row]
        turn = 246.5 - delta + min(2.8, 9 / (nr - 1)) * r
        route(
            row,
            "F",
            *[(xy(r, c)[0] + offset, y + 9) for c in range(nc - 1)],
            *dog([(xy(r, nc - 1)[0] + offset, y + 9), (turn, y + 9), (turn, b), (a, b)], 0.75),
        )
    for c in range(nc):
        net = f"C{c}"
        x = xy(0, c)[0] + (-2.35 if choc else 2.54)
        by = round(8.4 + 0.82 * c, 4)
        vias.append(dict(x=round(x, 4), y=by, od=0.7, drill=0.3, net=net))
        route(net, "B", (x, by), *[(x, xy(r, c)[1] - (5.9 if choc else 5.08)) for r in range(nr)])
        if choc:
            for r in range(nr):
                xx, yy = xy(r, c)
                route(net, "B", (x, yy - 5.9), (xx, yy - 5.9))
        tx, ty = edges[net]
        lane = [238.2, 240.1, 241.0, 239.8, 238.6, 237.4, 236.2, 235.0, 233.8, 232.6, 231.65, 230.7][
            c
        ] - delta
        if c in (2, 3):
            gap = L["header_start_y"] + 2.54 * (3.5 if c == 2 else 4.5)
            route(
                net,
                "F",
                *dog([(x, by), (lane, by), (lane, gap), (244.95 - delta, gap)]),
                (244.95 - delta + ty - gap, ty),
                (tx, ty),
            )
        else:
            route(net, "F", *dog([(x, by), (lane, by), (lane, ty), (tx, ty)]))
    for i, (x, y) in enumerate(L["mounts"], 1):
        parts.append(
            dict(
                ref=f"H{i}",
                kind="Mount",
                value="M3",
                center=[x, y],
                pads=[pin("", x, y, "", L["hole_mm"], L["hole_mm"])],
            )
        )
    return dict(schema="cedar48-board-v1", config=L, parts=parts, traces=traces, vias=vias)


if __name__ == "__main__":
    b = generate()
    (HERE / "design.json").write_text(json.dumps(b, indent=2) + "\n")
    print(len(b["parts"]), len(b["traces"]), len(b["vias"]))
