"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_case import fascia


@step(out="../CAD/STEP/reach_r_rim.step")
def reach_r_rim():
    return fascia("R")


if __name__ == "__main__":
    reach_r_rim()
