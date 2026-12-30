from cadgen import stl
from geometry import params, tray, plate, outline


@stl(out="../STL/classic87_middle.stl")
def classic87_middle():
    return tray('Classic87', "middle")


if __name__ == "__main__":
    classic87_middle()
