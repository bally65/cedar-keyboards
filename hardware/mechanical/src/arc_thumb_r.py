from cadgen import step
from arc_design import gauge_plate
from geometry import params


@step(out="../Arc/STEP/arc_thumb_r.step")
def arc_thumb_r():
    return gauge_plate(params("Grove42R"),None)


if __name__ == "__main__":
    arc_thumb_r()
