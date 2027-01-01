"""Position rules shared by the assembly, configuration reader and independent fit checks.
All global locations in mm. CAD +Y toward the display edge, +Z up.
"""

import math, json
from pathlib import Path
from functools import lru_cache
from reach_board import LINK, ROOT_Y, hand_x

NEUTRAL = 28.0
SEAT = 6.54
TIP = 19.34
LOW, HIGH = 6, 18
PIN_Z = -14.50
GUIDES = (-4.40, 4.40)
CLAMP = 26.50
HALF_W = 9.60
MIN_PITCH = 19.6
SCREEN_Z = 20.61
NAMES = ("index_inner", "index", "middle", "ring", "pinky", "pinky_outer", "thumb")
# Outward mm, screenward mm, far angle, near angle.
VALUES = [
    [0, 0, 14, 12],
    [0, 2, 15, 13],
    [0, 5, 12, 10],
    [0, 3, 14, 12],
    [0, -3, 17, 15],
    [0, -5, 18, 16],
    [0, 0, 10, 10],
]


@lru_cache(maxsize=1)
def mount_limits():
    return json.loads((Path(__file__).resolve().parents[1] / "checks/limits.json").read_text())


def mount_defaults():
    return {s: [150, 10, 5, 10, 0] for s in "LR"}


def defaults():
    return dict(
        model="Grove42-Reach",
        version=1,
        mount=mount_defaults(),
        **{s: [v.copy() for v in VALUES] for s in "LR"},
    )


def validate(d):
    if (
        not isinstance(d, dict)
        or d.get("model") != "Grove42-Reach"
        or type(d.get("version")) is not int
        or d["version"] != 1
    ):
        raise ValueError("profile")
    for h in "LR":
        v = d.get(h)
        if type(v) != list or len(v) != 7:
            raise ValueError("seven cassettes per hand")
        prev = None
        for j, z in enumerate(v):
            if (
                type(z) != list
                or len(z) != 4
                or not all(type(n) in (int, float) and math.isfinite(n) for n in z)
            ):
                raise ValueError("four finite assembly settings")
            x, y, a, b = z
            if any(abs(round(num, 1) - num) >= 1e-7 for num in z):
                raise ValueError("use 0.1 mm and 0.1 degree increments")
            if abs(x) > (5 if j == 6 else 6) or abs(y) > (4 if j == 6 else 5):
                raise ValueError("translation limit")
            if any(not LOW <= q <= HIGH for q in [a, b]):
                raise ValueError("seat angle")
            if j < 6:
                c = 55 + 22 * j + x
                if prev is not None and c - prev < MIN_PITCH - 1e-7:
                    raise ValueError("adjacent rails")
                prev = c
    if "mount" in d:
        for h in "LR":
            rows = d["mount"]
            if type(rows) != dict or h not in rows:
                raise ValueError("hand mount")
            v = rows[h]
            if type(v) != list or len(v) != 5 or any(type(x) != int for x in v):
                raise ValueError("mount settings")
            c, a, t, u, o = v
            if (
                not -4 <= a <= 20
                or t not in (0, 5, 10, 15, 20)
                or not 0 <= u <= 20
                or o not in (-6, 0, 6)
            ):
                raise ValueError("mount travel")
            lo, hi = mount_limits()[str(t)][a + 4][:2]
            if not lo <= c <= hi:
                raise ValueError("desk clearance")
    return d


def location(h, i, setting):
    x, y = setting[:2]
    return (
        hand_x(h, (63 if i == 6 else 55 + 22 * i) + x),
        y + (-69 if i == 6 else 0),
        90 if i == 6 else 0,
    )


def frame(deg, sign=1):
    # Integrate the circular neutral-axis segment, then continue on its tangent.
    if sign == 0:
        return 0.0, 0.0, 0.0
    t = math.radians(deg)
    rad = LINK / t
    return (
        sign * (ROOT_Y * (1 + math.cos(t)) + rad * math.sin(t)),
        ROOT_Y * math.sin(t) + rad * (1 - math.cos(t)),
        sign * t,
    )


def moved(deg, sign, y, z):
    y0, z0, a = frame(deg, sign)
    return (y0 + math.cos(a) * y - math.sin(a) * z, z0 + math.sin(a) * y + math.cos(a) * z)


def guide(deg, sign, p):
    return moved(deg, sign, sign * p, PIN_Z)


def swno(h, j, k):
    return (37 if h == "L" else 40) + k if j == 6 else k * 12 + (6 - j if h == "L" else 7 + j)


def point(h, j, setting, k, dx=0, dy=0, dz=TIP):
    x, y, rz = location(h, j, setting)
    sign = 1 - k
    q, z = moved(setting[2 if k == 0 else 3], sign, dy, dz)
    return [x - q, y + dx, z + NEUTRAL] if rz else [x + dx, y + q, z + NEUTRAL]


def info(cfg):
    validate(cfg)
    out = {}
    for h in "LR":
        hand = []
        for j, v in enumerate(cfg[h]):
            x, y, rz = location(h, j, v)
            hand.append(
                dict(
                    index=j,
                    name=NAMES[j],
                    jst="J" + str(j + 1),
                    x=x,
                    y=y,
                    turn=rz,
                    far=v[2],
                    near=v[3],
                    contacts=[dict(number=swno(h, j, k), point=point(h, j, v, k)) for k in range(3)],
                )
            )
        out[h] = hand
    return out
