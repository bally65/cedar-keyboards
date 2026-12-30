from cadgen import step
from arc_design import keycap


@step(out="../Arc/STEP/arc_cap120.step")
def arc_cap120():
    return keycap(1.2)


if __name__ == "__main__":
    arc_cap120()
