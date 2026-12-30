"""Regenerate parts with cadgen and independently tessellate slotted plates from STEP."""

from pathlib import Path
import sys, subprocess

base = Path(__file__).resolve().parent


def run(*args):
    subprocess.run([sys.executable, "-B", *args], cwd=base, check=True)


for name in ("STEP", "STL", "DXF", "Review", "src", "checks"):
    (base / name).mkdir(exist_ok=True)
for name in ("Arc/STEP", "Arc/STL", "Arc/Review"):
    (base / name).mkdir(exist_ok=True, parents=True)
run("entries.py")
for script in sorted((base / "src").glob("*.py")):
    if script.name not in (
        "geometry.py",
        "palm.py",
        "grove42_assembly.py",
        "arc_layout.py",
        "arc_design.py",
        "grove42_arc_view.py",
    ):
        run(str(script))
run("src/grove42_assembly.py")
run("checks/geometry.py", "--tessellate")
run("src/grove42_arc_view.py")
run("checks/arc_mesh.py")
run("checks/arc.py")
run("checks/arc_range.py")
