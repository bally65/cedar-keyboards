"""Grove42 Slide, production dimensions in mm."""

from cadgen import step
from slide_design import anchor


@step(out="../CAD/STEP/slide_anchor.step")
def slide_anchor():
    return anchor()


if __name__ == "__main__":
    slide_anchor()
