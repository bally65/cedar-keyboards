from cadgen import step
from arc_design import keycap


@step(out="../Arc/STEP/arc_cap117.step")
def arc_cap117():
    return keycap(1.17)


if __name__ == "__main__":
    arc_cap117()
