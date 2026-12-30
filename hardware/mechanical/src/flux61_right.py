from cadgen import stl
from geometry import params, tray, plate, outline


@stl(out="../STL/flux61_right.stl")
def flux61_right():
    return tray('Flux61', "right")


if __name__ == "__main__":
    flux61_right()
