"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_motion import wing


@step(out="../CAD/STEP/reach_wing.step")
def reach_wing():
    return wing()


if __name__ == "__main__":
    reach_wing()
