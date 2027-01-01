"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_case import backplane


@step(out="../CAD/STEP/reach_l_hub.step")
def reach_l_hub():
    return backplane("L")


if __name__ == "__main__":
    reach_l_hub()
