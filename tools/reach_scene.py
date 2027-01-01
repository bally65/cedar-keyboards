"""Blender drawings of the same Reach locks, key poses and OLED pixel buffer as the web version."""

import bpy, math, json, sys
from mathutils import Matrix, Vector


def run(g, mode):
    root = g["base"]
    sys.path.insert(0, str(root / "hardware/reach/src"))
    import reach_fit as f, reach_board as r, reach_cable as cables
    from reach_render import oled_face

    T = Matrix.Translation

    def rz(v):
        return Matrix.Rotation(math.radians(v), 4, "Z")

    def rx(v):
        return Matrix.Rotation(math.radians(v), 4, "X")

    def ry(v):
        return Matrix.Rotation(math.radians(v), 4, "Y")

    store = json.loads((root / "docs/reach-data.js").read_text().split("=", 1)[1].strip().rstrip(";"))
    data = store["meshes"]
    config = store["profile"]
    driver = g["driver"]
    textures = {}

    def model(n, c, tf):
        if n not in textures:
            raw = data[n]
            v = g["decode"](raw[0], "h")
            ind = g["decode"](raw[1], "H")
            obj = g["make"](
                n,
                [[q / raw[2] for q in v[i : i + 3]] for i in range(0, len(v), 3)],
                [ind[i : i + 3] for i in range(0, len(ind), 3)],
                c,
            )
            for poly in obj.data.polygons:
                poly.use_smooth = True
            obj.data.set_sharp_from_angle(angle=0.42)
            textures[n] = obj.data
        else:
            obj = bpy.data.objects.new(n, textures[n])
            g["scene"].collection.objects.link(obj)
        obj.matrix_world = tf
        return obj

    def box(tf, p, d, c, bevel=0.1):
        o = g["box"]((0, 0, 0), d, c, bevel)
        o.matrix_world = tf @ T(p)

    def disc(tf, p, r, h, c, bore=0):
        o = g["disk"](0, 0, 0, r, h, c, bore)
        o.matrix_world = tf @ T(p)

    amber = g["material"]("Machined buttons", "D69957", 0.55, 0.4)
    iron = g["material"]("Blue steel", "32556C", 0.18, 0.50)
    mat = g["material"]("Deck plate", "647B84", 0.12, 0.7)
    palm = g["material"]("Saddle", "EDA467", 0.02, 0.52)
    seal = g["material"]("Trim", "496965", 0.02, 0.60)
    dark = g["dark"]
    black = g["black"]
    blue = g["case"]

    def unit(tf, h, j, v, focus=False):
        model("reach_rail", iron, tf @ T((0, 0, -24)))
        box(tf, (r.JX, -r.JY, -3.21), (7.1, 3.0, 6.3), black, 0.21)
        for k in range(3):
            d = 1 - k
            deg = v[2 if k == 0 else 3]
            py, pz, rads = f.frame(deg, d)
            turn = tf @ T((0, py, pz)) @ rx(math.degrees(rads))
            model("reach_plate", dark, turn @ T((0, 0, 1.66)))
            if d:
                model("reach_wing", seal, turn @ T((0, 0, -17.85)))
            model("stiff", g["fr4"], turn)
            model("pi" + str(k), g["foil"], turn)
            mount = turn @ T((0, 0, f.SEAT))
            g["snapBase"](mount)
            box(turn, (-4.55, -4.5, -0.75), (3.8, 1.8, 1.36), black, 0.23)
            idx = f.swno(h, j, k)
            key = dict(
                sw=idx,
                seat=[0, 0, 0],
                u=[1, 0, 0],
                v=[0, 1, 0],
                axis=[0, 0, 1],
                code=store["keyboard"][0][idx - 1],
                row=3 if j == 6 else k,
            )
            driver.add(key, key["code"], adapter=mount)
            if d:
                for u in f.GUIDES:
                    yy, zz = f.guide(deg, d, u)
                    for s in [-1, 1]:
                        head = tf @ T((s * 7.88, yy, zz)) @ ry(90 * s)
                        disc(head, (0, 0, 0), 2.23, 2.54, amber)
                        disc(head, (0, 0, 1.27), 0.92, 0.024, black)
                raw = []
                for i in range(23):
                    t = math.radians(deg)
                    a = t * i / 22
                    rad = f.LINK / t
                    for x in [-4, 4]:
                        raw.append([x, d * (f.ROOT_Y + rad * math.sin(a)), rad * (1 - math.cos(a))])
                obj = g["make"](
                    "Neutral strip",
                    raw,
                    [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(22)],
                    g["foil"],
                )
                obj.matrix_world = tf

    if mode == "cassette":
        unit(T((0, 0, 24.1)), "L", 1, [0, 0, 14, 12], True)
        return
    model("base", mat, T((0, 0, 7)))
    for y in [-170, -24, 24, 90]:
        g["box"]((0, y, 3.5), (570, 12, 7), black, 0.6)
    for h, s in [("L", 1), ("R", -1)]:
        pre = "reach_" + h.lower() + "_"
        first = T((-150 * s, 0, 10)) @ rz(-s * 10) @ T((-92 * math.cos(math.radians(5)), 0, 0))
        tf = first @ T((0, 0, 8.4 + (184 * math.sin(math.radians(5)) if h == "R" else 0))) @ ry(-s * 5)
        model(pre + "shoe05", seal, first)
        model(pre + "tray", blue, tf)
        model(pre + "hub", g["fr4"], tf @ T((0, 0, 5.4)))
        model(pre + "rim", dark, tf @ T((0, 0, 23)))
        model(pre + "pod", dark, tf @ T((0 if h == "R" else 184, 60, 7)))
        model("saddle", palm, tf @ T((r.hand_x(h, 115), -101, 22.8)))
        before = set(g["scene"].objects)
        oled_face(
            g,
            h,
            (0 if h == "R" else 26, -64, 0.01),
            layer=(0 if h == "L" else 2),
            pressed=([15, 17] if h == "L" else [20, 40]),
        )
        g["apply"](before, tf)
        ux = r.hand_x(h, 23.8)
        box(tf, (ux, 68.52, 21.05), (11.8, 16, 5.6), black, 1.02)
        box(tf, (ux, 77, 21.05), (5.3, 6, 4.3), iron, 0.6)
        p = tf @ Vector((ux, 79, 21.05))
        g["path"](
            [
                p,
                p + Vector((2 * s, 12, 0)),
                p + Vector((s * 11, 50, -3)),
                p + Vector((s * 20, 162, -19)),
                p + Vector((s * 8, 344, -30)),
            ],
            black,
            1.63,
            True,
        )
        for i, v in enumerate(config[h]):
            x, y, rz0 = f.location(h, i, v)
            unit(tf @ T((x, y, 28)) @ rz(rz0), h, i, v)
            path = [tf @ Vector(p) for p in cables.path(h, i, v)]
            g["path"](path, black, 1)
            px, py = r.jc(h, i)
            box(tf, (px, 60 - py, 10.15), (7.05, 3.25, 6.3), black, 0.18)
        brand = tf @ T((r.hand_x(h, 144), -63.3, 24.88))
        g["font"]("G R O V E    /    4 2", 0, 0, 0, 3.26, g["winter"]).matrix_world = brand
