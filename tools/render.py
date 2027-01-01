"""Render a visual assembly from the STEP-derived STLs. Run Blender 5 in background mode.
Accessory geometry (keycaps, screws and electronics) is illustrative, not a part drawing.
Usage: blender -b --factory-startup -t 5 -P tools/render.py -- Cedar48
"""

import bpy, json, sys
from pathlib import Path
from mathutils import Vector
from math import pi, sin, cos

base = Path(__file__).resolve().parents[1]
stl = base / "hardware/mechanical/STL"
out = base / "docs/images"
tag = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "Cedar48"
native_c = "--typec" in sys.argv
legend = json.loads((base / "firmware/profiles" / tag / "keymap.json").read_text())["layers"][0]
scene = bpy.context.scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene.render.engine = "CYCLES"
scene.cycles.samples = 14
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 5
scene.render.resolution_x = 1440
scene.render.resolution_y = 860
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.filepath = str(out / (tag + ("-TypeC" if native_c else "") + ".png"))
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.world.use_nodes = True
scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (0.69, 0.76, 0.82, 1)
scene.world.node_tree.nodes.get("Background").inputs[1].default_value = 0.68
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 0.001
scene.render.film_transparent = False
colors = {
    "Grove": ("215447", "4B7366", "FCF3DC", "AFCCB7", "FF985B"),
    "Classic": ("233146", "485B73", "F1ECE2", "A8BFD9", "F5A551"),
    "Breeze": ("354A7D", "8094B3", "F3F3E9", "B3D1E9", "F4AC70"),
    "Flux": ("25293A", "5E637A", "DEDFF4", "B8B6D8", "A1E0D7"),
    "Swap": ("78405A", "CA7C7D", "FFF0DE", "F1BDB6", "FA925A"),
    "Touch": ("424553", "A9ACB5", "F2F0E8", "B0B7C3", "ABDE61"),
    "Duo": ("233B46", "367078", "EFECD7", "A0CFB6", "FF9C56"),
    "Cedar": ("22463B", "6B8B73", "F5EAD2", "ADCCB9", "F67C44"),
}
family = next(k for k in colors if tag.startswith(k))


