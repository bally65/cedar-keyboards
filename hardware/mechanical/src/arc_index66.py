from cadgen import step
from arc_design import gauge_plate
from geometry import params


@step(out="../Arc/STEP/arc_index66.step")
def arc_index66():
    return gauge_plate(params("Grove42L"),4)


if __name__ == "__main__":
    arc_index66()
