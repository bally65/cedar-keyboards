"""Shared IO tab spacer. Print two."""

from cadgen import step
import snap_board  # noqa: F401 - register shared geometric sources
from flex_frame import shim


@step(out="../CAD/STEP/snap_shim.step")
def snap_shim():
    return shim()


if __name__ == "__main__":
    snap_shim()
