"""A4 1:1 switch-side paper blanks and a five-page illustrated guide for the standard stack."""

from pathlib import Path
import os, math
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF
from pypdf import PdfReader
from flex_board import circuit, f

font = Path(os.getenv("CEDAR_TTF", "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"))
if font.is_file():
    pdfmetrics.registerFont(TTFont("TW", str(font)))
    tw = "TW"
else:
    from reportlab.pdfbase.cidfonts import UnicodeCIDFont

    tw = "MSung-Light"
    pdfmetrics.registerFont(UnicodeCIDFont(tw))
web = f.ROOT / "docs"
out = web / "downloads"
paper = out / "Grove42-Flex-paper.pdf"
book = out / "Grove42-Flex-guide.pdf"
site = "https://bally65.github.io/cedar-keyboards/flex.html"
ink = "#16372F"
pine = "#215443"
light = "#EBF3EC"
sage = "#D9EADD"
dim = "#3E6157"
line = "#BDD3C7"
red = "#B14B22"
orange = "#F2863F"
honey = "#FFF1D8"
dark = "#152D29"
white = "#FFFFFF"
blue = "#136D81"
purple = "#793A75"


def page_set(path, title):
    global pdf
    pdf = Canvas(str(path), pagesize=landscape(A4), invariant=True, pageCompression=1)
    pdf.setAuthor("Cedar Keys contributors")
    pdf.setCreator("Cedar Keys")
    pdf.setTitle(title)


def text(x, y, s, size=10, col=ink, face=tw, align="left", limit=None):
    if limit:
        actual = pdfmetrics.stringWidth(s, face, size) / mm
        if actual > limit:
            raise ValueError((s, actual, limit))
    pdf.setFillColor(HexColor(col))
    pdf.setFont(face, size / mm)
    {"mid": pdf.drawCentredString, "right": pdf.drawRightString, "left": pdf.drawString}[align](
        x, y, str(s)
    )


def bold(x, y, s, size=10, col=ink, align="left"):
    text(x, y, str(s), size, col, "Helvetica-Bold", align)


def draw(x1, y1, x2, y2, col=dim, w=0.24):
    pdf.setStrokeColor(HexColor(col))
    pdf.setLineWidth(w)
    pdf.line(x1, y1, x2, y2)


def box(x, y, w, h, fill, stroke=None, r=1):
    pdf.setFillColor(HexColor(fill))
    pdf.setLineWidth(0.20)
    pdf.setStrokeColor(HexColor(stroke or fill))
    pdf.roundRect(x, y, w, h, r, stroke=int(bool(stroke)), fill=1)


def dot(x, y, r, c, stroke=None):
    pdf.setFillColor(HexColor(c))
    pdf.setStrokeColor(HexColor(stroke or c))
    pdf.setLineWidth(0.18)
    pdf.circle(x, y, r, stroke=int(bool(stroke)), fill=1)


def plot(points, stroke=None, fill=None, w=0.20):
    p = pdf.beginPath()
    for i, (x, y) in enumerate(points):
        (p.lineTo if i else p.moveTo)(x, y)
    if fill:
        p.close()
        pdf.setFillColor(HexColor(fill))
    if stroke:
        pdf.setStrokeColor(HexColor(stroke))
        pdf.setLineWidth(w)
    pdf.drawPath(p, fill=int(bool(fill)), stroke=int(bool(stroke)))


def head(title, n, total, label, sub):
    pdf.saveState()
    pdf.scale(mm, mm)
    bold(15, 194, "CEDAR  /  KEYS     +     GROVE42 FLEX", 10, pine)
    bold(282, 194, f"REV F    /    {label}    /    {n:02d}   OF   {total:02d}", 9, dim, "right")
    draw(15, 190, 282, 190, pine, 0.33)
    text(15, 177, title, 21, pine)
    text(15, 167, sub, 10.6, ink, limit=264)


def end(note):
    draw(15, 19, 282, 19, line)
    text(15, 12, note, 9, dim, limit=203)
    bold(282, 12, "CEDAR KEYS     /     REV F", 8.7, pine, "right")
    pdf.linkURL(site, (228, 8, 282, 18), relative=1)
    pdf.restoreState()
    pdf.showPage()


def measure():
    draw(22, 29, 122, 29, pine)
    draw(13, 46, 13, 146, pine)
    for n in range(101):
        h = 3 if n % 10 == 0 else 1.6 if n % 5 == 0 else 0.8
        draw(22 + n, 29, 22 + n, 29 - h, pine, 0.14)
        draw(13, 46 + n, 13 + h, 46 + n, pine, 0.14)
        if n % 10 == 0:
            bold(22 + n, 22.6, n, 7, pine, "mid")
    bold(127, 26, "mm", 8, pine)
    bold(179, 25, "A4     /     100%", 8, red, "right")


