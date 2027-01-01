"""Reference display stack. The glass covers the six electrically independent electrodes."""

from cadgen import step
from glide_stack import head, g


@step(out="../CAD/STEP/glide_l_section.step")
def glide_l_section():
    return head("l".upper(), g.REF)


if __name__ == "__main__":
    glide_l_section()
