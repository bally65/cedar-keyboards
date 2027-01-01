"""Grove42 Slide, production dimensions in mm."""

from cadgen import dxf
from slide_design import outline


@dxf(out="../CAD/DXF/slide_cut.dxf")
def slide_cut():
    return outline()


if __name__ == "__main__":
    slide_cut()
