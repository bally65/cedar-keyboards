"""Grove42 Slide, production dimensions in mm."""

from cadgen import step
from slide_design import support_tray


@step(out="../CAD/STEP/slide_r_tray.step")
def slide_r_tray():
    return support_tray("R")


if __name__ == "__main__":
    slide_r_tray()
