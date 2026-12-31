"""Fit checks on the saved CAD, independent of the Gerber tests."""

import math, sys, json
from pathlib import Path
from itertools import combinations
import build123d as bd
from shapely import Point

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import flex_layout as f
from flex_frame import CARRIER, LO, shim_placement, tube
from flex_board import circuit
from arc_layout import xyz
from arc_design import axial, mx_envelope, boost_position
from geometry import screws
from mesh import PARTS, check_mesh, BASE
from pattern import need

sys.path.insert(1, str(f.ROOT / "hardware/mechanical/checks"))
from arc import rayfn, common, swept


def batch(items):
    return bd.Compound(children=items)


def box_at(k, dims, x, y, z):
    return bd.Box(*dims).moved(bd.Plane(origin=xyz(k, x, y, z), x_dir=k["u"], z_dir=k["axis"]).location)


def io(m):
    # Incl. body keep-outs. Header solder tails tested separately, module USB boot extends outside.
    a = [bd.Box(5.1, 26.8, 14).moved(bd.Pos(m["port"], f.H - 17.43, 22.6))]
    if m["side"] == "R":
        a.extend(
            [
                bd.Box(17.78, 33.02, 5.3).moved(bd.Pos(f.USB_X, f.H - 17.14, 18.25)),
                bd.Box(12, 17, 6).moved(bd.Pos(f.USB_X, f.H + 6, 20.50)),
            ]
        )
    return a


