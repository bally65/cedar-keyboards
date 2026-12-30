from cadgen import step
from arc_design import stem_gauge


@step(out="../Arc/STEP/arc_fit.step")
def arc_fit():
    return stem_gauge()


if __name__ == "__main__":
    arc_fit()
