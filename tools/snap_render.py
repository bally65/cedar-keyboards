"""Assembly-only drawing helpers for the Snap family. Local +Z is pull direction."""

import bpy
from mathutils import Matrix


def book(g):
    build = g["make"]
    decode = g["decode"]
    box = g["box"]
    data = g["data"]

    def shape(desc, blob, material, frame):
        v = decode(blob[0], "h")
        idx = decode(blob[1], "H")
        vertices = [[x / 200 for x in v[j : j + 3]] for j in range(0, len(v), 3)]
        mesh = build(desc, vertices, [idx[j : j + 3] for j in range(0, len(idx), 3)], material)
        mesh.matrix_world = frame
        return mesh

    def position(frame, x, y, z):
        return frame @ Matrix.Translation((x, y, z))

    def item(frame, what, x, y, z, dimensions, r=0):
        ob = box((0, 0, 0), dimensions, what, r)
        ob.matrix_world = position(frame, x, y, z)

    colors = {
        "case": "173B4D",
        "dark": "245164",
        "main": "FFEFD4",
        "foam": "6D9C9E",
        "feet": "CF7846",
        "winter": "CCE5D8",
        "fr4": "2C795F",
        "silver": "CBD2CE",
        "black": "212B34",
        "gold": "FFC24B",
        "stem": "EB794A",
        "ink": "182D36",
        "key": "567583",
        "seat": "1C2728",
        "diode": "172325",
        "wire": "AD5124",
    }
    for c, hexcode in colors.items():
        g[c] = g["material"](
            c,
            hexcode,
            0.64 if c in ["gold", "silver"] else 0.03,
            0.35 if c in ["gold", "silver"] else 0.47,
        )

    def socket(frame):
        shape("Fixed MX receptacle", data["socket"], g["seat"], frame)
        for x, y, d in [(-6.985, 2.54, -1), (5.715, 5.08, 1)]:
            item(frame, g["silver"], x, y, -6.93, (1.80, 1.65, 0.65), 0.095)
            item(frame, g["silver"], x - d * 0.60, y, -7.55, (0.60, 1.30, 1.22), 0.06)
            item(frame, g["gold"], x - d * 2.4, y, -8.0, (3.00, 0.96, 0.23), 0.05)
        for x, y in [(2.54, 5.08), (-3.81, 2.54)]:
            for s in [-1, 1]:
                item(frame, g["gold"], x, y + s * 0.33, -6.93, (1.25, 0.14, 1.75), 0.03)

    def actuator(frame):
        # Only the switch and its mechanical contacts move, the socket stays on the FPC.
        for dx, dy, r in [(-5.08, 0, 0.75), (5.08, 0, 0.75), (0, 0, 1.8)]:
            g["disk"](0, 0, 0, r, 3.22, g["black"], 0.06).matrix_world = position(frame, dx, dy, -6.56)
        for dx, dy in [(2.54, 5.08), (-3.81, 2.54)]:
            item(frame, g["gold"], dx, dy, -6.68, (1, 0.42, 3.33), 0.045)
        item(frame, g["stem"], 0, 0, 7.16, (5.50, 4.80, 2.07), 0.24)
        for dx, dy in [(4.1, 1.25), (1.25, 4.1)]:
            item(frame, g["stem"], 0, 0, 8.92, (dx, dy, 2.75), 0.11)
        for sx in [-1, 1]:
            item(frame, g["key"], sx * 5.9, 0, 3.28, (1.36, 7.8, 3.7), 0.21)
            for sy in (-1, 1):
                item(frame, g["black"], sx * 4.7, sy * 6.7, 1.7, (2.6, 1.15, 2.5), 0.13)

    def module():
        frame = Matrix.Translation((0, 0, 24))
        shape("Clipped stop deck", data["detail"]["deck"], g["dark"], position(frame, 0, 0, 5.5))
        shape("Contact bed", data["detail"]["bed"], g["foam"], position(frame, 0, 0, -10))
        shape("Film", data["detail"]["pi"], g["foil"], frame)
        shape("Stiffener", data["detail"]["fr4"], g["fr4"], frame)
        for x, y in [(6.09, 5.08), (-7.36, 2.54)]:
            item(frame, g["gold"], x, y, -6.61, (2.55, 2.5, 0.10), 0.035)
        socket(position(frame, 0, 0, -4.9))
        item(frame, g["diode"], 0, -3.65, -7.25, (2.75, 1.55, 1.16), 0.16)
        k = next(k for k in data["L"]["switches"] if k["sw"] == 17)
        k = dict(k, seat=(0, 0, 24), sw=38)
        g["driver"].add(k, "F", lift=17, split=10)
        glyph = next((o for o in bpy.context.scene.objects if o.name.startswith("Printed F")), None)
        if glyph:
            bpy.data.objects.remove(glyph, do_unlink=True)

    g.update(snapBase=socket, snapMoving=actuator, snapModule=module)
