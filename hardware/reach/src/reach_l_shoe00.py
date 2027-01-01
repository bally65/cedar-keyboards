"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_case import shoe


@step(out="../CAD/STEP/reach_l_shoe00.step")
def reach_l_shoe00():
    return shoe("L", 0)


if __name__ == "__main__":
    reach_l_shoe00()
