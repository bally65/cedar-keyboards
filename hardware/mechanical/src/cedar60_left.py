from cadgen import stl
from geometry import params, tray, plate, outline


@stl(out="../STL/cedar60_left.stl")
def cedar60_left():
    return tray('Cedar60', "left")


if __name__ == "__main__":
    cedar60_left()
