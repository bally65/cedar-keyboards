# Grove42 Arc｜凹面分體鍵盤製作手冊

[3D 調整弧度](https://bally65.github.io/cedar-keyboards/arc.html) · [左右手試放紙樣](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Arc-layout.pdf) · [角度和接線圖](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Arc-guide.pdf) · [試按件](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Arc-print-test.zip) · [完整套件](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Arc-kit.zip) · [英文](https://github.com/bally65/cedar-keyboards/blob/main/ARC.md)

把左手食指放在 F，往螢幕方向伸到 R，再彎回來碰 V。三顆鍵的指腹接觸點落在同一條凹弧上，兩端的開關朝中央傾斜。按下時，鍵帽沿自己的軸線向下移動。左右各 18 顆手指鍵和三顆拇指鍵。鍵帽本身也做成圓滑的淺凹面。

**Rev E 是尚未打樣的工程原型。** 所有尺寸都是試配起點。手指有多個關節，實際指尖路徑會隨手型、姿勢與施力改變。這個圓弧模型無法預測個人舒適度。

## 先試三顆鍵

1. A4 直印 `Grove42-Arc-layout.pdf`，比例 100%，量兩條 100 mm 標尺。剪下兩張紙樣，雙手自然分開。先找到 A、S、D、F 和 J、K、L、分號，再試兩側的空白、退格和 Fn。紙樣的鍵心是鍵帽接觸點的俯視位置。
2. 到曲率工坊選左手或右手、手指及弧度，按剖面下方的下載鈕。每個 ZIP 只有一種三鍵試按件，另附說明和授權。試印套件則含四個預設直列、左、右拇指架、軸心量規及三種鍵帽。平底朝下，以毫米原尺寸列印。直列 27 × 76 mm，拇指架 78 × 42 mm，較靠近身體的一鍵朝兩手中間。
3. 先印 `arc_fit`。辨識孔一、二、三個分別對應十字槽臂寬 1.17、1.20、1.25 mm，對應 `arc_cap117`、`arc_cap120`、`arc_cap125`。十字全寬 4.16 mm，深 3.75 mm，選鬆緊合適的一款。不要硬壓。試柱與鍵帽的列印方向不同，需用成品再試。先印三顆，檢查卡扣、晃動、到底、放手回彈和接腳離桌距離。清除支撐和毛邊，保留卡扣台階，避開指腹面與十字槽。
4. 用同三顆開關和鍵帽比較。每次只改一項，手指放在中間，先前伸再彎回，觀察是否要移動整個手掌。半徑越小，兩端越高、內傾越大。若兩端擠住指尖，可試較大的半徑。拇指改試左右掃動。每次都確認側邊鍵也能按到。試按架底面在整機會比底殼底面高 13.6 mm，可墊等高、穩固的平板比較高度。
5. 下載曲率設定。自訂值只存在目前的瀏覽器和自己保存的 JSON，沒有寫進鍵盤。整套 ZIP 內是下表的預設版。網頁可重新匯入曲率檔。

| 指列 | 左手範例，靠掌至螢幕 | 預設半徑 | 兩端高於中鍵 | 兩端內傾 |
| --- | --- | ---: | ---: | ---: |
| 小指 | Z · A · Q | 54 mm | 3.47 mm | 20.7° |
| 無名指 | X · S · W | 64 mm | 2.90 mm | 17.3° |
| 中指 | C · D · E | 74 mm | 2.49 mm | 14.9° |
| 食指 | V · F · R | 66 mm | 2.81 mm | 16.8° |
| 拇指 | Ctrl · 空白 · Fn 1，橫向 | 扇形 | 1.80 mm | 8° |

每手四根手指可分別選 52–90 mm，步長 1 mm。小指與食指各管兩列，主列與副列共用同一半徑。食指內列中鍵另高 0.1 mm。中鍵和前後鍵的水平投影距離各 19.05 mm。以 R 表示該列半徑，內傾角為 asin(19.05/R)，抬高量為 R − √(R² − 19.05²)。拇指扇形的平面半徑 86 mm，三鍵共同俯仰 −4°，兩端橫向內傾可分手選 4–12°，步長 1°。兩端高度隨內傾角 β 調為 1.8 × tan(β/2) / tan(4°) mm。這是設計用比例，與前後指列的公式不同。

## 選擇套件與重建方式

- **第一次製作**　用完整套件的 `Arc/Arc-BOM.csv` 採購。兩張 PCB、兩個底殼、兩片新鍵架、42 個帶卡扣的 MX 相容開關、42 個鍵帽、84 條短線。另備主控、二極體、J1 和鎖件。左右檔案有別，不能只將左側鏡射。鍵帽表面為 R36 mm 球面，離中心 7 mm 處約高 0.69 mm，上緣圓角 R0.63 mm。渲染圖有字，列印件無刻。
- **已有 Rev D**　[只下載立體鍵區](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Arc-decks.zip)。保留底殼、原 PCB、排線、韌體和同版斜座。取下平面定位板，已直接焊接的開關要先逐顆解焊。Rev C 短殼另需 [Rev D 底殼](https://bally65.github.io/cedar-keyboards/downloads/Grove42-shells.zip)。原版 PCB 零件表的平板、隔柱和軸體安裝方式不適用於 Arc。
- **想保留平面直焊**　選 [Rev D 平面版](https://bally65.github.io/cedar-keyboards/downloads/Grove42-kit.zip)。兩種鍵架擇一使用。
- **自行調弧度**　取用 [完整原始碼](https://github.com/bally65/cedar-keyboards/releases/download/rev-e/Cedar-Keys-Rev-E.zip)，在解壓後有 requirements-design.txt 的目錄用 Python 3.12 執行下列命令。將下載的 `Grove42-Arc-fit.json` 放在這裡，使用新的輸出目錄。第一個製圖命令只做左右手十個試按件。第二個命令產生兩片鍵架及自己的接線表，會重新讀回檢查。試配通過後，才用新鍵架取代預設兩件。預覽總裝 STEP 維持標準弧度。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-design.txt
python tools/arc_custom.py Grove42-Arc-fit.json --trials --out my-tests
python tools/arc_custom.py Grove42-Arc-fit.json --out my-decks
```

## 裝配次序

1. **斷電試放。** 對照 `Grove42-Arc-guide.pdf` 第 3–5 頁。原板是平的，僅用作接線底板。完整套件的 `Grove42-fit.pdf` 僅核對 PCB 鑽孔。禁止彎板。鍵架位於 `Arc/STL/grove42l_arc.stl` 和 `grove42r_arc.stl`，平底朝下，標準件每片約 158 × 124 × 19.81 mm。改圖用 STEP，`Review` 只是組裝檢視。軸孔沿各自的軸線量為 14 × 14 mm，卡扣厚 1.5 mm，請先檢查切片器的支撐和孔徑。
2. **組 PCB。** 背面裝 42 顆 1N4148，色環朝 K。兩側裝 1 × 10 排針 J1。右板才裝 KB2040，元件朝上，USB-C 朝後。PCB 底面和正面離底殼外底 9.0、10.6 mm，立體鍵架的平底和基座上緣在 13.6、16.6 mm。每側六個 **3.0 mm 絕緣隔柱**，請勿沿用舊 3.5 mm 隔柱。
3. **逐鍵接線。** 將開關扣入各自的斜座，按圖辨別前後方向。每鍵兩條柔軟絕緣線，接回同編號的兩個板孔。以左手 F 為例，SW17.1 接 C4，SW17.2 接 K17，再由 D17 通往 R1。K17 是網路名稱，接到二極體的 A 腳。色環端為 K 腳。保留每顆二極體，不要把整排第二腳併在一起。兩側各 21 鍵，共 84 條短線。
4. **檢查線束。** `Arc/wire-map.csv` 逐一列出兩端位置，`switches.json` 含軸向和接觸點。從鍵帽側俯視，各半板外接矩形左下角是 X、Y 原點，X 往右、Y 朝螢幕、Z 從底殼底面向上，單位 mm。tail 為沿軸座下方 7.3 mm 假設的焊接點。direct_gap_mm 是直線距離，不能直接作裁線長度。預留焊接、轉彎和拆蓋的餘量，避免夾線，實測電氣間隙後再合蓋。
5. **調手高。** 中排接觸點高 36.4–38.5 mm，不含腳墊或斜座。先平放。每半用六組 M3 鎖件，試量 20–22 mm 長度，頭和墊片直徑至多 6.5 mm。底部螺帽和螺牙突出至多 5 mm，用較高的絕緣腳墊。搭配 5° 或 10° 斜座時移除腳墊，兩側高邊相對。選配的 `arc_lift` 沿既有凹槽加高 8 mm，寬 98 mm。檔案以短端朝下，高 98 mm，先檢查底邊穩定性並加邊裙。較高的肩朝按鍵，居中試放，確認貼合後用約 0.4 mm 可移除膠層固定。勿使活動的增高片滑入鍵區。
6. **先量再接電。** 量測每鍵按下時同號兩孔導通、放開時無誤短路。斷電接好兩側 J1，方焊盤第 1 腳對第 1 腳，1–6 對 C0–C5，7–10 對 R0–R3。僅被動矩陣訊號，不能接電源或音源線。排線需留餘長。USB-C 只接右手。
7. **測試再改鍵。** 先備份。安裝 [KB2040 專用 CircuitPython](https://circuitpython.org/board/adafruit_kb2040/)，將 `firmware/CIRCUITPY` 內五個檔案放到磁碟根目錄，最後複製 code.py。可將 `optional/bench.py` 暫代 code.py，在序列埠送 Y 開始、Q 結束，逐鍵及跨手確認後恢復正式檔案。用[改鍵工坊](https://bally65.github.io/cedar-keyboards/?model=Grove42)或套件內的 Cedar-Keys-Offline.html 匯出 keymap.json。左 Fn 1 搭配 Q 到 P 輸入 1 到 0，右 Fn 2 搭配 H/J/K/L 操作方向。Mac 配置另附。曲率 JSON 只給製圖程式使用。

## 已查核的範圍

標準版 13 件 STEP 都是單一有效實體，STL 均封閉。4 mm 行程以 17.6 mm 鍵帽包絡檢查，標準版相鄰鍵帽投影間隙最小約 1.27 mm。所有滑桿值合併的保守下界約 1.26 mm。模型未含真實套筒磨耗、焊錫、線材轉彎、列印變形和實際開關公差。較大的現成鍵帽要重新做干涉檢查。網頁和渲染圖供預覽，尺寸請以各零件 STEP 為準。詳見[驗證紀錄](https://github.com/bally65/cedar-keyboards/blob/main/VALIDATION.md)。

凹面鍵區有 [Kinesis Advantage360](https://kinesis-ergo.com/shop/adv360/) 等既有實例。這裡的弧度、座標、曲面和試按件由本專案自行設計。開關行程參考 [CHERRY MX2A Red](https://www.cherry.de/fileadmin/media/Industrial/Switch/MX_RED/Data_sheet_MX2A_Red.pdf)，外形假設參考 [MX 尺寸圖](https://www.maltron.com/uploads/6/1/2/5/61250099/mx1a_11nn_data_sheet.pdf#page=2)、[定位板規格](https://wiki.ai03.com/books/case-and-plate-design/page/switch-dimensions-and-physical-specifications/revisions/97)與[十字軸資料](https://deskthority.net/wiki/Keycap_mount)。請以實際採購版本覆核。
