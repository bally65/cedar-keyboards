"""Screen deterministic mixed settings of the shared templates. Only the PCB is swept.
Flex and FR4 tolerances still need to be approved on real samples.
"""

from pathlib import Path
import json, sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from pattern import survey, net_checks, verify_copper, need
from flex_board import f, circuit


def configs():
    for i in range(39):
        d = f.factory()
        for sgn, h in [(1, "L"), (-1, "R")]:
            d[h] = {
                "pinky": 52 + (i * sgn) % 39,
                "ring": 52 + (-i * sgn + 38) % 39,
                "middle": 52 + (sgn * 5 * i + 23) % 39,
                "index": 52 + (sgn * 7 * i + 14) % 39,
                "thumb": 4 + (i * sgn + 4) % 9,
            }
        yield d


def check(data):
    report = {}
    for s in "LR":
        m = f.design(s, data)
        b = circuit(m)
        net_checks(m, b)
        v = verify_copper(m, b)
        q = survey(m, b)
        report[s] = dict(
            fit=data[s],
            edge_clearance_mm=v["minima"]["copper_outline"][0],
            copper_clearance_mm=v["minima"]["copper_clearance"][0],
            stiffener_to_bend_mm=q["min_island_to_bend_mm"],
            via_to_bend_mm=q["min_via_center_to_bend_mm"],
        )
    return report


if __name__ == "__main__":
    results = []
    for i, d in enumerate(configs(), 1):
        results.append(check(d))
        if i % 10 == 0:
            print(i, "profiles per hand", flush=True)
    for hand in "LR":
        for key in f.factory()[hand]:
            values = set(res[hand]["fit"][key] for res in results)
            need(
                values == set(range(4, 13) if key == "thumb" else range(52, 91)),
                "not all values visited",
            )
    data = dict(
        physical_sample=False,
        method="39 mixed parameter sets on both hands. All individual control values covered. PCB geometry only.",
        profiles=results,
    )
    (Path(__file__).resolve().parent / "sweep.json").write_text(json.dumps(data, indent=2) + "\n")
    print("78 PCB patterns passed.")
