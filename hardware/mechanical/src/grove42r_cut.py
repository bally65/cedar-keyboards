from cadgen import dxf
from geometry import params, tray, plate, outline, cradle


@dxf(out="../DXF/grove42r_cut.dxf")
def grove42r_cut():
    return outline(params('Grove42R'))


if __name__ == "__main__":
    grove42r_cut()
