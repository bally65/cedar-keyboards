"""Grove42 Snap part in mm, standard L hand."""

from cadgen import step
from snap_board import design
from snap_frame import bed


@step(out="../CAD/STEP/snap_l_bed.step")
def snap_l_bed():
    return bed(design("L"))


if __name__ == "__main__":
    snap_l_bed()
