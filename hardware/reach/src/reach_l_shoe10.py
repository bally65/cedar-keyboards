"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_case import shoe


@step(out="../CAD/STEP/reach_l_shoe10.step")
def reach_l_shoe10():
    return shoe("L", 10)


if __name__ == "__main__":
    reach_l_shoe10()
