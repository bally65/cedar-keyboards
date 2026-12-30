from cadgen import dxf
from geometry import params, tray, plate, outline


@dxf(out="../DXF/flux61_cut.dxf")
def flux61_cut():
    return outline(params('Flux61'))


if __name__ == "__main__":
    flux61_cut()
