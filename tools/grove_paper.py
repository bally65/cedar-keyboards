"""Two A4 tracing sheets for evaluating hand positions. Coordinates refer to the saved PCB."""

import math, os, sys
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader
from grove import profile, rounds

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hardware/mechanical/src"))
import palm


def trace(pdf, c, x0, top, extra=0):
    """Sketch the rounded perimeter. Offset each circular arc about its center."""
    path = pdf.beginPath()
    radius = c["corner_mm"]
    for index, (a, m, b) in enumerate(rounds(c)):
        vx = (a[0] + b[0]) / 2 - m[0]
        vy = (a[1] + b[1]) / 2 - m[1]
        d = math.hypot(vx, vy)
        center = m[0] + radius * vx / d, m[1] + radius * vy / d
        t, stop = [math.atan2(v[1] - center[1], v[0] - center[0]) for v in (a, b)]
        arc = (stop - t + math.pi) % (2 * math.pi) - math.pi
        for n in range(25):
            theta = t + arc * n / 24
            x = x0 + center[0] + (radius + extra) * math.cos(theta)
            y = top - center[1] - (radius + extra) * math.sin(theta)
            if n or index:
                path.lineTo(x, y)
            else:
                path.moveTo(x, y)
    path.close()
    return path


def make(dest, arc=False):
    font = Path(os.getenv("CEDAR_TTF", "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"))
    if font.is_file():
        pdfmetrics.registerFont(TTFont("TW", str(font)))
        tw = "TW"
    else:
        from reportlab.pdfbase.cidfonts import UnicodeCIDFont

        tw = "MSung-Light"
        pdfmetrics.registerFont(UnicodeCIDFont(tw))
    out = dest / ("Grove42-Arc-layout.pdf" if arc else "Grove42-layout.pdf")
    pdf = Canvas(str(out), pagesize=A4, invariant=1, pageCompression=1)
    pdf.setTitle(("Grove42 Arc" if arc else "Grove42") + " | A4 hand placement | 1:1")
    pdf.setAuthor("Cedar Keys contributors")
    pdf.setCreator("Cedar Keys")
    PAPER = "#FFFFFF"
    pine, ink, dull, amber, pale, light = (
        "#1C584C",
        "#14352E",
        "#41605A",
        "#A54621",
        "#DCEDE4",
        "#F6F7F3",
    )

    def write(x, y, s, size=10, color=ink, f=None, align="left"):
        pdf.setFillColor(HexColor(color))
        pdf.setFont(f or tw, size / mm)
        {"left": pdf.drawString, "right": pdf.drawRightString, "center": pdf.drawCentredString}[align](
            x, y, s
        )

    def line(x, y, b, c, color=dull, width=0.16):
        pdf.setLineWidth(width)
        pdf.setStrokeColor(HexColor(color))
        pdf.line(x, y, b, c)

    def bold(x, y, s, size=10, color=pine, align="left"):
        write(x, y, s, size, color, "Helvetica-Bold", align)

    for hand in ("L", "R"):
        c = profile("Grove42" + hand)
        left = hand == "L"
        title, aim, thumb = (
            ("左手", "A、S、D、F", "空白鍵") if left else ("右手", "J、K、L、分號", "退格鍵")
        )
        pdf.saveState()
        pdf.scale(mm, mm)
        bold(16, 279, "CEDAR  /  KEYS", 10)
        bold(58, 278.5, "Grove42", 19, ink)
        write(96, 278.5, "Arc 指尖試放圖" if arc else "掌托試放圖", 13, pine)
        bold(
            194,
            279,
            ("REV E    /    " if arc else "REV D    /    ") + ("LEFT" if left else "RIGHT"),
            10,
            pine,
            "right",
        )
        line(16, 274, 194, 274, pine, 0.35)
        write(16, 266, "A4 直印 100%，關閉縮放。確認兩條標尺都長 100 mm。", 10)
        bold(194, 266.3, "PRINT A4 AT 100%", 8, amber, "right")
        x0 = 26
        top = 252
        path = pdf.beginPath()
        for i, (u, v) in enumerate(palm.boundary(c)):
            (path.lineTo if i else path.moveTo)(x0 + u, top - c["height_mm"] + v)
        path.close()
        pdf.setLineWidth(0.22)
        pdf.setStrokeColor(HexColor(pine))
        pdf.setFillColor(HexColor("#DBE9E3"))
        pdf.setDash(1.2, 0.9)
        pdf.drawPath(path, stroke=1, fill=1)
        pdf.setDash()
        pdf.saveState()
        pdf.clipPath(path, stroke=0)

        def location(u, d):
            x, y, _ = palm.point(c, u, d)
            return (x0 + x, top - c["height_mm"] + y)

        for d in [4, 24, 36]:
            line(
                *location(-15, d),
                *location(180, d),
                "#72A18B" if d == 24 else "#B2CFC2",
                0.32 if d == 24 else 0.18,
            )
        pdf.restoreState()
        pdf.setFillColor(HexColor(PAPER))
        pdf.setStrokeColor(HexColor("#7C9488"))
        pdf.setLineWidth(0.16)
        pdf.drawPath(trace(pdf, c, x0, top), stroke=1, fill=1)
        pdf.saveState()
        pdf.translate(*location(77, 19.5))
        pdf.rotate(math.degrees(math.atan2(palm.DY, palm.DX)) * (1 if left else -1))
        write(0, 0, "掌托凹槽   /   32 mm", 9, pine, align="center")
        pdf.restoreState()
        bold(x0 + 78, top - 7, "G R O V E    /    4 2", 8, pine, "center")
        bold(x0 + c["link_x"], top - 10, "J1", 6, dull, "center")
        if not left:
            pdf.setStrokeColor(HexColor(dull))
            pdf.setLineWidth(0.16)
            pdf.roundRect(x0 + 19.11, top - 33.65, 17.78, 33.02, 1, stroke=1, fill=0)
            bold(x0 + 28, top - 11, "USB-C", 6, dull, "center")
            bold(x0 + 28, top - 17, "KB2040", 6, dull, "center")
        for k in c["ergokeys"]:
            key = k["code"]
            index = k["index"] + 1
            home = key in ("A", "S", "D", "F", "J", "K", "L", "SEMI")
            thumbkey = k["r"] == 3
            target = key in ("BSP", "SPACE")
            label = {
                "CTRL": "Ctrl",
                "GUI": "GUI",
                "BSP": "Back",
                "SPACE": "Space",
                "ENTER": "Enter",
                "FN1": "Fn 1",
                "FN2": "Fn 2",
                "ALT": "Alt",
                "ESC": "Esc",
                "TAB": "Tab",
                "SHIFT": "Shift",
                "SEMI": ";",
                "QUOTE": "'",
                "SLASH": "/",
                "COMMA": ",",
                "DOT": ".",
            }.get(key, key)
            pdf.saveState()
            if arc:
                import arc_layout

                loc = arc_layout.pose(k, c)
                xx, yy, _ = loc["contact"]
                pdf.translate(x0 + xx, top - 124 + yy)
            else:
                pdf.translate(x0 + k["x"], top - k["y"])
            pdf.rotate(-k["angle"])
            pdf.setFillColor(HexColor("#FAD7BB" if target else pale if home or thumbkey else light))
            pdf.setStrokeColor(HexColor(amber if target else pine if home or thumbkey else "#79918B"))
            pdf.setLineWidth(0.32 if target or home else 0.16)
            if arc:
                pdf.roundRect(-8.8, -8.8, 17.6, 17.6, 1.9, fill=1, stroke=1)
                if k["r"] in (0, 2):
                    arrow = 1 if k["r"] == 2 else -1
                    line(0, 5.6 + 1.35 * arrow, -1.05, 5.6 - 0.2 * arrow, amber, 0.34)
                    line(0, 5.6 + 1.35 * arrow, 1.05, 5.6 - 0.2 * arrow, amber, 0.34)
            else:
                pdf.roundRect(-9.2, -9.2, 18.4, 18.4, 1.9, fill=1, stroke=1)
            bold(0, -1, label, 14 if len(label) == 1 else 10.4, ink, "center")
            write(0, -6.1, f"SW{index}", 5.7, dull, "Helvetica", "center")
            if key in ("F", "J"):
                line(-2.3, 5.0, 2.3, 5.0, pine, 0.60)
            pdf.restoreState()
        line(16, 72, 194, 72, "#ADBFBA", 0.2)
        write(16, 63, title + "試放", 13, pine)
        write(48, 63, "沿虛線剪下紙樣。先分開左右兩半，再依前臂的方向轉動。", 10, ink)
        write(16, 54, "01", 10, amber, "Helvetica-Bold")
        write(
            26,
            54,
            ("左手小指到食指放在 " if left else "右手食指到小指放在 ")
            + aim
            + "。拇指先碰橙色的"
            + thumb
            + "，再試兩側按鍵。",
            10,
        )
        write(16, 46, "02", 10, amber, "Helvetica-Bold")
        write(
            26,
            46,
            "鍵心按指腹接觸點投影。橙色箭頭指向低側。外框為示意，立體觸感請用試按件確認。"
            if arc
            else "淺綠色是外殼延伸區，深色線是槽底。紙樣無法呈現高度與觸感，請先印試片。",
            10,
        )
        if arc:
            write(
                16,
                37.5,
                "小指 ____ mm　　無名指 ____ mm　　中指 ____ mm　　食指 ____ mm　　拇指 ____ °",
                9.8,
                pine,
            )
        for i in range(101):
            u = 2.7 if i % 10 == 0 else 1.8 if i % 5 == 0 else 0.8
            line(20 + i, 28, 20 + i, 28 - u, pine, 0.15)
            if i % 10 == 0:
                bold(20 + i, 21.5, str(i), 7, pine, "center")
                line(13, 112 + i, 15.6, 112 + i, pine, 0.15)
        line(20, 28, 120, 28, pine, 0.22)
        line(13, 112, 13, 212, pine, 0.2)
        bold(126, 25.5, "mm", 8)
        write(139, 27, "間距                       mm", 9)
        line(149, 26.6, 166, 26.6)
        write(139, 20, "平放    /    5°    /    10°", 9)
        pdf.restoreState()
        pdf.showPage()
    pdf.save()
    doc = PdfReader(out)
    if len(doc.pages) != 2:
        raise ValueError("two A4 pages required")
    for p in doc.pages:
        if abs(p.mediabox.width / mm - 210) > 0.001 or abs(p.mediabox.height / mm - 297) > 0.001:
            raise ValueError("A4 scale")
        text = p.extract_text()
        if text.count("SW") != 21 or "PRINT A4 AT 100%" not in text:
            raise ValueError("missing switch labels")
    if not arc:
        profile_sheet(dest / "Grove42-profile.pdf", tw)
    return out


