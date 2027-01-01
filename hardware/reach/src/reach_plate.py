"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_motion import plate


@step(out="../CAD/STEP/reach_plate.step")
def reach_plate():
    return plate()


if __name__ == "__main__":
    reach_plate()
