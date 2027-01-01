"""Right-hand service assembly on its deck datum. Mirror only the manufactured pocket for the other side."""

from cadgen import step, build123d as bd
from reach_screen import screen_components
from oled_carrier import oled_carrier
from oled_bezel import oled_bezel
from oled_lens import oled_lens


@step(out="../CAD/STEP/oled_section.step")
def oled_section():
    parts = screen_components()
    parts.update(
        carrier=oled_carrier(),
        trim=oled_bezel().moved(bd.Pos(0, 0, 12.9)),
        lens=oled_lens().moved(bd.Pos(0, 0, 14.15)),
    )
    return bd.Compound(label="Service view | right display", children=list(parts.values()))


if __name__ == "__main__":
    oled_section()