def note(x, y, title, lines, width=94, h=6.35, fs=10.2):
    text(x, y, title, 12.7, pine, limit=width)
    for j, t in enumerate(lines):
        text(x, y - 7.2 - j * h, t, fs, dim, limit=width)


def qr(x, y):
    q = QrCodeWidget(site)
    x0, y0, x1, y1 = q.getBounds()
    a = 23 / (x1 - x0)
    z = Drawing(23, 23, transform=[a, 0, 0, a, 0, 0])
    z.add(q)
    renderPDF.draw(z, pdf, x, y)
    pdf.linkURL(site, (x, y, x + 23, y + 23), relative=1)


def designart(m, back=False):
    def xy(x, y):
        return (21 + (f.W - x if back else x), 159 - y)

    def polygon(p, stroke, fill, pen=0.17):
        plot([xy(*v) for v in p.exterior.coords], stroke, fill, pen)

    b = circuit(m)
    polygon(f.outline(m), ink, "#FFFAF0" if back else "#FFE0A3", 0.24)
    if not back:
        for key, r in f.islands(m).items():
            polygon(r, "#89B89F", sage)
    for a in f.segments(m):
        polygon(f.region(a), red if not back else None, "#FFE1BF" if back else orange, 0.12)
    if back:
        for t in b["traces"]:
            plot(
                [xy(*a) for a in t["points"]],
                blue if t["layer"] == "F" else "#8C693D",
                None,
                t["width"],
            )
        for v in b["vias"]:
            dot(*xy(v["x"], v["y"]), v["od"] / 2, ink)
    for p in b["parts"]:
        for pad in p["pads"]:
            x, y = xy(pad["x"], pad["y"])
            if "drill" in pad:
                if pad["pin"]:
                    color = (
                        blue
                        if p["kind"] == "MX" and pad["pin"] == "1"
                        else red
                        if p["kind"] == "MX"
                        else ink
                    )
                    if pad["shape"] == "rect":
                        box(
                            x - pad["od"] / 2,
                            y - pad["od"] / 2,
                            pad["od"],
                            pad["od"],
                            color,
                            None,
                            0.06,
                        )
                    else:
                        dot(x, y, pad["od"] / 2, color)
                dot(x, y, pad["drill"] / 2, white, dim if not pad["pin"] else None)
            elif back:
                dot(x, y, 0.54, red if pad["label"] == "K" else ink)
        if p["kind"] == "D35" and back:
            x, y = xy(*p["center"])
            pdf.saveState()
            pdf.translate(x, y)
            pdf.rotate(p["angle"])
            box(-1.17, -0.72, 2.34, 1.44, dark, None, 0.08)
            draw(-0.7, -0.62, -0.7, 0.62, white, 0.26)
            bold(-2.7, -0.58, "K", 5.4, red, "mid")
            bold(4.35, -0.58, p["ref"], 5.2, pine, "mid")
            pdf.restoreState()
    for k in m["keys"]:
        pdf.saveState()
        pdf.translate(*xy(*k["center"]))
        pdf.rotate(k["angle"] if back else -k["angle"])
        if back:
            box(-3.4, -6.64, 6.8, 2.20, white, None, 0.41)
        bold(0, -6.18, "SW" + str(k["sw"]), 6.1, ink, "mid")
        if not back and k["bend"]:
            bold(-1.45, 4.47, str(round(k["bend"]["deg"], 1)) + "°", 5.6, pine, "mid")
        pdf.restoreState()
    x, y = xy(m["port"], 17.43)
    bold(x, y - 14.68, "J1", 7, ink, "mid")
    bold(x + 2.0, y + 10.85, "1", 6, ink)
    if m["side"] == "R":
        x, y = xy(f.USB_X, 17.14)
        bold(x, y + 11.7, "USB-C", 6.2, ink, "mid")
        bold(x, y - 2.50, "KB2040", 6.6, ink, "mid")
    measure()


