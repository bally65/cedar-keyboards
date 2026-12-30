"""Envelope check across all slider values. A positive separation of two convex hulls
bounds every pair of their member footprints, including independent finger choices.
This does not replace the 3D, meshing and hardware checks on each custom deck.
"""

import itertools
import json
from shapely import MultiPoint, Point, box
from arc_mesh import ARC, MECH
from arc import swept, need
import arc_layout as a


def bounds(side):
    c = json.loads(
        (MECH.parent / "electrical/projects" / ("Grove42" + side) / "profile.json").read_text()
    )
    caps = {}
    towers = {}
    pins = []
    for key in c["ergokeys"]:
        is_thumb = key["r"] == 3
        poses = (
            [a.pose(key, c, thumb=t) for t in range(4, 13)]
            if is_thumb
            else [a.pose(key, c, (r,) * 6) for r in range(52, 91)]
        )
        num = key["index"] + 1
        caps[num] = MultiPoint([v for k in poses for v in swept(k).exterior.coords]).convex_hull
        towers[num] = MultiPoint([v[:2] for k in poses for v in a.ledge(k, a.BEZEL)]).convex_hull
        pins.extend(
            a.xyz(k, dx, dy, -8.6)[2] - 10.6
            for k in poses
            for dx, dy in ((2.54, 5.08), (-3.81, 2.54), (0, 0))
        )

    def compare(p, q):
        d, i, j = min((p[i].distance(q[j]), i, j) for i, j in itertools.permutations(p, 2))
        return dict(gap_mm=round(d, 5), keys=[i, j])

    m3 = min(
        obj.distance(Point(x, 124 - y)) - 3.25
        for obj in [*caps.values(), *towers.values()]
        for x, y in c["mounts"]
    )
    hardware = [box(c["link_x"] - 2.55, 93, c["link_x"] + 2.55, 120)]
    if side == "R":
        hardware.append(box(19.11, 90.35, 36.89, 123.37))
    elec = min(obj.distance(hw) for obj in [*caps.values(), *towers.values()] for hw in hardware)
    cc = compare(caps, caps)
    ct = compare(caps, towers)
    tt = compare(towers, towers)
    need(cc["gap_mm"] > 0.8 and ct["gap_mm"] > 0.5 and tt["gap_mm"] > 0.5, (cc, ct, tt))
    need(m3 > 0.45 and elec > 1 and min(pins) > 3, (m3, elec, min(pins)))
    return dict(
        key_poses=len(pins) // 3,
        keys=len(caps),
        caps=cc,
        cap_to_other_tower=ct,
        towers=tt,
        bolt_gap_mm=round(m3, 5),
        header_gap_mm=round(elec, 5),
        pin_gap_mm=round(min(pins), 5),
    )


if __name__ == "__main__":
    result = dict(
        method="Convex hull of 4 mm swept XY projections over each permitted discrete setting, per key. Nominal pin tip Z checked separately.",
        physical_sample=False,
        finger_radii_mm=[52, 90],
        thumb_degrees=[4, 12],
        step=1,
        combinations_per_hand=39**4 * 9,
        sides={side: bounds(side) for side in "LR"},
    )
    (ARC / "range.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result)
