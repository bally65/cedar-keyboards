"""Grove42 Flex. Print this part in mm. Keep left and right distinct."""

from cadgen import step
from flex_layout import design
from flex_frame import upper


@step(out="../CAD/STEP/grove42r_upper.step")
def grove42r_upper():
    return upper(design("R"))


if __name__ == "__main__":
    grove42r_upper()
