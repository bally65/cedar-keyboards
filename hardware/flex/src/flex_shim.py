"""Shared IO tab spacer. Print two."""

from cadgen import step
from flex_frame import shim


@step(out="../CAD/STEP/flex_shim.step")
def flex_shim():
    return shim()


if __name__ == "__main__":
    flex_shim()
