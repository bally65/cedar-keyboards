from cadgen import stl
from geometry import params, tray, plate, outline


@stl(out="../STL/cedar72_left.stl")
def cedar72_left():
    return tray('Cedar72', "left")


if __name__ == "__main__":
    cedar72_left()
