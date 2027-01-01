"""Universal three-key flex and handed, passive signal carriers for Grove42 Reach.
Front PCB view in mm, +Y toward the typist. Mount the 5-pin SH connectors straight through.
USB and the 4-pin display cable stay on the KB2040. No power on any switch loom.
"""

import sys, math
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
for name in ["hardware/snap/src", "hardware/electrical", "tools"]:
    sys.path.insert(0, str(ROOT / name))
import snap_board as old
from options import plated, hole, sm
from board import point, dog, left, right

WIDTH = 184.0
PITCH = 25.60
ROOT_Y = 9.20
LINK = PITCH - 2 * ROOT_Y
FOIL_X = 9.55
WIDTH_F = 18.48
HALF = 8.73
STRIP_Y = PITCH + HALF
STRIP = "Reach3"
BOARDS = [STRIP, "ReachHubL", "ReachHubR"]
JST = "BM05B-SRSS-TB"
JX = 3.35
JY = 5.75
MAP = ["COL", "NC", "NEAR", "HOME", "FAR"]
SHAPE = [
    (0, 0),
    (38.45, 0),
    (38.45, 47),
    (184, 47),
    (184, 73),
    (31.5, 73),
    (31.5, 106.0),
    (81, 106.0),
    (81, 114.0),
    (0, 114.0),
]


def eye(x0, y0, x1, y1, r=1.0):
    from shapely import box

    return box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, quad_segs=6)


def islands():
    return [
        eye(0.31, y - 8.39, WIDTH_F - 0.31, y + 8.39, 0.98) for y in [HALF, STRIP_Y, 2 * PITCH + HALF]
    ]


def perimeter(tag):
    from shapely import Polygon, box, union_all
    from shapely.affinity import scale

    if tag == STRIP:
        panel = [eye(0, y - HALF, WIDTH_F, y + HALF, 1.34) for y in [HALF, STRIP_Y, 2 * PITCH + HALF]]
        # Gentle transitions into the flexible necks. No copper changes inside the bends.
        body = union_all(panel + [box(FOIL_X - 4, HALF, FOIL_X + 4, HALF + 2 * PITCH)])
        return (
            body.buffer(0.45, quad_segs=5)
            .buffer(-0.45, quad_segs=5, join_style="mitre")
            .simplify(0.006)
        )
    body = (
        Polygon(SHAPE)
        .buffer(1.0, quad_segs=6)
        .buffer(-2.0, quad_segs=6, join_style="mitre")
        .buffer(1.0, quad_segs=6)
        .simplify(0.008)
    )
    return body if tag.endswith("R") else scale(body, -1, 1, origin=(WIDTH / 2, 0))


class Drawing:
    def __init__(self, tag):
        self.flex = tag == STRIP
        self.parts = []
        self.traces = []
        self.vias = []
        self.config = dict(
            id=tag,
            width_mm=WIDTH_F if self.flex else WIDTH,
            height_mm=STRIP_Y * 2 if self.flex else 114.0,
            pcb_mm=0.12 if self.flex else 1.6,
            family="Reach",
            columns=1 if self.flex else 6,
            rows=3,
            description="Three replaceable MX contact switches. Connector and diodes on the back."
            if self.flex
            else "One KB2040 and seven three-key units. Optional OLED via the separate native four-pin QT port.",
        )

    def data(self):
        return dict(config=self.config, parts=self.parts, traces=self.traces, vias=self.vias)

    def wire(self, n, l, *coords, r=0):
        pts = []
        for p in coords:
            if not pts or math.dist(pts[-1], p) > 1e-6:
                pts.append(p)
        if r:
            pts = dog(pts, r)
        if len(pts) > 1:
            self.traces.append(dict(net=n, layer=l, width=0.20, points=[point(*p) for p in pts]))

    def via(self, n, p):
        self.vias.append(dict(x=round(p[0], 4), y=round(p[1], 4), od=0.60, drill=0.30, net=n))

    def sh(self, ref, p, col):
        x, y = p
        # Viewed from the component's side, numbered left to right along the lower edge.
        d = -1 if self.flex else 1
        pads = [
            sm(i + 1, x + (i - 2) * d, y + 1.325, 0.6, 1.55, MAP[i], n)
            for i, n in enumerate([col, "", "R2", "R1", "R0"])
        ]
        for i, s in enumerate((-1, 1)):
            pads.append(sm(i + 6, x + d * s * 3.30, y - 1.2, 1.2, 1.8, "MP" + str(i + 1), ""))
        self.parts.append(
            dict(
                ref=ref,
                kind="Link",
                fp="SH5_bottom" if self.flex else "SH5_top",
                value=JST,
                center=p,
                pads=pads,
                back=self.flex,
                smd=True,
            )
        )
        return [(a["x"], a["y"]) for a in pads[:5]]


def key_y(i):
    return HALF + i * PITCH


