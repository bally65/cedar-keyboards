"""Render a continuous cover from measured CAD. Use the physical monochrome framebuffer."""

from mathutils import Matrix
from pathlib import Path
import math, sys, bpy


def face(g, hand, shift, layer, pressed):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "firmware/glide"))
    from glyphs import pixels

    mode = g["mode"]
    t = Matrix.Translation
    sign = 1 if hand == "R" else -1
    x, y, z = [a + b for a, b in zip((0 if hand == "R" else 158, 124, 20.6), shift)]
    angle = 24 if mode == "glide-side" else 18
    f = t((x, y, z))
    panel = (
        f
        @ t((sign * 16.465, -46.65, 9.55))
        @ Matrix.Rotation(math.radians(angle), 4, "X")
        @ t((-16.465, 51.6, 0))
    )
    case = g["material"]("Continuous blue surround", "224D60", 0.05, 0.37)
    glass = g["material"](
        "Dielectric reverse mask",
        "213F50" if mode == "glide-mist" else "071420",
        0.02,
        0.265 if mode == "glide-mist" else 0.215,
    )
    bsdf = glass.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Specular IOR Level"].default_value = 0.19 if mode != "glide-mist" else 0.12

    def piece(name, mat, tf):
        o = g["mesh"]("../../glide/CAD/STL/glide_" + name, 0, 0, 0, mat)
        o.matrix_world = tf

    piece(hand.lower() + "_" + str(angle), case, f)
    piece("lens", glass, panel)
    buff = pixels(
        hand,
        layer if layer is not None else 0,
        pressed if pressed is not None else ([17] if hand == "L" else [20]),
        hint="LIGHT" if mode == "glide-side" else None,
        level=11,
    )
    emission = bpy.data.materials.new("Warm white OLED")
    emission.use_nodes = True
    shader = emission.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (0.72, 0.96, 1, 1)
    shader.inputs["Emission Color"].default_value = (0.72, 0.96, 1, 1)
    shader.inputs["Emission Strength"].default_value = 3.6
    verts = []
    faces = []
    for j in range(64):
        for i in range(128):
            if buff[128 * (j // 8) + i] & (1 << (j % 8)):
                n = len(verts)
                u = 16.465 + (i - 63.5) * 21.744 / 128
                v = -18.149 - (j - 31.5) * 10.864 / 64
                verts.extend(
                    (u + dx * 0.079, v + dy * 0.079, 0.014)
                    for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))
                )
                faces.append((n, n + 1, n + 2, n + 3))
    g["make"]("OLED raster", verts, faces, emission).matrix_world = panel
