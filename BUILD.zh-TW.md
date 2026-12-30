# Cedar Keys 組裝、改鍵與校正

這是 Rev D 套件，共 17 款鍵盤。本版為 Grove42 加入弧形掌托，電路沿用 Rev C。原有 12 款沿用 Rev A 電路板，Classic61、Classic87、Classic104、Flux61 採 Rev B 板。已檢查設計檔、輸出幾何和韌體邏輯，**尚未製造實體鍵盤**。以下尺寸是設計值。建議先做單鍵試片，再打第一張樣板。公開套件內不含第三方韌體二進位檔或付費工具。

## 先選對型號

| 適合的工作 | 型號 | 硬體 | PCB | 機構檔前綴 |
| --- | --- | --- | --- | --- |
| 相片、程式、文書快捷鍵 | Cedar12 | 3 × 4，MX 焊接 | 2 層 1.6 mm | cedar12 |
| 數字與算式 | Cedar16 | 4 × 4，MX 焊接 | 2 層 1.6 mm | cedar16 |
| 不用獨立數字列 | Cedar48 | 4 × 12，MX 焊接 | 2 層 1.6 mm | cedar48 |
| 需要獨立數字列 | Cedar60 | 5 × 12，MX 焊接 | 2 層 1.6 mm | cedar60 |
| 需要功能鍵與數字列 | Cedar72 | 6 × 12，MX 焊接 | 2 層 1.6 mm | cedar72 |
| 矮鍵帽、短行程 | Breeze48 | 4 × 12，Choc V1 焊接 | 2 層 1.6 mm | breeze48 定位板，cedar48 底殼 |
| 經常換 MX 軸 | Swap12、Swap48 | 背焊熱插拔軸座 | 2 層 1.6 mm | cedar12、cedar48 |
| 可調觸發 | Flux12、Flux48 | 背面線性霍爾感測器 | 4 層 1.2 mm | cedar12、cedar48 |
| 磁軸搭配標準鍵帽 | Flux61 | 60% ANSI 錯列，逐鍵感測 | 4 層 1.2 mm | flux61 |
| 60% 精簡型 | Classic61 | ANSI 錯列，五腳 MX | 4 層 1.6 mm | classic61 |
| 獨立方向與功能鍵 | Classic87 | ANSI TKL，五腳 MX | 4 層 1.6 mm | classic87 |
| 辦公及數字輸入 | Classic104 | ANSI 全尺寸，五腳 MX | 4 層 1.6 mm | classic104 |
| 手指錯列與弧形拇指鍵 | Grove42 | 左右各 18 + 3，五腳 MX，平放或 5°、10° 斜座 | 2 張 2 層 1.6 mm | grove42l、grove42r |
| 左右分體 | Duo48 | 左右各 4 × 6，MX 焊接 | 2 張 2 層 1.6 mm | duo48l、duo48r |
| 無機械按鍵 | Touch12 | 3 × 4，自電容電極 | 2 層 1.6 mm | cedar12 底殼，不裝定位板 |

型號後的數字是實體按鍵數。各款的 1u 間距均為 19.05 mm。Classic 三款和 Flux61 是美式錯列，Grove42 採手指分列與拇指弧形排列，其餘採格狀排列。Cedar60 是 60 顆等寬鍵。格狀鍵盤可用等寬 1u 鍵帽，採購前請核對軸心介面及數量。Breeze48 也使用 19.05 mm 間距，須配 Choc V1 專用鍵帽。Touch12 不需要軸體、鍵帽或二極體。

## 檔案和方向

