"""Render the generated Flex assembly or its solder side from the checked placement map.
Run Blender 5 with --background --factory-startup -P tools/flex_render.py -- [assembly|foil|stack|front]
"""

import sys, bpy, json, base64, array
from mathutils import Matrix, Vector
from pathlib import Path
from math import sin, cos, radians, pi

base = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(base / "tools"))
from arc_render import ArcRender

mode = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "assembly"
scene = bpy.context.scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene.render.engine = "CYCLES"
scene.cycles.samples = 26
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
scene.render.resolution_x = 1512
scene.render.resolution_y = 940
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.world.use_nodes = True
scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (0.90, 0.94, 1, 1)
scene.world.node_tree.nodes.get("Background").inputs[1].default_value = 0.68
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"


def material(n, hexcode, metal=0, r=0.42):
    mat = bpy.data.materials.new(n)
    mat.use_nodes = True
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value = tuple(
        (int(hexcode[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)
    ) + (1,)
    node.inputs["Metallic"].default_value = metal
    node.inputs["Roughness"].default_value = r
    return mat


case = material("Case", "23574D")
dark = material("Deck", "265147")
foam = material("Support", "5A8175")
main = material("Porcelain", "FAF2E1")
bright = material("Marker", "FCF8E2")
winter = material("Pale green", "B3CABB")
black = material("Molding", "1B292D")
silver = material("Plating", "B4C6CC", 0.77, 0.32)
gold = material("ENIG", "FFBA49", 0.65, 0.29)
cu = material("Traces", "88420B", 0.37, 0.39)
foil = material("Polyimide", "E99A18", 0.26, 0.32)
fr4 = material("Top stiffener", "487761", 0, 0.4)
table = material("Warm light gray", "ECEAE2")
feet = material("Support cradle", "CF7546")
harness = material("Cable", "354B48")
ink = material("Legend", "233D33")


def add(o, m):
    o.data.materials.append(m)
    return o


def make(name, verts, faces, m):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    return add(obj, m)


def box(p, d, m, r=0):
    x, y, z = (v * 0.5 for v in d)
    v = [
        (-x, -y, -z),
        (x, -y, -z),
        (x, y, -z),
        (-x, y, -z),
        (-x, -y, z),
        (x, -y, z),
        (x, y, z),
        (-x, y, z),
    ]
    o = make(
        "Details",
        v,
        [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
        m,
    )
    o.location = p
    if r:
        b = o.modifiers.new("Radius", "BEVEL")
        b.width = r
        b.segments = 3
    return o


def mesh(name, x, y, z, m):
    fn = (base / "hardware/mechanical/STL" / (name + ".stl")).resolve()
    bpy.ops.wm.stl_import(filepath=str(fn), use_scene_unit=False)
    obj = bpy.context.selected_objects[0]
    obj.location = (x, y, z)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    obj.data.set_sharp_from_angle(angle=0.4)
    return add(obj, m)


def font(t, x, y, z, size, m):
    text = bpy.data.curves.new("Mark", "FONT")
    text.align_x = "CENTER"
    text.align_y = "CENTER"
    text.body = t
    text.size = size
    ob = bpy.data.objects.new(t, text)
    scene.collection.objects.link(ob)
    ob.location = (x, y, z)
    return add(ob, m)


def disk(x, y, z, r, h, m, inner=0):
    n = 26
    vs = [
        (d * cos(i * pi * 2 / n), d * sin(i * pi * 2 / n), zz)
        for d, zz in [(r, -h / 2), (r, h / 2), (inner, h / 2), (inner, -h / 2)]
        for i in range(n)
    ]
    faces = [
        (i + j * n, (i + 1) % n + j * n, (i + 1) % n + ((j + 1) % 4) * n, i + ((j + 1) % 4) * n)
        for i in range(n)
        for j in range(4)
    ]
    o = make("Pad", vs, faces, m)
    o.location = (x, y, z)
    return o


def path(coords, mat, r, soft=False):
    curve = bpy.data.curves.new("Route", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = r
    curve.bevel_resolution = 3
    curve.use_fill_caps = True
    line = curve.splines.new("BEZIER" if soft else "POLY")
    if soft:
        line.bezier_points.add(len(coords) - 1)
        for p, c in zip(line.bezier_points, coords):
            p.co = c
            p.handle_left_type = p.handle_right_type = "AUTO"
    else:
        line.points.add(len(coords) - 1)
        for p, c in zip(line.points, coords):
            p.co = (*c, 1)
    o = bpy.data.objects.new("Route", curve)
    scene.collection.objects.link(o)
    return add(o, mat)


def apply(before, frame):
    bpy.context.view_layer.update()
    for item in set(scene.objects) - before:
        item.matrix_world = frame @ item.matrix_world


def decode(d, fmt):
    arr = array.array(fmt)
    arr.frombytes(base64.b64decode(d))
    if sys.byteorder != "little" and fmt != "B":
        arr.byteswap()
    return arr


is_glide = mode.startswith("glide-")
optical = mode in ("oled", "screens","glide-ink","glide-mist","glide-side")
reach = mode in ("reach", "cassette", "keys", "reach-side","glide-pair","glide-keys")
snap = "--snap" in sys.argv or optical or reach
data = json.loads(
    (base / ("docs/snap-data.js" if snap else "docs/flex-data.js"))
    .read_text()
    .split("=", 1)[1]
    .strip()
    .rstrip(";")
)
if snap:
    from snap_render import book

    book(globals())
driver = ArcRender(globals())
slide = mode in ("slide", "shoe", "grip")
if slide:
    from slide_render import add_slide

    add_slide(globals())


def flex(hand, copper=True):
    a = data[hand]
    z0 = data["z0"]

    def mappt(x, y, z, n):
        if not n:
            return (x, y, z0 + z)
        x0, y0, dx, dy, t, arc, theta, _ = a["folds"][n - 1]
        s = dx * (x - x0) + dy * (y - y0)
        if s <= t:
            return (x, y, z0 + z)
        ang = theta * min(1, (s - t) / arc)
        bend = arc / theta
        extra = max(0, s - t - arc)
        shift = t + (bend - z) * sin(ang) + extra * cos(ang) - s
        return x + dx * shift, y + dy * shift, z0 + bend - (bend - z) * cos(ang) + extra * sin(ang)

    def axis(x, y, n):
        p = Vector(mappt(x, y, 0, n))
        v = Vector(mappt(x, y, 1, n)) - p
        return Matrix.Translation(p) @ Vector((0, 0, 1)).rotation_difference(v).to_matrix().to_4x4()

    for name, paint in [("flex", foil), ("stiff", fr4)]:
        a0, a1, a2 = a[name]
        v = decode(a0, "h")
        idx = decode(a1, "H")
        owner = decode(a2, "B")
        pts = [mappt(*(x / 200 for x in v[j : j + 3]), owner[j // 3]) for j in range(0, len(v), 3)]
        make(name, pts, [idx[j : j + 3] for j in range(0, len(idx), 3)], paint)
    if copper:
        for net, l, v in a["traces"]:
            z = 0.046 if l == "F" else -0.046
            path([mappt(x, y, z, i) for x, y, i in v], cu, 0.104)
        for ref, pin, net, x, y, n, diam, hole, spin in a["pads"]:
            M = axis(x, y, n)
            if hole:
                pad = disk(0, 0, 0, diam / 2, 0.16, gold, hole / 2)
                pad.matrix_world = M
            else:
                ob = box(
                    (0, 0, 0),
                    (2.55, 2.50, 0.17) if ref.startswith("SW") else (0.90, 0.95, 0.17),
                    gold,
                    0.035,
                )
                ob.matrix_world = M @ Matrix.Rotation(-radians(spin), 4, "Z")
        for net, x, y, n in a["vias"]:
            disk(0, 0, 0, 0.30, 0.148, cu, 0.15).matrix_world = axis(x, y, n)
    for k in a["switches"]:
        M = driver.local(k)

        def sm(x, y, z, dims, col, r):
            obj = box((0, 0, 0), dims, col, r)
            obj.matrix_world = M @ Matrix.Translation((x, y, z))

        if snap:
            snapBase(M)
        dz = 0.28 if snap else 0
        sm(0, -3.65, -7.03 - dz, (2.75, 1.55, 1.16), black, 0.14)
        sm(0.83, -3.65, -7.60 - dz, (0.33, 1.4, 0.035), winter, 0.005)
        for sg in [-1, 1]:
            sm(sg * 1.55, -3.65, -6.58 - dz, (0.69, 0.63, 0.41), silver, 0.06)
    return a


frames = {}


def build(hand, spread=False):
    s = 1 if hand == "L" else -1
    old = set(scene.objects)
    stem = "grove42" + hand.lower()
    a = data[hand]

    def internal(name, z, m, x=0, y=0):
        if snap:
            kind = {"_upper": "deck", "_lower": "bed", "_grid": "grid", "_lid": "lid"}
            tag = (
                "snap_shim"
                if name == "flex_shim"
                else "snap_" + hand.lower() + "_" + kind[name[len(stem) :]]
            )
            return mesh("../../snap/CAD/STL/" + tag, x, y, z, m)
        return mesh("../../flex/CAD/STL/" + name, x, y, z, m)

    if spread:
        frames[hand] = Matrix.Translation((-79, -62, -9.0))
    elif slide:
        frames[hand] = slideHand(hand)
        old = set(scene.objects)
    else:
        alpha = radians(5)
        pos = (
            Matrix.Translation((-s * 122, 0, 0))
            @ Matrix.Rotation(-s * radians(10), 4, "Z")
            @ Matrix.Translation((-79 * cos(alpha), -62, 0))
        )
        frame = (
            pos
            @ Matrix.Translation((0, 0, 8 + (0 if hand == "L" else 158 * sin(alpha))))
            @ Matrix.Rotation(-s * alpha, 4, "Y")
        )
        mesh(stem + "_rise05", 0, 0, 0, feet)
        apply(old, pos)
        old = set(scene.objects)
        frames[hand] = frame
        mesh(stem + "_tray", 0, 0, 0, case)
    if snap:
        internal(stem + "_grid", 3 - (22 if spread else 0), feet)
    internal(stem + "_lower", 9, foam)
    previous = set(scene.objects)
    flex(hand, spread)
    if not spread:
        if snap or hand == "R":
            ux = a["port"] if snap else 23.8
            box((ux, 106.86, 18.75), (17.78, 33.02, 1.44), black, 0.34)
            box((ux, 120.72, 21.015), (8.96, 7.6, 3.14), silver, 0.56)
            box((ux, 108, 19.96), (6.7, 6.7, 1.0), harness, 0.15).rotation_euler.z = pi / 4
            for x in (ux - 7.62, ux + 7.62):
                for j in range(13):
                    disk(x, 122.1 - j * 2.54, 19.49, 0.83, 0.18, gold, 0.36)
                    box((x, 122.1 - j * 2.54, 19.65), (0.61, 0.61, 0.8), silver, 0.04)
            for x in (-3.05, 3.05):
                box((ux + x, 97.3, 19.94), (4, 3, 1), silver, 0.28)
                disk(ux + x, 97.3, 20.6, 1.15, 0.68, black)
            font("KB2040", 23.8, 92.5, 19.55, 1.24, bright)
        if not snap:
            box((a["port"], 106.57, 21.5), (3.70, 25.7, 11.80), black, 0.48)
    if spread:
        apply(previous, Matrix.Translation((0, 0, 36)))
    internal("flex_shim", 15.60 + (56 if spread else 0), winter, 19.6 if s < 0 else 138.4, 103.775)
    dz = 75 if spread else 0
    if optical:
        mesh("../../reach/CAD/STL/oled_" + hand.lower() + "_deck", 0, 0, 15.72, dark)
    else:
        internal(stem + "_upper", (15.72 if snap else 17.6) + dz, dark)
    if not spread:
        if optical:
            from reach_render import oled_face

            oled_face(globals(), hand)
        elif snap:
            internal(stem + "_lid", 20.6, dark)
        for x, y in a["mounts"] + ([] if snap else a["bolts"]):
            r = 2.55 if [x, y] in a["mounts"] else 1.78
            disk(x, 124 - y, 21.05, r, 0.9, silver, 0.22)
            for phi in [pi / 4, -pi / 4]:
                box((x, 124 - y, 21.54), (r * 1.16, 0.32, 0.07), harness, 0.05).rotation_euler.z = phi
        for k in a["switches"]:
            if snap and mode == "swap" and k["sw"] == 17:
                driver.add(dict(k, sw=38), k["code"], lift=17.0, split=10.0)
            else:
                driver.add(k, k["code"])
    font(
        "G R O V E    /    S N A P" if snap else "G R O V E    /    F L E X",
        78,
        115.4,
        20.66 + dz,
        2.20,
        winter,
    )
    apply(old, frames[hand])


if reach:
    from reach_scene import run

    run(globals(), mode)
elif mode == "shoe":
    pass
elif mode == "grip":
    build("L")
elif mode in ("foil", "front"):
    previous = set(scene.objects)
    hand = "R" if mode == "foil" else "L"
    flex(hand)
    flip = mode == "foil"
    T = (
        Matrix.Translation((0, 0, 26 if flip else -10))
        @ Matrix.Rotation(pi if flip else 0, 4, "Y")
        @ Matrix.Translation((-79, -62, 0))
    )
    apply(previous, T)
elif mode == "module":
    snapModule()
elif mode == "swap":
    build("L")
elif mode == "stack":
    build("L", True)
else:
    build("L")
    build("R")
    if snap:
        for hand, sign in [("L", -1), ("R", 1)]:
            mat = frames[hand]
            pos = data[hand]["port"]
            old = set(scene.objects)
            # Factory-molded USB-C plugs. Both leads exit to ordinary data ports.
            box((pos, 132.02, 21.04), (11.7, 15.0, 5.5), black, 1.18)
            box((pos, 141.5, 21.04), (5.2, 4.0, 4.5), dark, 0.90)
            box((pos, 125.7, 21.04), (9.0, 1.9, 5.44), silver, 0.36)
            apply(old, mat)
            point = mat @ Vector((pos, 143, 21.04))
            path(
                [
                    point,
                    point + Vector((sign * 3, 16, 0)),
                    point + Vector((sign * 4, 44, -3)),
                    point + Vector((-sign * 14, 115, -6)),
                    point + Vector((-sign * 16, 280, -8)),
                ],
                black,
                1.62,
                True,
            )
    for j in range(0 if snap else 10):
        l = frames["L"] @ Vector((data["L"]["port"], 118 - 2.54 * j, 26.8))
        r = frames["R"] @ Vector((data["R"]["port"], 118 - 2.54 * j, 26.8))
        path(
            [
                l,
                l + Vector((0.6, 0, 7)),
                l + Vector((10, 0, 11)),
                (0, (l.y + r.y) / 2 - 5.0, (l.z + r.z) / 2 + 7),
                r + Vector((-10, 0, 11)),
                r + Vector((-0.6, 0, 7)),
                r,
            ],
            feet if j == 0 else harness,
            0.65,
            True,
        )
box((0, 0, -33.1 if snap and mode == "stack" else -10.1 if slide else -3.1), (2200, 2200, 6), table)


def look(obj, at):
    obj.rotation_euler = (Vector(at) - obj.location).to_track_quat("-Z", "Y").to_euler()


camloc, focus, size, height = {
    "slide": ((66, -610, 779), (0, -35, 28), 678, 915),
    "shoe": ((-294, -426, 659), (-145, -17, 7), 264, 1114),
    "grip": ((-236, -466, 346), (-171, -64, 33), 166, 1080),
    "glide-ink": ((26,-317,355),(-60,29,46),95,1180),
    "glide-mist": ((26,-317,355),(-60,29,46),95,1180),
    "glide-side": ((238,-292,225),(-60,29,46),104,1116),
    "glide-pair": ((62,-642,728),(0,-42,32),686,950),
    "glide-keys": ((-85,-464,426),(-156,-28,42),287,1098),
    "oled": ((21, -325, 395), (-60, 29, 46), 91, 1180),
    "screens": ((79, -397, 445), (0, -19, 22), 486, 899),
    "reach": ((83, -572, 824), (0, -37, 29), 695, 945),
    "reach-side": ((173, -615, 361), (0, -47, 35), 712, 802),
    "cassette": ((247, -151, 110), (0, 0, 21), 105, 1165),
    "keys": ((-286, -455, 360), (-155, -20, 43), 286, 1118),
    "cover": ((21, -325, 395), (-60, 29, 46), 97, 1180),
    "ports": ((-84, 445, 189), (-58, 38, 43), 117, 1030),
    "stack": ((-375, -530, 302), (0, 0, 30 if snap else 44), 258, 1440),
    "module": ((82, 161, 95), (0, 0, 32), 78, 1670),
    "swap": ((-410, -345, 291), (-110, 10, 42), 157, 1092),
    "assembly": ((79, -397, 445), (0, -19, 22), 486, 899),
    "front": ((-327, -234, 205), (0, 0, 7), 217, 1022),
    "foil": ((-184, -355, 500), (0, 0, 11), 211, 1138),
}[mode]
scene.render.resolution_y = height
bpy.ops.object.camera_add(location=camloc)
cam = bpy.context.object
cam.data.type = "ORTHO"
cam.data.ortho_scale = size
cam.data.clip_end = 3000
look(cam, focus)
scene.camera = cam
for loc, energy, diam in [
    ((-160, -170, 315), 1570000, 230),
    ((262, -40, 185), 460000, 185),
    ((-55, 255, 215), 750000, 197),
]:
    bpy.ops.object.light_add(type="AREA", location=loc)
    obj = bpy.context.object
    obj.data.energy = energy
    obj.data.shape = "DISK"
    obj.data.size = diam
    look(obj, (0, 0, 12))
scene.render.filepath = str(
    base
    / "docs/images"
    / (
        (
            "Grove42-Glide-" if is_glide else "Grove42-Reach-"
            if optical or reach
            else "Grove42-Slide-"
            if slide
            else "Grove42-Snap-"
            if snap
            else "Grove42-Flex-"
        )
        + ("assembly" if mode in ("slide","reach") else mode.removeprefix("glide-"))
        + ".png"
    )
)
bpy.ops.render.render(write_still=True)
