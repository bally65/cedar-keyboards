"""Grove42 Slide, production dimensions in mm."""

from cadgen import step
from slide_design import base


@step(out="../CAD/STEP/slide_base.step")
def slide_base():
    return base()


if __name__ == "__main__":
    slide_base()