- 從[改鍵工坊](https://bally65.github.io/cedar-keyboards/)選型號下載套件。解開後看 `electronics/<型號>/BOM.csv`。Duo48 與 Grove42 各自的兩個子目錄合起來才是一把。
- 開啟同名 `.kicad_pro`。PCB 的 `F.Cu` 是鍵帽面，USB 朝遠離使用者的方向。控制板元件面向上。Classic 三款和 Flux61 的控制板見下節。其他版本使用 [Adafruit KB2040 #5302](https://learn.adafruit.com/adafruit-kb2040/pinouts) 和兩排 13 針、2.54 mm 排針，兩排中心相距 15.24 mm。請核對頂端左邊 D+、右邊 D−。其他 Pro Micro 外形控制板的腳序可能不同。
- 焊前用實體控制板核對 USB、排針與按鍵方向。KB2040 的 D+、D−、RAW 和 RESET 在載板上不接訊號。供電和 USB 由控制板負責。數位矩陣是被動開關，只有磁軸版使用控制板的 3V3 電源。Touch12 另使用 GND。
- `*-fab.zip` 提供 Gerber 和分開的金屬化、非金屬化鑽孔。板廠需要確認層數、厚度與孔徑。請勿混用不同型號的鋼網或座標檔。背面貼裝檔請先核對座標鏡射、旋轉及元件第一腳。
- 先以 1:1 輸出定位板，量至少兩組 19.05 mm 中心距。檢查軸體扣位、帽距、螺絲、USB 線頭。切割公差與材料回彈會影響卡扣力。

## 先用紙檢查尺寸

工坊的「原尺寸 A4 圖」和套件內的 `型號-fit.pdf` 為同一份檔案。用 A4 橫式、實際大小 100% 列印，取消縮放和符合頁面。先確認左側與下方標尺都為 100 mm，再比對控制板排針、軸腳、平衡桿和固定孔。孔位讀自製造用鑽孔檔。虛線是按鍵外形參考，不能當作切割線。

- Classic 三款與 Flux61 各兩頁，將左、右兩頁上下的十字線對準，圖面重疊 12 mm。先裁掉遮住另一頁的白邊。
- Duo48 和 Grove42 的兩頁分別是兩張獨立 PCB，照各自的圖檢查。其餘各款一頁。
- 下單時使用 `*-fab.zip`。定位板使用對應的 `*_cut.dxf`。紙張只能先排查尺寸問題。

## Classic 與 Flux61 的控制板

這四款採[第一代 Raspberry Pi Pico（RP2040）](https://datasheets.raspberrypi.com/pico/pico-datasheet.pdf#page=7)，介面是 Micro-USB。模組 21 × 51 mm，兩排各 20 針，針距 2.54 mm，兩排中心相距 17.78 mm。USB 朝上時，左上是第 1 腳 GP0，右上是第 40 腳 VBUS。將 BOOTSEL 按鈕朝上，使用直排針。模組的板邊和 USB 接頭應朝後方缺口。不要代換成 Pico W、Pico 2 或 KB2040。

四款都用軸心置中的 6.25u 空白鍵、左右 Shift 2.25u 和 2.75u、單行 Enter 2.25u、Backspace 2u，以及七顆 1.25u 底列修飾鍵。先安裝 Cherry 型 PCB 平衡桿，每把需要 1 組 6.25u 和 4 組 2u。Classic104 的數字區還要 3 組 2u，其中加號和 Enter 為直向。6.25u 兩側中心距為 100 mm，其餘為 23.8 mm。使用絕緣墊片，確認鎖附零件不磨到線路。先試裝再焊。

**Classic** 使用 1.6 mm PCB 和五腳 PCB 固定式 MX 軸，省去定位板。先讓軸體緊貼板面，在每顆軸上先焊一腳，調整平整度和長鍵手感後再焊另一腳。四層全為訊號層，依序為正面短接、內層列、內層欄、背面欄。不要把內層改為電源平面。每一實體排分成左右兩組共用 11 條欄線，掃描位置會跳號。軟體已依 SW 編號轉換，不能直接按第幾列、第幾欄推算 JSON 項次。

**Flux61** 的 1.2 mm PCB 需使用支援該厚度的 PCB 平衡桿，或該平衡桿原廠供應的薄板墊片。搭配套件內的非磁性定位板。十個平衡桿避空窗為 7 × 16.5 mm，中心朝使用者側偏移 0.4 mm，屬試配值。驗證桿體、鋼絲回彈及磁鐵附近金屬的影響。GP0 至 GP20 控制 21 組感測器，GP28、GP27、GP26 讀取三路 ADC。63 個組合中的第 41 和 55 號為空位，編號從 0 起算。校正與改鍵工具只使用 61 個實際 SW 編號。磁軸的電源層順序見下節。

**預設操作**　按住 Fn 1 加 H、J、K、L 對應左、下、上、右。按住 Fn 1 加 1 至 0、減號、等號對應 F1 到 F12。Fn 1 加 Esc 可輸入反引號。Fn 2 配合 Z、X、C、V 是 Ctrl 快捷鍵。Classic104 數字區採獨立 USB 數字鍵碼，系統的 Num Lock 會影響輸入。

## 各系列焊接

**Cedar、Duo、Swap、Breeze、Classic**　每鍵一顆 1N4148，軸向 DO-35，腳距 7.62 mm，裝在電路板背面。色環對準板上 K 和粗線。電路方向為 C 欄 → 開關 → 二極體 A → 二極體 K → R 列。Breeze 的二極體方向與 MX 不同，一律以 K 為準。有定位板的焊接款應先將軸扣在定位板，再裝到 PCB 焊接。先插一排測試接觸與平整度。

**Swap**　背面先焊 [Kailh CPG151101S11](https://www.kailhswitch.com/Content/upload/pdf/201815927/PG151101S11.pdf) 尺寸的 MX 軸座。兩個接腳孔設計直徑 3.05 mm。先比對手上的軸座凸柱和焊片位置。拔插時斷電並托住軸座。熱插拔只適用於對應 MX 軸體。

**Grove42**　請先閱讀[專屬製作手冊](https://github.com/bally65/cedar-keyboards/blob/main/GROVE42.zh-TW.md)。試手型用 Grove42-layout.pdf 直印，孔位用 Grove42-fit.pdf 橫印。弧形掌托和斜座請使用相符的 Rev D 檔案。左右各 21 鍵，平放時加腳墊，搭配斜座時先移除腳墊。與 Duo48 的韌體不通用。

**Duo48 與 Grove42**　左半部沒有控制器，USB 只接右半部。兩側 J1 是間距 2.54 mm 的單排 10 針直立排針，使用短的 1 對 1 母對母平排線。斷電接線，方形焊盤和「1」標記互接。1–6 腳為 C0–C5，7–10 腳為 R0–R3。兩端都是訊號，不能接 USB、TRRS 或電源。從短線開始做雜訊、接頭拉力和兩側組合鍵測試。

**Touch12**　12 個電極在正面防焊層下，每片另配 1 MΩ 0603 下拉電阻。確認板廠保留覆蓋電極的防焊層並蓋住過孔。上電和重新載入時保持手指離開。環境濕度、線長、裝飾膜和接地方式會改變靈敏度，先測最靠近與最遠的觸控區。不要把厚金屬板覆蓋在上面。

**Flux 磁軸**　建議熟悉小型表面貼裝的使用者先做 Flux12。依 [Gateron Magnetic Jade Pro 規格第 7 頁](https://www.gateron.com/u_file/2505/21/file/GateronMagneticJadeProSwitchKS-20TF10B045NW-Y106PRO1.pdf#page=7) 規劃 1.2 mm PCB、兩定位孔與朝下的 N 極。採 [TI TMAG5253BA4IQDMRR](https://www.ti.com/lit/ds/symlink/tmag5253.pdf) 線性雙極性感測器，DMR X2SON。感測器在背面，從背面看第一腳在左上，焊接中心散熱墊，中心墊保持電氣隔離。每鍵一顆 100 nF，另有一顆 4.7 µF 和每欄 10 kΩ 的 EN 下拉。四層順序為 F.Cu、GND、3V3、B.Cu。勿改成兩層送廠。

每次只開一欄，其餘欄輸出高阻抗，按列共用類比輸入。行程是 ADC 訊號的正規化比例，磁場與行程通常不成線性。韌體留了 10 µs 的換欄間隔，在使能後等待 80 µs，再丟棄每路第一個 ADC 樣本。這些是初始軟體參數。請量測共享輸出釋放、負載電容、穩定時間、串擾、滿行程飽和和溫漂。不要用這些等待值推算實體回報率。

## 機構與鎖附

1. `mechanical/` 裡的 STEP 可修改實體。定位板的 `*_cut.dxf` 使用毫米，含方孔、固定孔與控制板缺口。雷切前先試小片。附定位板的 MX 和磁軸為 1.5 mm 非磁性定位板、14.0 mm 方孔、3.5 mm 隔柱。Choc V1 試配為 1.2 mm、13.95 mm 方孔、1.0 mm 隔柱。
2. 底殼底板 3 mm，支柱高 6 mm，四周名義間隙每側 0.5 mm。底部朝下列印，孔與支柱為 M3 通孔設計。各層之間用絕緣墊與尼龍隔柱。用螺絲量完堆疊再選長度，MX 建議先試 M3 × 20，Breeze 先試 M3 × 18，Touch 和 Classic 先試 M3 × 14。螺帽和外露螺牙朝桌面，腳墊要比突出量高。
3. 12 欄大板有一體式底殼，另附可選的左右分件 STL。分件是平接縫，用整張 PCB 和定位板共同鎖固。分件底殼仍然使用完整的一張 PCB，Duo48 和 Grove42 則各用兩張獨立電路板。Classic 和 Flux61 另提供左、中、右三段底殼 STL，平接後使用一整張 PCB 對位鎖固。請勿分割 PCB 或定位板。
4. 壓到底檢查鍵帽互不碰撞，焊腳、磁軸零件與金屬固定件互不干涉。通電前用萬用表檢查 VCC 和 GND 沒有短路。

## 安裝與改鍵

1. 先備份控制板原有檔案。Classic 與 Flux61 使用 [Pico 版 UF2](https://circuitpython.org/board/raspberry_pi_pico/)，其他使用 [KB2040 版 UF2](https://circuitpython.org/board/adafruit_kb2040/)。使用可傳輸資料的 USB 線，按住 BOOTSEL 或 BOOT 接電進入開機載入器，再將對應的 UF2 複製到出現的磁碟。韌體會檢查控制板識別碼，無法自動判別接上哪張載板。
2. 將韌體壓縮包 `CIRCUITPY/` 裡的五個檔案，或完整套件的 `firmware/CIRCUITPY/` 內容，複製到實體 CIRCUITPY 磁碟的最上層。先複製 engine.py、scanner.py、hardware.py、keymap.json，最後放 code.py。程式使用內建 USB HID 介面，不必另裝第三方 HID 函式庫。
3. 開啟改鍵工坊，確認型號，選主層、Fn 1 或 Fn 2，再點一個鍵帽和想要的功能。要移動 Fn，請在主層先指定新位置，再改舊位置。FN 鍵在三層共用。按住兩個 Fn 時，最後按下的層優先。透明鍵會往下層尋找。
4. 用試打區檢查後，下載 `keymap.json` 並替換磁碟上的同名檔。若瀏覽器自動加編號，請改回原名。所有鍵先放開再等重新載入。若設定無效，回復原型號韌體包中的設定。網頁試打僅模擬部分美式鍵位，系統快捷鍵只顯示按法。
5. 預設是標準 USB 六鍵報告，另有修飾鍵。GUI 在 Mac 是 Command，在 Windows 是 Windows 鍵。快捷鍵區可將 Ctrl+C 換成 GUI+C。鍵盤送出 US HID usage，中文輸入由作業系統的輸入法負責。網頁配色只是預覽。

## 選用的裝配檢查

完整套件的 `optional/bench.py` 供首件測試使用。先把符合型號的 `scanner.py`、`hardware.py` 複製到 CIRCUITPY。備份原本的 `code.py`，把 `bench.py` 複製成磁碟上的 `code.py`。開啟 CircuitPython 序列終端並重設，送 Y 開始，Q 中止。測試結束後放回原本的五個韌體檔。

- 數位與觸控款依序按下再放開，核對終端回報的位置與 A4 圖的 SW 或 TP 編號。開始前先放開所有鍵。事件溢位需重測。
- 磁軸款保持靜止三秒，再依序逐顆壓到底並放開。程式顯示 64 次含檢查的掃描總時間、靜止範圍和訊號差。無法跨過門檻的鍵可按 Q 停止並檢查方向、焊點和腳序。測試門檻是初始工程值，掃描時間包含程式處理，不能推算 USB 延遲。
- 測試程式只經序列埠顯示位置或讀值，不送出鍵盤事件，也不寫入校正記憶體。裝配檢查無法取代後續校正。

## Flux 首次校正

使用支援 CircuitPython 的序列終端，重設控制板，保持所有鍵放開。當序列畫面提示時傳送 `Y`。先維持 3 秒靜止，程式會量測基線。照左上到右下的順序，把每鍵完整按到底再放開。看清單裡哪些鍵還沒達到最低訊號差。全部完成且放開後傳送 `S`。程式會讀回並核對校正紀錄。新板未完成此流程不會打字。

- 重校時，重設後在序列提示的兩秒內傳 `C`，再按上述流程。傳 `Q` 放棄。校正紀錄保存在 microcontroller.nvm 起始區段，Flux12 佔 63 bytes、Flux48 佔 207 bytes、Flux61 佔 259 bytes。若內有其他程式的資料先備份，韌體會拒絕覆寫無法辨識的使用中區段。
- 預設按壓達 48% 觸發，回到 31% 釋放。打開快速觸發後，第一次仍需 48%，之後根據手指轉向的峰值或谷值計算相對變化，初始差值為 12%。連續兩個掃描樣本才承認狀態轉換，接近零點時解除快速重觸發。可按需要加大差值減少抖動。
- 要單獨調 W，在工坊點 W，再勾選「單獨調整」。例如將 W 初次觸發調至 40%，打開快速觸發。未設例外的鍵繼續沿用共用設定。鍵帽上的青色短線標示獨立設定。取消勾選即回復共用值。設定跟著實體位置，三層共用。舊版韌體需更新整組五個檔案才能套用逐鍵參數。
- 若觸發不穩，先看是否有磁極、軸距、焊接、感測器料號、ADC 飽和或其他鍵干擾。確認後再改閾值。網頁的試按滑桿只顯示門檻邏輯。

## 實作查核依據

- [Pico 腳位與電力規格](https://datasheets.raspberrypi.com/pico/pico-datasheet.pdf)、[CircuitPython Pico 腳位定義](https://github.com/adafruit/circuitpython/blob/main/ports/raspberrypi/boards/raspberry_pi_pico/pins.c)
- [PCB 平衡桿尺寸](https://www.xemstudio.com/objects/cherry-mx-pcb-mount-stabilizers/)、[KiCad 6.25u 孔距參考](https://github.com/KiCad/kicad-footprints/blob/master/Button_Switch_Keyboard.pretty/SW_Cherry_MX_6.25u_PCB.kicad_mod)、[薄板墊片規格例 TX AP Screw-in](https://divinikey.com/products/tx-ap-screw-in-stabilizers?variant=40546761343041)
- [KB2040 原廠板檔](https://github.com/adafruit/Adafruit-KB2040-PCB) 和 [CircuitPython 的 KB2040 腳位定義](https://github.com/adafruit/circuitpython/blob/main/ports/raspberrypi/boards/adafruit_kb2040/pins.c)
- [MX 1u 的 KiCad 參考尺寸](https://github.com/KiCad/kicad-footprints/blob/master/Button_Switch_Keyboard.pretty/SW_Cherry_MX_1.00u_PCB.kicad_mod)、[MX 板材與高度](https://wiki.ai03.com/books/case-and-plate-design/page/switch-dimensions-and-physical-specifications/revisions/97)、[Kailh Choc V1 原廠圖](https://cdn-shop.adafruit.com/product-files/5114/5114_CPG135001D03.pdf)
- [Kailh 熱插拔軸座焊片參照](https://github.com/keebio/Hybrid-Switches.pretty/blob/master/MX-Hotswap-1u-Antishear.kicad_mod)、[KB2040 觸控說明](https://learn.adafruit.com/adafruit-kb2040/capacitive-touch)、[TI 鍵盤位置感測應用](https://www.ti.com/lit/an/slya093/slya093.pdf)
- [鍵盤矩陣 API](https://docs.circuitpython.org/en/latest/shared-bindings/keypad/) 和 [USB HID API](https://docs.circuitpython.org/en/latest/shared-bindings/usb_hid/)
