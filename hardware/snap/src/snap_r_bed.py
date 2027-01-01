"""Grove42 Snap part in mm, standard R hand."""

from cadgen import step
from snap_board import design
from snap_frame import bed


@step(out="../CAD/STEP/snap_r_bed.step")
def snap_r_bed():
    return bed(design("R"))


if __name__ == "__main__":
    snap_r_bed()
