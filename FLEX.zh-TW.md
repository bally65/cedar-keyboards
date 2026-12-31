# Grove42 Flex｜凹面軟板鍵盤

[看 3D 彎折與逐鍵走線](https://bally65.github.io/cedar-keyboards/flex.html) · [原尺寸試折紙樣](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-paper.pdf) · [五頁圖解](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-guide.pdf) · [完整套件](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-kit.zip) · [English](https://github.com/bally65/cedar-keyboards/blob/rev-f.1/FLEX.md)

一隻手用一片軟性印刷電路板，包含六個三鍵指列、三顆拇指鍵和接頭。前後排各有六條彎折帶，拇指左右各一條。每手共 14 處，組裝時固定成形。鍵架承受按鍵力，板上銅箔負責傳遞訊號。

**Rev F 是尚未實體打樣的工程原型。** 設計檔通過數位檢查，還需要板廠確認補強工法、材料厚度和加工公差，也要試裝確認軸體、回彈、焊接與耐用度。請先試一套。

## 哪些步驟省下來了

| 整把鍵盤 | Arc 手工接線版 | Flex 軟板版 |
| --- | ---: | ---: |
| 每鍵短線 | 2 條 | 0 條 |
| 開關與板間的接線工作 | 84 條線、168 個線端 | 84 個開關接腳直接焊入板孔 |
| 二極體 | 42 顆軸向穿孔件 | 42 顆背面貼片件 |
| 左右互連 | 1 條十芯排線 | 1 條十芯排線 |
| 主控 | 右手 KB2040 | 右手 KB2040 |

表中的 168 和 84 只算開關連接。兩版都要另外裝二極體、J1、排針和主控。新板可以請有軟板貼裝能力的廠商先貼好二極體。仍需焊接開關，沒有熱插拔插座。多處補強、開槽、貼片治具與客製板形會影響報價，目前沒有廠商報價。

**既有零件**　保留 Rev D 掌托底殼、搭配的 5° 或 10° 斜座、Arc 鍵帽、相符的 MX 開關、排線、主控與 Grove42 韌體。改用 Flex 左右軟板、立體定位架、底托、U 形墊框和新規格二極體。舊平面 PCB、平面定位板、舊隔柱及 Arc 立體定位架不能裝入這一套。既有鍵盤先斷電和解焊，留意重用接腳的直度與殘錫。

## 先決定手型

1. A4 橫向、100% 列印兩頁紙樣。量橫向和直向標尺，各 100 mm。沿輪廓剪下，從開關面看，讓前後排都抬高。只在橙色的紙面緩彎。實板不得照紙樣再切割或壓出摺線。
2. 想確認手指觸及範圍，可用 [Arc 手型紙樣](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Arc-layout.pdf)。Flex 保留所有鍵帽中心的俯視位置。兩版的高度、板形和拇指軸向不同。Arc 單指試按件只供比較弧度。
3. 標準四指半徑從小指到食指依序為 54、64、74、66 mm。中排開關座共用平面，座面離底殼外底 20.6 mm，裝上配套鍵帽後中排接觸點高 33.4 mm，還沒計入腳墊或斜座。相較 Arc 降低 3.0–5.1 mm。讓中排共平面是為了保留橫向的連續佈線區。
4. 拇指中鍵水平，兩端沿各自的弦朝中心傾斜 8°，預設接觸點高出 1.57 mm。取消舊版三鍵共同俯仰，讓兩個扇形分支各自繞一條軸彎曲。試配後再決定是否加裝掌托增高片。

| 三鍵指列 | 接觸面半徑 | 前後排各內傾 | 軟板攤平後相鄰軸心距 |
| --- | ---: | ---: | ---: |
| 小指 | 54 mm | 20.66° | 26.598 mm |
| 無名指 | 64 mm | 17.32° | 25.278 mm |
| 中指 | 74 mm | 14.92° | 24.355 mm |
| 食指 | 66 mm | 16.78° | 25.068 mm |

指尖前後的投影間距為 19.05 mm。軟板在指腹凹弧的外側，必須保留更長的展開尺寸。板材彎折帶的中性面半徑固定採 8 mm。每處只有兩條分居正反面、彼此錯開的 0.20 mm 直線跨過，補強片、過孔、焊盤和元件都留在帶外。

## 檔案與板廠溝通

標準版每手的定位架為 158 × 124 mm。單手軟板攤平後，依切割中心線量得約 150.85 × 120.46 mm，這個外接尺寸供估算用。送製時照 Edge_Cuts 原尺寸，不要放大到鍵架大小。

- [只下載電路資料](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-FPC.zip)或取完整套件的 electronics 目錄。左手 Grove42FlexL 和右手 Grove42FlexR 各自開案，不能直接鏡射。每份 `*-fab.zip` 含兩面銅箔與覆蓋膜開窗、背面錫膏與文字、外形、鍍孔及非鍍孔鑽檔和 `fr4t_1.2.gbr`。請使用平放光繪檔，成形 STEP 用於檢查裝配。
- 詢價時附上 `FAB-NOTES.md`、`fold-map.csv` 和 `FR4-relief.csv`。指定雙層 PI 軟板、黃覆蓋膜、ENIG、成品未補強區約 0.12 mm。開關面每板有 22 個名義 1.2 mm FR-4 補強區，含 21 個鍵位和一個接頭區。獨立補強 Gerber 中深色代表材料，開口要留空。請廠商確認孔壁、膠層、套位、排版、貼片載板與分板方式。**覆核對方回傳的疊構和加工預覽後才能判斷能否製作。**
- 背面二極體採 1N4148W-7-F，SOD123 封裝。本專案 PCB 焊盤 **1 為 A、2 為 K**，色環朝 K。K17 這種名稱指矩陣的獨立網路，接二極體 A 腳。請用 cathodes.csv 和背面 K 記號確認方向，不可單憑貼片機旋轉值。
- 立體零件可用[列印包](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-print.zip)。左右各印一件 upper、lower 和 tray，另印兩片相同的 flex_shim。平底朝下，單位 mm。支撐物不要留在卡扣、曲面及焊接窗口。上蓋軸孔沿當地軸線 14 × 14 mm，卡扣厚 1.5 mm，列印後請實測。
- 先用 arc_fit 比較十字槽，再試三顆鍵帽。識別孔一、二、三個分別為 1.17、1.20、1.25 mm 槽臂寬。從 arc_cap117、120、125 選合適的尺寸，總計 42 顆。勿強壓。配套無刻鍵帽按 17.6 mm 外框檢查，改成更大、不同高度或裙邊的成品鍵帽要重查完整行程。

## 裝配與第一次通電

1. 對照整把的 `Flex-BOM.csv`。先核對左右、USB 朝後方向、孔距、補強孔位及 10 芯排線腳序。先在平放且有支撐的軟板背面貼裝二極體，再從開關面裝兩側 J1，右板另裝 KB2040。其元件朝上，USB-C 朝後，兩排 13 針的排距 15.24 mm。確認焊腳未短路。
2. 每手一片 U 形墊框，開口朝後，放在接頭補強區和定位架之間。四處 H1–H4 用 M2 × 10 mm 螺栓和螺帽，頭徑至多 4 mm。輕鎖，勿壓傷軟板。用底托對準軟板中央和各分支。底托已有一體式支柱，整片板要自然落入，不要拉伸對孔。
3. 上蓋、底托與軟板先在殼外對合固定，保留底部焊接空間。先試中排一鍵，再試同列兩端。確認卡扣咬合、中心柱和腳位穿孔、補強片貼在開關底面，才焊兩支金屬接腳。逐列完成並裝拇指組。用細烙鐵頭和適合該軟板的焊接條件。避免在彎折帶施壓、長時間加熱或撬起銅箔。
4. 焊後清潔、檢查鄰腳短路，逐鍵量測按下和放開，並核對二極體方向。以 F 為例，C4 經 SW17 與 D17 到 R1，對應 J1 第 5、8 腳。J1 兩端方焊盤均為 1，1–6 接 C0–C5，7–10 接 R0–R3。十芯一對一、僅被動矩陣訊號。請斷電插拔。
5. 檢查窗口內有無錫球、翹腳及夾板，放回底殼。每手六組 M3 × 25 mm 作起點，量實際堆疊再選螺絲，頭及墊片直徑至多 6.5 mm。底部螺帽和螺牙總突出至多 5 mm。平放用更高的絕緣腳墊，放入同版斜座前移除腳墊。
6. 先備份。右邊主控安裝 [KB2040 版 CircuitPython](https://circuitpython.org/board/adafruit_kb2040/)，把套件 firmware/CIRCUITPY 內的五個檔案複製到同名磁碟根目錄，最後放 code.py。先用 optional/bench.py 暫代 code.py，序列埠送 Y 開始、Q 離開，確認逐鍵和跨手組合後還原。到[改鍵工坊](https://bally65.github.io/cedar-keyboards/?model=Grove42)匯出 keymap.json。Mac 版另附。只有右手接 USB。

## 依照自己的設定改板

[下載精簡製圖程式](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-builder.zip)。從[曲率工坊](https://bally65.github.io/cedar-keyboards/arc.html)匯出 Grove42-Arc-fit.json，放入程式目錄，與 requirements-design.txt 同層。小指和食指各自的主副兩列共用一個值。每手四指 52–90 mm，拇指兩端 4–12°，全部使用整數。JSON 只傳遞半徑與拇指角度，其他高度及疊構採本頁 Flex 規格。請用 Flex 產生器，舊版 arc_custom.py 只做手工接線鍵架。

在 Python 3.12、KiCad CLI 10.0.9 環境中，用以下命令產生相符的兩手軟板和支架。若 KiCad 未加入 PATH，將 KICAD_CLI 設成可執行檔的完整路徑。輸出目錄必須是新名稱。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-design.txt
python hardware/flex/build.py Grove42-Arc-fit.json --out my-flex
```

同次輸出的 projects、CAD/STEP、CAD/STL、fold-map.csv 與檢查報告一起使用。底殼、鍵帽和韌體仍用完整套件。標準版紙樣、靜態總裝與網頁預覽只對應預設尺寸。不能靠反覆折彎一張成品板更換手型。詳細[驗證範圍](https://github.com/bally65/cedar-keyboards/blob/rev-f.1/VALIDATION.md)及[完整原始碼](https://github.com/bally65/cedar-keyboards/tree/rev-f.1/hardware/flex)已另列。
