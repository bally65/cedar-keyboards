"""Independent STEP, stack, socket and continuous straight pull clearances.
Local switch coordinates in CAD mm: +Y away from typist, +Z along extraction.
"""

import sys, math, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from snap_board import BASE, ROOT, design, circuit, f, HOLES, DIA
from snap_frame import (
    deck,
    bed,
    housing,
    solder_tab,
    pad_shape,
    local,
    DECK_Z,
    LO,
    GRID_Z,
    GRID_H,
    STOP_GAP,
    SUPPORT_GAP,
    SEAT_PAD,
    PAD_SIZE,
    BOTTOM,
    GUARDS,
)

sys.path.insert(0, str(ROOT / "hardware/flex/checks"))
from fit import (
    batch,
    box_at,
    common,
    rayfn,
    axial,
    screws,
    tube,
    shim_placement,
    xyz,
    mx_envelope,
    boost_position,
    swept,
    need,
    Point,
)
from mesh import check_mesh
import build123d as bd
import numpy as np
from itertools import combinations

PARTS = ["snap_shim"] + [f"snap_{s}_{p}" for s in "lr" for p in ["deck", "bed", "grid", "lid"]]
LIFT = 16.0
CAP_LIFT = 4.6
# Restricted gauge for each of the two puller jaws. No generic puller fit claim.
JAW_WIDTH = 3.0
JAW_GAUGE = 0.45
JAW_Y = 8.15


def io(m):
    # Both Type-C modules are upright. Test the board, receptacle and a 12 x 6 mm plug boot.
    x = m["usb_x"]
    return [
        bd.Box(17.78, 33.02, 5.30).moved(bd.Pos(x, f.H - 17.14, 18.25)),
        bd.Box(9.0, 7.6, 3.15).moved(bd.Pos(x, f.H - 3.28, 21.045)),
        bd.Box(12, 21, 6).moved(bd.Pos(x, f.H + 11.02, 21.045)),
    ]


def axes(k):
    return np.array([k["u"], k["v"], k["axis"]])


def obb(k, width, depth, z0, z1, y=0):
    return (
        np.asarray(xyz(k, 0, y, (z0 + z1) / 2)),
        axes(k),
        np.array([width / 2, depth / 2, (z1 - z0) / 2]),
    )


def gap(p, q):
    """Positive result lower-bounds disjoint oriented boxes by a separating-axis gap."""
    c, x, r = p
    d, y, s = q
    directions = np.vstack([x, y, np.cross(x[:, None, :], y[None, :, :]).reshape(-1, 3)])
    lengths = np.linalg.norm(directions, axis=1)
    ok = lengths > 1e-7
    dirs = directions[ok] / lengths[ok, None]
    return float(max(abs(dirs @ (c - d)) - abs(dirs @ x.T) @ r - abs(dirs @ y.T) @ s))


def pull_check(keys):
    margins = {}
    remove = {}

    def record(label, i, j, d):
        if label not in margins or d < margins[label]["gap_mm"]:
            margins[label] = dict(gap_mm=round(d, 6), keys=[i, j])

    for k in keys:
        i = k["sw"]
        moving = obb(k, 15.60, 15.60, 0.0, LIFT + 1.05)
        barrel = obb(k, 13.7, 13.7, -5.0, LIFT)
        cap = obb(k, 17.6, 17.6, 5.70, 14.65 + CAP_LIFT)
        tongs = [obb(k, JAW_WIDTH, JAW_GAUGE, 0.25, 15.0 + LIFT, sy * JAW_Y) for sy in [-1, 1]]
        for n in keys:
            j = n["sw"]
            if i == j:
                continue
            if math.dist(k["seat"], n["seat"]) > 45:
                continue
            shoulder = obb(n, 15.6, 15.6, 0.0, 1.05)
            body = obb(n, 14.40, 14.40, 1.0, 6.65)
            stem = obb(n, 6.0, 6.0, 6.60, 10.30)
            bare = [shoulder, body, stem]
            neighboring = obb(n, 17.6, 17.6, 5.70, 14.65)
            for label, probes in [("switch", [moving, barrel]), ("puller", tongs)]:
                sep = min(gap(p, q) for p in probes for q in bare)
                record(label, i, j, sep)
                if min(gap(p, neighboring) for p in probes) < 0.25:
                    remove.setdefault(i, set()).add(j)
            cap_gap = gap(cap, neighboring)
            record("cap_box", i, j, cap_gap)
            if cap_gap < 0.15:
                remove.setdefault(i, set()).add(j)
    return dict(
        margins=margins,
        clear_adjacent_caps={str(k): sorted(v) for k, v in sorted(remove.items())},
        lift_mm=LIFT,
        cap_lift_mm=CAP_LIFT,
        jaw_width_mm=JAW_WIDTH,
        jaw_thickness_mm=JAW_GAUGE,
    )


