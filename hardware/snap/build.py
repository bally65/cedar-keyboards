"""Build a matched pair of Grove42 Snap boards, hot-swap plates, beds and tray inserts.
Grove42-Arc-fit.json is a dimensional input, not a device keymap.
"""

from pathlib import Path
import argparse, json, shutil, sys, subprocess, tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "src"))
import snap_board as g
from snap_frame import deck, bed, grid, panel, lid
from flex_frame import shim
from snap_release import pair
from snap_fit import inspect, PARTS
from flex_release import save
import build123d as bd


def personal(settings, dest):
    g.f.validate(settings)
    if dest.exists():
        raise FileExistsError("Use a new directory for the paired design")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        result = Path(tmp) / "kit"
        target = result / "CAD/STEP"
        target.mkdir(parents=True)
        pair(result, settings)

        def export(n, solid):
            if not bd.export_step(solid, target / (n + ".step")):
                raise ValueError(n)
            print("Exported", n, flush=True)

        export("snap_shim", shim())
        for hand in "LR":
            m = g.design(hand, settings)
            for name, func in [
                ("fpc", panel),
                ("bed", bed),
                ("deck", deck),
                ("grid", grid),
                ("lid", lid),
            ]:
                export("snap_" + hand.lower() + "_" + name, func(m))
        inspect(result / "CAD", settings)
        from snap_book import custom

        custom(result / "Grove42-Snap-1to1.pdf", settings)
        for p in result.rglob("*.kicad_prl"):
            p.unlink()
        for p in (
            HERE / "ORDER.md",
            HERE / "Snap-BOM.csv",
            HERE / "QC.csv",
            g.ROOT / "SNAP.zh-TW.md",
            g.ROOT / "SNAP.md",
        ):
            if p.exists():
                shutil.copyfile(p, result / p.name)
        save(
            result / "configuration.json",
            dict(model="Grove42 Snap Rev G", physical_sample=False, settings=settings),
        )
        result.rename(dest)
    print("Two checked jobs saved together with the matching print files.", flush=True)


def standard():
    pair(HERE, g.f.factory())

    def run(p):
        subprocess.run([sys.executable, "-B", str(p)], cwd=HERE, check=True)

    for part in [*PARTS, "snap_l_fpc", "snap_r_fpc"]:
        run(HERE / "src" / (part + ".py"))
    inspect()
    run(HERE / "src/grove42_snap.py")
    run(HERE / "checks/assembly.py")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("fit", nargs="?", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--standard", action="store_true", help="Rebuild stock files in a scratch checkout")
    a = ap.parse_args()
    if a.standard and not a.fit and not a.out:
        standard()
    elif not a.standard and a.fit and a.out and a.fit.stat().st_size <= 4096:
        personal(json.loads(a.fit.read_text(encoding="utf-8")), a.out)
    else:
        ap.error("Pass a JSON input and --out <new directory>, or --standard")
