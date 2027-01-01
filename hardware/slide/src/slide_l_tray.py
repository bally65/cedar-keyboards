"""Grove42 Slide, production dimensions in mm."""

from cadgen import step
from slide_design import support_tray


@step(out="../CAD/STEP/slide_l_tray.step")
def slide_l_tray():
    return support_tray("L")


if __name__ == "__main__":
    slide_l_tray()
