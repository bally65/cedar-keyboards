from cadgen import step
from arc_design import deck
from geometry import params


@step(out="../Arc/STEP/grove42l_arc.step")
def grove42l_arc():
    return deck(params("Grove42L"))


if __name__ == "__main__":
    grove42l_arc()
