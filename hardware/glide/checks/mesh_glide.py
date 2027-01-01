"""Read final shell and lens STEP parts, then export and verify closed meshes in mm."""

from pathlib import Path
import json
from cadgen import read_step
import build123d as bd, trimesh

BASE = Path(__file__).resolve().parents[1]
PARTS = ["glide_lens", *[f"glide_{h}_{angle}" for angle in (18, 12, 24) for h in "lr"]]


def verify():
    result = {}
    for name in PARTS:
        obj = read_step(BASE / f"CAD/STEP/{name}.step")
        assert obj.is_valid and len(obj.solids()) == 1 and obj.volume > 100
        p = BASE / f"CAD/STL/{name}.stl"
        assert bd.export_stl(obj, p, tolerance=0.008, angular_tolerance=0.082)
        mesh = trimesh.load_mesh(p)
        delta = float(abs(1 - mesh.volume / obj.volume))
        assert mesh.is_volume and mesh.is_watertight and mesh.body_count == 1 and delta < 0.0006
        result[name] = dict(
            size_mm=[round(v, 5) for v in obj.bounding_box().size],
            material_cm3=round(obj.volume / 1000, 6),
            mesh_error=round(delta, 7),
            closed=True,
        )
        print(name, flush=True)
    (BASE / "checks/parts.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    verify()
