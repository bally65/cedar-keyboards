"""Grove42 Snap part in mm, standard R hand."""

from cadgen import step
from snap_board import design
from snap_form import formed_board


@step(out="../CAD/STEP/snap_r_fpc.step")
def snap_r_fpc():
    return formed_board(design("R"))


if __name__ == "__main__":
    snap_r_fpc()
