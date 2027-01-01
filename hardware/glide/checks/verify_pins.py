"""Check the final KiCad NC labels and generate the passive overlay wire schedule.
No new board design. Connections are made by the assembler on exposed KB2040 pins.
"""

from pathlib import Path
import sys, json, csv, runpy, hashlib, math, re
from xml.etree import ElementTree as ET

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parents[1]
sys.path[:0] = [str(ROOT / "firmware/glide"), str(BASE / "src")]
from surface import pin_order


def profile(side, layout):
    p = ROOT / "firmware"
    filename = (
        p / "reach/profiles" / side / "hardware.py"
        if layout == "Reach"
        else p / "typec/profiles" / ("Grove42" + side) / "hardware.py"
    )
    return runpy.run_path(str(filename))["HW"]


def wires():
    q = []
    for family in ("Reach", "Snap"):
        for side in "LR":
            h = profile(side, family)
            assert h["side"] == side
            expected = "ReachHub" + side if family == "Reach" else "Grove42Snap" + side
            path = BASE.parent / family.lower() / "projects" / expected
            pcb = (path / (expected + ".kicad_pcb")).read_text()
            raw = re.findall(r'\(net "unconnected-\(U1-([A-Z0-9+]+)-Pad([0-9]+)\)"\)', pcb)
            free = {a: int(b) for a, b in raw}
            assert free["GND1"] == 4
            pins = pin_order(h)
            assert set(pins).issubset(free) and len(set(pins)) == 6
            for i, p in enumerate(pins):
                assert (
                    free[p]
                    == {
                        "D0": 2,
                        "D1": 3,
                        "D2": 6,
                        "D3": 7,
                        "D4": 8,
                        "D5": 9,
                        "D9": 13,
                        "A2": 20,
                        "A1": 21,
                        "A0": 22,
                    }[p]
                )
                q.append(
                    [
                        family,
                        side,
                        "E" + str(i + 1),
                        p,
                        free[p],
                        "R" + str(i + 1),
                        1000000,
                        "KB2040 GND at U1.4",
                    ]
                )
    return q


def emit():
    # SVG artwork is a mounting reference, in millimetres, viewed through the face.
    from glide_shape import PANE_W, RUN, PANE_S, OC, PAD_S, PAD_W, PAD_H, PITCH

    folder = BASE / "overlay"
    folder.mkdir(exist_ok=True)
    with (folder / "electrodes.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "hardware",
                "hand",
                "electrode_viewed_from_top",
                "KB2040_pin",
                "U1_pad_in_project",
                "resistor",
                "pull_down_ohm",
                "return",
            ]
        )
        w.writerows(wires())
    # One pin number per device. Confirm pin 1 at the actual PCB, not by cable color.
    with (folder / "display.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["net", "KB2040_QT_pin", "OLED_326_QT_JP2_pin", "type"])
        for a, b, c in [("GND", 1, 8), ("3V3", 2, 7), ("SDA", 3, 1), ("SCL", 4, 2)]:
            w.writerow([a, b, c, "QT pigtail to JP2"])
    h = round(RUN - 2 * PANE_S, 3)

    def rect(x, y, w, h, r, f):
        return (
            f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" rx="{r:.3f}" fill="{f}"/>'
        )

    for k in ("dielectric-mask", "copper", "lens"):
        root = f'<svg xmlns="http://www.w3.org/2000/svg" width="{PANE_W}mm" height="{h}mm" viewBox="0 0 {PANE_W} {h}"><title>Glide {k}, front view, mm</title>'
        if k == "lens":
            root += rect(0, 0, PANE_W, h, 3.28, "#111111")
        if k == "copper":
            for i in range(6):
                root += rect(
                    PANE_W / 2 + (i - 2.5) * PITCH - PAD_W / 2,
                    PAD_S - PANE_S - PAD_H / 2,
                    PAD_W,
                    PAD_H,
                    0.55,
                    "#000000",
                )
        if k == "dielectric-mask":
            # White is the unprinted aperture. Polarity and any trapping require vendor review.
            root += rect(0.11, 0.13, 37.10, 46.54, 3.14, "#000000")
            root += rect(PANE_W / 2 - 11.92, OC - PANE_S - 6.45, 23.84, 12.90, 0.76, "#ffffff")
        root += "</svg>\n"
        ET.fromstring(root)
        (folder / (k + ".svg")).write_text(root)
    facts = {
        "hand_map_count": 4,
        "pad_routes": len(wires()),
        "PCB_changes": 0,
        "physical_measurements": False,
        "pin_constraint": "The U1 pad is not assigned to a net on any of the four host PCBs.",
        "lens_mm": [PANE_W, h, 1.0],
        "aperture_mm": [23.84, 12.90],
        "electrode_gap_mm": round(PITCH - PAD_W, 2),
        "electrode_center_s_mm": round(PAD_S - PANE_S, 3),
        "oled_center_s_mm": round(OC - PANE_S, 3),
    }
    (BASE / "checks/pins.json").write_text(json.dumps(facts, indent=2) + "\n")
    print(facts)


if __name__ == "__main__":
    emit()
