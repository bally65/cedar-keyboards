from cadgen import dxf
from geometry import params, tray, plate, outline


@dxf(out="../DXF/cedar48_cut.dxf")
def cedar48_cut():
    return outline(params('Cedar48'))


if __name__ == "__main__":
    cedar48_cut()
