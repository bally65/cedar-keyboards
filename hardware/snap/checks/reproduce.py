"""Compare one complete standard build with an independently generated copy."""

from pathlib import Path
import sys, json
from zipfile import ZipFile

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from compare import primitives, drills


def compare(candidate):
    assert not candidate.samefile(HERE)
    summary = dict(plots=0, drills=0, primitives=0, matched=[])
    for hand in "LR":
        tag = "Grove42Snap" + hand
        p = Path("projects") / tag
        with (
            ZipFile(HERE / p / (tag + "-fab.zip")) as orig,
            ZipFile(candidate / p / (tag + "-fab.zip")) as other,
        ):
            assert set(orig.namelist()) == set(other.namelist())
            for name in orig.namelist():
                if name.endswith(".gbr"):
                    sample = primitives(orig, name)
                    assert sample == primitives(other, name), name
                    summary["plots"] += 1
                    summary["primitives"] += sum(sum(v.values()) for _, v in sample)
                if name.endswith(".drl"):
                    assert drills(orig, name) == drills(other, name), name
                    summary["drills"] += 1
        for n in [
            "BOM.csv",
            "placements.csv",
            "cathodes.csv",
            "FR4-relief.csv",
            "fold-map.csv",
            "socket-map.csv",
            "formed-poses.json",
            "checks/summary.json",
            tag + ".kicad_sch",
        ]:
            assert (HERE / p / n).read_bytes() == (candidate / p / n).read_bytes(), n
            summary["matched"].append((p / n).as_posix())
    for n in ["CAD/verified.json", "CAD/assembly-check.json"]:
        assert json.loads((HERE / n).read_text()) == json.loads((candidate / n).read_text()), n
        summary["matched"].append(n)
    assert summary["plots"] == 16 and summary["drills"] == 4
    return summary


if __name__ == "__main__":
    result = compare(Path(sys.argv[1]))
    print(
        result["plots"],
        "plots",
        result["drills"],
        "drill files",
        result["primitives"],
        "primitives",
        len(result["matched"]),
        "reports and drawings match.",
    )
    (HERE / "checks/reproduced.json").write_text(json.dumps(result, indent=2) + "\n")
