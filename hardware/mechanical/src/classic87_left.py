from cadgen import stl
from geometry import params, tray, plate, outline


@stl(out="../STL/classic87_left.stl")
def classic87_left():
    return tray('Classic87', "left")


if __name__ == "__main__":
    classic87_left()
