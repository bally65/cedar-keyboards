"""Native reference positions and display framebuffer checksums for the web preview."""

from pathlib import Path
import json, sys, hashlib

base = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(base / "src"))
sys.path.insert(0, str(base.parents[1] / "firmware/L/CIRCUITPY"))
sys.path.insert(0, str(base.parents[1] / "firmware/reach"))
import reach_fit as f
from oled import image

v = f.info(f.defaults())
d = {
    h: {
        key["number"]: hashlib.sha256(image(h, (key["number"] - 1) % 3, [key["number"]])).hexdigest()
        for mod in v[h]
        for key in mod["contacts"]
    }
    for h in "LR"
}
for n, data in [("contacts", v), ("screen-frames", d)]:
    (base / "checks" / (n + ".json")).write_text(json.dumps(data, indent=2) + "\n")
