from cadgen import stl
from geometry import params, tray, plate, outline


@stl(out="../STL/cedar72_right.stl")
def cedar72_right():
    return tray('Cedar72', "right")


if __name__ == "__main__":
    cedar72_right()