def material(n, c, m=0, r=0.42):
    a = bpy.data.materials.new(n)
    a.use_nodes = True
    pr = a.node_tree.nodes.get("Principled BSDF")
    pr.inputs["Base Color"].default_value = tuple(
        (int(c[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)
    ) + (1,)
    pr.inputs["Metallic"].default_value = m
    pr.inputs["Roughness"].default_value = r
    return a


case, deck, main, mod, accent = [material("Finish " + str(i), v) for i, v in enumerate(colors[family])]
ink = material("Ink", "1C2E30")
gold = material("Contacts", "DBAA55", 0.68, 0.29)
bright = material("Legend", "FEF9EA")
black = material("Socket", "131F25")
steel = material("Nickel", "B7BDB8", 0.55, 0.32)
chip = material("IC", "384444")
basecolor = material("Ceramic", "C4CEC9", 0, 0.77)
floor = material("Ground", "E9E6DC", 0, 0.86)


def attach(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)
    return o


def bevel(o, d):
    if d:
        a = o.modifiers.new("Small radius", "BEVEL")
        a.width = d
        a.segments = 4
        a.limit_method = "ANGLE"
        a.use_clamp_overlap = True
        o.modifiers.new("Weighted edge", "WEIGHTED_NORMAL")
    return o


# Boxes and cylinders use geometry in mm, for stable small bevels.
def box(p, d, m, b=0):
    w, h, z = [v / 2 for v in d]
    vs = [
        (-w, -h, -z),
        (w, -h, -z),
        (w, h, -z),
        (-w, h, -z),
        (-w, -h, z),
        (w, -h, z),
        (w, h, z),
        (-w, h, z),
    ]
    me = bpy.data.meshes.new("Box")
    me.from_pydata(
        vs, [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    )
    o = bpy.data.objects.new("Detail", me)
    scene.collection.objects.link(o)
    o.location = p
    return bevel(attach(o, m), b)


def cylinder(x, y, z, r, d, m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=r, depth=d, location=(x, y, z))
    return attach(bpy.context.object, m)


def mesh(name, x, y, z, m):
    bpy.ops.wm.stl_import(filepath=str(stl / (name + ".stl")), use_scene_unit=False)
    o = bpy.context.selected_objects[0]
    o.location = (x, y, z)
    if name.startswith("grove42") and not name.endswith("_plate"):
        for poly in o.data.polygons:
            poly.use_smooth = True
        o.data.set_sharp_from_angle(angle=0.42)
    return attach(o, m)


def font(t, x, y, z, size, m):
    cv = bpy.data.curves.new("Legend", "FONT")
    cv.align_x = "CENTER"
    cv.align_y = "CENTER"
    cv.body = t
    cv.size = size
    ob = bpy.data.objects.new("Key " + t, cv)
    scene.collection.objects.link(ob)
    ob.location = (x, y, z)
    attach(ob, m)
    return ob


def keygeom(low, u=1, v=1):
    levels = [
        (0, 8.7, 0.85),
        (0.35, 8.92, 1.1),
        (0.85, 8.89, 1.15),
        (5.45, 7.52, 1.58),
        (5.9, 7.24, 1.69),
        (6.23, 6.78, 1.76),
        (6.32, 6.27, 1.8),
    ]
    pts = []
    faces = []
    for z, a, r in levels:
        for cx, cy, ang in [
            (a - r, a - r, 0),
            (-a + r, a - r, 90),
            (-a + r, -a + r, 180),
            (a - r, -a + r, 270),
        ]:
            for j in range(7):
                k = (ang + j * 15) * pi / 180
                dx = (u - 1) * 9.525 * (1 if cx > 0 else -1)
                dy = (v - 1) * 9.525 * (1 if cy > 0 else -1)
                pts.append((dx + cx + r * cos(k), dy + cy + r * sin(k), z * (0.62 if low else 1)))
    N = 28
    for i in range(len(levels) - 1):
        for j in range(N):
            q = (j + 1) % N
            faces.append((i * N + j, i * N + q, (i + 1) * N + q, (i + 1) * N + j))
    faces += [tuple(reversed(range(N))), tuple(range(len(pts) - N, len(pts)))]
    me = bpy.data.meshes.new("Sculpted cap")
    me.from_pydata(pts, [], faces)
    me.update()
    for p in list(me.polygons)[:-2]:
        p.use_smooth = True
    return me


low = tag.startswith("Breeze")
touch = tag.startswith("Touch")
shape = keygeom(low)
classic = family == "Classic" or tag == "Flux61"
caps = {(1, 1): shape}


def cap(x, y, z, k, u=1, v=1):
    m = (
        accent
        if k in ("ESC", "ENTER", "CTRL+V")
        else case
        if k in ("FN1", "FN2")
        else main
        if len(k) == 1 or k == "SPACE"
        else mod
    )
    labels = {
        "ESC": "Esc",
        "SHIFT": "Shift",
        "CTRL": "Ctrl",
        "GUI": "Meta",
        "ALT": "Alt",
        "FN1": "Fn1",
        "FN2": "Fn2",
        "SPACE": "____",
        "BSP": "Back",
        "ENTER": "Enter",
        "TAB": "Tab",
        "QUOTE": "'",
        "SEMI": ";",
        "GRAVE": "~",
        "MINUS": "-",
        "COMMA": ",",
        "DOT": ".",
        "SLASH": "/",
        "DEL": "Del",
        "UP": "^",
        "DOWN": "v",
        "LEFT": "<",
        "RIGHT": ">",
    }
    if classic:
        labels.update(
            {
                "BSL": chr(92),
                "LB": "[",
                "RB": "]",
                "EQUAL": "=",
                "RALT": "Alt",
                "RCTRL": "Ctrl",
                "RSHIFT": "Shift",
                "NENTER": "Enter",
                "NDOT": ".",
                "NADD": "+",
                "NSUB": "-",
                "NMUL": "*",
                "NDIV": "/",
                "PRT": "Prt",
                "SCROLL": "Scr",
                "PAUSE": "Pause",
                "CAPS": "Caps",
                "NUM": "Num",
            }
        )
        labels.update({"N" + str(i): str(i) for i in range(10)})
    if family == "Grove":
        labels.update({"SPACE": "Space", "ENTER": "Enter", "BSP": "Back", "RSHIFT": "Shift"})
        if k in ("SPACE", "BSP"):
            m = accent
        if k == "ENTER":
            m = mod
    val = labels.get(k, k.replace("CTRL+", "Ctrl+"))
    if not touch:
        if (u, v) not in caps:
            caps[(u, v)] = keygeom(low, u, v)
        key = bpy.data.objects.new(k, caps[(u, v)].copy())
        scene.collection.objects.link(key)
        key.location = (x, y, z)
        attach(key, m)
        if classic:
            box((x, y, z - 4.5), (14, 14, 9), black, 0.6)
            if u >= 2 or v >= 2:
                span = 50 if u == 6.25 else 11.9
                for a in (-span, span):
                    box(
                        (x + a if v == 1 else x, y if v == 1 else y + a, z - 4.5), (6, 6, 9), case, 0.45
                    )
        else:
            box((x, y, z - 2.25), (13.8, 13.8, 4.5), black, 0.4)
        z += 6.34 * (0.62 if low else 1)
    else:
        box((x, y, z + 0.04), (13.5, 13.5, 0.07), m, 0.03)
        z += 0.09
    size = min(5.4, 18 / len(val))
    font(val, x, y, z + 0.03, size, bright if m == case else ink)


def module(cx, top, z, analog):
    if classic:
        box((cx, top - 26.03, z), (21, 51, 1), case, 0.28)
        if native_c:
            box((cx - 0.14, top - 2.55, z + 2.10), (8.95, 7.5, 3.2), steel, 0.44)
            box((cx, top - 49, z + 1.5), (8.0, 3.8, 2.2), bright, 0.33)
        else:
            box((cx, top - 2.6, z + 1.8), (7.65, 5.6, 2.6), steel, 0.48)
        box((cx, top - 25, z + 1), (7, 7, 1), black, 0.25).rotation_euler.z = pi / 4
        box((cx, top - 12, z + 1), (4.3, 3.5, 1.0), steel, 0.08)
        cylinder(cx, top - 12, z + 1.9, 1.3, 0.95, black)
        box((cx - 4.4, top - 35, z + 0.95), (4.7, 5.4, 0.9), chip, 0.16)
        for dx in (-8.89, 8.89):
            for j in range(20):
                cylinder(cx + dx, top - 1.9 - 2.54 * j, z + 0.55, 0.86, 0.22, gold)
                box((cx + dx, top - 1.9 - 2.54 * j, z + 0.86), (0.64, 0.64, 0.85), steel, 0.08)
        font("RP2040", cx, top - 44, z + 0.57, 1.6, bright)
        return
    box((cx, top - 17.14, z), (17.78, 33.02, 1.45), black, 0.42)
    box((cx, top - 3.28, z + 2.1), (8.96, 7.6, 3.2), steel, 0.6)
    box((cx, top - 16.25, z + 1.21), (6.7, 6.7, 1), chip, 0.14).rotation_euler.z = pi / 4
    for dx in [-7.62, 7.62]:
        for j in range(13):
            cylinder(cx + dx, top - 1.90 - 2.54 * j, z + 0.81, 0.92, 0.22, gold)
            box((cx + dx, top - 1.90 - 2.54 * j, z + 1.12), (0.64, 0.64, 0.85), steel, 0.08)
    for j in range(3):
        box((cx + 3.3 * j - 3.3, top - 9.5, z + 1.08), (2.2, 1.65, 0.8), basecolor, 0.1)
        box((cx + 3.3 * j - 3.3, top - 23.1, z + 1.08), (1.7, 1, 0.75), steel, 0.08)
    for offset in [-3.15, 3.15]:
        box((cx + offset, top - 27.4, z + 1.4), (4, 3.4, 1.4), steel, 0.1)
        cylinder(cx + offset, top - 27.4, z + 2.3, 1.1, 0.7, black)
    font("KB2040", cx, top - 31.3, z + 1.06, 1.27, bright)


def add_board(code, offset, first=False):
    p = json.loads((base / "hardware/electrical/projects" / code / "profile.json").read_text())
    w, h = p["width_mm"], p["height_mm"]
    isleft = first or code.endswith("L")
    split = code.startswith("Duo")
    x0 = offset
    y0 = -h / 2
    stem = code.lower() if split or classic else "cedar" + str(p["rows"] * p["columns"])
    mesh(stem + "_tray", x0, y0, 0, case)
    box((x0 + w / 2, 0, 9 + p["pcb_mm"] / 2), (w - 0.1, h - 0.1, p["pcb_mm"]), deck, 0.6)
    if not touch and family != "Classic":
        mesh(
            ("breeze48" if low else stem) + "_plate", x0, y0, 9 + p["pcb_mm"] + p["plate_gap_mm"], deck
        )
    top = 9 + p["pcb_mm"] + p["plate_gap_mm"] + p["plate_mm"]
    for x, y in p["mounts"]:
        a = x0 + x
        b = h / 2 - y
        cylinder(a, b, top + 0.64, 2.7, 1.29, steel)
        box((a, b, top + 1.3), (2.6, 0.52, 0.08), black, 0.02).rotation_euler.z = 0.5
    if classic:
        for ix, k in enumerate(p["keys"]):
            cap(
                x0 + k["x"], h / 2 - k["y"], top + (4 if p["analog"] else 9), legend[ix], k["u"], k["v"]
            )
    for i in range(0 if classic else p["rows"]):
        for j in range(p["columns"]):
            ix = i * (12 if split else p["columns"]) + j + (6 if split and not isleft else 0)
            cap(
                x0 + p["first_center"][0] + p["unit_mm"] * j,
                h / 2 - (p["first_center"][1] + p["unit_mm"] * i),
                top + (0 if touch else (2 if low else 4.0)),
                legend[ix],
            )
    font(
        tag.upper()
        + (
            "   L"
            if isleft
            else "   R"
            if split
            else "   /   USB-C"
            if native_c
            else "   /   REV B"
            if classic
            else "   /   REV A"
        ),
        x0 + (w * 0.20 if classic else w * 0.27 if w > 190 else w * 0.41),
        h / 2 - 6.3,
        top + 0.04,
        2.85,
        bright,
    )
    if not isleft or native_c:
        module(x0 + p["controller_center_x"], h / 2, 9 + p["pcb_mm"] + 2.8, p["analog"])
    if split and not native_c:
        xx = x0 + (128 if isleft else 8)
        box((xx, h / 2 - 17.43, 14.9), (3, 25.5, 7), black, 0.24)
        for i in range(10):
            box((xx, h / 2 - 6 - 2.54 * i, 18.65), (0.7, 0.7, 0.86), gold, 0.06)
    return w, h


arcMode = "--arc" in sys.argv
if family == "Grove":
    sys.path.insert(0, str(base / "tools"))
    from grove_scene import build

    tilt = 10 if "--tilt" in sys.argv else 5
    if "--sample" in sys.argv:
        mesh("grove42_sample", 0, 0, 0, case)
        w, h = 62, 40.5
        scene.render.filepath = str(out / (tag + "-sample.png"))
        scene.cycles.samples = 26
    else:
        w, h = build(globals(), tilt)
    if "--detail" in sys.argv:
        scene.render.filepath = str(out / (tag + "-detail.png"))
    if tilt == 10:
        scene.render.filepath = str(out / (tag + "-tilt.png"))
elif family == "Duo":
    w, h = (363.4 if native_c else 335), 100
    add_board("Duo48R" if native_c else "Duo48L", -w / 2, True)
    add_board("Duo48R", w / 2 - 167.7)
    for n in range(0 if native_c else 10):
        x1, x2 = -w / 2 + 128, w / 2 - 167.7 + 8
        box(
            ((x1 + x2) / 2, 44 - 2.54 * n, 19.6),
            (x2 - x1, 2.1, 1.45),
            accent if n == 0 else black,
            0.48,
        )
else:
    data = json.loads((base / "hardware/electrical/projects" / tag / "profile.json").read_text())
    w = data["width_mm"]
    w, h = add_board(tag, -w / 2)


def look(obj, at):
    obj.rotation_euler = (Vector(at) - obj.location).to_track_quat("-Z", "Y").to_euler()


box((0, 0, -3), (2200, 2200, 6), floor)
bpy.ops.object.camera_add(location=(98, -395, 548))
cam = bpy.context.object
cam.data.type = "ORTHO"
look(cam, (0, 0, 8))
scene.camera = cam
size = max(w + 28, 0.966 * w + 0.26 * h + 26)
cam.data.ortho_scale = max(size, (0.78 * h + 0.19 * w + 46) * 1440 / 860)
if family == "Grove":
    cam.location = (58, -370, 635) if tilt == 5 else (33, -545, 201)
    look(cam, (0, -23, 23 if tilt == 5 else 28))
    cam.data.ortho_scale = 468 if tilt == 5 else 476
    if "--detail" in sys.argv:
        cam.location = (-395, -388, 235)
        look(cam, (-122, -63, 29))
        cam.data.ortho_scale = 202
        scene.cycles.samples = 30
    if "--sample" in sys.argv:
        cam.location = (200, -132, 114)
        look(cam, (0, 0, 7))
        cam.data.ortho_scale = 96
        scene.render.resolution_x = 1100
        scene.render.resolution_y = 680
    if tilt == 10:
        scene.render.resolution_y = 626
if arcMode:
    variant = "Arc"
    scene.cycles.samples = 22
    if "--column" in sys.argv:
        variant = "Arc-column"
        cam.location = (260, -36, 90)
        look(cam, (0, 0, 13))
        cam.data.ortho_scale = 89
        scene.render.resolution_y = 782
    elif "--well" in sys.argv:
        variant = "Arc-well"
        cam.location = (-473, -174, 204)
        look(cam, (-118, -2, 26))
        cam.data.ortho_scale = 228
        scene.render.resolution_y = 968
    elif "--tilt" in sys.argv:
        variant = "Arc-tilt"
        cam.location = (25, -545, 198)
        look(cam, (0, -11, 28))
        cam.data.ortho_scale = 464
        scene.render.resolution_y = 692
    else:
        cam.location = (85, -398, 540)
        look(cam, (0, -15, 25))
        cam.data.ortho_scale = 469
    scene.render.filepath = str(out / ("Grove42-" + variant + ".png"))
cam.data.clip_end = 2800
for loc, energy, diam in [
    ((-175, -125, 350), 1900000, 215),
    ((300, 120, 305), 790000, 310),
    ((-55, 290, 170), 600000, 210),
]:
    bpy.ops.object.light_add(type="AREA", location=loc)
    light = bpy.context.object
    light.data.energy = energy
    light.data.shape = "DISK"
    light.data.size = diam
    look(light, (0, 0, 0))
bpy.ops.render.render(write_still=True)
