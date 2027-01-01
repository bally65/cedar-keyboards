"""Grove42 Slide, production dimensions in mm."""

from cadgen import step
from slide_design import foot


@step(out="../CAD/STEP/slide_r_foot05.step")
def slide_r_foot05():
    return foot("R", 5)


if __name__ == "__main__":
    slide_r_foot05()
