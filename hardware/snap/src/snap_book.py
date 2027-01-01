"""The two-sided user card and the stock factory drawing packet."""

import snap_board as g
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A5, A4, landscape
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
import flex_book as b
from flex_book import text, bold, box, draw, dot, qr

NAV = "#14384C"
SKY = "#207491"
INK = "#172E3C"
DIM = "#44606D"
PAPER = "#FAF8F2"
COLD = "#E5F0F3"
W = "#FFFFFF"
GOLD = "#E99B36"
HEAT = "#AC421A"
LINE = "#C4D5DA"
LIGHT = "#FFEDD6"
b.site = "https://bally65.github.io/cedar-keyboards/snap.html"
url = b.site
docs = g.ROOT / "docs"
quick = docs / "downloads/Grove42-Snap-quick.pdf"
factory = docs / "downloads/Grove42-Snap-guide.pdf"


def start(path, size, title):
    b.pdf = Canvas(str(path), pagesize=landscape(size), invariant=True, pageCompression=1)
    b.pdf.setTitle(title)
    b.pdf.setAuthor("Cedar Keys contributors")
    b.pdf.setCreator("Cedar Keys")


def img(name, x, y, w):
    fn = docs / "images" / ("Grove42-Snap-" + name + ".png")
    a, c = ImageReader(fn).getSize()
    b.pdf.drawImage(str(fn), x, y, width=w, height=w * c / a)


def begin(title, i, total, slug, sub=None, small=False):
    p = b.pdf
    p.saveState()
    p.scale(mm, mm)
    if small:
        x, y, r = 10, 137.5, 200
        bold(x, y, "CEDAR KEYS    /    GROVE42 SNAP", 9, NAV)
        bold(r, y, "REV G    •    " + slug + "    /    " + str(i) + " OF 2", 8, DIM, "right")
        draw(x, y - 3.5, r, y - 3.5, NAV, 0.32)
        text(x, 122, title, 18, NAV)
    else:
        bold(15, 194, "CEDAR KEYS    /    GROVE42 SNAP", 10.2, NAV)
        bold(282, 194, f"REV G    /    {slug}    /    {i:02d}   OF   {total:02d}", 9, DIM, "right")
        draw(15, 190, 282, 190, NAV, 0.36)
        text(15, 177, title, 21, NAV)
        text(15, 167, sub, 10.5, INK, limit=264)


def finish(note, small=False):
    if small:
        draw(10, 16.6, 200, 16.6, LINE)
        text(10, 10, note, 8.6, DIM, limit=181)
        b.pdf.linkURL(url, (10, 6, 200, 15), relative=1)
    else:
        draw(15, 19, 282, 19, LINE)
        text(15, 12.5, note, 9, DIM, limit=212)
        bold(282, 12.5, "GROVE42  /  SNAP", 8.8, NAV, "right")
        b.pdf.linkURL(url, (232, 8, 282, 19), relative=1)
    b.pdf.restoreState()
    b.pdf.showPage()


def block(x, y, title, lines, width=98, size=10.1, step=6.0):
    text(x, y, title, size + 2.3, NAV, limit=width)
    for i, s in enumerate(lines):
        text(x, y - 7.0 - step * i, s, size, DIM, limit=width)


def key_pin(x, y, pegs):
    box(x - 13.7, y - 13.7, 27.4, 27.4, COLD, LINE, 2.35)
    for dx, dy, d in ((0, 0, 3.8), (-5.08, 0, 1.54), (5.08, 0, 1.54)):
        if dx == 0 or pegs:
            dot(x + dx * 1.64, y + dy, 1.64 * d / 2, NAV)
    for dx, dy in g.SLV:
        # Looking at the bottom of the switch, with its rear edge still up.
        xx, yy = x - dx * 1.64, y - dy * 1.64
        box(xx - 1, yy - 0.53, 2.0, 1.06, GOLD, HEAT, 0.10)
    text(x, y - 10.5, "五腳" if pegs else "三腳", 8.8, NAV, align="mid")


