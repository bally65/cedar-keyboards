"""Reaction grid for the left tray. Millimeters."""

from cadgen import step
from snap_board import design
from snap_frame import grid


@step(out="../CAD/STEP/snap_l_grid.step")
def snap_l_grid():
    return grid(design("L"))


if __name__ == "__main__":
    snap_l_grid()
