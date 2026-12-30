from cadgen import step
from arc_design import boost


@step(out="../Arc/STEP/arc_lift.step")
def arc_lift():
    return boost()


if __name__ == "__main__":
    arc_lift()
