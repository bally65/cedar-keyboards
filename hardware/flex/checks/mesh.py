"""Tessellate only the structural components. FPC data goes to a flex manufacturer."""

from pathlib import Path
import build123d as bd
import trimesh

BASE = Path(__file__).resolve().parents[1]
PARTS = ["flex_shim", *[f"grove42{s}_{n}" for s in "lr" for n in ["upper", "lower"]]]


def check_mesh(cad, name, export=False):
    root = cad / "STL"
    root.mkdir(exist_ok=True)
    stp = cad / "STEP" / (name + ".step")
    s = bd.import_step(stp)
    if len(s.solids()) != 1 or not s.is_valid:
        raise ValueError("STEP")
    path = root / (name + ".stl")
    if export:
        bd.export_stl(s, path, tolerance=0.012, angular_tolerance=0.12)
    obj = trimesh.load_mesh(path)
    v = abs(obj.volume / s.volume - 1)
    if (
        not obj.is_watertight
        or not obj.is_volume
        or obj.body_count != 1
        or v > 0.0006
        or abs(obj.bounds[0, 2]) > 0.001
    ):
        raise ValueError(
            (
                name,
                "mesh",
                obj.is_watertight,
                obj.is_volume,
                obj.body_count,
                round(v, 6),
                obj.bounds[0, 2],
                obj.euler_number,
            )
        )
    return dict(
        size_mm=[round(x, 4) for x in s.bounding_box().size],
        watertight=True,
        solids=1,
        mesh_volume_error=round(float(v), 7),
        Euler=int(obj.euler_number),
    )


if __name__ == "__main__":
    for name in PARTS:
        print(name, check_mesh(BASE / "CAD", name, True), flush=True)
