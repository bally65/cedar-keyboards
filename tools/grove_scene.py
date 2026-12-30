"""Assembly illustration. Real tray, cradle and plate meshes, simplified purchased parts."""

from math import pi, sin, cos, radians
from mathutils import Matrix, Vector
import bpy, json, sys


def build(env, tilt):
    g = env
    root = g["base"]
    bpy.context.scene.cycles.samples = 22
    case, deck, accent, steel, black, bright, ink = [
        g[n] for n in ("case", "deck", "accent", "steel", "black", "bright", "ink")
    ]
    box, cap, mesh, cylinder, font, module = [
        g[n] for n in ("box", "cap", "mesh", "cylinder", "font", "module")
    ]
    cable = g["material"]("Woven graphite", "394947", 0.08, 0.63)
    boardcolor = g["material"]("Signal", "24423D", 0, 0.5)
    wood = g["material"]("Ochre", "B65F37", 0.08, 0.42)
    sys.path.insert(0, str(root / "hardware/electrical"))
    from grove import rounds

    def board(p):
        pts = []
        for start, mid, end in rounds(p):
            # Circular arc between tangent points, sampled for the render only.
            r = p["corner_mm"]
            x0 = (start[0] + end[0]) / 2
            y0 = (start[1] + end[1]) / 2
            vx, vy = x0 - mid[0], y0 - mid[1]
            d = (vx * vx + vy * vy) ** 0.5
            ctr = (mid[0] + r * vx / d, mid[1] + r * vy / d)
            import math

            begin, finish = [math.atan2(y - ctr[1], x - ctr[0]) for x, y in (start, end)]
            span = (finish - begin + pi) % (2 * pi) - pi
            pts.extend(
                (
                    ctr[0] + r * cos(begin + span * t / 12),
                    p["height_mm"] - ctr[1] - r * sin(begin + span * t / 12),
                )
                for t in range(13)
            )
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) < 0:
            pts.reverse()
        n = len(pts)
        verts = [(x, y, z) for z in (9, 10.6) for x, y in pts]
        faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        me = bpy.data.meshes.new("Grove42 PCB")
        me.from_pydata(verts, [], faces)
        me.update()
        o = bpy.data.objects.new("PCB", me)
        bpy.context.scene.collection.objects.link(o)
        g["attach"](o, boardcolor)

    def apply(old, t):
        bpy.context.view_layer.update()
        for o in set(bpy.context.scene.objects) - old:
            o.matrix_world = t @ o.matrix_world

    def wire(points, mat, r=0.43):
        v = bpy.data.curves.new("Ribbon", "CURVE")
        v.dimensions = "3D"
        v.resolution_u = 6
        v.bevel_depth = r
        v.bevel_resolution = 4
        v.use_fill_caps = True
        seg = v.splines.new("BEZIER")
        seg.bezier_points.add(len(points) - 1)
        for point, co in zip(seg.bezier_points, points):
            point.co = co
            point.handle_left_type = "AUTO"
            point.handle_right_type = "AUTO"
        o = bpy.data.objects.new("J1 link", v)
        bpy.context.scene.collection.objects.link(o)
        g["attach"](o, mat)

    arc = None
    if g.get("arcMode"):
        from arc_render import ArcRender

        arc = ArcRender(g)
        if "--column" in sys.argv:
            arc.trial(
                json.loads((root / "hardware/electrical/projects/Grove42L/profile.json").read_text())
            )
            return 27, 76

    anchors = []
    for sign, side in [(1, "L"), (-1, "R")]:
        if arc and "--well" in sys.argv and sign < 0:
            continue
        code = "Grove42" + side
        name = code.lower()
        p = json.loads((root / "hardware/electrical/projects" / code / "profile.json").read_text())
        w, h = p["width_mm"], p["height_mm"]
        a = radians(tilt)
        z = 8 + (w * sin(a) if sign < 0 else 0)
        shift = (
            Matrix.Translation((-sign * 115, 0, 0))
            @ Matrix.Rotation(-sign * radians(10), 4, "Z")
            @ Matrix.Translation((-w * cos(a) / 2, -h / 2, 0))
        )
        posture = shift @ Matrix.Translation((0, 0, z)) @ Matrix.Rotation(-sign * a, 4, "Y")
        old = set(bpy.context.scene.objects)
        mesh(name + f"_rise{tilt:02}", 0, 0, 0, wood)
        apply(old, shift)
        old = set(bpy.context.scene.objects)
        mesh(name + "_tray", 0, 0, 0, case)
        if arc:
            arc.deck(name)
        else:
            mesh(name + "_plate", 0, 0, 14.1, deck)
        offset = 1 if arc else 0
        board(p)
        for x, y in p["mounts"]:
            cylinder(x, h - y, 16.19 + offset, 2.65, 1.18, steel)
            for k in (-0.62, 0.95):
                box((x, h - y, 16.78 + offset), (2.8, 0.48, 0.07), ink, 0.04).rotation_euler.z = k
            cylinder(x, h - y, 12.35 - offset * 0.25, 2.5, 3.5 - offset * 0.5, case)
            cylinder(x, h - y, -1.6, 3.15, 3.2, steel)
        if arc:
            for k in arc.layout.locations(p):
                arc.add(k, g["legend"][k["sw"] - 1])
        else:
            for k in p["ergokeys"]:
                x, y = k["x"], h - k["y"]
                before = set(bpy.context.scene.objects)
                box((x, y, 12.35), (13.9, 13.9, 3.5), black, 0.38)
                cap(x, y, 20.4, g["legend"][k["index"]])
                apply(
                    before,
                    Matrix.Translation((x, y, 0))
                    @ Matrix.Rotation(-radians(k["angle"]), 4, "Z")
                    @ Matrix.Translation((-x, -y, 0)),
                )
        if sign < 0:
            module(28, h, 13.45, False)
            for dx in (-7.62, 7.62):
                box((28 + dx, h - 17.14, 11.7), (2.56, 33, 2.2), black, 0.24)
        textx = 91 if sign > 0 else 67
        font(
            "G R O V E   /   A R C" if arc else "G R O V E   /   4 2",
            textx,
            h - 7.45,
            15.65 + offset,
            2.81,
            bright,
        )
        font(
            "L   .   0 1" if sign > 0 else "0 2   .   R",
            135 if sign > 0 else 22,
            h - 63,
            15.65 + offset,
            2.8,
            bright,
        )
        # The cable has slack. J1 is a top-entry passive harness on both boards.
        cx = p["link_x"]
        cy = h - 17.43
        box((cx, cy, 16.95), (4, 25.8, 12.7), black, 0.45)
        box((cx, cy, 23.75), (4.7, 26.1, 3.2), cable, 0.35)
        anchors.append([posture @ Vector((cx, h - 6 - 2.54 * j, 25.35)) for j in range(10)])
        apply(old, posture)
    if len(anchors) < 2:
        return 210, 170
    for i, (left, right) in enumerate(zip(*anchors)):
        v = 4 * sin(pi * i / 9)
        wire(
            [
                left,
                left + Vector((1, 1, 6)),
                left + Vector((10, 5, 10)),
                (0, (left.y + right.y) / 2 + 11, (left.z + right.z) / 2 + 8 + v * 0.2),
                right + Vector((-10, 5, 10)),
                right + Vector((-1, 1, 6)),
                right,
            ],
            accent if i == 0 else cable,
            1.10,
        )
    return 405, 170
