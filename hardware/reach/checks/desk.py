"""Conservative full-hand extents. Include every key position, all palm positions and a USB boot.
The flexible exterior cable past the molded boot is deliberately left for user routing.
"""

import math, json
from itertools import product
from pathlib import Path
import numpy as np
import trimesh

BASE = Path(__file__).resolve().parents[1]


def build():
    table = {}
    for angle in range(0, 21, 5):
        th = math.radians(angle)
        xy = []
        for hand in "LR":
            sign = 1 if hand == "L" else -1
            foot = trimesh.load_mesh(
                BASE / f"CAD/STL/reach_{hand.lower()}_shoe{angle:02d}.stl"
            ).vertices
            allp = np.array(
                list(product([-5, 189], [-145, 65], [0, 52.0]))
                + list(product([13.5, 34.5] if sign < 0 else [149.5, 170.5], [60, 82], [16, 27]))
            )
            xy.append(
                np.column_stack(
                    (sign * (allp[:, 0] - 92) * math.cos(th) - allp[:, 2] * math.sin(th), allp[:, 1])
                )
            )
            xy.append(np.column_stack((sign * (foot[:, 0] - 92 * math.cos(th)), foot[:, 1])))
        pts = np.vstack(xy)
        table[str(angle)] = []
        for yaw in range(-4, 21):
            alpha = math.radians(yaw)
            east = pts[:, 0] * math.cos(alpha) + pts[:, 1] * math.sin(alpha)
            north = -pts[:, 0] * math.sin(alpha) + pts[:, 1] * math.cos(alpha)
            lo = max(94, math.ceil(3.5 + east.max()))
            hi = min(188, math.floor(307.5 + east.min()))
            assert lo <= 150 <= hi and north.min() >= -180 and north.max() <= 100
            table[str(angle)].append(
                [
                    lo,
                    hi,
                    round(float(east.max()), 4),
                    round(float(east.min()), 4),
                    round(float(north.min()), 4),
                    round(float(north.max()), 4),
                ]
            )
    (BASE / "checks/limits.json").write_text(json.dumps(table, separators=(",", ":")) + "\n")
    return table


if __name__ == "__main__":
    print(len(build()) * 25, "angle pairs tested on both hands")
