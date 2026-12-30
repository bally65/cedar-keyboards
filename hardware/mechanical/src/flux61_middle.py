from cadgen import stl
from geometry import params, tray, plate, outline


@stl(out="../STL/flux61_middle.stl")
def flux61_middle():
    return tray('Flux61', "middle")


if __name__ == "__main__":
    flux61_middle()
