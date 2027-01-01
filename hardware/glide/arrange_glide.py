"""Reposition a complete Reach + Glide set. The touch overlays are independent of the scan PCBs."""

import argparse, csv, math, json, sys, tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path[:0] = [str(BASE / "src"), str(BASE.parent / "reach")]
from arrange import loads, digests, contacts, readback


def stock_source(cfg, angles):
    import glide_stack as st
    from cadgen import build123d as bd
    from cadgen import read_step
    from grove42_reach import make
    import reach_fit as f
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
        }

        def head(h, angle):
            def holder():
                return bd.Compound(
                    label=h + " cradle",
                    children=[
                        opened(f"glide/CAD/STEP/glide_{h.lower()}_{angle}"),
                        *st.fixed(h).values(),
                    ],
                )

            def trim():
                return bd.Compound(
                    label=h + " sensor", children=list(st.optic(h, angle).values())
                ).moved(bd.Pos(0, 0, -12.9))

            def pane():
                return opened("glide/CAD/STEP/glide_lens").moved(
                    bd.Pos(41 if h == "L" else 0, 0, -14.15) * st.g.pose(angle, h)
                )

            return dict(holder=holder, trim=trim, lens=pane)

        sides[h].update(head(h, angles[h]))
        foot = cfg.get("mount", f.mount_defaults())[h][2]
        feet[h] = loader(prefix + f"shoe{foot:02d}")
    return make(
        cfg, sides, feet, loader("slide/CAD/STEP/slide_base"), loader("slide/CAD/STEP/slide_anchor")
    )


def generate(profile, dest, chart_only=False, left=18, right=18):
    if any(x not in (12, 18, 24) for x in (left, right)):
        raise ValueError("cradle angle")
    angles = {"L": left, "R": right}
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
        report = dict(cradle_degrees=angles, physical_sample=False, board_sha256=before, settings=data)
        if not chart_only:
            import build123d as bd

            target = scratch / "grove42_glide_fit.step"
            if not bd.export_step(stock_source(data, angles), target):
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
    for side in ("left", "right"):
        p.add_argument("--" + side, type=int, choices=(12, 18, 24), default=18)
    args = p.parse_args()
    generate(args.profile, args.out, args.chart_only, args.left, args.right)
