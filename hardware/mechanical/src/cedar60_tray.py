from cadgen import step, stl
from geometry import params, tray, plate, outline


@step(out="../STEP/cedar60_tray.step")
@stl(out="../STL/cedar60_tray.stl")
def cedar60_tray():
    return tray('Cedar60')


if __name__ == "__main__":
    cedar60_tray()
