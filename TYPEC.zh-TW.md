# Cedar Keys　USB-C 版

[17 款圖鑑](https://bally65.github.io/cedar-keyboards/gallery.html)　·　[改鍵工坊](https://bally65.github.io/cedar-keyboards/)　·　[型號與檔案對照](https://github.com/bally65/cedar-keyboards/blob/main/hardware/typec/series.csv)

這一版讓每款鍵盤都能使用市售 USB-C 資料線。USB 訊號與連接器都留在原廠主控模組上。沒有自訂接腳順序，也不把開關矩陣接到 Type-C 接腳。所有硬體仍在打樣前階段。

## 收到預組鍵盤

| 拿到的鍵盤 | 連接方式 | 裝配與韌體 |
| --- | --- | --- |
| Grove42 Snap | 兩條 USB-C，各手一條 | 每側一顆 KB2040，左右手檔案不同 |
| Duo48 USB-C | 兩條 USB-C，各手一條 | 兩片完全相同的 Duo24C，左右手檔案不同 |
| Classic61、Classic87、Classic104、Flux61 的 C 版 | 一條 USB-C | Waveshare RP2040-Plus **16MB**，電池座不接 |
| Cedar12、16、48、60、72、Swap12、48、Breeze48、Flux12、48、Touch12 | 一條 USB-C | 既有 KB2040 版本已支援 USB-C |

先把桌面上的間距和角度調好，資料線留一段鬆弛，再接上電腦。分體版可直接接電腦兩個資料埠。需要一條線進電腦時，將兩手接到同一個有兩個下行 USB-C **資料埠**的集線器，再用它的上行線接電腦。像 [Belkin AVC018](https://www.belkin.com/sg/p/usb-c-to-4-port-usb-c-hub/AVC018btBK.html) 是這類產品的例子，尚未搭配實機測試。左右手都當 USB 裝置，不互接、不用被動分線或單純充電線。理線時固定外皮，保留原廠成形的插頭與護套。

## 分體版的按鍵

- 插上後，系統看見兩把 USB 鍵盤。兩手可分別使用，不用裝驅動或背景程式。左右各保留至少一顆 Fn。
- 按住本側 Fn 使用標示的功能層。短按並放開 Fn，在 220 毫秒內再按住同一顆，就能暫用另一層。第一次短按也必須在 220 毫秒內完成，期間不要按別的鍵。
- Grove42 預設左手 Fn 1 加 Q、W、E、R、T 為 1、2、3、4、5。右手先點再按住 Fn 2，加 Y、U、I、O、P 為 6、7、8、9、0。直接按住右 Fn 2 加 H、J、K、L 是左、下、上、右。Duo48 保留自己的鍵位。
- 改鍵時先備份，把同一份完整的 keymap.json 各複製一次到左右磁碟根目錄。hardware.py 必須保留各手版本。網頁點選試打採完整鍵圖，跨手 Fn 效果需開啟下方同步工具。不同系統合併兩把鍵盤的修飾鍵、同鍵重複、登入畫面或遊戲行為可能不同。

### 選用跨手 Fn

電腦端的 fn_link.py 只轉送 Fn 1 與 Fn 2 的開關狀態，不讀 HID、鍵碼或輸入內容。打字時程式須留在前景終端機執行。先分別插拔確認兩邊新增的 **CDC data** 埠，避開 CircuitPython 主控台。程式只有在收到兩份正確型號及手別的訊息後才開始轉送，按 Ctrl+C 可結束。以下指令在解壓後的韌體資料夾執行，代入實際左右資料埠名稱。Duo48 請把 42 改成 48。

```sh
python3 -m pip install pyserial
python3 -m serial.tools.list_ports -v
python3 optional/fn_link.py 42 LEFT_DATA_PORT RIGHT_DATA_PORT
```

跨手時先按好 Fn 再按另一側按鍵。兩側保留獨立 HID 報告，同步程式並不合併鍵盤。每 35 毫秒刷新一次狀態，狀態變動時嘗試立即傳送。失聯約 180 毫秒後清除對側 Fn，當前按鍵放開時仍使用原始按下紀錄。這是韌體設定值，尚無硬體延遲實測。

## 製作或更換主控

1. 依實際板號下載整套檔案。預組版由製作者先焊接主控、準備韌體並試用。舊式 Pico、Duo48 被動左板及 Grove42 舊主從版不能只靠換線變成雙 USB-C 版。舊版套件保留供維修。
2. 裝 [KB2040 專用 CircuitPython](https://circuitpython.org/board/adafruit_kb2040/) 或 [Waveshare RP2040-Plus 16MB 專用 CircuitPython](https://circuitpython.org/board/waveshare_rp2040_plus_16mb/)。使用相容的 11 系列。USB 朝後，主控元件朝上。單機版本用 CIRCUITPY 中五份檔案，雙機版用 L/CIRCUITPY 與 R/CIRCUITPY 各七份。每次只接一手，備份後先寫 hardware.py，最後寫 code.py，安全退出再重新上電，讓 boot.py 套用。不要用安裝目錄取代磁碟根目錄。
3. Classic 與 Flux61 的 USB-C 版用兩排 20 針、腳距 2.54 mm、排距 17.78 mm 的 [RP2040-Plus 模組](https://docs.waveshare.com/RP2040-Plus)。核對 [USB-C、電源及接腳圖](https://files.waveshare.com/upload/d/d1/RP2040_Plus.pdf)。左上腳 1 對 GP0。21 × 51 mm 板背留絕緣空隙，電池座保持空接。模組直接供電，勿再向 VBUS、VSYS 或 3V3 餵入電源。圖中 Pico 符號名僅表示排針編號。PCB 上的值與套件 BOM 指定 Plus 16MB。確認板邊插拔空間與平衡桿，再焊整排。
4. Duo48 USB-C 要做 **兩份** Duo24C，含兩片標為 duo48r 的定位板與底殼。兩片正面朝上、USB 朝後，不能鏡射。每張材料表均為單手數量，PCB 的 SW1 到 SW24 依各手韌體轉成全鍵盤位置。機械軸仍需由製作者預焊。左右電路之間沒有排線或電源線。Snap 則按其專屬手冊製作。
5. Classic 採五腳 MX 直焊。Flux61 需搭配 1.2 mm 電路板、磁軸、非磁性定位板與合適的平衡桿，依 [磁軸程序](https://github.com/bally65/cedar-keyboards/blob/main/BUILD.zh-TW.md) 校正。換主控或感測器後要重新量測。其餘型號按各自套件製作。
6. 首件需測 USB 正反插、冷啟動、喚醒、拔線、本側 Fn、兩手同按及集線器枚舉。核對實際峰值與持續用電、插頭外殼和 USB 供電品質。電路檢查和韌體模擬無法替代這些工作。
