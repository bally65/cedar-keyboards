"""Grove42 Slide, production dimensions in mm."""

from cadgen import step
from slide_design import saddle


@step(out="../CAD/STEP/slide_saddle.step")
def slide_saddle():
    return saddle()


if __name__ == "__main__":
    slide_saddle()
