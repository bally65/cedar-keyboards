"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_case import podium


@step(out="../CAD/STEP/reach_r_pod.step")
def reach_r_pod():
    return podium("R")


if __name__ == "__main__":
    reach_r_pod()
