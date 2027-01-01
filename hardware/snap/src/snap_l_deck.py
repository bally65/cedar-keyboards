"""Grove42 Snap part in mm, standard L hand."""

from cadgen import step
from snap_board import design
from snap_frame import deck


@step(out="../CAD/STEP/snap_l_deck.step")
def snap_l_deck():
    return deck(design("L"))


if __name__ == "__main__":
    snap_l_deck()
