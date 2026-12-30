from cadgen import step, stl
from geometry import params, tray, plate, outline


@step(out="../STEP/cedar12_tray.step")
@stl(out="../STL/cedar12_tray.stl")
def cedar12_tray():
    return tray('Cedar12')


if __name__ == "__main__":
    cedar12_tray()
