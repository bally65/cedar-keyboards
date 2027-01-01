from cadgen import step
from reach_screen import turn_trim
from oled_bezel import oled_bezel


@step(out="../CAD/STEP/oled_l_trim.step")
def oled_l_trim():
    return turn_trim(oled_bezel())


if __name__ == "__main__":
    oled_l_trim()
