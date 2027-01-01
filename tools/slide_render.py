"""Render the paired Slide add-on directly from its CAD mesh payload."""

from mathutils import Matrix
import json, math


def add_slide(g):
    build = g["make"]
    decode = g["decode"]
    paints = g["material"]
    data = json.loads(
        (g["base"] / "docs/slide-data.js").read_text().split("=", 1)[1].strip().rstrip(";")
    )

    def model(name, paint, frame):
        v, ix = data["meshes"][name]
        v = decode(v, "h")
        ix = decode(ix, "H")
        p = build(
            name,
            [[x / 80 for x in v[j : j + 3]] for j in range(0, len(v), 3)],
            [ix[j : j + 3] for j in range(0, len(ix), 3)],
            paint,
        )
        for poly in p.data.polygons:
            poly.use_smooth = True
        p.data.set_sharp_from_angle(angle=0.48)
        p.matrix_world = frame
        return p

    mat = paints("Satin alloy", "879A98", 0.28, 0.62)
    jade = paints("Slide insert", "357574", 0.04, 0.54)
    warm = paints("Palm saddle", "DF9058", 0.025, 0.62)
    amber = paints("Button head", "DDAC5E", 0.32, 0.49)
    trans = Matrix.Translation
    rot = Matrix.Rotation
    model("base", mat, Matrix.Identity(4))
    for y in (-170, -24, 24, 90):
        g["box"]((0, y, -3.5), (570, 12, 7), g["black"], 0.67)
    for j in (-1, 1):
        for x in range(90, 241, 5):
            g["box"]((x * j, -5.9, 3.012), (0.18, 4.2 if x % 10 == 0 else 2.2, 0.02), g["ink"], 0)
        for x in range(100, 241, 20):
            g["font"](str(x), x * j, -10.7, 3.02, 2.7, g["ink"])
    g["box"]((0, 0, 3.022), (0.20, 14, 0.02), g["ink"], 0)
    g["font"]("0", 0, -10.7, 3.02, 2.7, g["ink"])
    planes = {}
    for h, sign in (("L", 1), ("R", -1)):
        c, a, b, t, u = data["defaults"][h]
        ar = math.radians(a)
        br = math.radians(b)
        foot = trans((-sign * c, 0, 3)) @ rot(-sign * ar, 4, "Z") @ trans((-79 * math.cos(br), -65, 0))
        planes[h] = (
            foot
            @ trans((0, 0, 8.4 + (158 * math.sin(br) if sign < 0 else 0)))
            @ rot(-sign * br, 4, "Y")
        )
        model(h.lower() + "_foot%02d" % b, jade, foot)
        model("anchor", g["silver"], trans((-sign * (c + 24), 0, -5.5)))
        for x in [-sign * c, -sign * (c + 48)]:
            g["disk"](x, 0, 7.1, 5, 1, g["silver"])
            g["disk"](x, 0, 8.975, 4.8, 2.75, amber, 0.92)
            g["disk"](x, 0, 10.35, 1.61, 0.052, g["black"])

    def hand(h):
        a = data["defaults"][h]
        t, u = a[-2:]
        frame = planes[h]
        model(h.lower() + "_tray", g["case"], frame)
        vec = math.atan2(data["dy"], data["dx"])
        plate = (
            trans((0 if h == "L" else 158, 32, 0))
            @ rot(vec if h == "L" else -vec, 4, "Z")
            @ trans(((60 + u) * (1 if h == "L" else -1), -t, 10.50))
        )
        model("saddle", warm, frame @ plate)
        return frame

    g["slideHand"] = hand
