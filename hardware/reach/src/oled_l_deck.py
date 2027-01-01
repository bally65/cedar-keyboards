"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_screen import updated


@step(out="../CAD/STEP/oled_l_deck.step")
def oled_l_deck():
    return updated("L")


if __name__ == "__main__":
    oled_l_deck()
