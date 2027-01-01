"""A4 build, optical alignment and electrical brief. Dimensional reference on page 3."""

from pathlib import Path
import sys, math
import glide_shape as g
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from pypdf import PdfReader
import snap_book as q
import flex_book as b
from flex_book import text, bold, draw, box, dot, qr
from snap_book import SKY, NAV, INK, DIM, COLD, W, GOLD, HEAT, LINE, LIGHT

site = "https://bally65.github.io/cedar-keyboards/glide.html"
b.site = site
dest = g.ROOT / "docs/downloads/Grove42-Glide-guide.pdf"
q.start(dest, A4, "Grove42 Glide 隱藏滑動觸控與裝配圖")
p = b.pdf


def start(n, title, subtitle):
    p.saveState()
    p.scale(mm, mm)
    bold(15, 194, "CEDAR KEYS     /     GROVE42 GLIDE", 10, NAV)
    bold(282, 194, "REV I      /      0" + str(n) + "   OF   04", 9, DIM, "right")
    draw(15, 190, 282, 190, NAV, 0.33)
    text(15, 176, title, 21, NAV)
    text(15, 166, subtitle, 10.6, DIM, limit=265)


def end():
    draw(15, 19, 282, 19, LINE)
    text(
        15, 11.7, "工程原型，尚未實體打樣。尺寸單位為 mm。更多檔案與互動示範請開啟右側連結。", 8.9, DIM
    )
    bold(282, 11.7, "bally65.github.io/cedar-keyboards/glide.html", 8.6, SKY, "right")
    p.linkURL(site, (203, 7, 282, 17), relative=1)
    p.restoreState()
    p.showPage()


def photo(key, x, y, w):
    file = g.ROOT / "docs/images" / ("Grove42-Glide-" + key + ".png")
    im = ImageReader(file)
    a, c = im.getSize()
    p.drawImage(str(file), x, y, width=w, height=w * c / a)


def block(n, x, y, title, lines, maxwidth=104):
    bold(x, y, "0" + str(n), 10.5, SKY)
    text(x + 9, y, title, 12.4, NAV, limit=maxwidth - 9)
    for i, row in enumerate(lines):
        text(x, y - 8 - i * 6.0, row, 10, DIM, limit=maxwidth)


def arrow(x, x2, y, col):
    draw(x, y, x2, y, col, 0.58)
    for dx, s in [(x, 1), (x2, -1)]:
        draw(dx, y, dx + 2.8 * s, y + 1.65, col, 0.55)
        draw(dx, y, dx + 2.8 * s, y - 1.65, col, 0.55)


start(1, "在螢幕下緣滑動", "從護蓋下方約一指寬處開始，沿著鍵盤左右方向滑。外側沒有按鈕或刻印。")
photo("ink", 15, 44, 145)
text(15, 33, "墨黑面板外觀渲染。感應區藏在顯示內容下方，實際出光效果待測。", 9.2, DIM, limit=145)
block(1, 170, 147, "音量", ["向右滑增加音量，向左滑降低。", "電腦接收相對指令，畫面只提示方向。"])
block(
    2,
    170,
    116,
    "螢幕亮度",
    ["原地停留約 0.65 秒，等 LIGHT 出現再滑。", "共 16 段，只改這一手。放開即結束。"],
)
block(
    3, 170, 85, "喚醒與靜音", ["輕點一次喚醒。原地快速點兩下切換靜音。", "同側按鍵按住時暫停滑動操作。"]
)
qr(169, 28)
text(197, 44, "掃描試滑", 12, NAV)
text(197, 36, "預覽不會變更系統音量。", 9.4, DIM)
end()

start(
    2,
    "選一對斜座，保留原本的板子",
    "左右手可各自選 12°、18° 或 24°，預設為 18°。每手使用一件斜座。換角度要拆換斜座並重新檢查走線。",
)
photo("side", 15, 59, 131)
text(15, 49, "24° 側面示意。亮度提示只在操作時顯示。", 9.8, DIM)
for i, a in enumerate(g.ANGLES):
    x = 160 + i * 41
    y = 114
    w = 34
    ratio = w / (g.FRONT - g.at(0, 0, a)[0])
    l = y + g.LIP * ratio
    r = y + g.at(0, 0, a)[1] * ratio
    b.plot([(x, y), (x + w, y), (x + w, r), (x, l)], NAV, COLD, 0.32)
    draw(x + 1, l + 0.6, x + w - 1, r + 0.6, SKY, 0.93)
    bold(x + w / 2, y - 7, str(a) + " deg", 10.2, NAV, "mid")
    text(x + w / 2, y - 13, {12: "高 19.89", 18: "高 24.88", 24: "高 29.65"}[a], 8.8, DIM, align="mid")
text(160, 150, "左側朝使用者，右側朝 USB-C", 11, NAV)
text(160, 91, "高度自安裝基準面起算，未加整手傾斜。", 9.4, DIM)
block(
    1,
    160,
    77,
    "Reach 活動指列版",
    ["保留 14 條三鍵軟板、兩張主板及控制器。", "沿用底部四孔，保留原有螺絲及絕緣墊。"],
    119,
)
block(
    2,
    160,
    48,
    "標準 Snap 版",
    ["使用加裝包內有讓線槽的兩片上架。", "自訂弧度或外殼需另外確認空間。"],
    119,
)
text(15, 31, "維修前拔除兩條 USB-C。面板、觸控線與顯示器由組裝者預先接妥。", 9.6, HEAT, limit=138)
end()


def contour(x, y, w, h, r):
    p.setLineWidth(0.16)
    p.setStrokeColor(HexColor(NAV))
    p.roundRect(x, y, w, h, r, stroke=1, fill=0)


