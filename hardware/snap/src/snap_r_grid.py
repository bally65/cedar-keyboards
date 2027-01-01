"""Reaction grid for the right tray. Millimeters."""

from cadgen import step
from snap_board import design
from snap_frame import grid


@step(out="../CAD/STEP/snap_r_grid.step")
def snap_r_grid():
    return grid(design("R"))


if __name__ == "__main__":
    snap_r_grid()
