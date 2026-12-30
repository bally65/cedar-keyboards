from cadgen import dxf
from geometry import params, tray, plate, outline


@dxf(out="../DXF/cedar12_cut.dxf")
def cedar12_cut():
    return outline(params('Cedar12'))


if __name__ == "__main__":
    cedar12_cut()
