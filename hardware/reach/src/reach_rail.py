"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_motion import rail


@step(out="../CAD/STEP/reach_rail.step")
def reach_rail():
    return rail()


if __name__ == "__main__":
    reach_rail()
