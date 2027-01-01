"""Reference display stack. The glass covers the six electrically independent electrodes."""

from cadgen import step
from glide_stack import head, g


@step(out="../CAD/STEP/glide_r_section.step")
def glide_r_section():
    return head("r".upper(), g.REF)


if __name__ == "__main__":
    glide_r_section()
