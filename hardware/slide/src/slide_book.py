"""A4 assembly notes for the locking base. Uses the same coordinate system as CAD."""

import slide_design as g
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
import snap_book as b
from snap_book import text, bold, box, draw, dot, block, qr, SKY, NAV, DIM, W, COLD, HEAT, LIGHT
from reportlab.lib.units import mm
from math import radians, cos, sin

URL = "https://bally65.github.io/cedar-keyboards/slide.html"
b.b.site = URL
dest = g.ROOT / "docs/downloads/Grove42-Slide-guide.pdf"
b.start(dest, A4, "Grove42 Slide｜距離、角度與掌托鎖定")
p = b.b.pdf


def render(name, x, y, w):
    file = g.ROOT / "docs/images" / ("Grove42-Slide-" + name + ".png")
    a, c = ImageReader(file).getSize()
    p.drawImage(str(file), x, y, width=w, height=w * c / a)


def heading(i, h, sub):
    p.saveState()
    p.scale(mm, mm)
    bold(14, 195, "CEDAR KEYS    /    GROVE42 SLIDE", 10, NAV)
    bold(283, 195, f"REV G     /     SETUP     /     0{i}   OF   04", 9, DIM, "right")
    draw(14, 191, 283, 191, NAV, 0.31)
    text(14, 177, h, 21, NAV)
    text(14, 167, sub, 10.6, DIM, limit=267)


def end(note):
    draw(14, 19, 283, 19, COLD, 0.4)
    text(14, 12, note, 9.0, DIM, limit=220)
    bold(283, 12, "GROVE42    /    SLIDE", 8.6, NAV, "right")
    p.linkURL(URL, (230, 7, 283, 18), relative=1)
    p.restoreState()
    p.showPage()


heading(
    1,
    "先試擺，再固定兩手的位置",
    "這套底座搭配 Grove42 Snap 使用。桌面預留 620 × 300 mm 和走線空間。先坐到平常打字的位置，放鬆肩膀和雙手。",
)
render("assembly", 14, 51, 173)
qr(12, 23)
text(39, 37, "掃描開啟 3D 試擺與個人調整卡", 11, NAV)
bold(39, 29, "bally65.github.io/cedar-keyboards/slide.html", 9, DIM)
block(
    194,
    151,
    "01　食指先找 F 與 J",
    ["從平放開始。雙手自然落下後，", "移動左右兩半到合適位置。", "先留足間距，後續再慢慢收窄。"],
    88,
)
block(
    194,
    116,
    "02　轉動整側鍵區",
    ["使前臂和手背方向自然銜接。", "需要內側抬高時，分別挑選托架。", "兩手不必相同。"],
    88,
)
block(
    194,
    81,
    "03　最後調掌托",
    [
        "讓掌心落在凹槽，不壓著手腕。",
        "碰得到拇指鍵後再鎖，確認不滑動。",
        "若有壓迫感，先卸力重新調整。",
    ],
    88,
)
box(193, 24, 90, 25, LIGHT, None, 2)
text(197, 39, "本設計尚未打樣。先測試鎖固與穩定性，", 9.1, HEAT, limit=84)
text(197, 31, "再接上兩條 USB-C 資料線。", 9.1, HEAT)
end("調整不改動軟板或單手開關節距。不要把橋接區當成活動鉸鏈。拆裝前先拔除兩條資料線。")

heading(
    2,
    "兩個鎖點控制滑動與外轉",
    "拿起鍵盤，露出托架上的圓孔與弧槽。左圖是左手托架，右手配置對稱。底板直槽在下方，兩支 M5 都要穿過直槽。",
)
render("shoe", 14, 49, 145)
text(15, 41, "左邊螺絲在弧槽，右邊螺絲在轉軸。兩支接在同一根底部壓條。", 9.5, DIM)
text(15, 30, "圖中刻度供說明。實際底板依 DXF 切割，另貼尺帶或量測定位。", 9.5, DIM)
block(
    168,
    151,
    "A　底板直槽決定兩手距離",
    [
        "轉軸距中線每側 94 至 188 mm，角度會限制最小值。",
        "外側螺絲從轉軸向外再量 48 mm。",
        "先用尺確認位置，兩顆螺絲先別鎖緊。",
    ],
    114,
)
block(
    168,
    117,
    "B　弧槽讓托架繞著轉軸轉動",
    [
        "外轉角為 −4° 至 +20°。正值使兩側後端相互靠近。",
        "用量角器核對托架後緣。兩手可分開調整。",
        "兩顆螺絲交替鎖緊，再試推托架是否滑動。",
    ],
    114,
)
block(
    168,
    83,
    "C　側傾角靠不同托架支撐",
    [
        "選用 0°、5°、10°、15° 或 20°。",
        "更換時拆下這側的兩支 M5，保留墊圈及底下壓條。",
        "放回後重新確認鎖點。鍵盤本體可從托架上提起。",
    ],
    114,
)
box(168, 24, 115, 25, COLD, None, 2)
bold(172, 40, "M5 x 12     /     48 mm     /     2 PER SIDE", 9.9, NAV)
text(172, 31, "底板厚 3，托架橫梁 3.6，墊圈 1.0，名義咬合 4.4 mm。", 9, DIM)
end(
    "壓條採金屬件，Ø4.2 導孔需攻 M5 × 0.8 通牙。底部四條止滑條承重後應仍有淨空。托架用止口定位，不可倒提。"
)

