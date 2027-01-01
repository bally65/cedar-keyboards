"""Stock Reach design. Run in a clean checkout. Use arrange.py alone for personal placement."""

from pathlib import Path
import sys, subprocess, argparse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def run(p, *args):
    print(p.name, flush=True)
    subprocess.run([sys.executable, "-B", str(p), *args], check=True, cwd=HERE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boards", action="store_true")
    ap.add_argument("--geometry", action="store_true")
    ap.add_argument("--ts", action="store_true")
    args = ap.parse_args()
    stock = not any(vars(args).values())
    if args.boards or stock:
        run(HERE / "src/reach_release.py")
    if args.ts:
        run(HERE / "checks/ts_check.py")
    if not (args.geometry or stock):
        return
    sys.path.insert(0, str(HERE / "checks"))
    from mesh_reach import stems

    for part in [
        *stems(),
        "reach_l_hub",
        "reach_r_hub",
        "reach_flex",
        "oled_section",
        "reach_unit",
        "grove42_reach",
    ]:
        run(HERE / "src" / (part + ".py"))
    for script in [
        "mesh_reach",
        "desk",
        "verify_oled",
        "sweep_arm",
        "cable_field",
        "test_case",
        "check_assembly",
    ]:
        run(HERE / "checks" / (script + ".py"))
    run(HERE / "checks/browser_refs.py")
    if (ROOT / "docs").is_dir():
        run(HERE / "src/reach_assets.py")
    print("Stock parts and placement data rebuilt.")


if __name__ == "__main__":
    main()
