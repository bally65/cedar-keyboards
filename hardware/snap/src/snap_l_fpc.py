"""Grove42 Snap part in mm, standard L hand."""

from cadgen import step
from snap_board import design
from snap_form import formed_board


@step(out="../CAD/STEP/snap_l_fpc.step")
def snap_l_fpc():
    return formed_board(design("L"))


if __name__ == "__main__":
    snap_l_fpc()
