"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_case import shoe


@step(out="../CAD/STEP/reach_r_shoe10.step")
def reach_r_shoe10():
    return shoe("R", 10)


if __name__ == "__main__":
    reach_r_shoe10()
