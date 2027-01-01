"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_case import fascia


@step(out="../CAD/STEP/reach_l_rim.step")
def reach_l_rim():
    return fascia("L")


if __name__ == "__main__":
    reach_l_rim()
