from cadgen import dxf
from geometry import params, tray, plate, outline


@dxf(out="../DXF/duo48l_cut.dxf")
def duo48l_cut():
    return outline(params('Duo48L'))


if __name__ == "__main__":
    duo48l_cut()
