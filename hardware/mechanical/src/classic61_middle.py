from cadgen import stl
from geometry import params, tray, plate, outline


@stl(out="../STL/classic61_middle.stl")
def classic61_middle():
    return tray('Classic61', "middle")


if __name__ == "__main__":
    classic61_middle()
