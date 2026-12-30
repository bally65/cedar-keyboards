from cadgen import stl
from geometry import params, tray, plate, outline


@stl(out="../STL/classic61_right.stl")
def classic61_right():
    return tray('Classic61', "right")


if __name__ == "__main__":
    classic61_right()
