"""Regenerate parts with cadgen and independently tessellate slotted plates from STEP."""

from pathlib import Path
import sys, subprocess

base = Path(__file__).resolve().parent


def run(*args):
    subprocess.run([sys.executable, "-B", *args], cwd=base, check=True)


for name in ("STEP", "STL", "DXF", "src", "checks"):
    (base / name).mkdir(exist_ok=True)
run("entries.py")
for script in sorted((base / "src").glob("*.py")):
    if script.name != "geometry.py":
        run(str(script))
run("checks/geometry.py", "--export-plate-stl")
