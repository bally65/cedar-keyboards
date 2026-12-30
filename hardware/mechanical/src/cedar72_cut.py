from cadgen import dxf
from geometry import params, tray, plate, outline


@dxf(out="../DXF/cedar72_cut.dxf")
def cedar72_cut():
    return outline(params('Cedar72'))


if __name__ == "__main__":
    cedar72_cut()
