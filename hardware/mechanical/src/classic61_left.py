from cadgen import stl
from geometry import params, tray, plate, outline


@stl(out="../STL/classic61_left.stl")
def classic61_left():
    return tray('Classic61', "left")


if __name__ == "__main__":
    classic61_left()