def fit(m, folder=BASE / "CAD"):
    side = m["side"]
    stem = "grove42" + side.lower()
    mech = f.ROOT / "hardware/mechanical"

    def read(name):
        return bd.import_step(folder / "STEP" / (name + ".step"))

    top = read(stem + "_upper").moved(bd.Pos(0, 0, CARRIER))
    bed = read(stem + "_lower").moved(bd.Pos(0, 0, LO))
    spreader = read("flex_shim").moved(shim_placement(m))
    fab = read(stem + "_fpc")
    tray = bd.import_step(mech / "STEP" / (stem + "_tray.step"))
    lift = bd.import_step(mech / "Arc/STEP/arc_lift.step").moved(boost_position(m["base"]))
    need(fab.is_valid and len(fab.solids()) == 23, "23 regions")
    cores = [q for q in fab.children if q.label.startswith("Continuous")]
    need(len(cores) == 1 and len(cores[0].solids()) == 1, "continuous core")
    material_area = f.outline(m).area
    board = circuit(m)
    for p in [a for part in board["parts"] for a in part["pads"] if "drill" in a] + board["vias"]:
        material_area -= math.pi * (p["drill"] / 2) ** 2
    need(abs(cores[0].volume - material_area * f.THICK) < 0.001, "developed area")
    rt, rl, rp, rs = [rayfn(obj) for obj in [top, bed, fab, spreader]]
    fr = rayfn(cores[0])
    pins = []
    drivers = []
    diodes = []
    housings = []
    moves = []
    caps = {}
    bore = 0
    holes = 0
    tails = 0
    seats = 0
    probe = mx_envelope()
    for k in m["keys"]:
        i = k["sw"]
        n = k["axis"]
        for x, y in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            need(not rt(xyz(k, x * 6.98, y * 6.98), n, -5, 0.05), ("bore", i))
            need(rt(xyz(k, x * 7.18, y * 7.18), n, -5, 0.05) == [-1.5, 0.0], ("lip", i))
            bore += 1
        # Re-imported PI and FR4 faces must be at the correct height along the switch axis.
        for x, y in [(3.8, -4), (-3.5, -4)]:
            pt = xyz(k, x, y)
            need(fr(pt, n, -9, -2) == [-6.32, -6.2], ("flex stack", i, fr(pt, n, -9, -2)))
            need(rp(pt, n, -9, -2) == [-6.32, -6.2, -5.0], ("stiffener stack", i, rp(pt, n, -9, -2)))
            seats += 1
        for x, y, d in [
            (2.54, 5.08, 1.50),
            (-3.81, 2.54, 1.50),
            (0, 0, 4.10),
            (-5.08, 0, 1.80),
            (5.08, 0, 1.80),
        ]:
            pt = xyz(k, x, y)
            for angle in range(0, 360, 45):
                a = math.radians(angle)
                inner = xyz(k, x + (d / 2 - 0.025) * math.cos(a), y + (d / 2 - 0.025) * math.sin(a))
                outer = xyz(k, x + (d / 2 + 0.025) * math.cos(a), y + (d / 2 + 0.025) * math.sin(a))
                need(not rp(inner, n, -8, -3), ("open FPC hole", i, x, y))
                need(fr(outer, n, -8, -3) == [-6.32, -6.2], ("pin hole edge", i, x, y))
            holes += 1
            if abs(x) in (2.54, 3.81):
                need(not rl(pt, n, -25, -5), ("access", i, x, y))
                tool = bd.Cone(1.85, 0.65, 14.0).moved(
                    bd.Plane(origin=xyz(k, x, y, -13.32), x_dir=k["u"], z_dir=n).location
                )
                drivers.append(tool)
                tails += 1
            pins.append(
                bd.Cylinder(d / 2 - 0.13, 3.60).moved(
                    bd.Plane(origin=xyz(k, x, y, -6.80), x_dir=k["u"], z_dir=n).location
                )
            )
        diodes.append(box_at(k, (4.12, 1.95, 1.40), 0, -3.65, -7.02))
        caps[i] = swept(k)
        moves.append(axial(k, bd.Box(17.6, 17.6, 12.95), 8.175))
        housings.append(axial(k, probe))
    slot_gap = min(caps[i].distance(caps[j]) for i, j in combinations(caps, 2))
    bolt_gap = min(o.distance(Point(x, y)) - 3.25 for x, y in screws(m["base"]) for o in caps.values())
    need(slot_gap > 0.8 and bolt_gap > 1.0, "moving gap")
    bolts = []
    for x, y in screws(m["base"]):
        bolts.extend([tube(x, y, 1.5, -4.4, 20.6), tube(x, y, 3.25, 20.6, 22.6)])
        for ray in (rt, rl, rp):
            need(not ray((x, y, 0), (0, 0, 1), 0, 32), "frame bolt")
    for x, y in m["bolts"]:
        y = f.H - y
        bolts.extend(
            [tube(x, y, 1.0, 10.6, 20.6), tube(x, y, 2.0, 20.6, 22.3), tube(x, y, 2.38, 12.30, 14.28)]
        )
        for ray in (rt, rl, rp, rs):
            need(not ray((x, y, 0), (0, 0, 1), 0, 32), "IO bolt")
    jack = io(m)
    posts = []
    for el in board["parts"]:
        if el["kind"] in ("Module", "Link"):
            for pad in el["pads"]:
                x, y = pad["x"], f.H - pad["y"]
                need(not rp((x, y, 0), (0, 0, 1), 10, 20), "header alignment")
                posts.append(tube(x, y, 0.40, 11.25, 15.55))
    checks = []

    def pair(a, one, b, two):
        v = common(one, two)
        if v > 0.0001:
            print(a, b, v, flush=True)
        need(v < 0.0001, (a, b, v))
        checks.append(a + " / " + b)

    solids = {
        "plate": top,
        "bed": bed,
        "FPC": fab,
        "tray": tray,
        "lift": lift,
        "shim": spreader,
        "strokes": batch(moves),
        "bodies": batch(housings),
        "pins": batch(pins),
        "diode": batch(diodes),
        "access": batch(drivers),
        "screws": batch(bolts),
        "IO": batch(jack),
        "header_pins": batch(posts),
    }
    for a, names in [
        ("plate", "bed FPC tray lift shim strokes bodies pins screws IO"),
        ("bed", "FPC tray lift shim pins diode access screws IO header_pins"),
        ("FPC", "tray lift shim screws"),
        ("tray", "pins IO header_pins"),
        ("shim", "strokes screws IO header_pins"),
        ("access", "diode screws"),
        ("strokes", "screws lift IO"),
        ("pins", "FPC diode screws"),
        ("screws", "IO header_pins"),
    ]:
        for name in names.split():
            pair(a, solids[a], name, solids[name])
    return dict(
        hand=side,
        lip_checks=bore,
        stiffener_probes=seats,
        aligned_switch_holes=holes,
        header_contacts=len(posts),
        solder_tool_envelopes=tails,
        tool_tip_diameter_mm=1.30,
        tool_diameter_at_14mm_mm=3.70,
        pairs_checked=len(checks),
        tested_pairs=checks,
        overlaps=0,
        min_cap_gap_mm=round(slot_gap, 5),
        min_cap_to_M3_head_mm=round(bolt_gap, 5),
        flex_volume_error_mm3=round(abs(cores[0].volume - material_area * f.THICK), 7),
        flex_pieces=1,
        stiffener_count=22,
    )


def inspect(cad=BASE / "CAD", config=None, export=True):
    report = dict(
        physical_sample=False, keys=42, travel_mm=4, trial_fit=f.factory() if config is None else config
    )
    report["parts"] = {part: check_mesh(cad, part, export) for part in PARTS}
    report["fit"] = {}
    for hand in "LR":
        check = fit(f.design(hand, config), cad)
        report["fit"][hand] = check
        print(hand, check["pairs_checked"], "CAD interference checks passed", flush=True)
    (cad / "verified.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    inspect()