def user():
    start(quick, A5, "Grove42 Snap｜預組版使用與換軸卡")
    begin("收到預組版，左右各接一條 USB-C", 1, 2, "QUICK START", small=True)
    img("assembly", 10, 51, 107.8)
    text(10, 46, "預組成品示意。機械軸和鍵帽可自行更換。", 8.4, DIM)
    block(
        124,
        108,
        "01　左右手分開接",
        ["用兩條 USB-C 資料線，接到電腦", "或同一個有資料埠的 USB 集線器。"],
        76,
        9.8,
    )
    block(
        124,
        82,
        "02　選對兩個資料埠",
        ["兩側各自接電腦，請勿直接互接。", "勿用純充電線或無源一分二線。"],
        76,
        9.8,
    )
    block(
        124,
        56,
        "03　每側 Fn 都能換兩層",
        [
            "按住本側 Fn 使用標示的層。",
            "先點一下再快速按住可切到另一層。",
            "右 Fn 按住配 H、J、K、L 是方向。",
        ],
        76,
        9.8,
    )
    qr(8, 18)
    text(34, 32, "掃描看換軸示範與改鍵工具", 10, NAV)
    bold(34, 24.8, "bally65.github.io/cedar-keyboards/snap.html", 8.1, DIM)
    finish("預組版由製作者先完成貼片、兩顆主控、韌體和試鍵。裸板與零件包需另行裝配。", True)
    begin("免焊換軸，沿著每顆鍵自己的角度操作", 2, 2, "CHANGE A SWITCH", small=True)
    img("swap", 10, 60.4, 78)
    key_pin(29, 40, False)
    key_pin(65, 40, True)
    text(10, 20.3, "軸體底視圖　金色是接腳，深色是塑膠柱。", 8.7, DIM)
    content = [
        ("01　拔掉兩條 USB-C，取下鍵帽", ["用拔帽器抓住鍵帽底緣，順著軸心拔起。"]),
        (
            "02　用拔軸器夾住前後卡扣",
            ["夾爪對準卡扣，沿著這顆鍵的角度拔出。", "若工具被擋住，先取下相鄰鍵帽。"],
        ),
        (
            "03　對準新軸的金屬腳",
            ["兩支接腳必須筆直。對齊柱和孔，輕壓就位。", "遇到阻力就退出檢查，避免把接腳壓彎。"],
        ),
        (
            "04　裝回鍵帽，再通電測試",
            ["若軸座移動、軟板翹起或按鍵連發，先停用。", "不要撬開插座，交給組裝者檢查。"],
        ),
    ]
    for j, (title, lines) in enumerate(content):
        block(94, [108, 88, 64, 40][j], title, lines, 106, 9.85, 5.9)
    finish("適用腳位相符的三腳或五腳 MX 機械軸。磁軸、光軸與矮軸不適用。換軸前請斷電。", True)
    b.pdf.save()


def socket_plot(key, size=1, back=True, with_ref=True):
    from snap_frame import PROFILE, PAD_SIZE, SEAT_PAD

    p = b.pdf
    h = -1 if back else 1
    p.saveState()
    p.scale(size, size)
    if not with_ref:
        for x in (-7, 7):
            draw(x, -3.66, x, 7, LINE, 0.045)
            if x > 0:
                draw(-7, x, 7, x, LINE, 0.045)
        draw(-8.82, 0, 8.82, 0, SKY, 0.035)
        draw(0, -3.66, 0, 7.66, SKY, 0.035)
    b.plot([(h * x, y) for x, y in PROFILE], NAV, "#CBDADD", 0.13 if with_ref else 0.045)
    for x, y in g.PADS:
        w, ht = g.LAND
        box(h * x - w / 2, -y - ht / 2, w, ht, GOLD, None, 0.05)
    for (x, y), d in zip(g.HOLES, g.DIA):
        if with_ref:
            dot(h * x, -y, d / 2, W, NAV)
        else:
            dot(h * x, -y, d / 2, NAV)
            dot(h * x, -y, d / 2 - 0.035, W)
            draw(h * x - 0.35, -y, h * x + 0.35, -y, NAV, 0.043)
            draw(h * x, -y - 0.35, h * x, -y + 0.35, NAV, 0.043)
    a, b0 = SEAT_PAD
    w, d = PAD_SIZE
    box(h * a - w / 2, b0 - d / 2, w, d, "#3C918A", None, 0.08)
    if with_ref:
        bold(0, -6.27, "SW" + str(key["sw"]), 5.6, NAV, "mid")
        box(-1.16, -4.31, 2.32, 1.32, NAV, None, 0.14)
        draw(-0.73, -4.19, -0.73, -3.10, W, 0.245)
        bold(-2.66, -4.16, "K", 5.2, HEAT, "mid")
    else:
        for i, (x, y) in enumerate(g.PADS, 1):
            bold(h * x, -y - 0.27, i, 2.35, NAV, "mid")
        for tag, (x, y) in zip(["A", "B"], g.SLV):
            bold(h * x + 0.59, -y - 0.27, tag, 2.15, NAV, "mid")
        bold(h * a, b0 - 0.16, "FILM", 2.35, W, "mid")
    p.restoreState()


