"""Traditional Chinese Arc guide, generated directly from contact points and the PCB routing map."""

import math, os
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader
from arc_profile import ROOT, board, records, factory
from grove import rounds
from grove_paper import make as make_layout

out = ROOT / "docs/downloads/Grove42-Arc-guide.pdf"
out.parent.mkdir(exist_ok=True, parents=True)
font = Path(os.environ.get("CEDAR_TTF", "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"))
if font.exists():
    pdfmetrics.registerFont(TTFont("TW", str(font)))
    tw = "TW"
else:
    from reportlab.pdfbase.cidfonts import UnicodeCIDFont

    tw = "MSung-Light"
    pdfmetrics.registerFont(UnicodeCIDFont(tw))
pdf = Canvas(str(out), pagesize=landscape(A4), invariant=1, pageCompression=1)
pdf.setTitle("Grove42 Arc | 指列弧度、試印與接線")
pdf.setAuthor("Cedar Keys contributors")
pdf.setCreator("Cedar Keys")
ink, pine, light, mid, dim, orange, dark, white = (
    "#16352E",
    "#245946",
    "#E8F1EB",
    "#B7CDC4",
    "#49675E",
    "#A1431B",
    "#203D38",
    "#FFFFFF",
)


def text(x, y, s, size=10, color=ink, font=tw, align="left"):
    pdf.setFillColor(HexColor(color))
    pdf.setFont(font, size / mm)
    {"left": pdf.drawString, "right": pdf.drawRightString, "center": pdf.drawCentredString}[align](
        x, y, str(s)
    )


def bold(x, y, s, size=10, color=pine, align="left"):
    text(x, y, s, size, color, "Helvetica-Bold", align)


def line(x, y, u, v, color=mid, w=0.23):
    pdf.setStrokeColor(HexColor(color))
    pdf.setLineWidth(w)
    pdf.line(x, y, u, v)


def box(x, y, w, h, fill, stroke=None, r=1):
    pdf.setFillColor(HexColor(fill))
    pdf.setStrokeColor(HexColor(stroke or fill))
    pdf.setLineWidth(0.24)
    pdf.roundRect(x, y, w, h, r, stroke=1 if stroke else 0, fill=1)


def dot(x, y, r, color=orange):
    pdf.setFillColor(HexColor(color))
    pdf.circle(x, y, r, stroke=0, fill=1)


def page(n, heading, en):
    pdf.saveState()
    pdf.scale(mm, mm)
    bold(15, 194, "CEDAR  /  KEYS     •     GROVE42 ARC", 10)
    bold(281, 194, f"REV E     /     {en}     /     0{n}   OF   05", 9, dim, "right")
    line(15, 190, 282, 190, pine, 0.33)
    text(15, 177, heading, 21, pine)


def end(note):
    line(15, 19, 282, 19, mid, 0.23)
    text(15, 12.4, note, 9, dim)
    bold(281, 12.4, "BALLY65    /    CEDAR KEYS", 8, pine, "right")
    pdf.restoreState()
    pdf.showPage()


def poly(pts, fill, stroke=None, pen=0.17):
    p = pdf.beginPath()
    for i, q in enumerate(pts):
        (p.lineTo if i else p.moveTo)(*q)
    p.close()
    pdf.setFillColor(HexColor(fill))
    if stroke:
        pdf.setStrokeColor(HexColor(stroke))
        pdf.setLineWidth(pen)
    pdf.drawPath(p, fill=1, stroke=int(bool(stroke)))


def note(x, y, title, lines):
    text(x, y, title, 13, pine)
    for j, l in enumerate(lines):
        text(x, y - 7.3 - 5.5 * j, l, 10.2, dim)


keys = records(factory())
page(1, "每根手指，各有一條凹弧", "KEYWELL")
text(
    15,
    167,
    "中排最低，靠螢幕與靠手掌的兩排都向中間傾斜。單顆鍵帽的指腹接觸面，另做半徑 36 mm 的球面淺凹。",
    11.3,
)
image = ROOT / "docs/images/Grove42-Arc-well.png"
pdf.drawImage(str(image), 15, 68, width=137, height=92.09)
text(15, 62, "左半部設計示意。標示為預覽，實際列印的鍵帽無字。", 8.7, dim)
box(162, 146, 119, 14, pine, None, 2)
for x, s in zip((168, 195, 226, 256), ("指列", "半徑", "抬高量", "內傾角")):
    text(x, 151, s, 10, white)
