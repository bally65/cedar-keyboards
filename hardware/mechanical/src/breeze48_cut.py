from cadgen import dxf
from geometry import params, tray, plate, outline


@dxf(out="../DXF/breeze48_cut.dxf")
def breeze48_cut():
    return outline(params('Breeze48'))


if __name__ == "__main__":
    breeze48_cut()
