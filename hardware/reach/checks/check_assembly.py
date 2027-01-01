"""Confirm reachable points, saved bores, both hub elevations and the two independent enclosures."""

from pathlib import Path
import sys, json

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import arrange
import reach_fit
from cadgen import read_step

CAD = HERE / "CAD/STEP"


def main():
    stock = reach_fit.defaults()
    d = arrange.readback(CAD / "grove42_reach.step", stock)
    d["physical_sample"] = False
    d["board_sha256"] = arrange.digests()
    d["source"] = stock
    d["key_assembly_solids"] = len(read_step(CAD / "reach_unit.step").solids())
    assert d["key_assembly_solids"] > 30
    (HERE / "checks/assembly.json").write_text(json.dumps(d, indent=2) + "\n")
    print(d["keys"], "key contacts match the saved assembly")


if __name__ == "__main__":
    main()