for j, (title, ix) in enumerate([("小指", 1), ("無名指", 2), ("中指", 3), ("食指", 4), ("拇指", 36)]):
    p = keys[ix]
    yy = 132 - j * 13.5
    if j % 2 == 0:
        box(162, yy, 119, 13, light)
    text(168, yy + 4.5, title, 10)
    bold(195, yy + 4.5, f"{p['radius']:g} mm" if ix < 36 else "Fan", 10, ink)
    bold(
        226,
        yy + 4.5,
        f"{p['contact'][2] - keys[ix + 12 if ix < 36 else 37]['contact'][2]:.2f} mm",
        10,
        ink,
    )
    bold(256, yy + 4.5, f"{abs(p['pitch'] if ix < 36 else p['roll']):.1f}°", 10, orange)
text(163, 70, "抬高量以該列中間的指腹接觸點為基準。", 9, dim)
text(163, 63, "拇指沿扇形分布，另有共同的 4° 俯仰角。", 9, dim)
note(15, 49, "01　先試按", ["用相同的三顆開關和鍵帽試不同半徑。", "先確認手指能輕鬆碰到兩端。"])
note(
    107,
    49,
    "02　再調曲率",
    ["左右四指各選 52 到 90 mm，拇指 4° 到 12°。", "半徑越小，前後排的內傾角越大。"],
)
note(199, 49, "03　重建與製作", ["自訂值交給 arc_custom.py。", "套件內的定位架採表列預設尺寸。"])
end("尚未實體打樣。請依實際手型、鍵帽高度與桌面試配，這些角度沒有通用的最佳值。")


def ruler():
    line(15, 28.5, 115, 28.5, pine)
    for i in range(101):
        h = 2.7 if i % 10 == 0 else 1.5 if i % 5 == 0 else 0.8
        line(15 + i, 28.5, 15 + i, 28.5 - h, pine, 0.16)
        if i % 10 == 0:
            bold(15 + i, 22.4, i, 7, pine, "center")
    bold(121, 25, "mm", 8.4)


def strip(col, x, y):
    seq = sorted(
        [k for k in keys if k["col"] == col and k["row"] < 3], key=lambda k: k["row"], reverse=True
    )
    home = seq[1]["contact"]
    box(x - 38, y, 76, 3, pine, None, 0.5)
    for k in seq:
        u = x + k["seat"][1] - home[1]
        v = y + k["seat"][2] - 13.6
        theta = math.radians(k["pitch"])
        dx = 9.1 * math.cos(theta)
        dy = 9.1 * math.sin(theta)
        poly([(u - dx, y + 2.8), (u - dx, v - dy), (u + dx, v + dy), (u + dx, y + 2.8)], "#497867")
        pdf.saveState()
        pdf.translate(u, v)
        pdf.rotate(k["pitch"])
        poly([(-7.8, 0), (-7.8, 1), (-7, 1), (-5.1, 6.6), (5.1, 6.6), (7, 1), (7.8, 1), (7.8, 0)], dark)
        face = (
            [(-8.75, 5.7), (-7.85, 13.3)]
            + [(t, 12.8 + 36 - math.sqrt(36**2 - t * t)) for t in [(-7 + j * 0.25) for j in range(57)]]
            + [(7.85, 13.3), (8.75, 5.7)]
        )
        poly(face, "#F9C3A1" if k["row"] == 1 else "#F4EDDC", ink)
        bold(0, 8.15, k["code"], 9.5, ink, "center")
        pdf.restoreState()
        dot(x + k["contact"][1] - home[1], y + k["contact"][2] - 13.6, 0.65)


