from cadgen import step, stl
from geometry import params, tray, plate, outline


@step(out="../STEP/cedar16_tray.step")
@stl(out="../STL/cedar16_tray.stl")
def cedar16_tray():
    return tray('Cedar16')


if __name__ == "__main__":
    cedar16_tray()
