from cadgen import stl
from geometry import params, tray, plate, outline


@stl(out="../STL/classic104_left.stl")
def classic104_left():
    return tray('Classic104', "left")


if __name__ == "__main__":
    classic104_left()