def strip():
    b = Drawing(STRIP)
    for i in range(3):
        y = key_y(i)

        def at(x, v):
            return point(FOIL_X + x, y + v)

        def tr(n, l, *pts):
            b.wire(n, l, *[at(*p) for p in pts])

        def via(n, x, v):
            b.via(n, at(x, v))

        k = "K" + str(i + 1)
        r = "R" + str(i)
        pads = [sm(1, *at(*old.CN), *old.LAND, "COL", "C"), sm(2, *at(*old.KN), *old.LAND, "SW", k)] + [
            hole(*at(*p), d) for p, d in zip(old.HOLES, old.DIA)
        ]
        b.parts.append(
            dict(
                ref="SW" + str(i + 1),
                kind="MX",
                fp="CPG151101S11",
                back=True,
                smd=True,
                value=old.PN,
                center=at(*old.PICK),
                pads=pads,
            )
        )
        b.parts.append(
            dict(
                ref="D" + str(i + 1),
                kind="D35",
                fp="SOD123_A1K2",
                back=True,
                smd=True,
                value="1N4148W",
                center=at(-4.55, 4.50),
                pads=[
                    sm(1, *at(-6.125, 4.5), 0.9, 0.95, "A", k),
                    sm(2, *at(-2.975, 4.5), 0.9, 0.95, "K", r),
                ],
            )
        )
        tr(k, "B", old.KN, (-7.36, 1.88), (-6.125, 3.115), (-6.125, 4.50))
        tr("C", "B", old.CN, (5.54, -4.53), old.VIA)
        via("C", *old.VIA)
        if i != 0:
            tr("C", "F", (3.15, -8.0), (3.15, -7.80), (3.67, -7.80), (5.54, -5.93), old.VIA)
        if i != 2:
            tr("C", "F", old.VIA, (4.93, -2.88), (3.15, -1.1), (3.15, 8))
        if i == 0:
            tr(r, "B", (-2.975, 4.5), (-2.975, 5.6), (-2.65, 5.925), (-2.65, 8))
        if i == 1:
            b.sh("J1", at(JX, JY), "C")
            tr("C", "B", old.VIA, (7.76, -0.66), (7.76, 5.94), (6.625, 7.075), (5.35, 7.075))
            tr("R0", "B", (-2.65, -8), (-2.65, -6.66))
            via("R0", -2.65, -6.66)
            tr(
                "R0",
                "F",
                (-2.65, -6.66),
                (-6.18, -6.66),
                (-7.36, -5.48),
                (-7.36, 5.5),
                (-5.785, 7.075),
                (-4.4, 7.075),
            )
            via("R0", -4.4, 7.075)
            tr("R0", "B", (-4.4, 7.075), (1.35, 7.075))
            tr("R1", "B", (-2.975, 4.5), (-1.85, 4.5))
            via("R1", -1.85, 4.5)
            tr("R1", "F", (-1.85, 4.5), (1.65, 4.5))
            via("R1", 1.65, 4.5)
            tr("R1", "B", (1.65, 4.5), (2.35, 5.20), (2.35, 7.075))
            tr("R2", "B", (-2.65, 8.36), (3.12, 8.36), (3.35, 8.13), (3.35, 7.075))
        if i == 2:
            tr(r, "B", (-2.975, 4.5), (-1.85, 4.5))
            via(r, -1.85, 4.5)
            tr(r, "F", (-1.85, 4.5), (-5.9, 4.5), (-7.4, 3), (-7.4, -5), (-5.74, -6.66), (-2.65, -6.66))
            via(r, -2.65, -6.66)
            tr(r, "B", (-2.65, -6.66), (-2.65, -8))
    for i in [0, 1]:
        for n, l, x in [("C", "F", 3.15), ("R" + str(2 * i), "B", -2.65)]:
            b.wire(
                n,
                l,
                (FOIL_X + x, key_y(i) + (8.36 if i == 1 and l == "B" else 8)),
                (FOIL_X + x, key_y(i + 1) - 8),
            )
    return b.data()


def hand_x(h, u):
    return u if h == "R" else WIDTH - u


def jc(h, j):
    return (hand_x(h, 55 + 22 * j) + JX, 53.25) if j < 6 else (hand_x(h, 63) + JY, 108.75)


