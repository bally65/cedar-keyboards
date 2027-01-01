"""A4 fit templates. Read hole centres directly from each released KiCad Excellon archive."""

from pathlib import Path
import re, sys, zipfile, json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.colors import HexColor
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
EC = ROOT / "hardware/electrical"
sys.path.insert(0, str(EC))
from board import generate
from variants import PROFILES, HALVES

INK = "#1B3634"
PINE = "#14624F"
DIM = "#446765"
WARM = "#AA461E"
PALE = "#B7CDCA"
PAPER = "#FFFFFF"


def drill_data(board, source=EC):
    path = source / "projects" / board
    with zipfile.ZipFile(path / (board + "-fab.zip")) as z:
        for suffix in ["PTH", "NPTH"]:
            code = {}
            s = z.read(board + "-" + suffix + ".drl").decode()
            if "METRIC" not in s:
                raise ValueError("Excellon in mm required")
            for ln in s.splitlines():
                head = re.fullmatch(r"(T\d+)C([.0-9]+)", ln)
                if head:
                    code[head[1]] = float(head[2])
                if ln in code:
                    diameter = code[ln]
                hit = re.fullmatch(r"X([-0-9.]+)Y([-0-9.]+)", ln)
                if hit:
                    yield float(hit[1]), -float(hit[2]), diameter, suffix


def render(pdf, tag, board, part, pages, *, design=None, source=EC):
    d = generate(board, route=False) if design is None else design
    c = d["config"]
    holes = list(drill_data(board, source))
    folder = source / "projects" / board
    check = json.loads((folder / "checks/summary.json").read_text())
    if len(holes) != sum(check["verified_drill_hits"].values()):
        raise ValueError(board + " Excellon hit count")
    w, h = c["width_mm"], c["height_mm"]
    tiled = w > 266
    panel = w / 2 + 6 if tiled else w
    offset = w / 2 - 6 if tiled and part else 0
    x0 = (297 - panel) / 2 - offset
    yt = (210 + h) / 2
    xmin = x0 + offset
    if xmin < 13 or h > 150:
        raise ValueError("sheet overflow")
    pdf.saveState()
    pdf.scale(mm, mm)

    def line(x, y, a, b, color=INK, pen=0.15):
        pdf.setLineWidth(pen)
        pdf.setStrokeColor(HexColor(color))
        pdf.line(x, y, a, b)

    def caption(x, y, s, pt=8, style="Helvetica", color=INK, align="left"):
        pdf.setFont(style, pt / mm)
        pdf.setFillColor(HexColor(color))
        {"left": pdf.drawString, "mid": pdf.drawCentredString, "right": pdf.drawRightString}[align](
            x, y, s
        )

    def cross(x, y, sz):
        line(x - sz, y, x + sz, y, WARM, 0.19)
        line(x, y - sz, x, y + sz, WARM, 0.19)

    caption(14, 193.5, "CEDAR  /  KEYS", 10, "Helvetica-Bold", PINE)
    caption(55, 193, board, 15, "Helvetica-Bold")
    rev = "G" if c.get("usb") else "C" if c.get("ergokeys") else "B" if c.get("keys") else "A"
    caption(
        99,
        193.5,
        f"PCB   {w:g} x {h:g} mm     /     {c['pcb_mm']} mm     /     REV {rev}",
        8.5,
        "Helvetica-Bold",
        DIM,
    )
    caption(
        283,
        193.5,
        f"FIT CHECK     {pdf.getPageNumber()} / {pages}",
        10,
        "Helvetica-Bold",
        PINE,
        "right",
    )
    line(14, 190.5, 283, 190.5, PINE, 0.26)
    caption(
        14,
        185.7,
        "TOP VIEW    /    USB edge up" if not board.endswith("L") else "TOP VIEW    /    J1 to right",
        8,
        "Helvetica-Bold",
    )
    caption(
        80,
        185.7,
        f"{len(holes)} drill hits     /     Labels follow PCB references",
        8,
        "Helvetica",
        DIM,
    )
    if tiled:
        caption(
            283,
            185.7,
            ("RIGHT" if part else "LEFT") + "    /    Match both crosses. Overlap 12 mm.",
            8,
            "Helvetica-Bold",
            WARM,
            "right",
        )
    else:
        caption(
            283, 185.7, "Dashed lines show approximate key envelopes.", 8, "Helvetica", DIM, "right"
        )
    pdf.saveState()
    clip = pdf.beginPath()
    clip.rect(xmin - 0.2, yt - h - 0.25, panel + 0.4, h + 0.5)
    pdf.clipPath(clip, stroke=0)
    pdf.setLineWidth(0.22)
    pdf.setStrokeColor(HexColor(INK))
    if c.get("ergokeys"):
        from grove_paper import trace

        pdf.drawPath(trace(pdf, c, x0, yt), stroke=1, fill=0)
    else:
        pdf.roundRect(x0, yt - h, w, h, c["corner_mm"], stroke=1, fill=0)
    for item in d["parts"]:
        x = x0 + item["center"][0]
        y = yt - item["center"][1]
        k = item["kind"]
        ref = item["ref"]
        if k in ("Module", "Pico", "Link"):
            a, b = {"Module": (17.78, 33.02), "Pico": (21, 51), "Link": (2.54, 25.4)}[k]
            pdf.setStrokeColor(HexColor(DIM))
            pdf.setLineWidth(0.2)
            pdf.rect(x - a / 2, y - b / 2, a, b)
            if k == "Link":
                caption(x - 2, y + b / 2 - 2, "1", 6, "Helvetica-Bold", WARM, "right")
                caption(x - 2, y, ref, 7, "Helvetica-Bold", PINE, "right")
            else:
                caption(
                    x,
                    y + 1,
                    "KB2040" if k == "Module" else "PLUS 16MB" if c.get("usb") else "PICO",
                    6.7,
                    "Helvetica-Bold",
                    PINE,
                    "mid",
                )
                caption(x, y - 2, "USB-C UP" if c.get("usb") else "USB UP", 6, "Helvetica", DIM, "mid")
                caption(x - a / 2 + 3.5, y + b / 2 - 2, "1", 6, "Helvetica-Bold", WARM, "mid")
        if k not in ("Choc", "MX", "Socket", "Magnetic", "Electrode"):
            continue
        if c.get("keys"):
            key = c["keys"][int(ref[2:]) - 1]
            a = key["u"] * 19.05 - 1.1
            b = key["v"] * 19.05 - 1.1
        else:
            a = b = 13.5 if k == "Electrode" else 17.95
        pdf.setStrokeColor(HexColor(DIM))
        pdf.setLineWidth(0.12)
        pdf.setDash(0.85, 0.65)
        if item.get("angle"):
            pdf.saveState()
            pdf.translate(x, y)
            pdf.rotate(-item["angle"])
            pdf.roundRect(-a / 2, -b / 2, a, b, 1.3, stroke=1, fill=0)
            pdf.restoreState()
        else:
            pdf.roundRect(x - a / 2, y - b / 2, a, b, 1.3, stroke=1, fill=0)
        pdf.setDash()
        if k in ("Magnetic", "Electrode"):
            cross(x, y, 1.1)
        if item.get("angle"):
            pdf.saveState()
            pdf.translate(x, y)
            pdf.rotate(-item["angle"])
            caption(0, -3.9, ref, 5.4, "Helvetica-Bold", PINE, "mid")
            pdf.restoreState()
        else:
            caption(x, y - 3.9, ref, 5.4, "Helvetica-Bold", PINE, "mid")
    # Black outlines = drilled holes. Dark green indicates plated holes.
    for x, y, dia, kind in holes:
        pdf.setStrokeColor(HexColor(INK if kind == "NPTH" else PINE))
        pdf.setFillColor(HexColor(PAPER))
        pdf.setLineWidth(0.14 if dia > 0.6 else 0.09)
        pdf.circle(x0 + x, yt - y, dia / 2, stroke=1, fill=1)
    pdf.restoreState()
    if tiled:
        for y in [yt + 2.4, yt - h - 2.4]:
            cross(x0 + w / 2, y, 1.6)
    # Vertical reference for asymmetric printer scaling.
    for x in [11.2]:
        line(x, 55, x, 155, DIM, 0.13)
        for i in range(11):
            line(x, 55 + 10 * i, x + (2.1 if i % 5 == 0 else 1.1), 55 + 10 * i, DIM, 0.14)
    line(14, 20.1, 114, 20.1, PINE, 0.25)
    for i in range(101):
        ht = 3.2 if not i % 10 else 2.1 if not i % 5 else 1.0
        line(14 + i, 20.1, 14 + i, 20.1 - ht, PINE, 0.15)
        if not i % 10:
            caption(14 + i, 13.2, str(i), 7, "Helvetica-Bold", PINE, "mid")
    caption(123, 18, "PRINT A4 AT 100%    /    Disable page fitting.", 9, "Helvetica-Bold", WARM)
    caption(
        123,
        12.8,
        "Both scales must measure 100 mm. Check parts on paper before ordering. For fabrication use the Gerbers.",
        8,
        "Helvetica",
        DIM,
    )
    pdf.restoreState()
    pdf.showPage()