def diagram(x, y, k, technical):
    w = 37.32 * k
    h = 46.8 * k
    color = "#142F3E"
    if technical:
        contour(x, y, w, h, 3.28 * k)
    else:
        box(x, y, w, h, color, None, 3.28 * k)
    cy = y + h - 15.749 * k
    py = y + h - 41.1 * k
    if technical:
        contour(x + w / 2 - 11.92 * k, cy - 6.45 * k, 23.84 * k, 12.90 * k, 0.76 * k)
    else:
        box(x + w / 2 - 11.92 * k, cy - 6.45 * k, 23.84 * k, 12.90 * k, "#081B24", None, 0.76 * k)
        bold(x + w / 2, cy - 0.8, "OLED    128 x 64", 11.5, W, "mid")
    for i in range(6):
        cx = x + w / 2 + (i - 2.5) * 5 * k
        if technical:
            contour(cx - 2.24 * k, py - 3.85 * k, 4.48 * k, 7.70 * k, 0.55 * k)
        else:
            box(cx - 2.24 * k, py - 3.85 * k, 4.48 * k, 7.70 * k, GOLD, None, 0.55 * k)
            bold(cx, py - 0.8, "E" + str(i + 1), 9, NAV, "mid")
    if not technical:
        text(x + w / 2, py + 7 * k, "僅此區域可滑動", 10.3, W, align="mid")
        arrow(x + w / 2 - 10 * k, x + w / 2 + 10 * k, py + 5.5 * k, GOLD)


start(
    3,
    "護蓋、透光窗與六片電極",
    "全部視圖均從正面看。背面施工須換算方向，裝好後由使用者左至右依序是 E1 到 E6。下圖橘色只表示內部銅箔。",
)
diagram(19, 38, 2.40, False)
bold(63.8, 30, "2.4x", 9.3, DIM, "mid")
diagram(133, 90, 1, True)
bold(151.66, 84, "1 : 1", 9.2, DIM, "mid")
text(151.66, 145, "原尺寸紙樣", 11.2, NAV, align="mid")
block(
    1,
    184,
    146,
    "一體式鏡片",
    [
        "37.32 × 46.80，四角 R3.28，厚 1.00。",
        "選絕緣硬化 PMMA，背面使用非導電油墨。",
        "油墨留窗 23.84 × 12.90，中心距後緣 15.749。",
    ],
    98,
)
block(
    2,
    184,
    109,
    "感應帶",
    [
        "每片 4.48 × 7.70，中心距 5.00，縫隙 0.52。",
        "六片合寬 29.48，中心距後緣 41.10。",
        "背膠須滿貼，清除氣泡，防止膠料橋接。",
    ],
    98,
)
block(
    3,
    124,
    65,
    "100% 列印，關閉縮放",
    ["量測下方 100 mm 標尺。紙樣只用於試放，切割和印刷請另用原始向量圖。"],
    154,
)
draw(126, 36, 226, 36, NAV, 0.3)
for i in range(11):
    draw(126 + i * 10, 35, 126 + i * 10, 40 if i in (0, 5, 10) else 38, NAV, 0.25)
bold(126, 29, "0", 9, DIM, "mid")
bold(176, 29, "50", 9, DIM, "mid")
bold(226, 29, "100 mm", 9, DIM, "mid")
end()

start(
    4,
    "先測一面，再封裝",
    "每片電極各接一支空閒 GPIO，並由該訊號經獨立的 1 MΩ 電阻接到同側 GND。不可將六路訊號直接並聯。",
)
names = ["適用板型", "E1", "E2", "E3", "E4", "E5", "E6"]
xs = [16, 112, 142, 172, 202, 232, 262]
box(15, 144, 267, 12, NAV, None, 1.2)
for i, v in enumerate(names):
    text(xs[i] + 2, 148, v, 10, W)
for j, row in enumerate(
    [
        ["Reach 左／右、Snap 左", "D0", "D1", "D9", "A0", "A1", "A2"],
        ["Snap 右", "D0", "D1", "D2", "D3", "D4", "D5"],
    ]
):
    top = 132 - 12 * j
    if not j:
        box(15, top, 267, 12, COLD, None, 0)
    for k, v in enumerate(row):
        text(xs[k] + 2, top + 4, v, 10, NAV)
draw(15, 118, 282, 118, LINE)
block(
    1,
    15,
    105,
    "顯示與觸控分開接",
    [
        "每側一條預製 QT 引線，另一端由工廠焊到顯示器 JP2。",
        "QT 1、2、3、4 對應 JP2 8、7、1、2。",
        "訊號依序為 GND、3V3、SDA、SCL，逐點測通斷。",
        "必須核對 326 QT 實物的版本、方向和腳號。",
    ],
    127,
)
block(
    2,
    153,
    105,
    "韌體與開機",
    [
        "安裝對應版本的左、右手軟體，各 11 個檔案。",
        "每手各接電腦或資料集線器，不可兩半互接。",
        "插電時手指離開護蓋，等候基準取樣。",
        "測 42 鍵、Fn、音量、靜音、亮度及拔插復原。",
    ],
    126,
)
block(
    3,
    15,
    62,
    "封裝前的首件檢查",
    [
        "先乾裝並量測電阻、線材絕緣、感應雜訊與誤觸。",
        "檢查傾斜可視角、遮光效果與鏡片受力變形。",
        "實際線長和焊點位置依實物固定，另加應力釋放。",
    ],
    127,
)
block(
    4,
    153,
    62,
    "失效時",
    [
        "無反應先拔線。請組裝者檢查下拉電阻與焊點。",
        "感應板故障應能保留一般打字。",
        "手濕、戴手套或變更面板材料時需重新驗證。",
    ],
    126,
)
end()
p.save()
assert len(PdfReader(dest).pages) == 4
print(dest.name, dest.stat().st_size)