def sheet():
    page_set(paper, "Grove42 Flex | 1:1 FPC 彎折紙樣")
    for i, side in enumerate("LR"):
        m = f.design(side)
        head(
            ("左" if i == 0 else "右") + "手軟板紙樣　／　從開關面看",
            i + 1,
            2,
            "PAPER FIT",
            "A4 橫印，實際大小 100%。先量橫、直兩條標尺，都應是 100 mm。朝向螢幕的一側在上方。",
        )
        designart(m)
        note(
            191,
            151,
            "01　沿深色外框剪下",
            [
                "先剪外形，再分開每根指列旁的切槽。",
                "圓孔僅供對位，試彎時可以不打孔。",
                "保留中排和拇指的連接部分。",
            ],
        )
        note(
            191,
            113,
            "02　只在橙色區輕彎",
            [
                "有字的一面朝上，讓前後排兩端抬起。",
                "沿圓弧過渡，綠色補強區維持平坦。",
                "紙張可以練習，實板請用配套底托。",
            ],
        )
        note(
            191,
            75,
            "03　看清接腳和編號",
            [
                "每側 21 個開關，14 處彎曲。",
                "藍、紅兩孔是各開關的兩個訊號接腳。",
                "紙樣僅示意板形，請勿直接當製造檔。",
            ],
        )
        qr(188, 21.4)
        text(214, 34.5, "掃描查看成形和拆解", 10, pine)
        bold(214, 28.0, "3D   /   GROVE42 FLEX", 8.6, dim)
        end("請勿在實板上劃線、壓折或切開銅箔。半徑 8 mm 是彎折帶的設計半徑。")
    pdf.save()


def image(name, x, y, w):
    from reportlab.lib.utils import ImageReader

    path = web / "images" / ("Grove42-Flex-" + name + ".png")
    a, b = ImageReader(path).getSize()
    pdf.drawImage(str(path), x, y, width=w, height=w * b / a)


def section():
    # Side view through the F, R, V column. Dimensions anchored to axis centers.
    scale = 2.48
    cx = 104.0
    z0 = 35.5

    def x(t):
        return cx + t * scale

    def y(h):
        return z0 + h * scale

    keys = [k for k in f.design("L")["keys"] if k["c"] == 4 and k["r"] < 3]
    home = keys[1]["target"][1]
    box(x(-34.5), y(0), 69 * scale, 3 * scale, "#BFD3C9")
    box(x(-34.5), y(9), 69 * scale, 2 * scale, "#9BB9AC")
    for key in keys:
        a = key["bend"]
        if not a:
            continue

        def sheetpoint(t, z):
            u, v, h = f.formed(a, t, 0, z)
            return x(home - v), y(h)

        def pathpoints(offset):
            return [sheetpoint(a["blank"] * i / 110, offset) for i in range(111)]

        start = a["t"] - 2.5
        stop = a["t"] + a["arc"] + 2.5
        surface = [sheetpoint(start + (stop - start) * i / 44, -0.24) for i in range(45)]
        plot(surface + [(u, y(10.8)) for u, v in (surface[-1], surface[0])], None, "#D7E6DD")
        plot(pathpoints(0), orange, None, 1.05)
        plot([sheetpoint(a["t"] + i * a["arc"] / 18, 0.16) for i in range(19)], red, None, 0.65)
    for k in keys:
        X, Y, Z = f.place(k, off=f.DEPTH - f.CONTACT)
        angle = (1 - k["r"]) * (k["bend"]["deg"] if k["bend"] else 0)
        a1 = math.radians(angle)
        mid = (home - Y) + (Z - 10) * math.tan(a1)
        box(x(mid) - 5.20 * scale, y(8.6), 10.4 * scale, 2.8 * scale, white, None, 0.0)
        pdf.saveState()
        pdf.translate(x(home - Y), y(Z))
        pdf.rotate(angle)
        pdf.scale(scale, scale)

        def patch(points, color, stroke=None):
            plot(points, stroke, color, 0.110)

        patch([(-9.15, -2.95), (9.15, -2.95), (9.15, 0), (-9.15, 0)], pine)
        patch([(-7.3, -6.2), (7.3, -6.2), (7.3, -5), (-7.3, -5)], "#55896F")
        patch(
            [(-6.85, -5), (6.85, -5), (6.85, 0.85), (5.1, 6.6), (-5.1, 6.6), (-6.85, 0.85)], "#243E3A"
        )
        patch([(-1.9, 6.6), (1.9, 6.6), (1.9, 10.2), (-1.9, 10.2)], "#65897D")
        patch(
            [(-8.76, 5.70), (-7.90, 13.42)]
            + [(u, 12.8 + 36 - math.sqrt(36**2 - u * u)) for u in [-7 + i / 4 for i in range(57)]]
            + [(7.90, 13.42), (8.76, 5.7)],
            "#FFC38D" if k["r"] == 1 else "#F8F0D9",
            pine,
        )
        draw(-7.3, -6.26, 7.3, -6.26, orange, 0.16)
        draw(5.08, -4.99, 5.08, -8.35, "#B97B20", 0.55)
        draw(2.54, -4.99, 2.54, -8.35, "#B97B20", 0.55)
        bold(0, 8, k["code"], 6.6, pine, "mid")
        dot(0, 12.80, 0.36, red)
        pdf.restoreState()
    pdf.setDash(1.2, 0.9)
    plot(
        [(x(i / 2), y(33.4 + 66 - math.sqrt(66**2 - (i / 2) ** 2))) for i in range(-56, 57)],
        red,
        None,
        0.34,
    )
    pdf.setDash()
    text(23, 25.8, "掌側", 9.6, pine)
    text(187, 25.8, "螢幕側", 9.6, pine, align="right")
    bold(104, 26.25, "V    /    F    /    R               R66 mm", 9, red, "mid")
    text(104, 146, "指腹弧線　　前後兩鍵各抬高 2.81 mm，內傾 16.8°", 10.4, pine, align="mid")
    draw(104, 141, 104, 131, red, 0.25)


