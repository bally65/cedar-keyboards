from cadgen import step, stl
from geometry import params, tray, plate, outline


@step(out="../STEP/cedar72_tray.step")
@stl(out="../STL/cedar72_tray.stl")
def cedar72_tray():
    return tray('Cedar72')


if __name__ == "__main__":
    cedar72_tray()
