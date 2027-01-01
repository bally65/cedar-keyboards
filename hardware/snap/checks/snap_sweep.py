"""Mixed fit geometry and copper checks. Includes all individual slider values."""

import sys, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from snap_board import circuit, design, BASE, f, check_lands
from sweep import configs
from pattern import verify_copper, survey, net_checks
from flex_form import split


def check(data):
    pair = {}
    for hand in "LR":
        m = design(hand, data)
        b = circuit(m)
        net_checks(m, b)
        v = verify_copper(m, b)
        q = survey(m, b)
        r = check_lands(m, b)
        assert len(split(m)) == 15
        pair[hand] = dict(
            fit=data[hand],
            trace_gap_mm=v["minima"]["copper_clearance"][0],
            edge_mm=v["minima"]["copper_outline"][0],
            land_to_bend_mm=r["land_to_bend_mm"],
            backer_to_bend_mm=q["min_island_to_bend_mm"],
            via_to_bend_mm=q["min_via_center_to_bend_mm"],
        )
    return pair


if __name__ == "__main__":
    records = []
    for i, data in enumerate(configs(), 1):
        records.append(check(data))
        if i % 10 == 0:
            print(i, "pairs", flush=True)
    for s in "LR":
        for finger in f.factory()[s]:
            assert {r[s]["fit"][finger] for r in records} == set(
                range(4, 13) if finger == "thumb" else range(52, 91)
            )
    (BASE / "checks/sweep.json").write_text(
        json.dumps(dict(physical_sample=False, profiles=records), indent=2) + "\n"
    )
    print(len(records) * 2, "patterns passed")
