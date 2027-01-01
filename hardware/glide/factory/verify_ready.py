"""Read-only comparison of a provisioned board with the eleven files in the shipment.
Run from a host after provisioning, never on the microcontroller.
"""

import argparse, json
from pathlib import Path
import hashlib

FILES = (
    "scanner.py",
    "engine.py",
    "hardware.py",
    "keymap.json",
    "code.py",
    "boot.py",
    "keyhalf.py",
    "oled.py",
    "surface.py",
    "panel.py",
    "glyphs.py",
)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def verify(template, mount):
    if template.resolve() == mount.resolve():
        raise ValueError("Compare separate template and target directories")
    result = {}
    for name in FILES:
        dest = mount / name
        if not dest.is_file() or dest.is_symlink() or digest(dest) != digest(template / name):
            raise ValueError("Check " + name)
        result[name] = digest(dest)
    if json.loads((mount / "keymap.json").read_text())["model"] != "Grove42":
        raise ValueError("Incorrect keymap")
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mount", type=Path)
    p.add_argument("side", choices=("L", "R"))
    p.add_argument("--firmware", type=Path, default=Path(__file__).resolve().parents[1] / "firmware")
    a = p.parse_args()
    print(json.dumps(verify(a.firmware / a.side / "CIRCUITPY", a.mount), indent=2))
    print(
        a.side, "Eleven shipping files match. Reconnect and check USB HID with factory/checklist.csv."
    )
