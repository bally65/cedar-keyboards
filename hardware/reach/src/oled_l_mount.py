from cadgen import step
from reach_screen import mirror_mount
from oled_carrier import oled_carrier


@step(out="../CAD/STEP/oled_l_mount.step")
def oled_l_mount():
    return mirror_mount(oled_carrier())


if __name__ == "__main__":
    oled_l_mount()
