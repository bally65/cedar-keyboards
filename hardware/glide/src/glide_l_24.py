"""Glide optical module. Sloped parts and the shared lens use millimetres."""

from cadgen import step
import glide_shape as g


@step(out="../CAD/STEP/glide_l_24.step")
def glide_l_24():
    return g.shell(24, "L")


if __name__ == "__main__":
    glide_l_24()
