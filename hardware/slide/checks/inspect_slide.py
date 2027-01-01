"""Read back the delivered assembly, prints, guide slots, fastener gauges and drill pattern."""

import math, json, sys
from pathlib import Path
from itertools import product
import numpy as np
import trimesh, ezdxf
from cadgen import read_step, build123d as bd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import slide_design as g
from snap_fit import common, rayfn
from arc_layout import xyz
from snap_board import design
from grove42_slide import DEFAULT, pad_locks

D = g.HERE / "CAD"


def read(name):
    return read_step(D / "STEP" / (name + ".step"))


def clear(a, b, name):
    value = common(a, b)
    if value > 0.0001:
        raise ValueError((name, value))


def vertical(ray, x, y, a=-1, b=40):
    return ray((x, y, 0), (0, 0, 1), a, b)


def verify_stock():
    stats = {}
    for tag in ["slide_base", *g.names()]:
        p = read(tag)
        assert p.is_valid and len(p.solids()) == 1 and p.volume > 0, tag
        stats[tag] = {"size_mm": [round(x, 5) for x in p.bounding_box().size], "solids": 1}
        if tag == "slide_base":
            continue
        mesh = trimesh.load_mesh(D / "STL" / (tag + ".stl"))
        error = abs(mesh.volume / p.volume - 1)
        assert mesh.body_count == 1 and mesh.is_volume and mesh.is_watertight and error < 0.001, (
            tag,
            error,
        )
        stats[tag].update(volume_error=round(float(error), 7), watertight=True)
    f = ezdxf.readfile(D / "DXF" / "slide_cut.dxf")
    assert f.units == 4 and not f.audit().has_errors
    m = list(f.modelspace())
    assert len(m) == 16 and all(e.dxf.layer == "CUT" and e.dxftype() in ("LINE", "ARC") for e in m)
    arcs = [e for e in m if e.dxftype() == "ARC" and abs(e.dxf.radius - 2.825) < 0.0001]
    assert sorted((round(e.dxf.center.x, 5), round(e.dxf.center.y, 5)) for e in arcs) == [
        (x, 0.0) for x in (-237, -85, 85, 237)
    ]
    assert len([e for e in m if e.dxftype() == "ARC" and abs(e.dxf.radius - 15) < 0.00001]) == 4
    return stats


def check_base():
    b = read("slide_base")
    assert math.dist(tuple(b.bounding_box().size), (620, 300, 3)) < 1e-4
    ray = rayfn(b)
    for sign in [1, -1]:
        for n in range(g.C_MIN, g.C_MAX + 1):
            for x in (n, n + g.ARC_R):
                for y in [-2.8, 2.8]:
                    assert not vertical(ray, sign * x, y)
                assert vertical(ray, sign * x, 2.85) == [0, 3]
    a = read("slide_anchor")
    probe = rayfn(a)
    for x in (-24, 24):
        assert not vertical(probe, x, 2.08)
        assert vertical(probe, x, 2.12) == [0, 5.5]
    return {
        "slot_centres_mm": [85, 237],
        "rail_width_mm": 5.65,
        "plate_mm": 3,
        "clamp_pitch_mm": 48,
        "thread_engagement_M5_mm": 4.4,
        "under_bar_free_mm": 1.5,
    }


def mesh_pts(name):
    return trimesh.load_mesh(D / "STL" / (name + ".stl")).vertices.copy()


def envelope(hand, tray):
    side = 1 if hand == "L" else -1
    pad = read("slide_saddle")
    handfit = design(hand)
    limits = []
    for k in handfit["keys"]:
        limits.extend(xyz(k, x, y, z) for x, y, z in product((-8.8, 8.8), (-8.8, 8.8), (-2, 14.65)))
    limits.extend(product((handfit["usb_x"] - 6, handfit["usb_x"] + 6), (118, 146), (18.045, 24.045)))
    for t, u in product((11, 33), (-6, 6)):
        p = g.pad_at(pad, hand, t, u).bounding_box()
        limits.extend(product(*zip(tuple(p.min), tuple(p.max))))
    q = np.array(limits)
    for n in ["lid", "deck", "bed"]:
        mesh = trimesh.load_mesh(
            g.ROOT / "hardware/snap/CAD/STL" / ("snap_" + hand.lower() + "_" + n + ".stl")
        )
        shift = {"lid": 20.6, "deck": 15.72, "bed": 9}[n]
        q = np.vstack((q, mesh.vertices + [0, 0, shift]))
    q = np.vstack((q, mesh_pts("slide_" + hand.lower() + "_tray")))
    ranges = {}
    for tent in g.TILTS:
        j = math.radians(tent)
        x = (q[:, 0] - 79) * math.cos(j) - side * q[:, 2] * math.sin(j)
        xy = np.vstack(
            (
                np.column_stack([x, q[:, 1] - 65]),
                mesh_pts("slide_" + hand.lower() + "_foot%02d" % tent)[:, :2] - [g.piv_x(tent), 65],
            )
        )
        frame = []
        for yaw in range(g.A_MIN, g.A_MAX + 1):
            a = math.radians(yaw)
            east = side * math.cos(a) * xy[:, 0] + math.sin(a) * xy[:, 1]
            north = -side * math.sin(a) * xy[:, 0] + math.cos(a) * xy[:, 1]
            # Include the whole rear cable gauge. Limit each side independently.
            low = max(g.C_MIN, math.ceil(float(east.max()) + 3.0))
            high = min(g.C_MAX, math.floor(g.SPAN / 2 + float(east.min()) - 2))
            assert low <= high and float(north.min()) >= -190 and float(north.max()) <= 110, (
                hand,
                tent,
                yaw,
                low,
                high,
                north.min(),
                north.max(),
            )
            frame.append(
                [
                    low,
                    high,
                    *[round(float(v), 3) for v in (east.min(), east.max(), north.min(), north.max())],
                ]
            )
        ranges[str(tent)] = frame
    return ranges


