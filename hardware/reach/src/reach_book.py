"""Illustrated A4 fitting guide. The two board sheets are generated at true scale."""

import reach_board as r
import reach_fit as f
import reach_screen as screen
import math, sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
import snap_book as b
from snap_book import text, bold, box, draw, dot, block, qr, SKY, NAV, DIM, W, COLD, HEAT, LIGHT, GOLD
from pypdf import PdfReader
from oled import image

url = "https://bally65.github.io/cedar-keyboards/reach.html"
b.b.site = url
dest = r.ROOT / "docs/downloads/Grove42-Reach-guide.pdf"
b.start(dest, A4, "Grove42 Reach｜雙螢幕、活動指列與鎖定方法")
p = b.b.pdf


def pic(key, x, y, w):
    file = r.ROOT / "docs/images" / ("Grove42-Reach-" + key + ".png")
    a, d = ImageReader(file).getSize()
    p.drawImage(str(file), x, y, width=w, height=w * d / a)


def header(i, title, sub):
    p.saveState()
    p.scale(mm, mm)
    bold(14, 195, "CEDAR KEYS     /     GROVE42 REACH", 10, NAV)
    bold(283, 195, f"REV H      /      SETUP      /      0{i}  OF  07", 9, DIM, "right")
    draw(14, 191, 283, 191, NAV, 0.30)
    text(14, 177, title, 20.8, NAV)
    text(14, 167, sub, 10.5, DIM, limit=268)


def close(note):
    draw(14, 19, 283, 19, COLD, 0.46)
    text(14, 12, note, 8.9, DIM, limit=213)
    bold(283, 12, "GROVE42    /    REACH", 8.5, NAV, "right")
    p.linkURL(url, (235, 7, 283, 18), relative=1)
    p.restoreState()
    p.showPage()


