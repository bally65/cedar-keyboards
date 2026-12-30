"""Two A4 tracing sheets for evaluating hand positions. Coordinates refer to the saved PCB."""

import math, os
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader
from grove import profile, rounds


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


def make(dest):
    font = Path(os.getenv("CEDAR_TTF", "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"))
    if font.is_file():
        pdfmetrics.registerFont(TTFont("TW", str(font)))
        tw = "TW"
    else:
        from reportlab.pdfbase.cidfonts import UnicodeCIDFont

        tw = "MSung-Light"
        pdfmetrics.registerFont(UnicodeCIDFont(tw))
    out = dest / "Grove42-layout.pdf"
    pdf = Canvas(str(out), pagesize=landscape(A4), invariant=1, pageCompression=1)
    pdf.setTitle("Grove42 | A4 hand placement | 1:1")
    pdf.setAuthor("Cedar Keys contributors")
    pdf.setCreator("Cedar Keys")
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
        bold(16, 192.8, "CEDAR  /  KEYS", 11)
        bold(60, 191.8, "Grove42", 19, ink)
        write(99, 192.4, "實際尺寸試放圖", 13, pine)
        bold(281, 192.4, "LEFT    /    01" if left else "RIGHT    /    02", 11, pine, "right")
        line(16, 188.4, 281, 188.4, pine, 0.35)
        write(
            16, 181.5, "A4 橫印，選擇「實際大小」或 100%。先量下方與左側的標尺，兩條都應為 100 mm。", 10
        )
        bold(281, 181.7, "PRINT A4 AT 100%", 9, amber, "right")
        x0 = 29
        top = 166
        pdf.setLineWidth(0.24)
        pdf.setStrokeColor(HexColor(pine))
        pdf.setDash(1.2, 0.9)
        pdf.drawPath(trace(pdf, c, x0, top, 3), stroke=1, fill=0)
        pdf.setDash()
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
            pdf.translate(x0 + k["x"], top - k["y"])
            pdf.rotate(-k["angle"])
            pdf.setFillColor(HexColor("#FAD7BB" if target else pale if home or thumbkey else light))
            pdf.setStrokeColor(HexColor(amber if target else pine if home or thumbkey else "#79918B"))
            pdf.setLineWidth(0.32 if target or home else 0.16)
            pdf.roundRect(-9.2, -9.2, 18.4, 18.4, 1.9, fill=1, stroke=1)
            bold(0, -1, label, 14 if len(label) == 1 else 10.4, ink, "center")
            write(0, -6.1, f"SW{index}", 5.7, dull, "Helvetica", "center")
            if key in ("F", "J"):
                line(-2.3, 5.0, 2.3, 5.0, pine, 0.60)
            pdf.restoreState()
        line(200, 36, 200, 170, "#ADBFBA", 0.2)
        write(208, 161, title + "試放", 16, ink)
        for n, (hd, ls) in enumerate(
            [
                (
                    "從自然的位置開始",
                    ["沿虛線剪下左右兩張紙，", "在桌上分開擺放。", "依前臂方向轉動紙樣。"],
                ),
                (
                    "手指放在綠框鍵",
                    [
                        "由小指到食指依序放在" if left else "由食指到小指依序放在",
                        aim + "。",
                        "試試向上、向下各一排。",
                    ],
                ),
                (
                    "試按橙色拇指鍵",
                    [
                        "拇指試碰" + thumb + "，再試",
                        "旁邊兩鍵。若必須勉強伸手，",
                        "先改變紙樣位置與間距。",
                    ],
                ),
            ]
        ):
            y = 150 - 31 * n
            bold(208, y, "0" + str(n + 1), 9, amber)
            write(216, y, hd, 11, pine)
            for j, txt in enumerate(ls):
                write(208, y - 6 - 5.1 * j, txt, 9.6, dull)
        line(208, 65, 281, 65, "#ADBFBA", 0.2)
        write(208, 57, "紙樣只檢查平面位置。", 10, amber)
        write(208, 50, "斜座、鍵帽高度與實際按力", 9.6, dull)
        write(208, 45, "需要實體試裝後再判斷。", 9.6, dull)
        for i in range(101):
            u = 2.7 if i % 10 == 0 else 1.8 if i % 5 == 0 else 0.8
            line(25 + i, 21, 25 + i, 21 - u, pine, 0.15)
            if i % 10 == 0:
                bold(25 + i, 14.5, str(i), 7, pine, "center")
                line(15.2, 54 + i, 17.8, 54 + i, pine, 0.15)
        line(25, 21, 125, 21, pine, 0.22)
        line(15.2, 54, 15.2, 154, pine, 0.2)
        bold(131, 18.5, "mm", 8)
        write(
            151,
            18.5,
            "調整紀錄     間距                         mm          斜座      平放   /   5°   /   10°",
            10,
        )
        line(182, 17.9, 199, 17.9)
        pdf.restoreState()
        pdf.showPage()
    pdf.save()
    doc = PdfReader(out)
    if len(doc.pages) != 2:
        raise ValueError("two A4 pages required")
    for p in doc.pages:
        if abs(p.mediabox.width / mm - 297) > 0.001 or abs(p.mediabox.height / mm - 210) > 0.001:
            raise ValueError("A4 scale")
        text = p.extract_text()
        if text.count("SW") != 21 or "PRINT A4 AT 100%" not in text:
            raise ValueError("missing switch labels")
    return out
