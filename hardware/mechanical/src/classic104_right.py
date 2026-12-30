from cadgen import stl
from geometry import params, tray, plate, outline


@stl(out="../STL/classic104_right.stl")
def classic104_right():
    return tray('Classic104', "right")


if __name__ == "__main__":
    classic104_right()
