"""Glide optical module. Sloped parts and the shared lens use millimetres."""

from cadgen import step
import glide_shape as g


@step(out="../CAD/STEP/glide_r_12.step")
def glide_r_12():
    return g.shell(12, "R")


if __name__ == "__main__":
    glide_r_12()
