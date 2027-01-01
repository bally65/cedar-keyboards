"""Glide optical module. Sloped parts and the shared lens use millimetres."""

from cadgen import step
import glide_shape as g


@step(out="../CAD/STEP/glide_r_18.step")
def glide_r_18():
    return g.shell(18, "R")


if __name__ == "__main__":
    glide_r_18()
