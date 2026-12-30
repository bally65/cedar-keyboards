from cadgen import step
from arc_design import keycap


@step(out="../Arc/STEP/arc_cap125.step")
def arc_cap125():
    return keycap(1.25)


if __name__ == "__main__":
    arc_cap125()
