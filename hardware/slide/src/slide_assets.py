"""Portable drawing data for an offline setup preview. Source remains STEP and DXF."""

import json, numpy as np
from cadgen import read_step
import slide_design as s
from flex_assets import enc
from grove42_slide import DEFAULT


def pack(part):
    mesh = read_step(s.HERE / "CAD/STEP" / (part + ".step"))
    v, i = mesh.tessellate(tolerance=0.025, angular_tolerance=0.19)
    points = np.rint(np.array([list(p) for p in v]) * 80)
    assert len(points) < 65535 and np.max(abs(points)) < 32767
    return [enc(points, "<i2"), enc(i, "<u2")]


if __name__ == "__main__":
    verify = json.loads((s.HERE / "CAD/verified.json").read_text())
    limits = {side: verify[side]["limits"] for side in "LR"}
    data = dict(defaults=DEFAULT, limits=limits, dx=s.palm.DX, dy=s.palm.DY, meshes={})
    for n in ["slide_base", *s.names()]:
        data["meshes"][n[6:]] = pack(n)
    out = s.ROOT / "docs/slide-data.js"
    out.write_text("const SLIDE=" + json.dumps(data, separators=(",", ":")) + ";\n")
    print("Slide preview", len(data["meshes"]), out.stat().st_size)
