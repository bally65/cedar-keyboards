"""Generate and check Slide drawings and prints in a full Cedar checkout."""

import sys, subprocess, argparse
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / "src"))
import slide_design as s


def run(path):
    subprocess.run([sys.executable, "-B", str(path)], cwd=BASE, check=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--parts", action="store_true")
    a = p.parse_args()
    for n in ["slide_cut", "slide_base", *s.names()]:
        run(BASE / "src" / (n + ".py"))
    from build123d import import_step, export_stl
    import trimesh

    dest = BASE / "CAD/STL"
    dest.mkdir(parents=True, exist_ok=True)
    for n in s.names():
        solid = import_step(BASE / "CAD/STEP" / (n + ".step"))
        f = dest / (n + ".stl")
        assert export_stl(solid, f, tolerance=0.012, angular_tolerance=0.10)
        mesh = trimesh.load_mesh(f)
        assert mesh.is_volume and mesh.body_count == 1 and mesh.is_watertight, n
        print("Mesh", n, flush=True)
    if a.parts:
        return
    run(BASE / "src" / "grove42_slide.py")
    run(BASE / "checks" / "inspect_slide.py")
    run(BASE / "src" / "slide_assets.py")


if __name__ == "__main__":
    main()
