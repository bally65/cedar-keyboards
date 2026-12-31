"""Grove42 Flex. Print this part in mm. Keep left and right distinct."""

from cadgen import step
from flex_layout import design
from flex_frame import lower


@step(out="../CAD/STEP/grove42r_lower.step")
def grove42r_lower():
    return lower(design("R"))


if __name__ == "__main__":
    grove42r_lower()
