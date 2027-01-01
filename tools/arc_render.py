"""Blender-only assembly render of the Arc decks. Legends are illustrative."""

import bpy, sys
from math import sqrt
from mathutils import Matrix


class ArcRender:
    def __init__(self, g):
        self.g = g
        sys.path.insert(0, str(g["base"] / "hardware/mechanical/src"))
        import arc_layout

        self.layout = arc_layout
        self.key_mesh = None
        self.well = g["material"]("Forest well", "25483D", 0.05, 0.36)
        self.mint = g["material"]("Home row", "D1E2CB", 0, 0.4)
        self.honey = g["material"]("Thumb orange", "FFA45A", 0, 0.38)
        self.olive = g["material"]("Navigation", "85AD99", 0, 0.4)
        self.ink = g["material"]("Printed legends", "132820", 0, 0.5)

    def deck(self, name):
        obj = self.g["mesh"]("../Arc/STL/" + name + "_arc", 0, 0, self.layout.BOTTOM, self.well)
        for poly in obj.data.polygons:
            poly.use_smooth = True
        obj.data.set_sharp_from_angle(angle=0.49)
        return obj

    def local(self, k):
        return Matrix(
            (
                (k["u"][0], k["v"][0], k["axis"][0], k["seat"][0]),
                (k["u"][1], k["v"][1], k["axis"][1], k["seat"][1]),
                (k["u"][2], k["v"][2], k["axis"][2], k["seat"][2]),
                (0, 0, 0, 1),
            )
        )

    def add(self, k, legend, adapter=None, lift=0, split=0):
        g = self.g
        pos = self.local(k)
        if adapter is not None:
            pos = adapter @ pos
        frame = pos @ Matrix.Translation((0, 0, lift))
        code = k["code"]
        i = k["sw"]
        color = (
            self.honey
            if i in (38, 41, 13)
            else g["case"]
            if i in (39, 40)
            else self.olive
            if len(code) > 1
            else self.mint
            if k["row"] == 1
            else g["main"]
        )
        # Purchased housing, simplified taper and stem support.
        for z, w, d, bevel in [
            (-2.4, 13.65, 5.2, 0.35),
            (0.5, 15.55, 1.0, 0.22),
            (2.2, 13.7, 2.7, 0.64),
            (4.3, 12.55, 2.5, 0.6),
            (5.6, 11.3, 1.7, 0.5),
        ]:
            block = g["box"]((0, 0, 0), (w, w, d), g["black"], bevel)
            block.matrix_world = frame @ Matrix.Translation((0, 0, z))
        if "snapMoving" in g:
            g["snapMoving"](frame)
        frame = frame @ Matrix.Translation((0, 0, split))
        if self.key_mesh is None:
            cap = g["mesh"]("../Arc/STL/arc_cap120", 0, 0, 0, color)
            self.key_mesh = cap.data
            for poly in cap.data.polygons:
                poly.use_smooth = True
            cap.data.set_sharp_from_angle(angle=0.44)
        else:
            cap = bpy.data.objects.new("SW" + str(i), self.key_mesh)
            bpy.context.scene.collection.objects.link(cap)
        cap.material_slots[0].link = "OBJECT"
        cap.material_slots[0].material = color
        cap.matrix_world = frame @ Matrix.Translation((0, 0, 5.7))
        kstr = {
            "SPACE": "Space",
            "BSP": "Back",
            "ESC": "Esc",
            "SHIFT": "Shift",
            "TAB": "Tab",
            "SEMI": ";",
            "QUOTE": "'",
            "SLASH": "/",
            "COMMA": ",",
            "DOT": ".",
            "CTRL": "Ctrl",
            "ALT": "Alt",
            "GUI": "Meta",
            "ENTER": "Enter",
            "FN1": "Fn 1",
            "FN2": "Fn 2",
        }.get(legend, legend)
        size = min(5.9, 19 / max(1, len(kstr)))
        obj = g["font"](kstr, 0, 0, 0, size, g["bright"] if i in (39, 40) else self.ink)
        # Conform the glyphs to the spherical contact surface, instead of using a flat label.
        bpy.context.view_layer.update()
        gl = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(obj, do_unlink=True)
        for pt in gl.vertices:
            x, y = pt.co.x, pt.co.y
            pt.co.z = (
                self.layout.CONTACT
                + 0.038
                + self.layout.DISH_RADIUS
                - sqrt(self.layout.DISH_RADIUS**2 - x * x - y * y)
            )
        glyph = bpy.data.objects.new("Printed " + kstr, gl)
        bpy.context.scene.collection.objects.link(glyph)
        glyph.matrix_world = frame

    def trial(self, p):
        keys = [k for k in self.layout.locations(p) if k["col"] == 4 and k["row"] < 3]
        tx, ty, _ = keys[1]["seat"]
        obj = self.g["mesh"]("../Arc/STL/arc_index66", 0, 0, 0, self.well)
        for poly in obj.data.polygons:
            poly.use_smooth = True
        obj.data.set_sharp_from_angle(angle=0.44)
        for k in keys:
            self.add(k, k["code"], Matrix.Translation((-tx, -ty, -self.layout.BOTTOM)))
