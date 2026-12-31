"""The formed substrate and the 22 bonded stiffeners in tray coordinates."""

from cadgen import step
from flex_layout import design
from flex_form import populated


@step(out="../CAD/STEP/grove42r_fpc.step")
def grove42r_fpc():
    return populated(design("R"))


if __name__ == "__main__":
    grove42r_fpc()
