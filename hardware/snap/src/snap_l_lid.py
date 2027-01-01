"""Grove42 Snap part in mm, standard L hand."""

from cadgen import step
from snap_board import design
from snap_frame import lid


@step(out="../CAD/STEP/snap_l_lid.step")
def snap_l_lid():
    return lid(design("L"))


if __name__ == "__main__":
    snap_l_lid()
