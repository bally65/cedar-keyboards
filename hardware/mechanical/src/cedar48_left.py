from cadgen import stl
from geometry import params, tray, plate, outline


@stl(out="../STL/cedar48_left.stl")
def cedar48_left():
    return tray('Cedar48', "left")


if __name__ == "__main__":
    cedar48_left()
