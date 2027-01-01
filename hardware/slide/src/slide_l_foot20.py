"""Grove42 Slide, production dimensions in mm."""

from cadgen import step
from slide_design import foot


@step(out="../CAD/STEP/slide_l_foot20.step")
def slide_l_foot20():
    return foot("L", 20)


if __name__ == "__main__":
    slide_l_foot20()
