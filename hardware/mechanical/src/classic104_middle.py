from cadgen import stl
from geometry import params, tray, plate, outline


@stl(out="../STL/classic104_middle.stl")
def classic104_middle():
    return tray('Classic104', "middle")


if __name__ == "__main__":
    classic104_middle()
