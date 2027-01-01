"""Read back both hands of the STEP review assembly and verify the actual cap surfaces."""

from pathlib import Path
import sys, math, json
from cadgen import read_step
import build123d as bd
from OCP.BRepAdaptor import BRepAdaptor_Surface

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from snap_board import design
from arc_layout import xyz


def check(path):
    obj = read_step(path)
    print("Loaded assembly", len(obj.solids()), [c.label for c in obj.children], flush=True)
    assert obj.is_valid and len(obj.children) == 2 and abs(obj.bounding_box().min.Z) < 0.0001
    errors = []
    a = math.radians(5)
    for side, sign in [("L", 1), ("R", -1)]:
        half = next(x for x in obj.children if x.label == "Grove42 Snap " + side)
        deck = next(x for x in half.children if x.label == "Deck " + side)
        assert len([x for x in deck.children if x.label == "USB C"]) == 1
        assert all("J1" not in str(c.label) for c in deck.children)
        caps = next(x for x in deck.children if x.label == "Cups")
        panel = next(x for x in deck.children if len(x.solids()) == 23)
        assert len(panel.solids()) == 23
        group = {z.label: z for z in deck.children}
        for group_name, quantity in [
            ("Hot swap receptacles", 21),
            ("Socket tabs", 42),
            ("Insulating fitting pads", 21),
            ("Contacts", 42),
        ]:
            assert len(group[group_name].solids()) == quantity
        g = math.radians(-10 * sign)

        def desk(p):
            x, y, z = p
            u = (x - 79) * math.cos(a) - sign * z * math.sin(a)
            v = y - 62
            return [
                -sign * 126 + u * math.cos(g) - v * math.sin(g),
                u * math.sin(g) + v * math.cos(g),
                8 + z * math.cos(a) + (x if sign == 1 else 158 - x) * math.sin(a),
            ]

        for k in design(side)["keys"]:
            cap = next(x for x in caps.children if x.label == "SW" + str(k["sw"]) + " " + k["code"])
            face = next(q for q in cap.faces() if q.geom_type == bd.GeomType.SPHERE)
            sph = BRepAdaptor_Surface(face.wrapped).Sphere()
            assert abs(sph.Radius() - 36) < 1e-5
            errors.append(math.dist(desk(xyz(k, 0, 0, 48.8)), sph.Location().Coord()))
    assert len(errors) == 42 and max(errors) < 0.0001
    return dict(
        usb_devices=2,
        solids=len(obj.solids()),
        caps_verified=len(errors),
        sphere_center_max_error_mm=round(max(errors), 7),
        assembly_extents_mm=[round(n, 4) for n in obj.bounding_box().size],
    )


if __name__ == "__main__":
    folder = Path(__file__).resolve().parents[1] / "CAD"
    d = check(folder / "STEP/grove42_snap.step")
    print(d)
    (folder / "assembly-check.json").write_text(json.dumps(d, indent=2) + "\n")
