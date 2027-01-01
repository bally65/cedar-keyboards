"""Grove42 Snap, Rev G. The physical switch origin and the socket pick origin differ.
All layout coordinates in this file are in the top view with Y toward the typist.
"""

import sys, math
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parents[1]
for p in [BASE / "checks", ROOT / "hardware/flex/src", ROOT / "hardware/flex/checks"]:
    sys.path.append(str(p))
import flex_layout as f
import flex_board
from options import sm, hole, plated
from board import point, left, right

NAME = "Grove42Snap"
PN = "CPG151101S11"
BACK = 1.48
OFFSET = BACK - f.STIFF
Z0 = f.Z0 - OFFSET
SEAT = f.SEAT
TOTAL = BACK + f.THICK
DEPTH = f.DEPTH + OFFSET
SLV = ((2.54, -5.08), (-3.81, -2.54))
HOLES = (*SLV, (0.0, 0.0), (-5.08, 0.0), (5.08, 0.0))
DIA = (3.05, 3.05, 4.05, 1.75, 1.75)
CN = (6.09, -5.08)
KN = (-7.36, -2.54)
PICK = (-0.635, -3.81)
PADS = (CN, KN)
LAND = (2.55, 2.50)
VIA = (5.54, -2.88)


def design(side, fit=None):
    m = f.design(side, fit, socket=True)
    m["usb_x"] = f.USB_X if side == "R" else f.W - f.USB_X
    m["port"] = m["usb_x"]
    return m


def local(k, dx, dy):
    return f.xy(k["center"], dx, dy, k["angle"])


class Socket:
    @staticmethod
    def controller(m, parts):
        # Two complete native USB devices. Each scans its own passive switch network.
        # Place the module upright on both halves. Reflect the fan-out, never the MCU.
        cols, rows, first = (
            ("D2 D3 D4 D5 D6 D7", "SCK MISO MOSI D10", 0)
            if m["side"] == "L"
            else ("MISO SCK A0 A1 A2 A3", "D6 D7 D8 D9", 6)
        )
        signals = {n: "C" + str(i + first) for i, n in enumerate(cols.split())}
        signals.update({n: "R" + str(i) for i, n in enumerate(rows.split())})
        xc = m["usb_x"]
        pads = []
        for i, n in enumerate(left + right):
            px = xc + (-7.62 if i < 13 else 7.62)
            py = 1.90 + 2.54 * (i % 13)
            pads.append(plated(i + 1, px, py, n, signals.get(n, ""), rect=i == 0))
        parts.append(dict(ref="U1", kind="Module", value="KB2040", center=[xc, 17.14], pads=pads))

    @staticmethod
    def connect(k, part, wire, via, col, sw):
        at = lambda t: local(k, *t)
        lands = [
            sm(i, *at(p), *LAND, name, net)
            for i, (p, name, net) in enumerate([(CN, "COL", col), (KN, "SW", sw)], 1)
        ]
        pads = lands + [hole(*at(p), d) for p, d in zip(HOLES, DIA)]
        relative = [(x - PICK[0], y - PICK[1]) for x, y in (*PADS, *HOLES)]
        part.update(
            value=PN,
            fp="MX_CPG151101S11",
            center=at(PICK),
            key_center=k["center"],
            smd=True,
            back=True,
            pads=pads,
            local=relative,
        )
        x, y = point(*at(VIA))
        via.append(dict(net=col, x=x, y=y, drill=0.30, od=0.60))
        wire(col, "B", at(CN), at((VIA[0], CN[1] + 0.55)), at(VIA))
        wire(sw, "B", *map(at, [KN, (-6.70, -1.88), (-6.70, 0.75), (-3.80, 3.65), (-1.575, 3.65)]))

    @staticmethod
    def column(k, wire, net, direction):
        a = lambda *v: wire(net, "F", *(local(k, *p) for p in v))
        if direction != 1:
            a((3.15, -7.80), (3.67, -7.80), (5.54, -5.93), VIA)
        if direction != -1:
            a(VIA, (4.93, -2.88), (3.15, -1.10), (3.15, 5.32), (3.15, 7.80))

    @staticmethod
    def thumb_end(k, wire, net, sg, last):
        points = (
            [VIA, (6.18, -3.52)]
            if sg == -1
            else [VIA, (2.52, -2.88), (2.15, -2.65), (1.52, -2.65), (-1.53, -5.70), (-5.38, -5.70)]
        )
        wire(net, "F", *(local(k, *p) for p in points), last)

    @staticmethod
    def thumb_fan(k, wire, net, sg, last):
        wire(net, "F", last, local(k, sg * 6.10, -4.20), local(k, sg * 6.30, -5.45))

    @staticmethod
    def thumb_middle(k, wire, net):
        wire(net, "F", *(local(k, *p) for p in [(0, -5.08), (0, -4.95), (2.07, -2.88), VIA]))

    @staticmethod
    def row3(k, wire, source):
        wire(
            "R3",
            "B",
            source,
            local(k, 0, -6.88),
            local(k, 0, -4.42),
            local(k, 3.22, -1.20),
            local(k, 3.22, 2.005),
            local(k, 1.575, 3.65),
        )


