"""Conservative XY separation of independent harnesses on the full editor grid.

Include every point on the three circular arcs. Rectangles include the full free wire
radius but exclude plug housings, which are tested as solids by test_case.py.
"""

import itertools, json, math, sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / "src"))
import reach_cable as cable


def limits(hand, j, v):
    p, q, d, ux, uy, b, r, length = cable.fit(hand, j, v)
    # The two vertical turns project to straight lines. The long horizontal arc
    # reaches coordinate extrema at its endpoints or at a zero derivative.
    result = []
    for i, (u, w) in enumerate(((ux, uy), (uy, -ux))):
        peak = math.atan2(-u, w)
        angles = [-b, b] + [t for k in (-1, 0, 1) if -b <= (t := peak + k * math.pi) <= b]
        center = p[i] + u * d / 2 + w * (cable.R * math.sin(b) - r * math.cos(b))
        vals = [p[i], q[i]] + [center + r * (w * math.cos(t) - u * math.sin(t)) for t in angles]
        result.extend((min(vals) - cable.R_BUNDLE, max(vals) + cable.R_BUNDLE))
    return result, min(cable.R, r), length - math.dist(p, q)


def box(hand, j):
    l, f = (50, 40) if j == 6 else (60, 50)
    n = 0
    low = [math.inf] * 2
    high = [-math.inf] * 2
    radius = slack = math.inf
    for x, y in itertools.product(range(-l, l + 1), range(-f, f + 1)):
        v = (x / 10, y / 10, 6, 18)
        edge, r, s = limits(hand, j, v)
        for k in (0, 1):
            low[k] = min(low[k], edge[2 * k])
            high[k] = max(high[k], edge[2 * k + 1])
        if x in (-l, 0, l) and y in (-f, 0, f):
            for pt in cable.path(hand, j, v, 24):
                for k in (0, 1):
                    assert (
                        edge[2 * k] + cable.R_BUNDLE - 1e-8
                        <= pt[k]
                        <= edge[2 * k + 1] - cable.R_BUNDLE + 1e-8
                    )
        radius = min(r, radius)
        slack = min(s, slack)
        n += 1
    return dict(grid_positions=n, xy_min=low, xy_max=high, radius=radius, slack=slack)


def verify():
    facts = dict(
        physical_sample=False, grid_mm=0.1, bundle_diameter_mm=cable.R_BUNDLE * 2, positions=0, pairs=0
    )
    gap = math.inf
    for side in "LR":
        b = [box(side, j) for j in range(7)]
        for a, z in itertools.combinations(b, 2):
            margin = math.hypot(
                *(
                    max(0, a["xy_min"][k] - z["xy_max"][k], z["xy_min"][k] - a["xy_max"][k])
                    for k in (0, 1)
                )
            )
            assert margin > 0.15
            gap = min(gap, margin)
            facts["pairs"] += 1
        facts[side] = [
            dict(min_mm=[round(v, 6) for v in p["xy_min"]], max_mm=[round(v, 6) for v in p["xy_max"]])
            for p in b
        ]
        facts["positions"] += sum(q["grid_positions"] for q in b)
        assert min(q["radius"] for q in b) >= 2.65 and min(q["slack"] for q in b) > 5
    facts["xy_envelope_gap_mm"] = math.floor(gap * 10000) / 10000
    return facts


if __name__ == "__main__":
    result = verify()
    (BASE / "checks/cable-field.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        result["positions"],
        "harness positions,",
        result["pairs"],
        "envelope pairs, minimum XY gap",
        result["xy_envelope_gap_mm"],
        "mm",
    )
