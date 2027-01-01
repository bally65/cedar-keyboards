"""Grove42 Slide, production dimensions in mm."""

from cadgen import step
from slide_design import foot


@step(out="../CAD/STEP/slide_r_foot00.step")
def slide_r_foot00():
    return foot("R", 0)


if __name__ == "__main__":
    slide_r_foot00()
