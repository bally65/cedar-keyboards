"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_case import tray


@step(out="../CAD/STEP/reach_r_tray.step")
def reach_r_tray():
    return tray("R")


if __name__ == "__main__":
    reach_r_tray()
