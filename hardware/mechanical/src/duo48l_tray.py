from cadgen import step, stl
from geometry import params, tray, plate, outline


@step(out="../STEP/duo48l_tray.step")
@stl(out="../STL/duo48l_tray.stl")
def duo48l_tray():
    return tray('Duo48L')


if __name__ == "__main__":
    duo48l_tray()
