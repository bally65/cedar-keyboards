from cadgen import dxf
from geometry import params, tray, plate, outline


@dxf(out="../DXF/cedar60_cut.dxf")
def cedar60_cut():
    return outline(params('Cedar60'))


if __name__ == "__main__":
    cedar60_cut()
