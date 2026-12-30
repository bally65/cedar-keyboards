from cadgen import dxf
from geometry import params, tray, plate, outline


@dxf(out="../DXF/duo48r_cut.dxf")
def duo48r_cut():
    return outline(params('Duo48R'))


if __name__ == "__main__":
    duo48r_cut()
