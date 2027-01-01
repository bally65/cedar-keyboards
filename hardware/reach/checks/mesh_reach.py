"""Export printable items and quantify mesh agreement with each saved part."""

from pathlib import Path
import json
from cadgen import read_step
import build123d as bd
import trimesh

BASE = Path(__file__).resolve().parents[1]
CAD = BASE / "CAD"


def stems():
    return (
        ["oled_" + s for s in ["bezel", "l_trim", "lens", "carrier", "l_mount", "l_deck", "r_deck"]]
        + ["reach_plate", "reach_wing", "reach_rail"]
        + [
            f"reach_{h}_{kind}"
            for h in "lr"
            for kind in ("pod", "tray", "rim", "shoe00", "shoe05", "shoe10", "shoe15", "shoe20")
        ]
    )


def main():
    result = {"printed": {}, "board_references": {}}
    for name in stems() + ["reach_flex", "reach_l_hub", "reach_r_hub"]:
        p = read_step(CAD / "STEP" / (name + ".step"))
        assert p.is_valid and len(p.solids()) == (4 if name == "reach_flex" else 1)
        facts = dict(
            size_mm=[round(x, 5) for x in p.bounding_box().size],
            volume_mm3=round(p.volume, 6),
            solids=len(p.solids()),
        )
        if name not in stems():
            result["board_references"][name] = facts
            continue
        fn = CAD / "STL" / (name + ".stl")
        assert bd.export_stl(p, fn, tolerance=0.012, angular_tolerance=0.10)
        mesh = trimesh.load_mesh(fn)
        delta = abs(mesh.volume / p.volume - 1)
        assert mesh.is_volume and mesh.is_watertight and mesh.body_count == 1 and delta < 0.0006, (
            name,
            delta,
        )
        facts.update(delta=round(float(delta), 7), watertight=True)
        result["printed"][name] = facts
        print(name, "mesh OK", flush=True)
    (BASE / "checks/parts.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