def profile_sheet(out, tw):
    """Dimensioned central cross section and an actual-size coupon silhouette."""
    pdf = Canvas(str(out), pagesize=landscape(A4), invariant=1, pageCompression=1)
    pdf.setCreator("Cedar Keys")
    pdf.setAuthor("Cedar Keys contributors")
    pdf.setTitle("Grove42 | Rev D | Front contour")
    pdf.scale(mm, mm)
    pine, ink, accent, guide = "#225A4B", "#17352F", "#AA481F", "#88A69A"

    def txt(x, y, s, size=10, color=ink, font=None, align="left"):
        pdf.setFont(font or tw, size / mm)
        pdf.setFillColor(HexColor(color))
        {"left": pdf.drawString, "right": pdf.drawRightString, "mid": pdf.drawCentredString}[align](
            x, y, s
        )

    def line(x, y, a, b, color=guide, weight=0.22):
        pdf.setStrokeColor(HexColor(color))
        pdf.setLineWidth(weight)
        pdf.line(x, y, a, b)

    def bold(x, y, s, size=10, color=ink, align="left"):
        txt(x, y, s, size, color, "Helvetica-Bold", align)

    def path_profile(ox, oy, multi):
        # Follow the central swatch with 0.05 mm spacing. Includes both rolled shoulders.
        def point(a, b):
            return (ox + a * multi, oy + b * multi)

        p = pdf.beginPath()
        p.moveTo(*point(0.5, 0.4))
        p.lineTo(*point(0.5, 15.6))
        for i in range(1, 61):
            phi = math.pi * (1 - i / 120)
            p.lineTo(*point(1.7 + 1.2 * math.cos(phi), 15.6 + 1.2 * math.sin(phi)))
        for i in range(35, 753):
            t = i * 0.05
            p.lineTo(*point(t, palm.profile(t)))
        for i in range(1, 61):
            phi = math.pi / 2 * (1 - i / 60)
            p.lineTo(*point(37.6 + 3.4 * math.cos(phi), 10.9 + 3.4 * math.sin(phi)))
        p.lineTo(*point(41, 0.4))
        for i in range(1, 31):
            phi = -math.pi / 2 * (i / 30)
            p.lineTo(*point(40.6 + 0.4 * math.cos(phi), 0.4 + 0.4 * math.sin(phi)))
        p.lineTo(*point(0.9, 0))
        for i in range(1, 31):
            phi = -math.pi / 2 * (1 + i / 30)
            p.lineTo(*point(0.9 + 0.4 * math.cos(phi), 0.4 + 0.4 * math.sin(phi)))
        p.close()
        return p

    bold(16, 193, "CEDAR   /   KEYS", 10, pine)
    bold(62, 192.3, "Grove42", 19, ink)
    txt(102, 192.6, "掌托剖面與試片", 15, pine)
    bold(281, 193, "REV D     /     6 : 1     /     mm", 10, pine, "right")
    line(16, 187.5, 281, 187.5, pine, 0.34)
    txt(
        16,
        179.8,
        "沿著靠鍵盤的高側往手掌方向看。中間的淺凹面先下降 4 mm，再回升 1.5 mm，最後接到外緣圓角。",
        10,
    )
    bold(281, 180, "GROVE42   /   SAMPLE", 8, accent, "right")
    tx, ty, zoom = 24, 55, 6
    X = lambda t: tx + t * zoom
    Z = lambda z: ty + z * zoom
    for a, b, tag in [(4, 24, "20 mm"), (24, 36, "12 mm")]:
        line(X(a), 169, X(b), 169, ink)
        for x in [X(a), X(b)]:
            line(x, 167.7, x, 170.3, ink, 0.3)
        bold((X(a) + X(b)) / 2, 171, tag, 9, pine, "mid")
    for t in [4, 24, 36]:
        pdf.setDash(1.25, 0.9)
        line(X(t), 167, X(t), Z(palm.profile(t)) + 0.8)
        pdf.setDash()
    p = path_profile(tx, ty, zoom)
    pdf.setFillColor(HexColor("#E3F0E9"))
    pdf.setStrokeColor(HexColor(pine))
    pdf.setLineWidth(0.58)
    pdf.drawPath(p, stroke=1, fill=1)
    for t in [4, 24, 36]:
        pdf.setFillColor(HexColor(accent))
        pdf.circle(X(t), Z(palm.profile(t)), 1, fill=1, stroke=0)
    for x, z, tag in [(4, 16.8, "靠鍵盤側"), (24, 12.8, "槽底"), (36, 14.3, "前唇")]:
        txt(X(x), Z(z) - 10, tag, 11, pine, align="mid")
        bold(X(x), Z(z) - 17, f"{z:.1f} mm", 12, ink, "mid")
    pdf.setDash(1, 0.9)
    line(X(4) + 1, Z(16.8), X(17) + 1, Z(16.8))
    line(X(17), Z(12.8), X(24) - 1, Z(12.8))
    line(X(24) + 1, Z(12.8), X(31), Z(12.8))
    line(X(31), Z(14.3), X(36) - 1, Z(14.3))
    pdf.setDash()
    for a, z1, z2, tag in [(17, 12.8, 16.8, "4.0"), (31, 12.8, 14.3, "1.5")]:
        line(X(a), Z(z1), X(a), Z(z2), accent, 0.28)
        for y in [z1, z2]:
            line(X(a) - 1, Z(y), X(a) + 1, Z(y), accent, 0.22)
        bold(X(a) + 2, Z((z1 + z2) / 2) - 1, tag, 9, accent)
    line(X(0.86), Z(16.45), 18, 164, guide, 0.25)
    bold(16, 166, "R1.2", 9, pine)
    line(X(40.15), Z(13.14), 275, 155, guide, 0.25)
    bold(281, 157, "R3.4", 9, pine, "right")
    txt(40, 91, "落差怎麼變化", 13, pine)
    txt(40, 82, "下坡最陡約 20.6°，回升最陡約 13.2°。高側、槽底和前唇的斜率都回到 0°。", 11)
    txt(40, 73, "這是掌托本身的剖面，與整把鍵盤的 5° 或 10° 側傾角度分開計算。", 10)
    txt(40, 64, "試片寬 62 mm，前後長 40.5 mm。上下高度以試片的底面為基準。", 10)
    bold(264, 62, "6 : 1", 12, pine, "right")
    line(16, 48, 281, 48, guide, 0.26)
    txt(16, 37, "實際大小核對", 12, pine)
    txt(16, 29, "列印試片時，將平底朝下，讓曲面朝上。", 9.3)
    txt(16, 22, "A4 橫印 100%，下方兩端相距 100 mm。", 9.3)
    line(16, 14, 116, 14, pine, 0.23)
    for u in range(0, 101, 10):
        line(16 + u, 12.6, 16 + u, 15.5, pine, 0.22)
    pdf.setStrokeColor(HexColor(pine))
    pdf.setFillColor(HexColor("#D5EAE0"))
    pdf.setLineWidth(0.2)
    pdf.drawPath(path_profile(129, 17, 1), stroke=1, fill=1)
    bold(149.7, 12, "1 : 1", 8, pine, "mid")
    txt(186, 36, "先印一塊試片，再印左右底殼。", 11, accent)
    txt(186, 28, "沿剖面滑過中央，檢查槽底、圓邊與列印層紋。", 9.2)
    txt(186, 20, "此頁為外形核對圖，不用於加工定位板。", 9.2)
    pdf.showPage()
    pdf.save()
