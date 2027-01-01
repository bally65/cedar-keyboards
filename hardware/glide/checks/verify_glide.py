"""Fit to saved Reach and standard Snap parts. Tests geometry, not touch response or strain."""

from pathlib import Path
import math, itertools, json, sys
from cadgen import read_step, build123d as bd

BASE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(BASE / "src"), str(BASE.parent / "reach")]
import glide_shape as g, glide_stack as assembly, arrange, reach_fit, reach_motion
from snap_fit import common, rayfn, box_at
from arc_design import level_box
from snap_board import design
from geometry import screws


def read(name):
    return read_step(BASE / "CAD/STEP" / (name + ".step"))


def check():
    tested = 0
    full = 0
    overlaps = []
    records = []

    def clear(name, p, q):
        nonlocal tested, full
        tested += 1
        a, b = p.bounding_box(), q.bounding_box()
        if any(l > r + 1e-5 for l, r in zip(a.min, b.max)) or any(
            l > r + 1e-5 for l, r in zip(b.min, a.max)
        ):
            return
        full += 1
        v = common(p, q)
        if abs(v) > 1e-5:
            print("CONFLICT", name, round(v, 7), flush=True)
            overlaps.append((name, v))

    def compare(a, b):
        for (k, p), (j, q) in itertools.product(a.items(), b.items()):
            clear(k + " vs " + j, p, q)

    for h in "LR":
        is_left = h == "L"
        short = h.lower()
        sign = -1 if is_left else 1
        loc = bd.Pos(184 if is_left else 0, 60, 20.61)
        snap = bd.Pos(158 if is_left else 0, 124, 20.6)
        deck = read_step(BASE.parent / f"reach/CAD/STEP/oled_{short}_deck.step").moved(
            bd.Pos(0, 0, 15.72)
        )
        rim = read_step(BASE.parent / f"reach/CAD/STEP/reach_{short}_rim.step").moved(bd.Pos(0, 0, 23))
        tray = read_step(BASE.parent / f"reach/CAD/STEP/reach_{short}_tray.step")
        seat = read_step(BASE.parent / f"reach/CAD/STEP/reach_{short}_pod.step").moved(
            bd.Pos(184 if is_left else 0, 60, 7)
        )
        oldtray = read_step(BASE.parent / f"mechanical/STEP/grove42{short}_tray.step")
        m = design(h)
        sw = {str(k["sw"]): box_at(k, (17.6, 17.6, 62), 0, 0, 26) for k in m["keys"]}
        # geometry.screws already maps the PCB top view to CAD's rear-facing +Y.
        assert tuple(screws(m["base"])) == tuple((x, 124 - y) for x, y in m["base"]["mounts"])
        hardware = {
            str(k): g.tube(x, y, 2.55, 20.60, 21.50) for k, (x, y) in enumerate(screws(m["base"]))
        }
        reach = {}
        for j, s, t in itertools.product((0, 6), (-1, 1), (-1, 1)):
            v = [s * (6 if j == 0 else 5), t * (5 if j == 0 else 4), 6, 18]
            reach[str((j, s, t))] = level_box(19.2, 79.70, -24, 65).moved(
                reach_motion.at_module(h, j, v)
            )
        for angle in g.ANGLES:
            frame = g.pose(angle, h)
            u = read("glide_" + short + "_" + str(angle))
            height = u.bounding_box().max.Z + 20.61
            assert height <= 52 and u.bounding_box().min.X >= (-37.44 if is_left else -4.51)
            probe = rayfn(u)
            for x, d in itertools.product(g.orig.f.BOLT_X, g.orig.f.BOLT_Y):
                z = probe((x * sign, -d, -1), (0, 0, 1), 0, 36)
                assert abs(z[0] - 5.55) < 0.001
            fixed = assembly.fixed(h)
            optics = assembly.optic(h, angle)
            group = {"shell": u, "pane": read("glide_lens").moved(frame), **fixed, **optics}
            for (k, p), (j, q) in itertools.combinations(group.items(), 2):
                clear(k + " / " + j, p, q)
            # Verify a slim Type C boot on the existing connection.
            usb = g.block(17.8, 29.8, -21, -0.521, -2.55, 3.45).moved(
                bd.Pos(-47.60 if is_left else 0, 0, 0)
            )
            compare({"USB": usb}, group)
            sh = {"case": u.moved(loc)}
            compare(sh, {"rim": rim, "tray": tray, "deck": seat, **reach})
            compare({"case": u.moved(snap)}, {"snap": deck, "lower": oldtray, **sw})
            compare({"case": u.moved(snap)}, hardware)
            if angle == g.REF:
                whole = read("glide_" + short + "_section")
                assert whole.is_valid and len(whole.solids()) > 20
                compare({"whole": whole.moved(loc)}, {"rim": rim, "tray": tray, "deck": seat, **reach})
                compare({"whole": whole.moved(snap)}, {"snap": deck, "lower": oldtray, **sw})
            # The non-metallised aperture clears the entire nominal emitting field.
            for i, j in itertools.product((-1, 1), repeat=2):
                p = bd.Vector(g.C + 10.872 * i, -g.OC + j * 5.432, -1.78)
                start = (frame * bd.Pos(p)).position
                normal = bd.Vector(
                    0,
                    -math.sin(math.radians(angle)),
                    math.cos(math.radians(angle)),
                )
                for ref in [optics["mask"], u]:
                    assert not rayfn(ref)(tuple(start), tuple(normal), 0, 4.5)
            records.append(
                dict(
                    hand=h,
                    angle=angle,
                    shell_height_mm=round(height - 20.61, 4),
                    deck_height_mm=round(height, 4),
                )
            )
            print(h, angle, "checked", tested, full, flush=True)
    data = arrange.readback(BASE / "CAD/STEP/grove42_glide.step", reach_fit.defaults())
    artwork = arrange.digests()
    assert (
        len(artwork) == 3
        and artwork
        == json.loads((BASE.parent / "reach/checks/assembly.json").read_text())["board_sha256"]
    )
    if overlaps:
        raise ValueError(overlaps)
    return dict(
        sample=False,
        poses=records,
        comparisons=tested,
        solid_intersections=full,
        overlaps=0,
        usb_boot_mm=[12, 6],
        hinge=False,
        pilot_depth_mm=4.55,
        electrode_mm=[g.PAD_W, g.PAD_H],
        pitch_mm=g.PITCH,
        strip_mm=round(g.PAD_W + 5 * g.PITCH, 3),
        assembly=data,
        board_sha256=artwork,
        excludes=[
            "individual lead and solder geometry",
            "film strain and tack",
            "optical transmission",
            "electrical performance",
        ],
    )


if __name__ == "__main__":
    report = check()
    (BASE / "checks/fit.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report["assembly"], flush=True)
