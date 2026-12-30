from cadgen import step, stl
from geometry import params, tray, plate, outline


@step(out="../STEP/cedar48_tray.step")
@stl(out="../STL/cedar48_tray.stl")
def cedar48_tray():
    return tray('Cedar48')


if __name__ == "__main__":
    cedar48_tray()
