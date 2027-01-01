"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_case import shoe


@step(out="../CAD/STEP/reach_r_shoe05.step")
def reach_r_shoe05():
    return shoe("R", 5)


if __name__ == "__main__":
    reach_r_shoe05()
