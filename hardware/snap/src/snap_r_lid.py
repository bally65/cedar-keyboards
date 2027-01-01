"""Grove42 Snap part in mm, standard R hand."""

from cadgen import step
from snap_board import design
from snap_frame import lid


@step(out="../CAD/STEP/snap_r_lid.step")
def snap_r_lid():
    return lid(design("R"))


if __name__ == "__main__":
    snap_r_lid()
