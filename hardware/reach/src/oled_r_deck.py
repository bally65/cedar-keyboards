"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_screen import updated


@step(out="../CAD/STEP/oled_r_deck.step")
def oled_r_deck():
    return updated("R")


if __name__ == "__main__":
    oled_r_deck()
