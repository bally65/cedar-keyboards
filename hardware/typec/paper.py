"""A4 scale drawings from the native USB-C variant boards."""

from build import DUO, PICO, ROOT, HERE, plus, strip_link
import sys

sys.path.insert(0, str(ROOT / "tools"))
from fit import render, Canvas, A4, landscape, PdfReader, mm


def paper():
    for tag in [DUO, *PICO]:
        b = strip_link() if tag == DUO else plus(tag)
        name = DUO if tag == DUO else tag + "C"
        out = ROOT / "docs/downloads" / (("Duo48" if name == DUO else tag) + "-TypeC-fit.pdf")
        count = 1 if tag == DUO else 2
        pdf = Canvas(str(out), pagesize=landscape(A4), invariant=1, pageCompression=1)
        pdf.setAuthor("Cedar Keys contributors")
        pdf.setCreator("Cedar Keys")
        pdf.setTitle(name + " | Type-C | 1:1")
        for i in range(count):
            render(pdf, name, name, i, count, design=b, source=HERE)
        pdf.save()
        pages = PdfReader(out).pages
        assert len(pages) == count and all(
            abs(page.mediabox.width / mm - 297) < 0.001 and "PRINT A4 AT 100%" in page.extract_text()
            for page in pages
        )
        print(name, len(pages), "A4")


if __name__ == "__main__":
    paper()
