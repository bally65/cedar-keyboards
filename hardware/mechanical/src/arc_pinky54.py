from cadgen import step
from arc_design import gauge_plate
from geometry import params


@step(out="../Arc/STEP/arc_pinky54.step")
def arc_pinky54():
    return gauge_plate(params("Grove42L"),1)


if __name__ == "__main__":
    arc_pinky54()
