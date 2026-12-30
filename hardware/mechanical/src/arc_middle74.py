from cadgen import step
from arc_design import gauge_plate
from geometry import params


@step(out="../Arc/STEP/arc_middle74.step")
def arc_middle74():
    return gauge_plate(params("Grove42L"),3)


if __name__ == "__main__":
    arc_middle74()
