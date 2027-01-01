"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_screen import bezel


@step(out="../CAD/STEP/oled_bezel.step")
def oled_bezel():
    return bezel()


if __name__ == "__main__":
    oled_bezel()