def underside(side, i, total, fit=None):
    m = g.design(side, fit)
    hand = "左" if side == "L" else "右"
    begin(
        hand + "手　／　軟板背面貼裝圖　1 : 1",
        i,
        total,
        "BACK   " + side,
        "從軟板底面看，螢幕方向朝上。圖面已左右翻轉，供現場核對。CAM 與座標檔維持原方向，請勿二次鏡射。",
    )
    f = g.f
    p = b.pdf

    def xy(x, y):
        return (21 + f.W - x, 159 - y)

    def polygon(poly, stroke, fill, pen=0.15):
        b.plot([xy(*v) for v in poly.exterior.coords], stroke, fill, pen)

    polygon(f.outline(m), NAV, "#FFF6E9", 0.235)
    for poly in f.islands(m).values():
        polygon(poly, "#95B8BB", "#E4F3EF")
    for z in f.segments(m):
        polygon(f.region(z), None, "#FFBE75")
    for k in m["keys"]:
        p.saveState()
        p.translate(*xy(*k["center"]))
        p.rotate(k["angle"])
        socket_plot(k)
        p.restoreState()
    for part in g.circuit(m)["parts"]:
        if part["kind"] in ("MX", "D35"):
            continue
        for pad in part["pads"]:
            x, y = xy(pad["x"], pad["y"])
            if pad["pin"]:
                if pad["shape"] == "rect":
                    box(x - 0.85, y - 0.85, 1.70, 1.70, HEAT, None, 0.01)
                else:
                    dot(x, y, pad["od"] / 2, NAV)
            dot(x, y, pad["drill"] / 2, W, DIM if not pad["pin"] else None)
    x, y = xy(m["usb_x"], 17.14)
    bold(x, y + 11.81, "USB-C", 6.0, NAV, "mid")
    bold(x, y - 1.9, "KB2040", 6.4, NAV, "mid")
    b.measure()
    block(
        191,
        151,
        "01　核對板別與比例",
        [
            "用 A4 紙橫印，選實際大小。",
            "確認橫、直兩條標尺均為 100 mm。",
            "每手有 21 個軸座與 21 顆二極體。",
        ],
        90,
    )
    block(
        191,
        117,
        "02　背面貼裝",
        [
            "金色為軸座焊盤。二極體色環朝 K。",
            "藍綠方塊是軸座支撐位置，放在底托。",
            "淡綠色是正面補強片的投影。",
            "橘色帶只用於成形，禁止放置元件。",
        ],
        90,
    )
    block(
        191,
        76,
        "03　每側一顆主控",
        ["U1 的方形焊盤為第 1 腳。", "KB2040 的 USB-C 朝螢幕方向。", "兩列排針中心距為 15.24 mm。"],
        90,
    )
    box(190, 24, 92, 22, COLD, None, 2)
    text(194, 38, "手型設定　單位為 mm 與度", 9, NAV)
    cfg = m["fit"]
    if side in cfg:
        cfg = cfg[side]
    bold(
        194,
        29.5,
        side
        + "    /    "
        + "     ".join(str(cfg[t]) for t in ("pinky", "ring", "middle", "index", "thumb"))
        + " deg",
        9.7,
        NAV,
    )
    finish("小指、無名指、中指、食指採半徑，拇指採角度。實際外形請依 Edge_Cuts 的中心線。")


def custom(path, settings):
    start(path, A4, "Grove42 Snap | 個人版貼裝核對圖")
    for i, s in enumerate("LR", 1):
        underside(s, i, 2, settings)
    b.pdf.save()


