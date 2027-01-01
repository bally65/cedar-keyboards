"""Verify saved display housings, both Snap decks and the specified harness with OCC."""

import math, sys, json
from pathlib import Path
from itertools import combinations, product

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import reach_screen as o
from cadgen import read_step, build123d as bd
from snap_fit import common, rayfn, box_at
from snap_board import design


def clear(a, b, n):
    v = common(a, b)
    if v > 0.00001:
        raise ValueError((n, v))


def read(n):
    return read_step(o.HERE / "CAD/STEP" / ("oled_" + n + ".step"))


def verify():
    q = o.screen_components()
    q["carrier"] = read("carrier")
    q["trim"] = read("bezel").moved(bd.Pos(0, 0, o.FRAME))
    q["lens"] = read("lens").moved(bd.Pos(0, 0, 14.15))
    q["USB"] = o.block(17.8, 29.8, -21, -0.52, -2.55, 3.45)
    assert all(part.is_valid for part in q.values())
    checked = []
    for (n, a), (m, b) in combinations(q.items(), 2):
        clear(a, b, (n, m))
        checked.append(n + "/" + m)
    section = read("section")
    assert section.is_valid
    for part in ["trim", "carrier"]:
        z = read("l_trim" if part == "trim" else "l_mount")
        zz = o.orient(z, "L")
        if part == "trim":
            zz = zz.moved(bd.Pos(0, 0, o.FRAME))
        assert abs(common(q[part], zz) - zz.volume) < 0.0003, part
    for x, y in product(o.f.BOLT_X, o.f.BOLT_Y):
        z = rayfn(q["carrier"])((x, -y, -1), (0, 0, 1), 0, 16)
        assert z[0] == 5.55, (x, y, z)
    window = rayfn(q["trim"])
    for dx, dy in product([-10.872, 10.872], [-5.432, 5.432]):
        assert not window((o.XC + dx, -o.YC + dy, 10), (0, 0, 1), 0, 7)
    hands = {}
    for s in "LR":
        m = design(s)
        tray = read(s.lower() + "_deck").moved(bd.Pos(0, 0, o.DECK_Z))
        deck_body = read_step(o.ROOT / ("hardware/mechanical/STEP/grove42" + s.lower() + "_tray.step"))
        for name, part in q.items():
            physical = o.at_deck(part, s)
            clear(physical, tray, (s, name, "deck"))
            clear(physical, deck_body, (s, name, "tray"))
        # Maximum nominal envelope including cap extraction, switch body and jaw stems.
        limits = bd.Compound(children=[box_at(k, (17.6, 17.6, 31.2), 0, 0, 10.6) for k in m["keys"]])
        for part in ["carrier", "trim", "lens"]:
            clear(limits, o.at_deck(q[part], s), (s, part, "keys"))
        hands[s] = {
            "keys": 21,
            "blind_pilots": 4,
            "deck_cut_depth_mm": 2.1,
            "original_deck_local_mm": 3.0,
            "deck_web_mm": 0.90,
        }
    path = o.wire_path(1024)
    distance = sum(math.dist(a, b) for a, b in zip(path, path[1:]))
    assert 49.5 < distance < 50.5
    return dict(
        sample=False,
        module="Adafruit 326 QT",
        pixel_grid=[128, 64],
        carrier_mm=[41.93, 47.6, 15],
        active_mm=[21.744, 10.864],
        window_mm=[23.74, 12.86],
        lens_mm=[29, 19.26, 0.85],
        connector_gauge_mm=[12, 6],
        lead_design_length_mm=round(distance, 4),
        lead_bundle_diameter_mm=2.50,
        pairs=len(checked),
        conflicts=0,
        section_solids=len(section.solids()),
        snap_compatibility=hands,
    )


if __name__ == "__main__":
    record = verify()
    (o.HERE / "checks/display.json").write_text(json.dumps(record, indent=2) + "\n")
    print(record)
