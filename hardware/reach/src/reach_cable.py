"""Constant-length routing gauge between opposed five-position SH plugs.
Two vertical quarter-turns blend into a planar arc. No cable stiffness model.
"""

import math
from reach_board import jc, JX, JY
from reach_fit import location, NEUTRAL

R = 2.65
R_BUNDLE = 1.0
HUB = 7.0 + 6.30
TOP = NEUTRAL - 0.06 - 6.30
DROP = (TOP - HUB - 2 * R) / 2


def termini(hand, j, v):
    x, y = jc(hand, j)
    X, Y, a = location(hand, j, v)
    return (x, 60 - y, HUB), (X + (JY if a else JX), Y + (JX if a else -JY), TOP)


def fit(hand, j, v):
    p, q = termini(hand, j, v)
    dx = q[0] - p[0]
    dy = q[1] - p[1]
    d = math.hypot(dx, dy)
    length = 30.0 if j == 6 else 25.6
    arc = length - 2 * DROP - math.pi * R
    if not 2 * R + arc > d:
        raise ValueError("Insufficient free length")
    lo, hi = 0.0, math.pi * 0.92
    for _ in range(40):
        b = 0.5 * (lo + hi)
        if 2 * R * math.cos(b) + arc * math.sin(b) / b > d:
            lo = b
        else:
            hi = b
    radius = arc / (2 * b)
    if radius < R:
        raise ValueError("radius")
    return p, q, d, dx / d, dy / d, b, radius, length


def path(hand, j, v, n=12):
    p, q, d, ux, uy, b, r, l = fit(hand, j, v)

    def to(x, y, z):
        return (p[0] + ux * x + uy * y, p[1] + uy * x - ux * y, z)

    c, s = math.cos(b), math.sin(b)
    pts = [p]
    for i in range(n + 1):
        a = i * math.pi / (2 * n)
        t = R * (1 - math.cos(a))
        pts.append(to(c * t, s * t, HUB + DROP + R * math.sin(a)))
    for i in range(1, 2 * n):
        a = b * (1 - i / n)
        pts.append(to(0.5 * d - r * math.sin(a), R * s + r * (math.cos(a) - c), HUB + DROP + R))
    for i in reversed(range(n + 1)):
        a = i * math.pi / (2 * n)
        t = R * (1 - math.cos(a))
        pts.append(to(d - c * t, s * t, TOP - DROP - R * math.sin(a)))
    return pts + [q]


def sweep(hand, j, v):
    from cadgen import build123d as bd

    pts = path(hand, j, v, 4)
    w = bd.Wire(
        [
            bd.Edge.make_line(pts[0], pts[1]),
            bd.Edge.make_three_point_arc(pts[1], pts[3], pts[5]),
            bd.Edge.make_three_point_arc(pts[5], pts[9], pts[13]),
            bd.Edge.make_three_point_arc(pts[13], pts[15], pts[17]),
            bd.Edge.make_line(pts[17], pts[18]),
        ]
    )
    s = bd.sweep(bd.Circle(R_BUNDLE).moved(bd.Pos(*pts[0])), path=w)
    s.color = bd.Color("#304243")
    s.label = "Loom J" + str(j + 1)
    return s
