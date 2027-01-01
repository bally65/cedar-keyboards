"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_case import shoe


@step(out="../CAD/STEP/reach_r_shoe20.step")
def reach_r_shoe20():
    return shoe("R", 20)


if __name__ == "__main__":
    reach_r_shoe20()
