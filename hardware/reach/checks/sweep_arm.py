"""Read back the kinematic parts. Sweep clamps and cap envelopes. No test of force or fatigue."""

import math, sys, json
from pathlib import Path
from itertools import product, combinations

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cadgen import build123d as bd
import reach_motion as m, reach_fit as f, reach_cable as c, reach_board as b
from shapely import LineString, Point, MultiPoint, box
from snap_fit import common
from test_case import read, batch
from reach_unit import bolt, entry
from snap_frame import housing, pad_shape, solder_tab, tube
from arc_design import mx_envelope, level_box


def check():
    rail = read("rail").moved(bd.Pos(0, 0, -24))
    wing = read("wing").moved(bd.Pos(0, 0, -17.85))
    guard = read("plate").moved(bd.Pos(0, 0, 1.66))
    body = mx_envelope().moved(bd.Pos(0, 0, 6.54))
    pad = pad_shape().moved(bd.Pos(0, 0, 6.54))
    socket = housing().moved(bd.Pos(0, 0, 6.54))
    tabs = batch([solder_tab(i).moved(bd.Pos(0, 0, 6.54)) for i in [-1, 1]])
    screen = entry()
    diode = level_box(4.14, 1.95, -1.52, -0.06, -4.55, -4.50)
    stp = read("flex")
    q = read("unit")
    assert stp.is_valid and q.is_valid
    tests = 0

    def clear(p, q, name):
        nonlocal tests
        v = common(p, q)
        tests += 1
        if v > 0.0001:
            raise ValueError((name, v))

    pins = []
    for dx, dy, d in [(-5.08, 0, 1.54), (5.08, 0, 1.54), (0, 0, 3.8)]:
        pins.append(tube(dx, dy, d / 2, -1.78, 1.54))
    for dx, dy in b.old.SLV:
        pins.append(level_box(1.04, 0.44, -1.81, 1.54, dx, -dy))
    package = dict(
        plate=guard, mx=body, terminals=batch(pins), socket=socket, film=pad, diode=diode, tabs=tabs
    )
    for (na, pa), (nb, pb) in combinations(package.items(), 2):
        clear(pa, pb, (na, nb))
    for tag, part in package.items():
        clear(wing, part, ("seat", tag))
        clear(rail, part, ("rail", tag))
        clear(stp, part, ("flex", tag))
        clear(screen, part, ("entry", tag))
    clear(rail, screen, "plug opening")
    clear(rail, stp, "FPC and rail")
    for sign, deg in [(1, 14), (-1, 12)]:
        mov = m.at_key(deg, sign)
        for key, p in {**package, "sled": wing}.items():
            clear(p.moved(mov), stp, ("tilt", sign, key))
    gauges = 0
    clearance = 100
    min_slot = 10
    end = 100
    low = 100
    slide = 100
    for sign, deg in product((-1, 1), range(f.LOW, f.HIGH + 1)):
        pose = m.at_key(deg, sign)
        mobile = wing.moved(pose)
        heads = batch([bolt(*f.guide(deg, sign, p)) for p in f.GUIDES])
        for part, tag in [(mobile, "seat"), (heads, "shafts and heads"), (guard.moved(pose), "plate")]:
            clear(part, rail, (tag, deg, sign))
        clear(heads, mobile, ("bores", deg, sign))
        # Conservative upper bound for the M3 screw and the complete square-nut travel.
        limit = level_box(5.6, 15.6, -21, -18.6, 0, sign * f.CLAMP)
        clear(mobile, limit, ("nut travel", deg, sign))
        gauges += 1
    # Axis-aligned X is common to all three seats. Evaluate the projected YZ
    # convex hulls for the complete stroke and for upward withdrawal.
    home = box(-8.8, 6.54 + 1.7, 8.8, 6.54 + 14.65)

    def hull(a, s, ys, zs):
        return MultiPoint([f.moved(a, s, y, z) for y, z in product(ys, zs)]).convex_hull

    for sign, j in product((-1, 1), range(600, 1801)):
        angle = j / 100
        for p in f.GUIDES:
            segment = LineString([f.guide(v, sign, p) for v in (f.LOW, f.HIGH)])
            delta = segment.distance(Point(f.guide(angle, sign, p)))
            min_slot = min(min_slot, 1.30 - 1.0 - delta, 2.85 - 2.35 - delta)
        cap = hull(angle, sign, [-8.8, 8.8], [8.24, 21.19])
        clearance = min(clearance, home.distance(cap))
        pull = hull(angle, sign, [-8.80, 8.8], [8.24, 25.79])
        end = min(end, pull.distance(home), cap.distance(box(-8.8, 8.24, 8.8, 25.79)))
        fin = hull(angle, sign, [-7.8, 7.8], [-17.85, -4.02])
        low = min(low, fin.bounds[1] + 18.6)
        q = hull(angle, sign, [-10.4, 10.4], [-4.35, 6.54])
        slide = min(slide, q.bounds[1] + 4.90)
    assert clearance > 1 and end > 0.15 and min_slot > 0.08 and low > 0.2 and slide > 0.25, (
        clearance,
        end,
        min_slot,
        low,
        slide,
    )
    result = dict(
        actual_solid_checks=tests,
        wing_cases=gauges,
        angular_samples=2402,
        min_guide_radial_reserve_mm=min_slot,
        cap_stroke_gap_mm=clearance,
        cap_release_mm=end,
        fin_to_nut_vertical_gap_mm=low,
        tray_to_arm_vertical_gap_mm=slide,
    )
    print(result, flush=True)
    return result


def profile_test():
    panels = m.flat_panels()
    sample = b.strip()
    flat = b.perimeter(b.STRIP).area
    hits = [a for p in sample["parts"] for a in p["pads"] if "drill" in a] + sample["vias"]
    nominal = 0.12 * (flat - sum(math.pi * a["drill"] ** 2 / 4 for a in hits))
    values = []
    for t0, t1 in [(6, 6), (6, 18), (18, 6), (14, 12), (18, 18)]:
        folded = m.formed(t0, t1, panels)
        p = folded.children[0]
        assert p.is_valid and len(p.solids()) == 1
        assert abs(p.volume - nominal) < 0.00001, (p.volume, nominal)
        values.append(dict(far=t0, near=t1, PI_volume_mm3=round(p.volume, 7)))
    return values


def leads():
    n = 0
    min_r = 100
    slack = 100
    for side in "LR":
        for j in range(7):
            for x, y in product(
                range(-5, 6) if j == 6 else range(-6, 7), range(-4, 5) if j == 6 else range(-5, 6)
            ):
                v = x, y, 14, 14
                p, q, d, dx, dy, beta, r, l = c.fit(side, j, v)
                line = c.path(side, j, v, 32)
                assert math.dist(p, line[0]) < 1e-6 and math.dist(q, line[-1]) < 1e-6
                edges = [math.dist(k, l) for k, l in zip(line, line[1:])]
                assert abs(sum(edges) - l) < 0.006, (j, v, sum(edges))
                assert max(edges) < 1.56
                min_r = min(min_r, c.R, r)
                slack = min(slack, l - math.dist(p, q))
                n += 1
    return dict(samples=n, min_radius_mm=min_r, least_length_over_chord_mm=round(slack, 5))


if __name__ == "__main__":
    result = {"sample": False, "motion": check(), "core": profile_test(), "looms": leads()}
    print(result["looms"])
    (b.HERE / "checks/motion.json").write_text(json.dumps(result, indent=2) + "\n")