def circuit(m):
    return flex_board.circuit(m, Socket)


def check_lands(m, b):
    from pattern import need
    from shapely import Point
    from shapely.ops import unary_union

    area = f.outline(m)
    islands = f.islands(m)
    bends = unary_union([f.region(o) for o in f.segments(m)])
    margins = []
    web = []
    bclear = []
    comps = {p["ref"]: p for p in b["parts"]}
    for k in m["keys"]:
        name = "SW" + str(k["sw"])
        p = comps[name]
        need(p["value"] == PN and p["back"] and p["smd"] and len(p["pads"]) == 7, "socket mounting")
        need(math.dist(local(k, *PICK), p["center"]) < 0.00001, "pick center")
        for a, coord in zip(p["pads"][:2], PADS):
            center = local(k, *coord)
            need((a["w"], a["h"]) == LAND and math.dist(center, (a["x"], a["y"])) < 0.0001, "land")
            poly = f.rect(center, *LAND, k["angle"])
            need(islands[name].covers(poly), "land needs full reinforcement")
            margins.append(poly.distance(islands[name].exterior))
            web.append(poly.distance(area.exterior))
            bclear.append(poly.distance(bends))
        for a, coord, d in zip(p["pads"][2:], HOLES, DIA):
            center = local(k, *coord)
            need(
                not a["pin"] and a["drill"] == d and math.dist(center, (a["x"], a["y"])) < 0.0001,
                "sleeve or peg",
            )
            need(islands[name].covers(Point(center).buffer(d / 2)), "hole outside backing")
    need(
        min(margins) > 0.24 and min(web) > 0.43 and min(bclear) > 2.50,
        ("solder land margins", min(margins), min(web), min(bclear)),
    )
    return dict(
        part=PN,
        count=21,
        side="B",
        socket_lands=42,
        sleeve_NPTH=42,
        peg_NPTH=63,
        finished_target_mm=TOTAL,
        stiffener_including_adhesive_mm=BACK,
        copper_to_stiffener_edge_mm=round(min(margins), 5),
        land_to_outline_mm=round(min(web), 5),
        land_to_bend_mm=round(min(bclear), 5),
        measured_sample=False,
    )


def placement_notes(folder, m, b, rows):
    from flex_release import csvfile
    from pattern import need

    table = [
        [
            "socket",
            "side",
            "rotation_KiCad_deg",
            "pick_x",
            "pick_y",
            "switch_x",
            "switch_y",
            "pad1_x",
            "pad1_y",
            "pad2_x",
            "pad2_y",
            "sleeve1_x",
            "sleeve1_y",
            "sleeve2_x",
            "sleeve2_y",
            "column",
            "local_net",
        ]
    ]
    for p in b["parts"]:
        if p["kind"] != "MX":
            continue
        row = next(r for r in rows if r["Ref"] == p["ref"])
        need(abs((float(row["Rot"]) + p["angle"] + 180) % 360 - 180) < 0.0001, "pick angle")
        table.append(
            [
                p["ref"],
                "B",
                -p["angle"],
                *[round(v, 5) for v in (*p["center"], *p["key_center"])],
                *[q[t] for q in p["pads"][:4] for t in ("x", "y")],
                *[q["net"] for q in p["pads"][:2]],
            ]
        )
    csvfile(folder / "socket-map.csv", table)
