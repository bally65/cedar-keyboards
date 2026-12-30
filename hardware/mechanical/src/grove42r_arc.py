from cadgen import step
from arc_design import deck
from geometry import params


@step(out="../Arc/STEP/grove42r_arc.step")
def grove42r_arc():
    return deck(params("Grove42R"))


if __name__ == "__main__":
    grove42r_arc()
