"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_case import podium


@step(out="../CAD/STEP/reach_l_pod.step")
def reach_l_pod():
    return podium("L")


if __name__ == "__main__":
    reach_l_pod()
