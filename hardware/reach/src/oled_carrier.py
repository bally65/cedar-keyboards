"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_screen import carrier


@step(out="../CAD/STEP/oled_carrier.step")
def oled_carrier():
    return carrier()


if __name__ == "__main__":
    oled_carrier()
