"""Create the pixel mask from the firmware. All screen surfaces and switches use engineering coordinates."""

import sys
from pathlib import Path
import bpy

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "firmware/reach"))
from oled import image


def oled_face(g, hand, shift=(0, 0, 0), layer=None, pressed=None):
    """A 128 x 64 panel rendered as lit pixel quads, not a pasted screenshot."""
    if g.get("is_glide"):
        from glide_render import face

        return face(g, hand, shift, layer, pressed)
    origin = (0 if hand == "R" else 158, 124, 20.60)
    x, y, z = [p + d for p, d in zip(origin, shift)]
    cx = x + (20.5 if hand == "R" else -20.5)
    cy = y - 18.499
    skin = g["dark"]
    shell = "oled_carrier" if hand == "R" else "oled_l_mount"
    bezel = "oled_bezel" if hand == "R" else "oled_l_trim"
    for n, v in [(shell, 0), (bezel, 12.9)]:
        g["mesh"]("../../reach/CAD/STL/" + n, x, y, z + v, skin)
    ink = g["material"]("Lens black", "051022", 0.06, 0.28)
    obj = g["mesh"]("../../reach/CAD/STL/oled_lens", x if hand == "R" else x - 41, y, z + 14.15, ink)
    buff = image(
        hand,
        (0 if hand == "L" else 2) if layer is None else layer,
        ([17, 22] if hand == "L" else [20, 40]) if pressed is None else pressed,
    )
    gl = bpy.data.materials.new("Monochrome OLED")
    gl.use_nodes = True
    node = gl.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value = (0.71, 0.97, 1, 1)
    node.inputs["Emission Color"].default_value = (0.73, 0.97, 1, 1)
    node.inputs["Emission Strength"].default_value = 3.6
    v = []
    f = []
    for row in range(64):
        for col in range(128):
            if not buff[row // 8 * 128 + col] & (1 << (row % 8)):
                continue
            a = cx + 21.744 * (col - 63.5) / 128
            b = cy - 10.864 * (row - 31.5) / 64
            s = len(v)
            v.extend(
                (a + u * 0.079, b + t * 0.079, z + 15.013)
                for u, t in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            )
            f.append((s, s + 1, s + 2, s + 3))
    g["make"]("OLED · physical plate map", v, f, gl)