def shapes(m):
    return {name: func(m) for name, func in [("deck", deck), ("bed", bed)]}


def fit(m, folder=BASE / "CAD", debug=False):
    side = m["side"]
    stem = "snap_" + side.lower() + "_"

    def read(name):
        return bd.import_step(folder / "STEP" / (name + ".step"))

    top = read(stem + "deck").moved(bd.Pos(0, 0, DECK_Z))
    bed = read(stem + "bed").moved(bd.Pos(0, 0, LO))
    grid = read(stem + "grid").moved(bd.Pos(0, 0, GRID_Z))
    cover = read(stem + "lid").moved(bd.Pos(0, 0, f.SEAT))
    spacer = read("snap_shim").moved(shim_placement(m))
    pcb = read(stem + "fpc")
    tray = bd.import_step(ROOT / "hardware/mechanical/STEP" / ("grove42" + side.lower() + "_tray.step"))
    lift = bd.import_step(ROOT / "hardware/mechanical/Arc/STEP/arc_lift.step").moved(
        boost_position(m["base"])
    )
    need(pcb.is_valid and len(pcb.solids()) == 23, "reopen FPC")
    core = next(q for q in pcb.children if q.label.startswith("Continuous"))
    need(len(core.solids()) == 1, "single flex core")
    board = circuit(m)
    holes = [p for t in board["parts"] for p in t["pads"] if "drill" in p] + board["vias"]
    volume = (f.outline(m).area - sum(math.pi * (p["drill"] / 2) ** 2 for p in holes)) * f.THICK
    need(abs(volume - core.volume) < 0.001, "developed area")
    rh, rt, rl, rp, rfr, rg, rs = [rayfn(p) for p in [housing(), top, bed, pcb, core, grid, spacer]]
    checks = []
    pins = []
    diodes = []
    tabs = []
    shells = []
    bodies = []
    moves = []
    pads = []
    tools = []
    lifts = []
    mx = mx_envelope()
    unit = housing()
    tabs0 = [solder_tab(s) for s in [-1, 1]]
    pad = pad_shape()
    caps = {}
    keys = m["keys"]
    report = pull_check(keys)
    if debug:
        print(side, report["margins"], report["clear_adjacent_caps"], flush=True)
    need(
        report["margins"]["puller"]["gap_mm"] > 0.10 and report["margins"]["switch"]["gap_mm"] > 0.10,
        "bare extraction clearance",
    )
    count = 0
    for k in keys:
        i = k["sw"]
        n = k["axis"]
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            need(rt(xyz(k, dx * 7.18, dy * 7.18), n, -1.52, 0.04) == [-1.50, 0.0], ("lip", i))
            need(not rt(xyz(k, dx * 6.98, dy * 6.98), n, -5, 0.04), ("open", i))
        for x, y, w, d in GUARDS:
            # Inner portion of each capture shoulder projects onto the reinforcement face.
            z = math.copysign(7.32, x)
            q = xyz(k, z, y)
            need(rt(q, n, -7, -0.1)[0] == round(-5 + STOP_GAP, 5), ("stop", i, z, y))
            need(rp(q, n, -7, -3) == [-6.60, -6.48, -5.0], ("backed", i, z, y, rp(q, n, -7, -3)))
        for j, ((x, by), d) in enumerate(zip(HOLES, DIA)):
            y = -by
            for a in range(0, 360, 45):

                def polar(r):
                    return xyz(k, x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)))

                need(not rp(polar(d / 2 - 0.02), n, -8, -4), ("bore", i, j, a))
                need(rfr(polar(d / 2 + 0.02), n, -8, -4) == [-6.6, -6.48], ("edge", i, j, a))
            if j < 2:
                pins.append(box_at(k, (1.04, 0.44, 3.35), x, y, -6.675))
            else:
                pins.append(local(k, tube(x, y, d / 2 - 0.105, -8.35, -5.0)))
            count += 1
        # Contact pad corners must lie under the solid center, not either spring recess.
        for a, b in [(-1, -1), (-1, 1), (1, -1), (1, 1), (0, 0)]:
            x = SEAT_PAD[0] + a * (PAD_SIZE[0] / 2 - 0.04)
            y = SEAT_PAD[1] + b * (PAD_SIZE[1] / 2 - 0.04)
            need(rh((x, y, 0), (0, 0, 1), -10, -5)[0] == round(BOTTOM, 5), ("resin", i, a, b))
            pt = xyz(k, x, y)
            need(
                rl(pt, n, -12, -6)[-1] == round(BOTTOM - SUPPORT_GAP, 5),
                ("post", i, rl(pt, n, -18, -6)),
            )
            post = xyz(k, x, y, BOTTOM - SUPPORT_GAP)
            need(rg((*post[:2], 0), (0, 0, 1), 0, 9.0) == [GRID_Z, GRID_Z + GRID_H], ("web", i, post))
        diodes.append(box_at(k, (4.12, 1.95, 1.40), 0, -3.65, -7.30))
        caps[i] = swept(k)
        moves.append(axial(k, bd.Box(17.6, 17.6, 12.95), 8.175))
        bodies.append(axial(k, mx))
        shells.append(local(k, unit))
        pads.append(local(k, pad))
        tabs.extend(local(k, t) for t in tabs0)
        lifts.extend(
            [
                box_at(k, (13.70, 13.70, LIFT + 5), 0, 0, (LIFT - 5) / 2),
                box_at(k, (15.6, 15.6, LIFT + 1.05), 0, 0, (LIFT + 1.05) / 2),
            ]
        )
        for side_y in (-1, 1):
            tools.append(
                box_at(k, (JAW_WIDTH, JAW_GAUGE, 14.75 + LIFT), 0, side_y * JAW_Y, (15.25 + LIFT) / 2)
            )
    slot_gap = min(caps[i].distance(caps[j]) for i, j in combinations(caps, 2))
    bolt_gap = min(c.distance(Point(x, y)) - 3.25 for x, y in screws(m["base"]) for c in caps.values())
    need(slot_gap > 0.80 and bolt_gap > 1.0, "travel clearance")
    bolts = []
    posts = []
    for x, y in screws(m["base"]):
        bolts.extend([tube(x, y, 1.5, -4.4, 20.6), tube(x, y, 3.25, 20.6, 22.60)])
        for ray in (rt, rl, rp, rg):
            need(not ray((x, y, 0), (0, 0, 1), 0, 32), "frame bolt")
    cover_ray = rayfn(cover)
    for x, y in m["bolts"]:
        y = f.H - y
        # Model washer, underside head and exposed shank. Thread engagement in
        # the cover is intentionally excluded from the interference envelopes.
        bolts.extend(
            [tube(x, y, 1.0, 13.60, 20.60), tube(x, y, 2.0, 11.6, 13.60), tube(x, y, 2.2, 13.6, 14.0)]
        )
        for ray in (rt, rl, rp, rg, rs):
            need(not ray((x, y, 0), (0, 0, 1), 0, 32), "IO bolt")
        for dx in (0, 0.75, -0.75):
            z = cover_ray((x + dx, y, 0), (0, 0, 1), 0, 30)
            need(z and abs(z[0] - 25.15) < 1e-5 and z[-1] >= 26.4, ("blind thread", x, y, z))
        for dx in (0.86, -0.86):
            z = cover_ray((x + dx, y, 0), (0, 0, 1), 0, 30)
            need(z and abs(z[0] - 20.6) < 1e-5, ("lid bore", x, y, z))
    for el in board["parts"]:
        if el["kind"] in ("Module", "Link"):
            for p in el["pads"]:
                x, y = p["x"], f.H - p["y"]
                need(not rp((x, y, 0), (0, 0, 1), 10, 20), "header alignment")
                posts.append(tube(x, y, 0.4, 10.97, 15.55))
    print(side, "inspection probes complete", flush=True)
    ag = {
        "lid": cover,
        "deck": top,
        "bed": bed,
        "grid": grid,
        "FPC": pcb,
        "tray": tray,
        "lift": lift,
        "shim": spacer,
        "stroke": batch(moves),
        "bodies": batch(bodies),
        "pins": batch(pins),
        "diodes": batch(diodes),
        "screws": batch(bolts),
        "IO": batch(io(m)),
        "headers": batch(posts),
        "socket": batch(shells),
        "seat_film": batch(pads),
        "tabs": batch(tabs),
        "puller": batch(tools),
        "withdraw": batch(lifts),
    }
    errors = []
    for a, names in [
        ("lid", "deck IO headers FPC bodies stroke screws puller withdraw tray"),
        ("deck", "bed FPC tray lift shim stroke bodies pins screws IO socket withdraw puller"),
        ("bed", "FPC tray lift shim pins diodes screws IO headers socket tabs seat_film grid"),
        ("grid", "FPC tray screws IO headers"),
        ("FPC", "tray lift shim screws socket tabs pins"),
        ("tray", "pins IO headers socket"),
        ("shim", "stroke screws IO headers"),
        ("stroke", "screws lift IO"),
        ("pins", "diodes screws socket seat_film tabs"),
        ("screws", "IO headers socket puller withdraw"),
        ("socket", "diodes tabs seat_film"),
        ("seat_film", "tabs diodes"),
        ("IO", "puller withdraw"),
    ]:
        for n in names.split():
            v = common(ag[a], ag[n])
            label = a + " / " + n
            if v > 0.0001:
                errors.append((label, v))
                print(side, label, round(v, 6), flush=True)
                if debug:
                    result = ag[a] & ag[n]
                    print(
                        "at",
                        [
                            (tuple(round(t, 2) for t in q.center()), round(q.volume, 4))
                            for q in result.solids()
                        ][:4],
                        flush=True,
                    )
            checks.append(label)
    need(not errors, errors)
    return dict(
        hand=side,
        usb_boot_mm=[12, 21, 6],
        native_type_c=1,
        blind_holes=4,
        nominal_thread_engagement_mm=3.0,
        lip_checks=84,
        capture_faces=84,
        aligned_switch_holes=count,
        header_contacts=len(posts),
        socket_bearing_probes=105,
        pairs_checked=len(checks),
        tested_pairs=checks,
        overlaps=0,
        min_cap_gap_mm=round(slot_gap, 6),
        min_cap_to_M3_head_mm=round(bolt_gap, 6),
        flex_volume_error_mm3=round(abs(core.volume - volume), 7),
        flex_pieces=1,
        stiffener_count=22,
        removal=report,
    )


def inspect(cad=BASE / "CAD", config=None, export=True):
    report = dict(
        physical_sample=False, keys=42, travel_mm=4, settings=f.factory() if config is None else config
    )
    report["parts"] = {part: check_mesh(cad, part, export) for part in PARTS}
    report["fit"] = {}
    for side in "LR":
        q = fit(design(side, config), cad)
        report["fit"][side] = q
        print(side, q["pairs_checked"], "CAD pair checks passed", flush=True)
    (cad / "verified.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    inspect()