def inspect_hand(hand):
    side = 1 if hand == "L" else -1
    tray = read("slide_" + hand.lower() + "_tray")
    pad = read("slide_saddle")
    ray = rayfn(tray)
    pocket = rayfn(pad)
    count = 0
    for x in [-22, 22]:
        for i in g.OFFSETS:
            assert vertical(pocket, x + i, 0)[0] == 6.55
    for t in range(11, 34):
        for u in g.TOWERS:
            for delta in [-1.70, 1.70]:
                p = g.palm.point({"half": hand, "width_mm": 158}, u + delta, t, 0)
                assert not vertical(ray, *p[:2]), (hand, p)
            for delta in [-3.95, 3.95]:
                p = g.palm.point({"half": hand, "width_mm": 158}, u + delta, t, 0)
                assert vertical(ray, *p[:2]) == [4.2, 10.5], (hand, p, vertical(ray, *p[:2]))
        for off in g.OFFSETS:
            sh = g.pad_at(pad, hand, t, off)
            # Each adjustable threaded hole remains concentric at every mm of travel.
            r = rayfn(sh)
            for u in g.TOWERS:
                p = g.palm.point({"half": hand, "width_mm": 158}, u, t, 0)
                assert vertical(r, *p[:2])[0] == 17.05, (p, vertical(r, *p[:2]))
            if t in (11, 22, 33):
                clear(tray, sh, ("saddle/tray", hand, t, off))
                for screw in pad_locks(hand, t):
                    clear(tray, screw, "recessed palm locks")
            count += 1
    # Swept pad slab includes every position and both lateral extremes.
    block = g.level_box(96, 58, g.PAD_BASE, 25, 60, -32).moved(g.turn(0, 0, 0))
    if hand == "R":
        block = g.mirror(block)
    clear(tray, block, "swept saddle top")
    for k in design(hand)["keys"]:
        for x, y, z in product((-8.8, 8.8), (-8.8, 8.8), (-2, 14.65)):
            a, b, c = xyz(k, x, y, z)
            if hand == "R":
                a = 158 - a
            t = a * g.palm.DY + (32 - b) * g.palm.DX
            assert t < 3, (hand, k["sw"], t)
    for u in g.TOWERS:
        sweep = g.level_box(32, 31, g.SEAT, g.PAD_BASE, u, -22).moved(g.turn(0, 0, 0))
        if hand == "R":
            sweep = g.mirror(sweep)
        clear(tray, sweep, ("rail solid sweep", hand, u))
    for tent in g.TILTS:
        shoe = read(f"slide_{hand.lower()}_foot{tent:02d}")
        body = tray.moved(g.placement(hand, tent))
        clear(shoe, body, ("shoe/tray", hand, tent))
        r = rayfn(shoe)
        px = g.piv_x(tent)
        probes = []
        for yaw in range(-4, 21):
            a = math.radians(yaw)
            x = px - side * 48 * math.cos(a)
            y = g.PIVOT - 48 * math.sin(a)
            assert math.dist((x, y), (px, g.PIVOT)) < 48.00001
            for xx, yy in [(px, g.PIVOT), (x, y)]:
                for deg in range(0, 360, 30):
                    t0 = math.radians(deg)
                    assert not vertical(r, xx + 2.79 * math.cos(t0), yy + 2.79 * math.sin(t0), -1, 5), (
                        hand,
                        tent,
                        yaw,
                        xx,
                        yy,
                    )
                if yaw in (-4, 0, 20):
                    probes.append(g.tube(xx, yy, 5.0, 3.6, 7.35))
        for gauge in probes:
            clear(body, gauge, "bolt heads vs body")
        # Existing through-fasteners can protrude 5 mm below the tray.
        for x, y in g.params("Grove42" + hand)["mounts"]:
            tip = g.tube(x, 124 - y, 3.25, -5, 0).moved(g.placement(hand, tent))
            clear(tip, shoe, ("nut", hand, tent, x))
            assert tip.bounding_box().min.Z > 0.2, ("nut/base", hand, tent, x)
        print(hand, tent, "degree seat checked", flush=True)
    return dict(
        palm_settings=count,
        tent_slots_checked=5 * 25,
        thread_engagement_M3_mm=5.1,
        limits=envelope(hand, tray),
    )


def main():
    report = {
        "physical_sample": False,
        "parts": verify_stock(),
        "plate": check_base(),
        "settings": DEFAULT,
    }
    for h in "LR":
        report[h] = inspect_hand(h)
    p = read("grove42_slide")
    assert p.is_valid
    caps = [s for group in p.children for s in group.children if str(s.label).endswith("dish")]
    assert len(caps) == 42, len(caps)
    report["assembly"] = {
        "solids": len(p.solids()),
        "caps": len(caps),
        "size_mm": [round(x, 4) for x in p.bounding_box().size],
    }
    (D / "verified.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report["assembly"])


if __name__ == "__main__":
    main()