heading(
    3,
    "掌托可以前後滑，橫向換三個孔位",
    "用手托住掌托再翻過來。鬆開底面兩顆 M3 可以前後滑。橫向要先取下兩顆，兩支腳選相同方向的孔。",
)
render("grip", 14, 59, 141)
text(15, 51, "掌托底下有兩支腳。上面是完整的凹面，沒有外露的螺絲。", 9.6, DIM)
box(14, 24, 141, 19, LIGHT, None, 2)
text(18, 31, "到位後交替鎖緊。不可逆著螺紋硬鎖，也不要讓手指伸進長槽。", 9.3, HEAT)
block(
    164,
    151,
    "01　前後移動　0 至 22 mm",
    ["從長槽最靠近按鍵的一端量到螺絲中心。", "兩顆螺絲一起往自己移動，量相同的行程。"],
    118,
)
block(
    164,
    122,
    "02　橫移時選反方向的孔",
    ["以下為左手從上方透視支腳。右手鏡射。", "往內移時選外側孔，往外移時選內側孔。"],
    118,
)
for j, txt in enumerate(["內移 6", "置中", "外移 6"]):
    y = 86 - j * 18
    text(165, y - 1, txt, 9.9, NAV)
    for x in [206, 249]:
        box(x - 15, y - 6, 30, 12, COLD, None, 2)
        for col in range(3):
            dot(x - 9 + 9 * col, y, 2.1, HEAT if j == col else W, HEAT if j == col else SKY)
text(191, 98, "外", 8.4, DIM)
text(261, 98, "內", 8.4, DIM)
text(164, 31, "橘色孔位鎖螺絲，兩支腳須一致。孔距 6 mm。", 9.5, HEAT)
end(
    "Ø2.50 導孔攻 M3 × 0.5 盲牙，至少 5.5 mm 全牙。M3 × 12 加 0.6 mm 墊圈，名義咬合 5.1 mm。避免低填充率試件直接受力。"
)

heading(
    4,
    "裝配對位尺　／　僅此頁工具為原尺寸",
    "A4 橫向列印，關閉符合頁面。先量下方標尺，再用這頁確認螺絲間距、長槽和角度。孔徑應以實物量測，不能照紙張鑽孔。",
)
for x, y, d in [(40, 132, 48), (40, 88, 44)]:
    for z in [x, x + d]:
        dot(z, y, 2.8 if y == 132 else 1.75, W, NAV)
        draw(z - 4, y, z + 4, y, SKY, 0.14)
        draw(z, y - 4, z, y + 4, SKY, 0.14)
    draw(x, y - 7, x + d, y - 7, NAV)
    draw(x, y - 8, x, y - 6, NAV)
    draw(x + d, y - 8, x + d, y - 6, NAV)
    bold(x + d / 2, y - 12, str(d) + " mm", 9.3, NAV, "mid")
text(20, 146, "底下壓條的兩個 M5 中心", 11, NAV)
text(20, 101, "掌托兩支腳的 M3 中心", 11, NAV)
text(20, 60, "掌托前後有效行程", 10, NAV)
draw(36, 51, 58, 51, NAV, 0.4)
for n in range(23):
    draw(36 + n, 51, 36 + n, 51 - (3.5 if n in [0, 22] or n % 5 == 0 else 1.4), SKY, 0.15)
bold(36, 43, "0", 8.5, NAV, "mid")
bold(58, 43, "22", 8.5, NAV, "mid")
text(132, 146, "外轉角　／　直線為底板橫向基準", 11, NAV)
for i in range(-4, 21):
    a = radians(i)
    start = 0 if i % 5 == 0 else 107
    z = 114
    draw(
        143 + start * cos(a),
        91 + start * sin(a),
        143 + z * cos(a),
        91 + z * sin(a),
        NAV if i % 5 == 0 else SKY,
        0.24 if i % 5 == 0 else 0.14,
    )
    if i % 5 == 0 or i == -4:
        bold(144 + 121 * cos(a), 90 + 121 * sin(a), str(i) + "°", 8.8, NAV)
dot(143, 91, 0.9, HEAT)
text(132, 65, "讓底板後緣平行 0° 線，托架後緣平行目標角度的線。", 9.8, DIM)
text(132, 56, "另一側把紙翻面透光使用。以卡片上的數值為準。", 9.8, DIM)
draw(20, 32, 120, 32, NAV, 0.28)
for i in range(101):
    draw(20 + i, 32, 20 + i, 32 - (3.6 if i % 10 == 0 else 2.2 if i % 5 == 0 else 1), NAV, 0.16)
bold(20, 24, "0", 8.8, NAV)
bold(120, 24, "100 mm", 8.8, NAV, "right")
bold(277, 27, "A4     /     100%", 10, HEAT, "right")
end("底板鎖點為兩支 M5。掌托鎖點為兩支 M3。不要混用兩組孔距。")
p.save()
