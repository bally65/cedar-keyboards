"""Make Grove42 Flex PCB, flat patterns, exact formed STEP, printable hardware and digital checks.
Usage from a checkout with KiCad CLI and the Python design dependencies installed:
  python hardware/flex/build.py path/to/Grove42-Arc-fit.json --out new-folder
Use --standard only in a scratch checkout to refresh the default manufacturing outputs.
"""

from pathlib import Path
import sys, json, tempfile, subprocess, argparse, shutil

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE / "src"), str(HERE / "checks")]
from flex_layout import factory, validate, design
from flex_release import release, save
from flex_frame import upper, lower, shim
from flex_form import populated
from fit import inspect
import build123d as bd


def pairs(settings, path):
    for s in "LR":
        release(s, path / "projects", settings)
    save(path / "Grove42-Arc-fit.json", settings)


def personal(settings, dest):
    validate(settings)
    if dest.exists():
        raise FileExistsError("Choose a fresh output directory.")
    dest.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        path = Path(temp) / "checked"
        stp = path / "CAD/STEP"
        stp.mkdir(parents=True)
        pairs(settings, path)

        def step(name, shape):
            if not bd.export_step(shape, stp / (name + ".step")):
                raise ValueError(name)
            print("Wrote", name, flush=True)

        step("flex_shim", shim())
        for hand in "LR":
            m = design(hand, settings)
            for kind, func in [("fpc", populated), ("upper", upper), ("lower", lower)]:
                step("grove42" + hand.lower() + "_" + kind, func(m))
        inspect(path / "CAD", settings)
        for f in path.rglob("*.kicad_prl"):
            f.unlink()
        for suffix in [".md", ".zh-TW.md"]:
            first = HERE.parents[1] / ("FLEX" + suffix)
            if first.exists():
                shutil.copyfile(first, path / first.name)
        shutil.copyfile(HERE / "Flex-BOM.csv", path / "Flex-BOM.csv")
        save(
            path / "build.json",
            dict(profile="Grove42 flex Rev F", physical_sample=False, settings=settings),
        )
        path.rename(dest)
    print("Saved a matched pair of custom FPCs, upper decks and forming beds.", flush=True)


def standard():
    pairs(factory(), HERE)
    for script in [
        "flex_shim",
        *[f"grove42{side}_{item}" for side in "lr" for item in ["fpc", "upper", "lower"]],
    ]:
        subprocess.run(
            [sys.executable, "-B", str(HERE / "src" / (script + ".py"))], check=True, cwd=HERE
        )
    inspect()
    subprocess.run([sys.executable, "-B", str(HERE / "src/grove42_flex.py")], check=True, cwd=HERE)
    subprocess.run([sys.executable, "-B", str(HERE / "checks/assembly.py")], check=True, cwd=HERE)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("settings", nargs="?", type=Path)
    p.add_argument("--out", type=Path)
    p.add_argument("--standard", action="store_true")
    args = p.parse_args()
    if args.standard and args.settings is None and not args.out:
        standard()
    elif not args.standard and args.settings and args.out and args.settings.stat().st_size <= 4096:
        personal(json.loads(args.settings.read_text(encoding="utf-8")), args.out)
    else:
        p.error("Provide a small fit JSON and --out <new directory>, or --standard.")