def main():
    dest = ROOT / "docs/downloads"
    dest.mkdir(exist_ok=True)
    for tag in sys.argv[1:] or PROFILES:
        if tag == "Grove42":
            from grove_paper import make

            make(dest)
        boards = HALVES.get(tag, [tag])
        tiled = tag.startswith("Classic") or tag == "Flux61"
        pages = 2 if len(boards) == 2 or tiled else 1
        out = dest / (tag + "-fit.pdf")
        pdf = Canvas(str(out), pagesize=landscape(A4), invariant=1, pageCompression=1)
        pdf.setCreator("Cedar Keys")
        pdf.setAuthor("Cedar Keys contributors")
        pdf.setTitle(tag + " | PCB fit check | A4 at 100%")
        for board in boards:
            for part in range(2 if tiled else 1):
                render(pdf, tag, board, part, pages)
        pdf.save()
        doc = PdfReader(out)
        if len(doc.pages) != pages:
            raise ValueError(tag)
        for page in doc.pages:
            if (
                abs(page.mediabox.width / mm - 297) > 0.001
                or abs(page.mediabox.height / mm - 210) > 0.001
            ):
                raise ValueError("wrong paper size")
            if "PRINT A4 AT 100%" not in page.extract_text():
                raise ValueError("scale label missing")
        print(tag, pages, "A4")


if __name__ == "__main__":
    main()
