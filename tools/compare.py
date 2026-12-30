"""Compare the released PCB plots against a clean, independently rebuilt hardware tree.

Usage: python tools/compare.py ../fresh-copy/hardware [--report comparison.json]
Uses gerbonara for geometric primitives. The archives may have different dates, aperture IDs
and plot order within one polarity run. Preserve ordering between positive and negative runs.
"""

from collections import Counter
from importlib.metadata import version
from itertools import groupby
from pathlib import Path
from zipfile import ZipFile
from gerbonara import GerberFile
import argparse
import json

REFERENCE = Path(__file__).resolve().parents[1] / "hardware"


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def primitives(archive, name):
    layer = GerberFile.from_string(archive.read(name).decode())
    items = (item for obj in layer.objects for item in obj.to_primitives())
    return [
        (dark, Counter(repr(p) for p in group))
        for dark, group in groupby(items, key=lambda p: p.polarity_dark)
    ]


def drills(archive, name):
    return [
        row
        for row in archive.read(name).decode().splitlines()
        if not row.startswith(("; DRILL file KiCad", "; #@! TF.CreationDate"))
    ]


def compare_pcb(a, b):
    stats = dict(layers=0, drill_files=0, primitives=0)
    with ZipFile(a) as left, ZipFile(b) as right:
        require(sorted(left.namelist()) == sorted(right.namelist()), a.name)
        for name in left.namelist():
            if name.endswith(".gbr"):
                x = primitives(left, name)
                require(x and x == primitives(right, name), name)
                stats["layers"] += 1
                stats["primitives"] += sum(sum(c.values()) for _, c in x)
            elif name.endswith(".drl"):
                require(drills(left, name) == drills(right, name), name)
                stats["drill_files"] += 1
    tag = a.parent.name
    for name in [
        "BOM.csv",
        "profile.json",
        "checks/summary.json",
        tag + ".kicad_sch",
        "placements.csv",
    ]:
        if name == "placements.csv" and not (a.parent / name).exists():
            require(not (b.parent / name).exists(), tag + " unexpected placements")
            continue
        require((a.parent / name).read_bytes() == (b.parent / name).read_bytes(), tag + " " + name)
    require(stats["drill_files"] == 2 and stats["layers"] >= 7, tag + " missing plots")
    return stats


def compare(other):
    require(not REFERENCE.samefile(other), "Use a separate rebuild")
    folders = "electrical/projects"
    files = lambda root: sorted(p.relative_to(root) for p in (root / folders).glob("*/*-fab.zip"))
    released = files(REFERENCE)
    require(released and released == files(other), "Board list differs")
    boards = {}
    for path in released:
        board = path.parent.name
        boards[board] = compare_pcb(REFERENCE / path, other / path)
        print(board, "OK")
    cad = Path("mechanical/checks/results.json")
    require(
        json.loads((REFERENCE / cad).read_text()) == json.loads((other / cad).read_text()),
        "CAD inspection report differs",
    )
    total = {k: sum(r[k] for r in boards.values()) for k in ("layers", "drill_files", "primitives")}
    total["boards"] = len(boards)
    return dict(
        gerbonara=version("gerbonara"),
        gerber_primitives_match=True,
        cad_inspection_report_match=True,
        totals=total,
        projects=boards,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("other_hardware", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    result = compare(args.other_hardware)
    print(result["totals"])
    if args.report:
        args.report.write_text(json.dumps(result, indent=2) + "\n")
