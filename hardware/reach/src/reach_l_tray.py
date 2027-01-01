"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_case import tray


@step(out="../CAD/STEP/reach_l_tray.step")
def reach_l_tray():
    return tray("L")


if __name__ == "__main__":
    reach_l_tray()
