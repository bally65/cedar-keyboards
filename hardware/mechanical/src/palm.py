"""Grove42 Rev D front contour. Unit vectors in the horizontal CAD plane, lengths in mm."""

import math

EDGE = 5.4
FRONT = 41.0
FRONT_CORNER = 24.0
TOP = 16.8
FLOOR = 12.8
LIP = 14.3
OUTER_ROLL = 3.4
INNER_ROLL = 1.2
START, BOTTOM, END = 4.0, 24.0, 36.0
SAMPLE_WIDTH = 62.0
DX, DY = 114 / math.hypot(114, 32), -32 / math.hypot(114, 32)


def point(c, u, t, z=0):
    """u runs along the front. t is the normal distance from the sloped PCB edge."""
    left = c["half"] == "L"
    x = DX * u + DY * t
    return (x if left else c["width_mm"] - x, 32 + DY * u - DX * t, z)


def controls(t0, z0, t1, z1):
    # The x handles advance uniformly. Matching the first and last three heights
    # gives both zero slope and zero second derivative at the end of each curve.
    return [(t0 + (t1 - t0) * i / 5, z0 if i < 3 else z1) for i in range(6)]


def halves(points):
    """Exact de Casteljau split at the inflection point for stable meshing."""
    left, right = [], []
    while points:
        left.append(points[0])
        right.append(points[-1])
        points = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(points, points[1:])]
    return (left, right[::-1])


def spans(t0, z0, t1, z1):
    """Subdivide exactly, so the STL mesher sees the inflection and both shoulders."""
    pieces = [controls(t0, z0, t1, z1)]
    for _ in range(3):
        pieces = [half for p in pieces for half in halves(p)]
    return pieces


def profile(t):
    """Upper surface in the broad central section, for diagrams and verification."""

    def ease(v):
        return v**3 * (10 + v * (-15 + 6 * v))

    if t < START:
        return TOP
    if t < BOTTOM:
        return TOP + (FLOOR - TOP) * ease((t - START) / (BOTTOM - START))
    if t < END:
        return FLOOR + (LIP - FLOOR) * ease((t - BOTTOM) / (END - BOTTOM))
    if t <= FRONT - OUTER_ROLL:
        return LIP
    return LIP - OUTER_ROLL + math.sqrt(max(0, OUTER_ROLL**2 - (t - FRONT + OUTER_ROLL) ** 2))


def polygon(c):
    # The rear and side offsets follow the PCB edge normals. The longer front
    # line is tangent to both rounded corners and passes below all six bolts.
    h, w = c["height_mm"], c["width_mm"]
    slope = 12 / 55
    b = h - 12 + EDGE * math.hypot(1, slope)
    join = (h + EDGE - b) / slope

    def front(x):
        return 32 - 32 * x / 114 - FRONT / DX

    v = [
        (-EDGE, b - slope * EDGE),
        (join, h + EDGE),
        (w + EDGE, h + EDGE),
        (w + EDGE, front(w + EDGE)),
        (-EDGE, front(-EDGE)),
    ]
    return [(w - x, y) for x, y in v] if c["half"] == "R" else v


def boundary(c, offset=0):
    """Filleted plan contour for 1:1 print, desk preview and mesh checks."""
    v = polygon(c)
    out = []
    for i, p in enumerate(v):
        r = FRONT_CORNER if p[1] < 50 else c["corner_mm"] + EDGE

        def unit(q):
            return tuple((q[j] - p[j]) / math.dist(q, p) for j in range(2))

        a, b = unit(v[i - 1]), unit(v[(i + 1) % len(v)])
        half = math.acos(sum(x * y for x, y in zip(a, b))) / 2
        axis = [x + y for x, y in zip(a, b)]
        center = [p[j] + axis[j] * r / (math.hypot(*axis) * math.sin(half)) for j in range(2)]

        def angle(d):
            x, y = [p[j] + r * d[j] / math.tan(half) - center[j] for j in range(2)]
            return math.atan2(y, x)

        t = angle(a)
        span = (angle(b) - t + math.pi) % (2 * math.pi) - math.pi
        count = max(3, math.ceil(abs(span) * 40))
        for j in range(count + 1):
            arg = t + span * j / count
            out.append(
                [
                    round(center[0] + (r + offset) * math.cos(arg), 4),
                    round(center[1] + (r + offset) * math.sin(arg), 4),
                ]
            )
    return out
