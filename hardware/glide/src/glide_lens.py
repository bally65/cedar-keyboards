"""Glide optical module. Sloped parts and the shared lens use millimetres."""

from cadgen import step
import glide_shape as g


@step(out="../CAD/STEP/glide_lens.step")
def glide_lens():
    return g.pane()


if __name__ == "__main__":
    glide_lens()
