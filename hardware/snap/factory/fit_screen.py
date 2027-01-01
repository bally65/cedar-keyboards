"""Inspect actual incoming dimensions in mm before stocking an assembled Snap set.
This necessary fit screen checks two round bosses with a fixed mounted orientation
and a free XY translation. Pads, assembly rotation and thermal distortion still
require visual inspection. Never label unmeasured units as accepted.
"""

import csv, math, argparse
from pathlib import Path

FIELDS = "side,sw,hole1,hole2,boss1,boss2,hole_dx,hole_dy,boss_dx,boss_dy,stack,back_gap,film".split(
    ","
)


def check(row):
    d = {n: float(row[n]) for n in FIELDS[2:]}
    if not all(math.isfinite(v) for v in d.values()):
        raise ValueError("Non-finite measurement")
    margin = [(d["hole" + j] - d["boss" + j]) / 2 for j in "12"]
    error = math.hypot(d["hole_dx"] - d["boss_dx"], d["hole_dy"] - d["boss_dy"])
    residual = d["back_gap"] - d["film"]
    reasons = []
    if min(margin) < 0 or error > sum(margin) + 1e-8:
        reasons.append("paired sleeve fit impossible at this rotation")
    if not all(
        3.0 - 1e-8 <= d["hole" + j] <= 3.10 + 1e-8 and 2.85 - 1e-8 <= d["boss" + j] <= 2.95 + 1e-8
        for j in "12"
    ):
        reasons.append("outside nominal drawing band")
    # TOP view, sleeve 1 minus sleeve 2, Y toward operator. These are receiving
    # limits. Passing them never substitutes for the actual supplier drawing.
    for prefix, tolerance in (("hole", 0.05), ("boss", 0.10)):
        if (
            abs(d[prefix + "_dx"] - 6.35) > tolerance + 1e-8
            or abs(d[prefix + "_dy"] + 2.54) > tolerance + 1e-8
        ):
            reasons.append("check " + prefix + " spacing or coordinate direction")
    if abs(d["stack"] - 1.60) > 0.050001:
        reasons.append("review effective local stack")
    if d["film"] < 0 or d["back_gap"] < 0 or not -0.000001 <= residual <= 0.050001:
        reasons.append("check for preload or unsupported socket")
    return dict(
        pair_margin_mm=round(sum(margin) - error, 6),
        residual_gap_mm=round(residual, 6),
        result="REVIEW" if reasons else "DIMENSIONS ONLY",
        notes=" / ".join(reasons),
    )


def inspect(rows):
    found = set()
    for r in rows:
        i = int(r["sw"])
        s = "L" if (i <= 36 and (i - 1) % 12 < 6) or i in (37, 38, 39) else "R"
        if not (1 <= i <= 42 and i not in found and s == r["side"]):
            raise ValueError("Invalid or repeated key " + str(i))
        found.add(i)
        yield dict(side=s, sw=i, **check(r))
    if found != set(range(1, 43)):
        raise ValueError("A complete report needs all 42 positions")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("measurements", type=Path)
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    with a.measurements.open(encoding="utf-8-sig") as f:
        summary = list(inspect(csv.DictReader(f)))
    with a.out.open("x", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(summary)
    print("Dimensional screen only. Continue with the physical checks in QC.csv.")
    if any(q["result"] == "REVIEW" for q in summary):
        raise SystemExit(1)
