from cadgen import stl
from geometry import params, tray, plate, outline


@stl(out="../STL/classic87_right.stl")
def classic87_right():
    return tray('Classic87', "right")


if __name__ == "__main__":
    classic87_right()