def hub(h):
    b = Drawing("ReachHub" + h)

    def ux(u):
        return hand_x(h, u)

    sign = 1 if h == "R" else -1

    def translate(*p):
        return (ux(p[0]), p[1])

    def line(net, l, *pts):
        b.wire(net, l, *[translate(*p) for p in pts], r=0.38)

    def jump(net, x, y):
        b.via(net, translate(x, y))

    # Logical root-outwards columns, shared rows. U1 remains face up.
    cols = ["D" + str(i) for i in (range(7, 1, -1) if h == "R" else range(2, 8))] + [
        "D8" if h == "R" else "A3"
    ]
    rows = ["SCK", "MISO", "MOSI"] if h == "R" else ["MOSI", "MISO", "SCK"]
    pins = {a: "C" + str(j) for j, a in enumerate(cols)}
    pins.update({a: "R" + str(j) for j, a in enumerate(rows)})
    pads = [
        plated(
            i + 1,
            ux(23.8) + (-7.62 if i < 13 else 7.62),
            1.90 + 2.54 * (i % 13),
            n,
            pins.get(n, ""),
            rect=i == 0,
        )
        for i, n in enumerate(left + right)
    ]
    b.parts.append(dict(ref="U1", kind="Module", value="KB2040", center=(ux(23.8), 17.14), pads=pads))
    for j, (x, y) in enumerate(
        [(x, y) for x in fbolts() for y in (3.75, 36.7)]
        + [(4, 62), (4, 102.5), (77.5, 110.0), (180.5, 49.95), (180.5, 70.0), (92, 69), (49, 69)]
    ):
        b.parts.append(
            dict(
                ref="H" + str(j + 1),
                kind="Mount",
                value="M2",
                center=translate(x, y),
                pads=[hole(*translate(x, y), 2.3)],
            )
        )
    targets = {a["net"]: (ux(a["x"]), a["y"]) for a in pads if a["net"]}
    bus = [61.6, 59.8, 58.0]
    for j in range(6):
        n = "C" + str(j)
        loc = b.sh("J" + str(j + 1), jc(h, j), n)
        x, y = loc[0]
        x = ux(x)
        lane = 54.70 - 1.08 * j
        line(n, "F", (x, y), (x, 56.30))
        jump(n, x, 56.3)
        line(
            n,
            "B",
            (x, 56.30),
            (x, lane),
            (21.6 + j * 1.38, lane),
            (21.6 + j * 1.38, targets[n][1]),
            targets[n],
        )
        for r in range(3):
            x, y = loc[4 - r]
            x = ux(x)
            nr = "R" + str(r)
            line(nr, "F", (x, y), (x, bus[r]))
            jump(nr, x, bus[r])
    # Local x grows toward the little finger on both hands.
    for r in range(3):
        n = "R" + str(r)
        x = 22.5 + r * 1.5
        later = ux(jc(h, 5)[0]) + sign * (2 - r)
        line(n, "B", (x, bus[r]), (later, bus[r]))
        jump(n, x, bus[r])
        line(n, "F", targets[n], (x, targets[n][1]), (x, bus[r]))
    # Thumb joins the three shared rows and a dedicated seventh column.
    loc = b.sh("J7", jc(h, 6), "C6")
    for idx in [0, 2, 3, 4]:
        n = {0: "C6", 2: "R2", 3: "R1", 4: "R0"}[idx]
        xp, yp = loc[idx]
        xp = ux(xp)
        h0 = 110.9 + (0.55 * (idx if h == "R" else 4 - idx))
        viaX = 12.4 + 1.30 * (idx if h == "L" else 4 - idx)
        if idx == 0:
            line(n, "F", (xp, yp), (xp, h0), (viaX, h0), (viaX, targets[n][1]), targets[n])
        else:
            r = int(n[1])
            line(n, "F", (xp, yp), (xp, h0), (viaX, h0), (viaX, bus[r]))
            jump(n, viaX, bus[r])
            line(n, "B", (viaX, bus[r]), (22.5 + r * 1.5, bus[r]))
    return b.data()


def fbolts():
    return (3.85, 35.35)


def board(tag):
    if tag not in BOARDS:
        raise ValueError(tag)
    return strip() if tag == STRIP else hub(tag[-1])


def model(tag):
    from shapely import box

    strip = tag == STRIP
    islands_by = {f"SW{j + 1}": r for j, r in enumerate(islands())} if strip else {}
    bridges = (
        [box(FOIL_X - 4, key_y(j) + ROOT_Y, FOIL_X + 4, key_y(j) + ROOT_Y + LINK) for j in range(2)]
        if strip
        else []
    )
    return dict(
        side=tag,
        reach=True,
        socket=strip,
        stiff=1.48 if strip else 0,
        outline=perimeter(tag),
        islands=islands_by,
        bridges=bridges,
    )


def hw(h):
    # Driver scans row-major. The two thumb rows are rotated so SW1 is on the left.
    assert h in "LR"
    mapping = []
    for row in range(3):
        mapping += [row * 12 + (5 - col if h == "L" else col + 6) for col in range(6)] + [
            36 + row + (3 if h == "R" else 0)
        ]
    return dict(
        model="Grove42",
        board_id="adafruit_kb2040",
        row_pins=(["MOSI", "MISO", "SCK"] if h == "L" else ["SCK", "MISO", "MOSI"]),
        column_pins=(
            ["D2", "D3", "D4", "D5", "D6", "D7", "A3"]
            if h == "L"
            else ["D7", "D6", "D5", "D4", "D3", "D2", "D8"]
        ),
        analog=False,
        key_count=42,
        scan_map=mapping,
        side=h,
        layout="Reach",
    )
