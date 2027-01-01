"""Compact engineering meshes and real display bitmaps for the interactive exploded view."""

import json, base64
import numpy as np
from cadgen import read_step
import reach_board as r
import reach_fit as f
from reach_motion import flat_panels
from snap_frame import housing
from arc_design import mx_envelope
from flex_assets import enc
from reach_screen import module, cord, ROOT
from oled import image

BASE = r.HERE
CAD = BASE / "CAD"


def mesh(source, units=128):
    # Deterministic, vertex-preserving mesh for small clearances and live motion.
    v, i = source.tessellate(tolerance=0.022, angular_tolerance=0.16)
    pts = np.rint(np.array([list(p) for p in v]) * units)
    assert np.max(abs(pts)) < 32767 and len(v) < 65535
    return [enc(pts, "<i2"), enc(i, "<u2"), units]


def prepare():
    stock = f.defaults()
    out = dict(
        profile=stock,
        limits=f.mount_limits(),
        names=f.NAMES,
        keyboard=json.loads((ROOT / "firmware/profiles/Grove42/keymap.json").read_text())["layers"],
        meshes={},
    )
    drawings = out["meshes"]
    for name in [
        "reach_plate",
        "reach_rail",
        "reach_wing",
        "oled_carrier",
        "oled_l_mount",
        "oled_l_trim",
        "oled_bezel",
        "oled_lens",
        *[
            f"reach_{s}_{k}"
            for s in "lr"
            for k in ("pod", "tray", "rim", "hub", "shoe00", "shoe05", "shoe10", "shoe15", "shoe20")
        ],
    ]:
        drawings[name] = mesh(read_step(CAD / "STEP" / (name + ".step")))
    for tag, file in [
        ("saddle", "slide/CAD/STEP/slide_saddle.step"),
        ("base", "slide/CAD/STEP/slide_base.step"),
        ("cap", "mechanical/Arc/STEP/arc_cap120.step"),
    ]:
        drawings[tag] = mesh(read_step(ROOT / "hardware" / file), 80 if tag == "base" else 128)
    for k, obj in [("body", mx_envelope()), ("socket", housing()), ("qt", module()), ("lead", cord())]:
        drawings[k] = mesh(obj)
    for j, (sheet, stiff) in enumerate(flat_panels()):
        drawings["pi" + str(j)] = mesh(sheet)
        if j == 0:
            drawings["stiff"] = mesh(stiff)
    out["panels"] = {s: [base64.b64encode(image(s, i)).decode("ascii") for i in range(3)] for s in "LR"}
    out["footprints"] = {s: [list(r.jc(s, j)) for j in range(7)] for s in "LR"}
    target = ROOT / "docs/reach-data.js"
    target.write_text("const REACH=" + json.dumps(out, separators=(",", ":")) + ";\n")
    print(target.name, target.stat().st_size, len(drawings), "meshes")
    (BASE / "Grove42-Reach-fit.json").write_text(json.dumps(stock, indent=2) + "\n")


if __name__ == "__main__":
    prepare()
