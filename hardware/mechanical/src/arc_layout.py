"""Grove42 Arc, Rev E. Right-handed CAD coordinates, mm. Positive Y faces away from the user.
The PCB datum remains at the left rear corner of each half in the KiCad profile.
"""

from math import sin, cos, radians, degrees, asin, tan

CONTACT = 12.8
STROKE = 4.0
RADIUS = (54.0, 54.0, 64.0, 74.0, 66.0, 66.0)
HOME_Z = (25.7, 25.7, 24.4, 23.6, 24.4, 24.5)
DIGITS = ("pinky_outer", "pinky", "ring", "middle", "index", "index_inner")
PITCH = 19.05
TOP = 16.6
BOTTOM = 13.6
HOLE = 14.0
CLIP = 1.5
BEZEL = 18.3
POCKET = 16.1
CAP = 17.6
DISH_RADIUS = 36.0
THUMB_TILT = 8.0
THUMB_RAKE = -4.0
THUMB_SHIFT = (-3.0, 3.2)
THUMB_Z = (25.6, 23.8, 25.6)


def xyz(p, u=0, v=0, w=0):
    return tuple(p["seat"][j] + u * p["u"][j] + v * p["v"][j] + w * p["axis"][j] for j in range(3))


def basis(a, b, g):
    a, b, g = map(radians, (a, b, g))
    ca, cb, cg = cos(a), cos(b), cos(g)
    sa, sb, sg = sin(a), sin(b), sin(g)
    return (
        (cg * cb, sg * cb, -sb),
        (cg * sb * sa - sg * ca, sg * sb * sa + cg * ca, cb * sa),
        (cg * sb * ca + sg * sa, sg * sb * ca - cg * sa, cb * ca),
    )


def thumb_rise(tilt):
    # Keep the original 1.8 mm rise at 8 degrees. The yawed fan is an independent fit.
    return 1.8 * (tan(radians(tilt / 2)) / tan(radians(THUMB_TILT / 2)))


def pose(k, c, rs=RADIUS, thumb=THUMB_TILT):
    sign = 1 if k["side"] == "L" else -1
    j = k["c"] if sign == 1 else 11 - k["c"]
    r = k["r"]
    x, y = k["x"], c["height_mm"] - k["y"]
    roll = 0.0
    yaw = -k["angle"]
    if r < 3:
        if j == 0:
            y += 1.80
        radius = rs[j]
        pitch = (1 - r) * degrees(asin(PITCH / radius))
        z = HOME_Z[j] + CONTACT + radius * (1 - cos(radians(pitch)))
        digit = DIGITS[j]
    else:
        x += sign * THUMB_SHIFT[0]
        y -= THUMB_SHIFT[1]
        pitch = THUMB_RAKE
        roll = (4 - j) * sign * thumb
        z = THUMB_Z[1] + (thumb_rise(thumb) if j != 4 else 0) + CONTACT
        radius = None
        digit = "thumb"
    u, v, n = basis(pitch, roll, yaw)
    seat = [p - CONTACT * e for p, e in zip([x, y, z], n)]
    return dict(
        sw=k["index"] + 1,
        code=k["code"],
        side=k["side"],
        row=r,
        col=k["c"],
        scan=k["scan"],
        digit=digit,
        radius=radius,
        pitch=pitch,
        roll=roll,
        yaw=yaw,
        u=u,
        v=v,
        axis=n,
        seat=seat,
        contact=(x, y, z),
    )


def locations(c, rs=RADIUS, thumb=THUMB_TILT):
    return [pose(k, c, rs, thumb) for k in c["ergokeys"]]


def walls(k, width):
    # Inner recess is vertically accessible. Grow its uphill side to accommodate
    # the housing's horizontal shift below the angled, 1.5 mm retaining rim.
    def bounds(component):
        d = 3 * k[component][2] / k["axis"][2]
        return (-width / 2 + min(d, 0), width / 2 + max(d, 0))

    return bounds("u"), bounds("v")


def ledge(k, width):
    (x0, x1), (y0, y1) = walls(k, width)
    return [xyz(k, x, y) for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]


STEMS = {"arc_cap117": 1.17, "arc_cap120": 1.20, "arc_cap125": 1.25}
STRIPS = {"arc_pinky54": 1, "arc_ring64": 2, "arc_middle74": 3, "arc_index66": 4}
THUMB_TRIALS = {"arc_thumb_l": "L", "arc_thumb_r": "R"}
PARTS = ["grove42l_arc", "grove42r_arc", "arc_fit", "arc_lift", *STEMS, *STRIPS, *THUMB_TRIALS]
