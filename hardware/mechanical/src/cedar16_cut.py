from cadgen import dxf
from geometry import params, tray, plate, outline


@dxf(out="../DXF/cedar16_cut.dxf")
def cedar16_cut():
    return outline(params('Cedar16'))


if __name__ == "__main__":
    cedar16_cut()
