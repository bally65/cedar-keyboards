from cadgen import stl
from geometry import params, tray, plate, outline


@stl(out="../STL/cedar60_right.stl")
def cedar60_right():
    return tray('Cedar60', "right")


if __name__ == "__main__":
    cedar60_right()
