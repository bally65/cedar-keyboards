"""Shared mechanical envelope and electrical pinouts. Coordinates from the top-left PCB corner."""

from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
PROFILES = {
    "Cedar12": (3, 4, "MX"),
    "Cedar16": (4, 4, "MX"),
    "Cedar48": (4, 12, "MX"),
    "Cedar60": (5, 12, "MX"),
    "Cedar72": (6, 12, "MX"),
    "Breeze48": (4, 12, "Choc"),
    "Flux12": (3, 4, "Hall"),
    "Flux48": (4, 12, "Hall"),
    "Flux61": (5, 15, "Hall"),
    "Swap12": (3, 4, "Socket"),
    "Swap48": (4, 12, "Socket"),
    "Touch12": (3, 4, "Touch"),
    "Duo48": (4, 12, "Split"),
    "Grove42": (4, 12, "Ergo"),
    # For the staggered family these are physical rows and occupied width in key units.
    "Classic61": (5, 15, "Classic"),
    "Classic87": (6, 18.25, "Classic"),
    "Classic104": (6, 22.5, "Classic"),
}
HALVES = {"Duo48": ["Duo48L", "Duo48R"], "Grove42": ["Grove42L", "Grove42R"]}
BOARDS = [tag for tag in PROFILES if tag not in HALVES] + [
    item for pair in HALVES.values() for item in pair
]


def profile(tag):
    if tag in ("Grove42", "Grove42L", "Grove42R"):
        import grove

        return grove.profile(tag)
    if tag == "Flux61":
        from staggered_hall import flux_profile

        return flux_profile()
    if tag.startswith("Classic") and tag in PROFILES:
        from classic import classic_profile

        return classic_profile(tag)
    a = json.loads((HERE.parent / "layout.json").read_text())
    if tag in ("Duo48L", "Duo48R"):
        left = tag.endswith("L")
        return dict(
            a,
            id=tag.lower() + "-revA",
            family="Split",
            analog=False,
            half=tag[-1],
            columns=6,
            width_mm=137 if left else 167.70,
            controller_center_x=128 if left else 154.7,
            first_center=[14.2 if left else 32.2, 25],
            plate_notch=[120 if left else 142.7, 39],
            mounts=(
                [[5, 4.5], [114, 4.5], [5, 95.5], [114, 95.5], [132, 95.5]]
                if left
                else [[21, 4.5], [137.2, 4.5], [5, 95.5], [137.2, 95.5], [161.7, 95.5]]
            ),
        )
    rows, cols, family = PROFILES[tag]
    if tag == "Cedar48":
        return dict(a, family=family, analog=False)
    dx = (12 - cols) * a["unit_mm"]
    dy = (4 - rows) * a["unit_mm"]
    w = round(a["width_mm"] - dx, 3)
    h = round(a["height_mm"] - dy, 3)
    mounts = [
        [round(x - (dx if x > 150 else 0), 3), round(y - (dy if y > 70 else 0), 3)]
        for x, y in a["mounts"]
        if not (x == 119 and cols < 8)
    ]
    a.update(
        id=tag.lower() + "-revA",
        family=family,
        rows=rows,
        columns=cols,
        width_mm=w,
        height_mm=h,
        controller_center_x=round(a["controller_center_x"] - dx, 3),
        mounts=mounts,
        analog=family == "Hall",
        row_pins=["A1", "A0", "SCK", "MISO", "MOSI", "D10"][-rows:],
        column_pins=a["column_pins"][:cols],
        plate_notch=[round(239 - dx, 3), 39],
    )
    if family == "Choc":
        a.update(plate_mm=1.2, plate_gap_mm=1.0, mx_cutout_mm=13.95)
    if family == "Touch":
        seq = ["D0", "D1", "A3", "A2", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9"]
        a.update(
            touch_pins=[seq[c * 3 + r] for r in range(3) for c in range(4)],
            plate_mm=0.0,
            plate_gap_mm=0.0,
        )
    if family == "Hall":
        cp = ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9", "MOSI", "D10"]
        a.update(pcb_mm=1.2, row_pins=["A3", "A2", "A1", "A0"][:rows], column_pins=cp[:cols])
    return a
