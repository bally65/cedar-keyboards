"""Regenerate both personal keywell decks from the browser fit file.
Run from the full source tree. The factory parts, electronics and firmware stay unchanged.
"""

from pathlib import Path
import argparse, json, sys, tempfile
from arc_profile import validate, write, board, radii, MECH, geom, FINGERS

sys.path.insert(1, str(MECH / "checks"))


def build(data, out, trials=False):
    validate(data)
    if out.exists():
        raise FileExistsError("Use a fresh output directory")
    import build123d as bd
    from arc_design import deck, gauge_plate
    from arc_mesh import part
    from arc import check_half, check_strip

    out.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as name:
        stage = Path(name) / "variant"
        (stage / "STEP").mkdir(parents=True)
        (stage / "STL").mkdir()
        report = dict(physical_sample=False, parts={}, sides={})
        for side in ["L", "R"]:
            rr = radii(data, side)
            angle = data[side]["thumb"]
            print("Grove42 Arc", side, rr, angle, flush=True)

            def export(name, shape):
                if not bd.export_step(shape, stage / "STEP" / (name + ".step")):
                    raise ValueError("STEP write")
                report["parts"][name] = part(name, export=True, folder=stage)

            c = board(side)
            if trials:
                report["sides"][side] = {}
                for digit, col in zip([*FINGERS, "thumb"], [*geom.STRIPS.values(), None]):
                    size = digit + (str(angle) + "deg" if col is None else str(int(rr[col])) + "mm")
                    name = "try_" + side.lower() + "_" + size
                    export(name, gauge_plate(c, col, rr, angle))
                    report["sides"][side][digit] = check_strip(c, name, col, stage, rr, angle)
            else:
                export("grove42" + side.lower() + "_arc", deck(c, rr, angle))
                report["sides"][side] = check_half(side, rr, stage, angle)
        if trials:
            (stage / "Grove42-Arc-fit.json").write_text(json.dumps(data, indent=2) + "\n")
        else:
            write(data, stage)
        (stage / "verified.json").write_text(json.dumps(report, indent=2) + "\n")
        stage.rename(out)
        print(
            "Saved ten checked trials."
            if trials
            else "Saved both checked decks and the matching wire map."
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("fit", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument(
        "--trials", action="store_true", help="Only make ten individual three-key trial pieces."
    )
    args = p.parse_args()
    if args.fit.stat().st_size > 4096:
        raise ValueError("Unexpected fit file size")
    build(json.loads(args.fit.read_text(encoding="utf-8")), args.out, args.trials)
