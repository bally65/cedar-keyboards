from cadgen import stl
from geometry import params, tray, plate, outline


@stl(out="../STL/flux61_left.stl")
def flux61_left():
    return tray('Flux61', "left")


if __name__ == "__main__":
    flux61_left()
