# Grove42 Snap　凹面、雙 USB-C、熱插拔

[試換一顆軸](https://bally65.github.io/cedar-keyboards/snap.html)　·　[調掌托與間距](https://bally65.github.io/cedar-keyboards/slide.html)　·　[下載完整套件](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Snap-kit.zip)　·　[換軸卡](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Snap-quick.pdf)

**預組交付時，使用者可以免焊換軸。** 這裡公開可修改的工程原型，目前沒有現貨、代工承諾或實機測試結果。只買兩張裸板仍需貼片、焊接及整機組裝。

## 第一次使用

1. 放好兩側，將兩條可傳資料的 USB-C 線分別接電腦或同一個集線器的下行資料埠。兩半均是 USB 裝置，不可直接互接。外殼後方只有資料線，主控、排針與四支固定螺絲藏在同色護蓋內。
2. 預組版應已載好韌體。按住左 Fn 1 加 Q 至 T 是 1 至 5。右 Fn 2 先短按，放開後 220 ms 內再按住，配 Y 至 P 是 6 至 0。右 Fn 2 直接按住加 H、J、K、L 是四個方向。
3. 要同時在左右手用同一層，可按兩側的本機 Fn，或按 [雙 USB-C 說明](https://github.com/bally65/cedar-keyboards/blob/main/TYPEC.zh-TW.md) 啟用電腦端的 Fn 同步。一般操作不用常駐程式。改鍵後將同一份 keymap.json 寫到兩側，左右 hardware.py 要分開。

## 更換一顆軸

先拔兩條 USB-C，扶住底殼。用拔帽器沿著這顆鍵的軸線取下鍵帽，再用拔軸器夾住前後卡扣，沿著同一方向拔出。手邊沒空間時先移開相鄰鍵帽。檢查新軸的兩支金屬腳是否筆直，對準中央柱及其餘定位柱。輕壓就位，裝回鍵帽後通電試按。遇到阻力、金屬腳彎折或插座移動就停下。請勿從側面撬起軸座。

軸座為 Kailh CPG151101S11。只用兩個金屬接腳、底部定位柱及 1.5 mm 定位架卡扣相符的三腳或五腳 MX 機械軸。磁軸、光軸、Choc 矮軸不適用。直接壓合過寬的接腳可能損壞插座。不同品牌先試一顆。

## 手掌如何調

| 需要調的部位 | 調整時間與方法 |
| --- | --- |
| 兩手距離與外轉 | 裸機可自由擺放。加裝 Slide 可沿直槽滑動、繞弧槽轉動再鎖緊 |
| 掌心支撐點 | Slide 的凹面掌托可前後移 22 mm，橫向有三個位置 |
| 內側抬高 | Snap 用平放腳墊或 5°、10° 托架。Slide 有五種托架，兩套托架安裝方式不同 |
| 四個指列的曲率與拇指角 | 要在做板前決定。Arc 手型設定可送進 Snap 製圖程式 |
| 同一手的開關中心距 | 目前固定。不能直接推移補強區或折軟板改鍵距 |

## 交給製作者

使用同一次輸出的兩張板、補強圖、上架、底托、格架、墊框和護蓋。另選標準底殼或 Slide 改裝底殼。標準套件中的掌托底殼與舊版共用，控制區端口改由主控架高配合護蓋的後側開口。請參照 [工廠說明](https://github.com/bally65/cedar-keyboards/blob/main/hardware/snap/ORDER.md)、Snap-BOM.csv、QC.csv 和六頁圖解。G 版不能在舊焊接板直接加裝軸座。

- 每側 21 顆熱插拔軸座與 21 顆二極體都要預焊。兩手共 168 個貼片焊點，另有兩顆主控與排針。沒有逐鍵的飛線與跨手排線。
- 每鍵上方四個限位面，下方有避開金屬觸片的承力柱與絕緣墊。底殼內的格架支撐底托。使用者換軸時不用拆底殼。支點、插拔力和抗剝離能力都需實機驗證。
- 固定主控前完成韌體寫入。每顆護蓋共四個底面 Ø1.60 mm 導孔，製作者需攻 M2 × 0.4 盲牙，至少 3.4 mm 有效牙深。拆蓋需從下方維修，預留維修空間。結構假設使用可攻牙的實心絕緣件，先作試樣。
- 預組時使用同一包內 firmware/L/CIRCUITPY 與 firmware/R/CIRCUITPY，每手七個檔案。請勿使用先前單主控的 Grove42-firmware.zip。鍵帽無印字，圖面上的字樣是預設鍵位示意。

## 變更曲率

從 [弧度工坊](https://bally65.github.io/cedar-keyboards/arc.html) 取得 Grove42-Arc-fit.json。只使用它的手型數字。用 [小型製圖包](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Snap-builder.zip) 內的 START.txt 安裝依賴，以 Python 3.12 和 KiCad CLI 10.0.9 執行。

```sh
python hardware/snap/build.py Grove42-Arc-fit.json --out my-snap
```

輸出包含兩手的 KiCad 專案、光繪、補強片、孔位、貼裝、摺彎表、配套列印件與新手型的原尺寸核對圖。使用新的輸出目錄。標準版手冊第 3、4 頁只適用預設曲率。改手型後請用輸出的 Grove42-Snap-1to1.pdf。列印掌托或換軸不需重新跑製圖程式。
