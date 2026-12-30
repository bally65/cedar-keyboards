from cadgen import step, stl
from geometry import params, tray, plate, outline


@step(out="../STEP/duo48r_tray.step")
@stl(out="../STL/duo48r_tray.stl")
def duo48r_tray():
    return tray('Duo48R')


if __name__ == "__main__":
    duo48r_tray()
