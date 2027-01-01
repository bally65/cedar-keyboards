"""Generate an optional STEP layout and coordinate chart, never regenerate circuit boards.
Run from a whole checkout or the portable Reach source bundle. No KiCad invocation here.
"""

from pathlib import Path
import argparse, math, json, sys, hashlib, csv, tempfile

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / "src"))
import reach_fit as f


def loads(path):
    if path.stat().st_size > 4096:
        raise ValueError("4 KiB limit")
    return f.validate(json.loads(path.read_text()))


def digests():
    return {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted((BASE / "projects").glob("*/*-fab.zip"))
    }


def pose(hand, j, position, settings):
    """Desk XYZ, measured from the top face of the support feet."""
    cx, a, t, pad, shift = settings.get("mount", f.mount_defaults())[hand]
    side = 1 if hand == "L" else -1
    r = math.radians(t)
    yaw = math.radians(-side * a)
    x, y, z = position
    xx = (x - 92) * math.cos(r) - side * z * math.sin(r)
    return [
        -side * cx + xx * math.cos(yaw) - y * math.sin(yaw),
        xx * math.sin(yaw) + y * math.cos(yaw),
        11.4 + (x if side == 1 else 184 - x) * math.sin(r) + z * math.cos(r),
    ]


def contacts(settings):
    allpts = {}
    for h, modules in f.info(settings).items():
        for m in modules:
            for k, key in enumerate(m["contacts"]):
                i = key["number"]
                pt = pose(h, m["index"], key["point"], settings)
                allpts[i] = dict(hand=h, module=m["jst"], sw=k + 1, point=pt)
    assert sorted(allpts) == list(range(1, 43))
    return allpts


def stock_source(cfg):
    from cadgen import read_step
    from grove42_reach import make
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def opened(name):
        root = BASE.parent
        if "/" not in name:
            name = "reach/CAD/STEP/" + name
        return read_step(root / (name + ".step"))

    def loader(n):
        return lambda: opened(n).moved(__import__("build123d").Pos(0, 0, 0))

    shared = {
        "cap": loader("mechanical/Arc/STEP/arc_cap120"),
        "lens": loader("oled_lens"),
        "saddle": loader("slide/CAD/STEP/slide_saddle"),
        "rail": loader("reach_rail"),
        "plate": loader("reach_plate"),
        "wing": loader("reach_wing"),
    }
    sides = {}
    feet = {}
    for h in "LR":
        prefix = "reach_" + h.lower() + "_"
        sides[h] = {
            **shared,
            **{name: loader(prefix + name) for name in ("tray", "hub", "pod", "rim")},
            "holder": loader("oled_l_mount" if h == "L" else "oled_carrier"),
            "trim": loader("oled_l_trim" if h == "L" else "oled_bezel"),
        }
        foot = cfg.get("mount", f.mount_defaults())[h][2]
        feet[h] = loader(prefix + f"shoe{foot:02d}")
    return make(
        cfg, sides, feet, loader("slide/CAD/STEP/slide_base"), loader("slide/CAD/STEP/slide_anchor")
    )


def readback(path, settings):
    from cadgen import read_step
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    import build123d as bd

    expected = contacts(settings)
    model = read_step(path)
    assert model.is_valid
    found = {}

    def walk(node, origin):
        if node.label and node.label.startswith("SW") and node.label.endswith(" dish"):
            i = int(node.label[2:-5])
            face = next(elt for elt in node.faces() if elt.geom_type == bd.GeomType.SPHERE)
            surf = BRepAdaptor_Surface(face.wrapped).Sphere()
            assert abs(surf.Radius() - 36) < 1e-5
            present = (origin * bd.Pos(*surf.Location().Coord())).position
            sh = expected[i]
            h = sh["hand"]
            col = int(sh["module"][1:]) - 1
            expected_xyz = pose(
                h, col, f.point(h, col, settings[h][col], sh["sw"] - 1, dz=f.TIP + 36), settings
            )
            found[i] = math.dist(tuple(present), expected_xyz)
        for el in node.children:
            walk(el, origin * node.location)

    walk(model, bd.Pos(0, 0, 0))
    assert len(found) == 42 and max(found.values()) < 1e-4, (len(found), list(found.items())[:3])
    return dict(
        keys=len(found),
        solids=len(model.solids()),
        sphere_max_error_mm=round(max(found.values()), 8),
        extent_mm=[round(n, 4) for n in model.bounding_box().size],
    )


def generate(profile, dest, chart_only=False):
    if dest.exists():
        raise FileExistsError("Choose a new output folder")
    data = loads(profile)
    before = digests()
    assert len(before) == 3
    pts = contacts(data)
    dest.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as td:
        scratch = Path(td) / "layout"
        scratch.mkdir()
        with (scratch / "contact-points.csv").open("w", newline="") as file:
            w = csv.writer(file, lineterminator="\n")
            w.writerow(["global", "hand", "module", "local_key", "x_mm", "y_mm", "z_mm"])
            for i, a in sorted(pts.items()):
                w.writerow([i, a["hand"], a["module"], a["sw"], *[round(q, 5) for q in a["point"]]])
        report = dict(physical_sample=False, board_sha256=before, settings=data)
        if not chart_only:
            import build123d as bd

            target = scratch / "grove42_reach_fit.step"
            if not bd.export_step(stock_source(data), target):
                raise RuntimeError("STEP export")
            report["assembly"] = readback(target, data)
        assert digests() == before
        (scratch / "verified.json").write_text(json.dumps(report, indent=2) + "\n")
        scratch.rename(dest)
    print("42 poses verified. Three circuit archives unchanged.", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("profile", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--chart-only", action="store_true")
    args = p.parse_args()
    generate(args.profile, args.out, args.chart_only)
