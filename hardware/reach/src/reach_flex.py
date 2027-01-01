"""Reach mechanical drawing. Units in mm."""

from cadgen import step
from reach_motion import formed


@step(out="../CAD/STEP/reach_flex.step")
def reach_flex():
    return formed(14, 12)


if __name__ == "__main__":
    reach_flex()