page(2, "四個三鍵試按架，先選弧度再做整把", "TEST STRIPS")
text(
    15,
    167,
    "A4 橫向 100% 列印。下方標尺應為 100 mm。指列中心與傾角按實際尺寸繪製，軸體和鍵帽外框為示意。",
    10.4,
)
for n, (code, title, col) in enumerate(
    [("P54", "小指", 1), ("R64", "無名指", 2), ("M74", "中指", 3), ("I66", "食指", 4)]
):
    y = 131 - 31.5 * n
    strip(col, 55, y)
    text(101, y + 19, title, 11.7, pine)
    bold(101, y + 12, "R" + str(int(keys[col]["radius"])) + " mm", 10.4, ink)
    bold(101, y + 5, f"{keys[col]['pitch']:.1f}°", 10, orange)
line(139, 27, 139, 160)
note(
    150,
    151,
    "拿同一根手指試四個半徑",
    [
        "先放在中央鍵。慢慢伸向螢幕，再彎回掌側。",
        "若需要挪動整隻手，換一種弧度或調整兩半位置。",
        "試片上左邊靠手掌，右邊靠螢幕。",
    ],
)
note(
    150,
    113,
    "確認軸心鬆緊",
    [
        "先印 arc_fit。識別孔 1、2、3 個的試柱分別是",
        "1.17、1.20、1.25 mm 十字臂寬。輕試、不要硬壓。",
        "選合適的 arc_cap 鍵帽，先印三顆確認回彈。",
    ],
)
note(
    150,
    74,
    "高度也要試",
    [
        "中排指腹接觸點離底殼底面 36.4 到 38.5 mm。",
        "未計腳墊及斜座。可選配 8 mm 掌托增高片。",
        "改變半徑不會改變鍵盤送出的鍵碼。",
    ],
)
text(150, 32, "另附左右拇指試按架，78 × 42 mm。兩端傾角預設 8°。", 9.5, orange)
ruler()
end("四個試按架各長 76 mm、寬 27 mm。列印時讓平底朝下。紙樣只供比較，按力與手感須試裝。")
page(3, "定位架高於 PCB，開關改以短線接回原焊點", "ASSEMBLY")
text(
    15,
    166,
    "保留左右 PCB、二極體、控制板、原底殼與線序。取下舊版平面定位板，改用 Rev E 立體定位架及 3 mm 絕緣隔柱。",
    10.3,
)
pdf.drawImage(str(ROOT / "docs/images/Grove42-Arc-column.png"), 15, 92, width=132, height=71.68)
text(15, 86, "三鍵試按架示意。左側 V，中央 F，右側 R。", 9, dim)
note(
    155,
    151,
    "01　斷電與分組",
    ["主控只安裝在右板，左右板各 21 鍵。舊軸若已焊死，", "需先解焊。不要扭折接腳，也不要彎折 PCB。"],
)
note(
    155,
    122,
    "02　安裝軸體",
    ["開關依各自的軸向扣入。開孔 14 mm，卡扣處厚 1.5 mm。", "先試裝小樣，確認回彈、夾持和焊腳空間。"],
)
note(
    155,
    93,
    "03　逐鍵連線",
    [
        "每鍵兩條絕緣短線，共 84 條。接到同編號 SW 的 1、2 腳。",
        "保留可開蓋檢修的餘量，不用銅箔或螺絲作回路。",
    ],
)
note(
    155,
    64,
    "04　合蓋與檢查",
    [
        "定位架下緣距 PCB 正面 3 mm，螺絲下方突出量至多 5 mm。",
        "先用萬用表核對，再以 bench.py 測試每顆鍵。",
    ],
)
box(15, 31, 131, 44, light, None, 2)
text(21, 66, "從底殼外底面算起", 11, pine)
for j, (n, z) in enumerate(
    [
        ("PCB 底面與正面", "9.0 / 10.6 mm"),
        ("立體定位架底部與平面上緣", "13.6 / 16.6 mm"),
        ("各軸座最低至最高的中心", "23.6 – 30.0 mm"),
    ]
):
    text(21, 57 - 8 * j, n, 9.3)
    bold(139, 57 - 8 * j, z, 9.6, ink, "right")