def pixels(x, y, h, layer, pressed):
    unit = 0.36
    box(x - 2, y - 2, 128 * unit + 4, 64 * unit + 4, NAV, None, 1.8)
    frame = image(h, layer, pressed)
    for j, v in enumerate(frame):
        for bit in range(8):
            if v & (1 << bit):
                box(
                    x + (j % 128) * unit,
                    y + (63 - 8 * (j // 128) - bit) * unit,
                    0.345,
                    0.345,
                    W,
                    None,
                    0.02,
                )


def ruler(px, y):
    draw(px, y, px + 100, y, NAV)
    for i in range(101):
        draw(px + i, y, px + i, y - (3.1 if i % 10 == 0 else 1.85 if i % 5 == 0 else 0.85), NAV, 0.17)
        if i % 10 == 0:
            bold(px + i, y - 7.2, i, 7.5, NAV, "mid")
    bold(px + 105, y - 4.9, "mm", 8.2, NAV)


def picture(pad, x, y, scale=1):
    if "drill" in pad:
        c = NAV if pad["pin"] else DIM
        if pad["pin"]:
            if pad["shape"] == "rect":
                z = pad["od"] * scale
                box(x - z / 2, y - z / 2, z, z, HEAT, None, 0.02)
            else:
                dot(x, y, scale * pad["od"] / 2, c)
        dot(x, y, scale * pad["drill"] / 2, W, None if pad["pin"] else c)
    else:
        w, h = pad["w"] * scale, pad["h"] * scale
        box(x - w / 2, y - h / 2, w, h, HEAT if pad["pin"] == "1" else SKY, None, 0.04)


def plot(tag, x0, y0, scale):
    data = r.board(tag)

    def xy(a, c):
        return x0 + a * scale, y0 - c * scale

    def region(poly, stroke, fill):
        b.b.plot([xy(*v) for v in poly.exterior.coords], stroke, fill, 0.21)

    region(r.perimeter(tag), NAV, "#F4F5ED")
    if tag == r.STRIP:
        for patch in r.islands():
            region(patch, SKY, "#DDEFEA")
        for bend in r.model(tag)["bridges"]:
            region(bend, GOLD, "#FFE7C3")
    for part in data["parts"]:
        for pad in part["pads"]:
            picture(pad, *xy(pad["x"], pad["y"]), scale)
        if part["kind"] == "Link":
            x, y = xy(*part["center"])
            if tag != r.STRIP:
                bold(x, y + (4.38 if part["ref"] != "J7" else -4.45), part["ref"], 6.9, NAV, "mid")
            else:
                bold(x + 6.70 * scale + 1.9, y - .8, "J1", 7.2, NAV, "mid")
        if part["kind"] == "Module":
            x, y = xy(*part["center"])
            bold(x, y + 10, "USB-C", 6.7, SKY, "mid")
            bold(x, y - 3.8, "KB2040", 7.7, NAV, "mid")
        if part["kind"] == "D35" and scale > 1:
            x, y = xy(*part["center"])
            bold(x + 6.65, y - 0.85, "K", 6.8, HEAT, "mid")


header(
    1,
    "先選要做的版本",
    "想讓每根手指都能獨立移動，要用 Reach 結構。已經有 Snap，只想將原來的護蓋換成螢幕，請用舊版加裝包。",
)
pic("assembly", 14, 50, 179)
qr(12, 22)
text(40, 36, "先拖動指列，再儲存自己的鎖點表", 11.2, NAV)
bold(40, 28, "bally65.github.io/cedar-keyboards/reach.html", 8.8, DIM)
block(
    200,
    151,
    "Reach　整機版",
    [
        "每手七組三鍵軟板。",
        "每組獨立調位置和角度。",
        "左右手各有一個 USB-C 主控。",
        "每側矩陣為 3 列 × 7 欄。",
    ],
    80,
    10.0,
)
block(
    200,
    108,
    "Snap　螢幕加裝版",
    [
        "沿用標準版原有軟板。",
        "更換上架和主控護蓋。",
        "每側沿用 4 列 × 6 欄。",
        "這個版本的指列仍固定。",
    ],
    80,
    10.0,
)
box(198, 24, 85, 42, LIGHT, None, 2)
text(202, 56, "兩個版本的韌體不可混用。", 10.3, HEAT)
text(202, 47, "預組版由製作者先焊好、裝好，", 9.7, HEAT)
text(202, 39, "驗收後才交付。組裝、調整或", 9.7, HEAT)
text(202, 31, "換軸前先拔掉兩條 USB 線。", 9.7, HEAT)
close("工程原型，尚未實物驗證。外殼與螢幕圖為渲染，標字是鍵位示意。預組交付後才有免焊換軸的使用方式。")
header(
    2,
    "先調指距，再調每根手指的落點",
    "先從六列等距開始。窄、標準、寬分別是 19.6、22、24.4 mm。移其中一列後，左右兩邊的間距都會跟著變。",
)
pic("keys", 14, 41, 154)
text(15, 32, "左手由內到外依序為 J1 至 J6，橫向拇指為 J7。", 9.6, DIM)
block(
    177,
    151,
    "01　先用網頁選一列",
    [
        "點按或拖曳鍵帽，整列會一起動。",
        "前後正值往螢幕，橫移正值往小指。",
        "可開啟同步，將本手的整套設定複製到另一側。",
    ],
    106,
)
block(
    177,
    116,
    "02　鬆開該組底面兩支 M3",
    [
        "先托住模組，略鬆螺絲再移動，不要全部拆掉。",
        "一般列左右各 6 mm，前後各 5 mm。",
        "拇指左右各 5 mm，前後各 4 mm。",
    ],
    106,
)
block(
    177,
    81,
    "03　對齊後交替鎖緊",
    [
        "底板的長槽控制一個方向，模組底下的長槽",
        "控制另一方向。兩顆螺絲向同一方向移等距。",
        "避免單邊鎖緊導致整列偏轉。",
    ],
    106,
)
box(176, 24, 107, 27, COLD, None, 2)
text(180, 41, "J1 到 J6 的基準 U 為 55、77、99、121、143、165。", 9.4, NAV)
text(180, 32, "J7 的基準 U 為 63，Y 為 −69。單位為 mm。", 9.4, NAV)
close(
    "U 從主板靠鍵盤中線的直邊量起，Y 從主板後緣往自己 60 mm 處為零。用位置表複核，不憑外殼圓角猜位置。"
)
header(
    3,
    "分開調兩端，中央鍵維持水平",
    "位置用底面的 M3。弧度用兩端各兩支橫向 M2。空間不足時先讓開相鄰模組，必要時握住五芯插殼卸下這一列。",
)
pic("cassette", 14, 54, 144)
text(15, 46, "圖中左邊為近端 B，右邊為遠端 A。兩端各有兩個金色鎖點。", 9.2, DIM)
text(15, 36, "拇指模組橫放後，A 是左鍵、B 是右鍵。", 9.3, DIM)
block(
    166,
    150,
    "01　先托住軸座與端座",
    [
        "用合適工具控制兩側螺絲和螺帽。略鬆同一端的兩支，",
        "讓座體沿導槽移動。不可拿鍵帽當槓桿，也不要扭軟板。",
    ],
    116,
    9.9,
)
block(
    166,
    120,
    "02　調整角度後交替鎖緊",
    [
        "以中央定位架的平面為基準，用角度規量端座。",
        "每端 6° 至 18°。移動後確認沒有夾住線或壓扁彎曲區。",
    ],
    116,
    9.9,
)
block(
    166,
    90,
    "03　試完全行程",
    ["兩端分別試到底，查看卡扣、相鄰鍵帽與螺絲。", "角度和前後投影距離連動，無法獨立指定兩者。"],
    116,
    9.9,
)
for z, deg in enumerate([6, 10, 14, 18]):
    x = 166 + z * 29.4
    d = f.moved(deg, 1, 0, f.TIP)[0]
    box(x, 26, 27.3, 35, COLD, None, 1.6)
    draw(x + 5, 50, x + 21, 50, NAV, 0.32)
    draw(
        x + 5,
        50,
        x + 5 + 16 * math.cos(math.radians(deg)),
        50 + 16 * math.sin(math.radians(deg)),
        HEAT,
        0.58,
    )
    bold(x + 13.5, 41, str(deg) + "°", 10.5, NAV, "mid")
    bold(x + 13.5, 32, f"{d:.2f} mm", 8.8, DIM, "mid")
close("只供偶爾設定並鎖住。軟板不負責回彈。鬆動、接頭被拉緊、起皺或出現異常阻力時，先停用再檢查。")
header(
    4,
    "螢幕裝回原來的主控位置",
    "每手一片 0.96 吋 128 × 64 OLED。使用 KB2040 上的四芯 STEMMA QT 接口，兩條外部 USB-C 線照舊從後面走。",
)
pic("oled", 14, 43, 145)
text(15, 32, "外框高度 15 mm，開窗 23.74 × 12.86 mm。保護片與上框齊平。", 9.4, DIM)
block(
    166,
    152,
    "01　核對元件和版本",
    [
        "選帶自動復位的 Adafruit 326 QT 版本。",
        "板外框含耳 29.21 × 31.75 mm。先試接與測顯示方向。",
        "4 芯 QT 接螢幕，5 芯 SH 接按鍵。請分辨兩者。",
    ],
    116,
    10,
)
block(
    166,
    117,
    "02　接好線、放上模組",
    [
        "按承座讓線槽收好線，選靠內側的模組插口。",
        "確認 USB-C 插頭進出順暢，線束沒有被擠壓。",
        "用四個絕緣墊支承固定耳，勿壓玻璃或面板排線。",
    ],
    116,
    10,
)
block(
    166,
    82,
    "03　看懂顯示內容",
    [
        "L 和 R 表示手別，橫條代表目前鍵層。實心格是按住的鍵。",
        "靜置 12 秒降亮度，75 秒熄屏，按鍵時喚醒。",
    ],
    116,
    9.7,
)
pixels(169, 30, "L", 0, [17])
pixels(230, 30, "R", 2, [20, 40])
close(
    "舊 Snap 加裝只用專用的兩片讓線上架與新螢幕組。手型 JSON 不寫進鍵盤，顯示內容不代表量到機械角度。"
)
header(
    5,
    "三鍵軟板　／　同一份圖製作 14 片",
    "從開關面看，背面軸座與接頭投影到正面。左圖約放大兩倍，中央為實際大小。藍綠是補強區，橘色是可彎曲區。",
)
plot(r.STRIP, 24, 159, 1.92)
plot(r.STRIP, 101, 150, 1)
bold(78, 145, "SW1", 8, NAV, "mid")
bold(78, 95, "SW2", 8, NAV, "mid")
bold(78, 46, "SW3", 8, NAV, "mid")
bold(109, 73, "1 : 1", 9.5, HEAT, "mid")
text(88, 58, "請用 A4 紙橫印。", 9.2, NAV)
text(88, 50, "確認下方 100 mm。", 9.2, NAV)
block(
    148,
    151,
    "A　材料與成形",
    [
        "軟板厚 0.12 mm，每鍵加含膠 1.48 mm 補強。",
        "開關區總厚目標 1.60 mm。每段中心彎區長 7.20 mm。",
        "全程保持平滑過渡，禁止壓出摺痕或反覆撓曲。",
    ],
    133,
    10.2,
)
block(
    148,
    114,
    "B　背面零件",
    [
        "每片三個 CPG151101S11、三個 SOD123 和一個五芯接頭。",
        "二極體色環朝 K。紅色方塊是焊盤 1。",
        "固定接頭時確認實際配對端，不能只看電線顏色。",
    ],
    133,
    10.2,
)
block(
    148,
    76,
    "C　先做試片",
    [
        "先驗證彎曲、插拔力、承力墊、膠接與軸座配合。",
        "每片有三組開關孔，孔與補強片須同軸。",
        "軸座彈片與焊片不可被支墊壓住。",
    ],
    133,
    10.2,
)
ruler(151, 32)
close(
    "第 3 頁端鍵距離量的是指腹接觸點，不是展開軟板的節距。板廠請依 Edge_Cuts 及補強片專用光繪檔製作。"
)
for i, h in enumerate("LR", 6):
    header(
        i,
        ("左" if h == "L" else "右") + "手主板　／　元件面　1 : 1",
        "每手各一片。正面朝上，螢幕方向在上。圖中深色是排針，藍色為五芯焊盤，紅色標示第 1 腳。",
    )
    plot("ReachHub" + h, 16, 155, 1)
    ruler(20, 33)
    block(
        207,
        151,
        "每手七組",
        ["J1、J2 為食指側。", "J3 中指，J4 無名指。", "J5、J6 為小指側。", "J7 是拇指。"],
        75,
        10.2,
    )
    block(
        207,
        109,
        "五芯定義",
        [
            "1　共用欄線",
            "2　留空",
            "3　近端 B　／　拇指組右鍵",
            "4　中間鍵",
            "5　遠端 A　／　拇指組左鍵",
        ],
        75,
        9.9,
    )
    block(
        207,
        60,
        "上電前",
        ["檢查兩端 1 對 1。", "確認未接入任何電源腳。", "每顆按下、放開都要測。"],
        75,
        9.9,
    )
    close(
        "水平尺必須為 100 mm。這張核對圖只供試擺，孔位與接線請依原始專案。兩張主板要個別製造，請勿手動鏡射。"
    )
p.save()
assert len(PdfReader(dest).pages) == 7
