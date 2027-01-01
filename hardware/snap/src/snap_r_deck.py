"""Grove42 Snap part in mm, standard R hand."""

from cadgen import step
from snap_board import design
from snap_frame import deck


@step(out="../CAD/STEP/snap_r_deck.step")
def snap_r_deck():
    return deck(design("R"))


if __name__ == "__main__":
    snap_r_deck()
