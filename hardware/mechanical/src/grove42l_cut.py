from cadgen import dxf
from geometry import params, tray, plate, outline, cradle


@dxf(out="../DXF/grove42l_cut.dxf")
def grove42l_cut():
    return outline(params('Grove42L'))


if __name__ == "__main__":
    grove42l_cut()
