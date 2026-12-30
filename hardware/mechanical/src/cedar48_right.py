from cadgen import stl
from geometry import params, tray, plate, outline


@stl(out="../STL/cedar48_right.stl")
def cedar48_right():
    return tray('Cedar48', "right")


if __name__ == "__main__":
    cedar48_right()
