"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_case import shoe


@step(out="../CAD/STEP/reach_l_shoe15.step")
def reach_l_shoe15():
    return shoe("L", 15)


if __name__ == "__main__":
    reach_l_shoe15()
