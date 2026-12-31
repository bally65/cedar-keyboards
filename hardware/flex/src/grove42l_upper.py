"""Grove42 Flex. Print this part in mm. Keep left and right distinct."""

from cadgen import step
from flex_layout import design
from flex_frame import upper


@step(out="../CAD/STEP/grove42l_upper.step")
def grove42l_upper():
    return upper(design("L"))


if __name__ == "__main__":
    grove42l_upper()
