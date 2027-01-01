"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_case import backplane


@step(out="../CAD/STEP/reach_r_hub.step")
def reach_r_hub():
    return backplane("R")


if __name__ == "__main__":
    reach_r_hub()