text(155, 32, "孔位與接線表見後兩頁。數位模型未含軟線和焊錫。", 9.6, orange)
end("框架與線材長度需試配。先斷電再插拔 J1，僅接被動矩陣訊號。使用配套的 Grove42 韌體。")
for i, side in enumerate("LR"):
    c = board(side)
    left = side == "L"
    page(4 + i, ("左" if left else "右") + "手接點圖　／　鍵帽側俯視", "LEFT" if left else "RIGHT")
    text(
        15,
        167,
        "此圖沿用平板 SW 位置標示焊點。紅色實心圓接 1 腳，綠色空心圓接 2 腳。兩頁比例 1:1，頂部均朝 USB 方向。",
        10.4,
    )
    X, Y = 20, 160
    for a1, b1 in zip(rounds(c), rounds(c)[1:] + rounds(c)[:1]):
        line(X + a1[2][0], Y - a1[2][1], X + b1[0][0], Y - b1[0][1], pine)
    for v, control, z in rounds(c):
        pdf.setStrokeColor(HexColor(pine))
        pdf.setLineWidth(0.22)
        p = pdf.beginPath()
        p.moveTo(X + v[0], Y - v[1])
        c1 = [control[j] * 4 / 3 - (v[j] + z[j]) / 6 for j in (0, 1)]
        p.curveTo(X + c1[0], Y - c1[1], X + c1[0], Y - c1[1], X + z[0], Y - z[1])
        pdf.drawPath(p)
    for x, y in c["mounts"]:
        pdf.setLineWidth(0.18)
        pdf.setStrokeColor(HexColor(dim))
        pdf.circle(X + x, Y - y, 1.7, stroke=1, fill=0)
    for g in (k for k in keys if k["side"] == side):
        k = next(p for p in c["ergokeys"] if p["index"] == g["sw"] - 1)
        xx, yy = X + k["x"], Y - k["y"]
        pdf.saveState()
        pdf.translate(xx, yy)
        pdf.rotate(-k["angle"])
        box(-8.4, -8.4, 16.8, 16.8, "#F1F5F2", mid, 1.1)
        bold(0, -4.15, "SW" + str(g["sw"]), 7.4, pine, "center")
        line(-0.65, 0, 0.65, 0, dim, 0.15)
        line(0, -0.65, 0, 0.65, dim, 0.15)
        pdf.restoreState()
        for wire in g["links"]:
            x, y, _ = wire["pad_xyz"]
            x += X
            y += Y - 124
            if wire["pin"] == 1:
                dot(x, y, 1.1)
            else:
                pdf.setStrokeColor(HexColor(pine))
                pdf.setLineWidth(0.34)
                pdf.circle(x, y, 1.03, stroke=1, fill=0)
    box(X + c["link_x"] - 1.5, Y - 30, 3, 25, light, pine, 0.6)
    bold(X + c["link_x"], Y - 34, "J1", 7, ink, "center")
    if not left:
        box(X + 19.11, Y - 33.65, 17.78, 33.02, light, pine, 1)
        bold(X + 28, Y - 15, "USB-C", 7, pine, "center")
        bold(X + 28, Y - 20, "KB2040", 6.3, dim, "center")
    note(
        189,
        150,
        "同號焊點配對",
        [
            "例如 SW" + ("17" if left else "20") + " 的兩條線只接同號開關。",
            "1 腳接 C 欄線。",
            "2 腳透過該鍵的二極體接 R 列線。",
        ],
    )
    note(
        189,
        111,
        "辨認方向",
        [
            "印刷電路板翻面後，左右位置會交換。",
            "以 SW 編號及焊盤號確認，不要直接",
            "按圖片左右接線。拇指區另有旋轉。",
        ],
    )
    note(
        189,
        72,
        "接好一排就先量測",
        [
            "按下時應導通到原本同號的兩個焊點。",
            "線徑、彎折和焊點大小需看實物。",
            "勿將同一排的 2 腳全部短接。",
        ],
    )
    text(189, 31, "完整接線欄位見 wire-map.csv。", 10, orange)
    ruler()
    end("A4 橫向 100% 列印，標尺應長 100 mm。這是接線參考圖，請勿拿來切割定位板。")
pdf.save()
doc = PdfReader(out)
assert len(doc.pages) == 5
for q in doc.pages:
    assert abs(q.mediabox.width / mm - 297) < 0.002 and abs(q.mediabox.height / mm - 210) < 0.002
for page in doc.pages[-2:]:
    assert page.extract_text().count("SW") >= 21
print(out.name, "5 pages, A4")

make_layout(out.parent, arc=True)
