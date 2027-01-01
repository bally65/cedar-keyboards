"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_screen import lens


@step(out="../CAD/STEP/oled_lens.step")
def oled_lens():
    return lens()


if __name__ == "__main__":
    oled_lens()
