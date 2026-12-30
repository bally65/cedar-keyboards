"""Make the direct-download three-switch samples for every setting in the browser.

The index and ring center heights are identical on the primary columns. Left and
right finger strips have the same geometry. The low thumb fans are handed.
"""

from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import argparse
import hashlib
import json
import sys
import tempfile
from arc_profile import ROOT, MECH, geom, board

sys.path.insert(1, str(MECH / "checks"))
DEST = ROOT / "docs/trials"


def choices():
    for name, col in [("pinky", 1), ("ring-index", 2), ("middle", 3)]:
        for radius in range(52, 91):
            yield f"{name}-{radius}mm", "L", col, radius, 8
    for side in "LR":
        for angle in range(4, 13):
            yield f"thumb-{side.lower()}-{angle}deg", side, None, 66, angle


def generate(job):
    import build123d as bd
    from arc_design import gauge_plate
    from arc_mesh import part
    from arc import check_strip
    from pack import package

    folder, name, side, col, radius, angle = job
    rs = (radius,) * 6
    c = board(side)
    shape = gauge_plate(c, col, rs, angle)
    if not bd.export_step(shape, folder / "STEP" / (name + ".step")):
        raise ValueError("STEP failed")
    checks = part(name, True, folder)
    check = check_strip(c, name, col, folder, rs, angle)
    filename = name + ".stl"
    info = folder / (name + ".txt")
    info.write_text(f"""Grove42 Arc  /  Rev E  /  {name}
Print one piece in mm with its flat base down. Test three MX switches and the Arc caps without power.
Each strip tests just one motion. Check that the pins clear the desk. Use the long edge of the thumb fan nearest your palm with its inner key closer to you.
平底朝下，以毫米列印。裝三顆 MX 開關和配套鍵帽，不接電，檢查針腳是否碰桌。
三鍵試按件用於比較手指弧度。拇指試按件的內側鍵靠近身體。請先試印再做整把。

Tilt / 傾角  {check["tilt_deg"]:.2f} deg
End rise / 兩端抬高  {check["end_rise_mm"]:.3f} mm
https://bally65.github.io/cedar-keyboards/arc.html
https://github.com/bally65/cedar-keyboards
""")
    out = DEST / (name + ".zip")
    package(out, {filename: folder / "STL" / filename, "LICENSE": ROOT / "LICENSE", "README.txt": info})
    return out.name, dict(**checks, **check, sha256=hashlib.sha256(out.read_bytes()).hexdigest())


def build(path, jobs):
    DEST.mkdir(parents=True, exist_ok=True)
    for p in ["STEP", "STL"]:
        (path / p).mkdir(parents=True, exist_ok=True)
    data = {}
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for filename, report in pool.map(generate, [(path, *choice) for choice in choices()]):
            data[filename] = report
            print(len(data), filename, report["relative_volume_error"], flush=True)
    assert len(data) == 135
    (DEST / "catalog.json").write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, choices=range(1, 5), default=2)
    parser.add_argument(
        "--review", type=Path, help="Keep the STEP and STL files in a fresh path for review"
    )
    args = parser.parse_args()
    if args.review:
        args.review.mkdir(parents=True, exist_ok=False)
        build(args.review, args.jobs)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            build(Path(tmp), args.jobs)