def work():
    start(factory, A4, "Grove42 Snap｜凹面熱插拔鍵盤製作與首件檢查")
    begin(
        "預組版如何做到拿到就能用",
        1,
        6,
        "HANDOFF",
        "本套為標準手型的工程設計與檢查圖。尚未打樣。請先確認疊構、軸座公差及成形治具，再製作首件。",
    )
    img("assembly", 15, 60, 165)
    text(15, 53, "組裝示意。鍵帽字樣、連接線和採購元件為圖解，列印鍵帽沒有刻字。", 9, DIM)
    qr(13, 23)
    text(40, 38, "線上看 3D 換軸與單鍵分解", 11.6, NAV)
    bold(40, 29, "bally65.github.io/cedar-keyboards/snap.html", 9.5, DIM)
    block(
        189,
        153,
        "01　先做兩張不同的軟板",
        ["左、右手各有一組製造檔。", "分別核對補強片、孔位和貼裝圖。", "不要把左板鏡射成右板。"],
        93,
    )
    block(
        189,
        118,
        "02　製作者先裝好固定零件",
        [
            "軸座、二極體和左右兩顆主控",
            "都要預焊。裝好支架後才可插入開關。",
            "以實際軸體和拔軸器測試。",
        ],
        93,
    )
    block(
        189,
        83,
        "03　確認通過再交付",
        [
            "寫入正式韌體，完成逐鍵及組合測試。",
            "裝好軸和鍵帽。附兩條資料線、",
            "兩種拔取工具與換軸卡。",
        ],
        93,
    )
    box(188, 25, 94, 29, LIGHT, None, 2)
    text(192, 44, "免焊適用於收到完整預組版的使用者。", 10.1, HEAT)
    text(192, 35, "單獨購買裸板，仍須完成上述工作。", 10.1, HEAT)
    finish("製造前先看 ORDER.md 與 Snap-BOM.csv。QC.csv 是空白首件紀錄表，需逐項實測。")
    begin(
        "單鍵孔位與焊盤　／　從開關面看",
        2,
        6,
        "ONE KEY",
        "平放時朝右為 X 正向，朝使用者為 Y 正向。原點是開關中心。背面的焊盤和支點投影到同一面，尺寸均為 mm。",
    )
    box(15, 40, 150, 120, PAPER, None, 2)
    p = b.pdf
    p.saveState()
    p.translate(94, 99)
    socket_plot(None, 7.7, False, False)
    p.restoreState()
    bold(22, 151, "TOP", 8.2, SKY)
    text(94, 54, "中心柱與兩側定位柱", 10, NAV, align="mid")
    text(94, 46, "灰藍為背面軸座外形。綠色為絕緣支墊。", 9.2, DIM, align="mid")
    text(16, 31, "底部軸座　Kailh CPG151101S11　／　放大示意，請以右表為準。", 9.6, NAV)
    block(
        174,
        153,
        "01　開關孔共五個",
        [
            "中心孔 Ø4.05，定位孔 Ø1.75，X 為 ±5.08。",
            "A 孔（+2.54，−5.08）與 B 孔（−3.81，−2.54）",
            "皆為 Ø3.05 ±0.05，補強貼合後同軸加工。",
            "兩個座孔需與來料一起試裝，五孔皆不鍍銅。",
        ],
        108,
    )
    block(
        174,
        112,
        "02　軸座與機台原點",
        [
            "焊盤 1 中心（+6.09，−5.08），接矩陣欄。",
            "焊盤 2 中心（−7.36，−2.54），接個別二極體。",
            "兩者均為 2.55 × 2.50，實際焊片覆蓋需試焊。",
            "座標中心（−0.635，−3.81），與開關中心不同。",
        ],
        108,
    )
    block(
        174,
        71,
        "03　底托只抵住塑膠橋",
        [
            "支墊中心（−0.635，−4.605），尺寸 3.15 × 2.69。",
            "名義厚度 0.15，依實測調整，留 0 至 0.05 間隙。",
            "不可頂高軸座。不可壓在彈片、焊片或焊點上。",
            "燈光透視並抽查定位後，再裝上開關。",
        ],
        108,
    )
    finish("焊盤中心、貼片參考點與支墊為本案的設計值。首件須用實物複核，禁止直接套用其他軸座。")
    for i, s in enumerate("LR", 3):
        underside(s, i, 6)
    begin(
        "成形與組裝　／　沿每顆鍵的傾角支撐",
        5,
        6,
        "ASSEMBLY",
        "先在平面完成貼片與主控焊接。依 fold-map.csv 一次成形，彎折區沿中性面半徑 8 mm 過渡。請勿銳摺或反覆壓平。",
    )
    img("stack", 15, 34, 129)
    text(15, 26, "左手四層分解圖。掌托底殼、主控、護蓋和墊框另裝。", 9.2, DIM)
    lines = [
        (
            "A　上方定位架　deck",
            ["板厚 1.50，開關孔 14 × 14。每鍵四處限位，", "距補強面名義 0.12，檢查四周沒有翹起。"],
        ),
        (
            "B　貼好零件的軟板　FPC",
            ["板厚 0.12，開關面加含膠 1.48，局部共 1.60。", "不得用直焊版的軟板或定位架替代。"],
        ),
        (
            "C　底托　bed",
            ["逐鍵確認支墊後，讓兩側承托面貼合板底。", "主控區另裝 2 mm 的 U 形墊框，開口朝後。"],
        ),
        (
            "D　承力格架　grid",
            ["先把格架套在底殼內的定位柱上，厚 5.95。", "與底托底面預留 0.05，檢查整片平整且無預壓。"],
        ),
    ]
    for j, (h, ss) in enumerate(lines):
        block(151, 152 - j * 30, h, ss, 130, 10.25)
    box(150, 24, 132, 17, LIGHT, None, 2)
    text(154, 30, "每側四支 M2 由板底鎖入護蓋，再以六組 M3 固定底殼。", 9.25, HEAT, limit=124)
    finish("電路板彎成凹面後維持固定。下壓由軸體提供行程，拔軸由定位架限位。支撐量與負載需實物驗證。")
    begin(
        "首件通電　／　逐鍵檢查與還原韌體",
        6,
        6,
        "ACCEPTANCE",
        "由鍵帽面看，數字為 SW 編號。斷電檢查短路和二極體方向，再將兩側 USB-C 各自連到電腦。分別打開左右主控的序列主控台。",
    )
    for i, s in enumerate("LR"):
        m = g.design(s)
        x0 = 15 + i * 136
        box(x0, 79, 131, 80, PAPER, None, 2)
        for k in m["keys"]:
            x = x0 + 11 + 0.772 * k["x"] if s == "L" else x0 - 2 + 0.772 * k["x"]
            y = 163 - 0.70 * k["y"]
            p.saveState()
            p.translate(x, y)
            p.rotate(-k["angle"])
            box(-6.18, -5.6, 12.36, 11.2, NAV if k["sw"] <= 36 else SKY, None, 1.25)
            bold(0, 0.42, f"{k['sw']:02d}", 9.5, W, "mid")
            bold(0, -3.37, k["code"], 5.8, W, "mid")
            p.restoreState()
        bold(x0 + 5, 151, s + "   /   " + "USB-C", 8.6, SKY)
    block(
        15,
        68,
        "01　暫用測試程式",
        [
            "載入 Snap 專用的 L 或 R 韌體。",
            "暫以 accept.py 取代 code.py。",
            "開啟序列主控台，鬆開所有按鍵。",
            "按 Y 開始，按 Q 可停止。",
        ],
        85,
        9.9,
    )
    block(
        106,
        68,
        "02　逐一按下再放開",
        [
            "每側依序按放 21 鍵，再測兩組。",
            "同組鍵全部按下後才放開。",
            "左　17 ＋ 18　／　14 ＋ 15 ＋ 26",
            "右　19 ＋ 20　／　20 ＋ 21 ＋ 32",
        ],
        85,
        9.9,
    )
    block(
        197,
        68,
        "03　交付前還原",
        [
            "保存結果，換回正式的 code.py。",
            "用 verify_ready.py 核對七個檔案。",
            "安全退出、斷電重插，實測打字、",
            "左右換層鍵、全鍵及換軸操作。",
        ],
        85,
        9.9,
    )
    finish("通過掃描僅代表事件順序符合。請另記錄按壓、拔插力、壽命、鍵帽間隙、焊點與成形品質。")
    b.pdf.save()


if __name__ == "__main__":
    user()
    work()