def manual():
    page_set(book, "Grove42 Flex | 凹面軟板鍵盤製作與驗收")
    head(
        "一片軟板接完一隻手",
        1,
        5,
        "CONSTRUCTION",
        "每手 21 顆開關。上方定位架固定軸向，中間的柔性電路傳遞訊號，下方底托承托彎折帶。",
    )
    image("stack", 15, 32, 134)
    text(15, 25, "左半部拆解渲染。零件間距刻意拉開，省略開關及緊固件。", 8.8, dim)
    box(158, 129, 124, 30, light, None, 2.6)
    for n, (num, label) in enumerate([("2", "片軟板"), ("0", "條開關引線"), ("84", "個開關焊點")]):
        xx = 179 + n * 41
        bold(xx, 143, num, 21, pine, "mid")
        text(xx, 135, label, 9.2, dim, align="mid")
    note(
        159,
        117,
        "原本的短線改成雙面銅箔",
        [
            "每鍵兩條短線、四個線端，整把原有 168 個線端。",
            "新版直接焊兩支開關接腳，省下剪線和剝線。",
            "二極體、排針、主控及兩手之間的排線仍須裝配。",
        ],
        119,
    )
    note(
        159,
        84,
        "沿用底殼、斜座和韌體",
        [
            "沿用 Rev D 左右掌托底殼與同版斜座、Arc 鍵帽。",
            "改用 Flex 的上蓋、U 形墊框、軟板和底托。",
            "更改曲率時重新生成整套，避免混用其他弧度。",
        ],
        119,
    )
    qr(156, 23)
    text(183, 38, "先看 3D 組裝，再印原尺寸紙樣", 10.4, pine)
    bold(183, 30, "bally65.github.io/cedar-keyboards/flex.html", 9, dim)
    end("工程原型，尚未打樣。製造前須確認材料疊構、孔位和補強工藝。套件內的零件採標準曲率。")
    head(
        "兩種半徑，分別決定手感和軟板的形狀",
        2,
        5,
        "SECTION",
        "左手食指列側視。橙色是軟板，綠色是補強區，紅點是放開按鍵時的指腹接觸點。剖面只供理解形狀，不是切割樣板。",
    )
    section()
    note(
        198,
        151,
        "手指弧度",
        [
            "小指、無名指、中指和食指分別採",
            "54、64、74、66 mm。中排接觸點",
            "離底殼底面 33.4 mm，未計腳墊。",
        ],
        84,
    )
    note(
        198,
        115,
        "板材彎曲",
        [
            "軟板厚度名義值 0.12 mm，彎曲",
            "半徑 8 mm。開關和過孔都在平坦",
            "的補強區。每手有 14 個彎折帶。",
        ],
        84,
    )
    note(
        198,
        79,
        "為什麼孔距變大了",
        ["指尖中心前後投影差 19.05 mm。", "電路板在凹弧外側，攤平後食指列", "軸心距約 25.07 mm。"],
        84,
    )
    text(198, 36, "軟板要平放製造，依底托輕彎成形。", 9.6, red)
    text(198, 29, "請勿把彎折帶壓成摺痕。", 9.6, red)
    end("拇指三鍵沿扇形布置，兩端各向中鍵內傾 8°。中排共平面。手感與實際材料回彈都需要實物確認。")
    head(
        "先裝貼片，再成形，最後焊開關",
        3,
        5,
        "ASSEMBLY",
        "USB 斷電後操作。先用萬用表確認每鍵及排線，再接上電腦。焊接時以實物檢查溫度、時間及支撐。",
    )
    image("foil", 15, 72, 116)
    text(15, 65, "右板背面渲染示意。引腳在上圖中尚未焊入。", 9, dim)
    box(15, 26, 116, 33, light, None, 2)
    text(20, 50, "每半部需要", 11.5, pine)
    text(20, 42, "1 片軟板、1 個定位架、1 個底托、1 個 U 形墊框", 9.7)
    text(20, 34, "21 顆軸、21 顆二極體、1 組 J1、4 組 M2、6 組 M3", 9.7)
    for n, (title, lines) in enumerate(
        [
            (
                "01　核對板別與貼片方向",
                [
                    "每手 21 顆 1N4148W-7-F，裝在背面，色環對板上 K。",
                    "本案焊盤 1 接 A，焊盤 2 接 K。先核對樣品再批次貼裝。",
                ],
            ),
            (
                "02　安裝排針與控制板",
                [
                    "J1 方焊盤是第 1 腳，兩側均裝在開關面。僅右手裝 KB2040。",
                    "USB-C 向後，板上元件朝上。排針排距為 15.24 mm。",
                ],
            ),
            (
                "03　固定補強區",
                [
                    "上蓋與接頭補強片之間放 2 mm 的 U 形墊框，開口朝後。",
                    "用四組 M2 固定。沿底托曲面托住軟板，對準三排和拇指區。",
                ],
            ),
            (
                "04　按列安裝開關",
                [
                    "先試中排，再裝兩端，逐顆確認兩支接腳穿孔。不得硬壓。",
                    "從底托窗口焊接。檢查 42 顆開關、84 個焊點。",
                ],
            ),
            (
                "05　檢查再入殼",
                [
                    "每手六個 M3 鎖點。J1 用十芯一對一排線，對齊兩側第 1 腳。",
                    "先查短路、導通和二極體方向，最後只接右側 USB-C。",
                ],
            ),
        ]
    ):
        note(141, 151 - 26.4 * n, title, lines, 141, h=6.1, fs=10.15)
    end("安裝 Grove42 韌體後可暫用 bench.py 在序列埠試鍵。完整零件表與檢查方式見 FLEX.zh-TW.md。")
    for i, s in enumerate("LR"):
        m = f.design(s)
        head(
            ("左" if i == 0 else "右") + "手焊接面　／　從底部看",
            4 + i,
            5,
            "BACK SIDE",
            "朝螢幕的一側仍在上方，左右方向與紙樣相反。藍色走線來自正面，棕色走線來自背面。兩層在圖上重疊顯示。",
        )
        designart(m, True)
        note(
            191,
            150,
            "二極體色環對 K",
            [
                "黑色是二極體位置。白條及紅色 K",
                "代表陰極。以焊盤 2 為陰極。",
                "對照 cathodes.csv 的正面座標。",
            ],
            90,
        )
        note(
            191,
            114,
            "逐鍵檢查",
            [
                ("以 SW17 的 F 鍵為例，按下時" if s == "L" else "以 SW20 的 J 鍵為例，按下時"),
                ("C4 經 SW17 與 D17 連到 R1。" if s == "L" else "C7 經 SW20 與 D20 連到 R1。"),
                (
                    "J1 第 5 腳是 C4，第 8 腳是 R1。"
                    if s == "L"
                    else "U1 第 23 腳是 C7，第 11 腳是 R1。"
                ),
            ],
            90,
        )
        note(
            191,
            78,
            "接頭方向",
            [
                "J1 第 1 至 6 腳是 C0 到 C5。",
                "J1 第 7 至 10 腳是 R0 到 R3。",
                "所有腳位都只用於開關矩陣。",
            ],
            90,
        )
        box(191, 27, 90, 19, honey, None, 1.5)
        text(196, 38.5, "1:1 接點參考圖，請勿當光繪檔。", 9.6, red)
        text(196, 32.1, "兩個焊接面的圖形不可再次鏡射。", 9.4, red)
        end(
            "焊接前請對照實板的方焊盤、K 色環標記及開關編號。若製造廠需要正面座標，使用配套的 KiCad 專案及表格。"
        )
    pdf.save()


if __name__ == "__main__":
    sheet()
    manual()
    for dest, n in [(paper, 2), (book, 5)]:
        doc = PdfReader(dest)
        assert len(doc.pages) == n
        for page in doc.pages:
            assert (
                abs(page.mediabox.width / mm - 297) < 0.001
                and abs(page.mediabox.height / mm - 210) < 0.001
            )
        for page in doc.pages[-2:]:
            assert page.extract_text().count("SW") >= 21
        print(dest.name, n, "A4 pages checked")
