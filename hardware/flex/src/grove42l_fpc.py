"""The formed substrate and the 22 bonded stiffeners in tray coordinates."""

from cadgen import step
from flex_layout import design
from flex_form import populated


@step(out="../CAD/STEP/grove42l_fpc.step")
def grove42l_fpc():
    return populated(design("L"))


if __name__ == "__main__":
    grove42l_fpc()
