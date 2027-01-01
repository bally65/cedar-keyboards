"""Independently rebuild electronic jobs and compare copper, drills, placements and netlist sources."""

from pathlib import Path
import tempfile, json, sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "src"))
import reach_board as r
from reach_release import run
from compare import primitives, drills


def verify():
    info = dict(outlines=0, layers=0, drill_files=0, plot_primitives=0, sources=0)
    with tempfile.TemporaryDirectory() as scratch:
        tmp = Path(scratch)
        for tag in r.BOARDS:
            run(tag, tmp)
            src = HERE / "projects" / tag
            dest = tmp / "projects" / tag
            with ZipFile(src / (tag + "-fab.zip")) as old, ZipFile(dest / (tag + "-fab.zip")) as new:
                assert set(old.namelist()) == set(new.namelist())
                for n in old.namelist():
                    if n.endswith(".gbr"):
                        v = primitives(old, n)
                        assert v == primitives(new, n), n
                        info["plot_primitives"] += sum(sum(q.values()) for _, q in v)
                        info["layers"] += 1
                        info["outlines"] += int("Edge_Cuts" in n)
                    elif n.endswith(".drl"):
                        assert drills(old, n) == drills(new, n)
                        info["drill_files"] += 1
            for f in [*src.glob("*.csv"), src / (tag + ".kicad_sch"), src / "checks/summary.json"]:
                assert f.read_bytes() == (dest / f.relative_to(src)).read_bytes(), f.name
                info["sources"] += 1
    print(info)
    (HERE / "checks/reproduced.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    verify()
