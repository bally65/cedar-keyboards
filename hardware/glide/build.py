"""Regenerate the Glide parts and check the saved geometry in a full project checkout."""

from pathlib import Path
import subprocess, sys

BASE = Path(__file__).resolve().parent


def run(name):
    subprocess.run([sys.executable, "-B", str(BASE / (name + ".py"))], cwd=BASE, check=True)


if __name__ == "__main__":
    sys.path.insert(0, str(BASE / "checks"))
    from mesh_glide import PARTS

    for name in PARTS + ["glide_l_section", "glide_r_section", "grove42_glide"]:
        run("src/" + name)
    for name in ["mesh_glide", "verify_pins", "verify_glide", "gestures"]:
        run("checks/" + name)
    run("src/glide_assets")
