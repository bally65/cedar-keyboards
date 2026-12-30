from cadgen import step
from arc_design import gauge_plate
from geometry import params


@step(out="../Arc/STEP/arc_thumb_l.step")
def arc_thumb_l():
    return gauge_plate(params("Grove42L"),None)


if __name__ == "__main__":
    arc_thumb_l()
