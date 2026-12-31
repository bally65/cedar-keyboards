# Cedar Keys

[17 款鍵盤圖鑑 · Gallery](https://bally65.github.io/cedar-keyboards/gallery.html)　·　[改鍵工坊 · Keymap Studio](https://bally65.github.io/cedar-keyboards/?model=Grove42)　·　[繁體中文組裝手冊](BUILD.zh-TW.md)　·　[English build guide](BUILD.md)　·　[Downloads](https://github.com/bally65/cedar-keyboards/releases/latest)

**17 款有線鍵盤的開源設計。** 選一把鍵盤就能試排三層鍵位、下載韌體、列印原尺寸核對圖或取得整套硬體設計檔。Flux 系列可為每一顆磁軸單獨設定觸發、釋放和快速觸發。

**Rev F · Engineering prototypes.** The collection includes three Hall-effect designs, three traditional ANSI MX sizes, ortholinear boards, hot-swap and low-profile versions, two split keyboards and a capacitive touch pad. Every kit includes editable KiCad files, a bill of materials, production plots, enclosure CAD, a 1:1 A4 fit sheet, CircuitPython firmware and an optional serial input test.

## Grove42 Flex · 每隻手一片凹面軟板

[操作 3D 走線圖 · Interactive circuit](https://bally65.github.io/cedar-keyboards/flex.html) · [1:1 試折紙樣](docs/downloads/Grove42-Flex-paper.pdf) · [五頁圖解](docs/downloads/Grove42-Flex-guide.pdf) · [完整套件](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-kit.zip)

![Grove42 Flex exploded assembly with the continuous amber circuit, green backers, deck and forming bed](docs/images/Grove42-Flex-stack.png)

左手與右手各有一片雙層聚醯亞胺軟板。每片連接 21 顆按鍵，只有鍵間的 14 個區段要彎曲。每個開關下方黏合 FR-4 補強片，上蓋固定軸體，底托支撐軟板。原本要剪的 84 條短線全數省去，保留 84 個直接焊接的開關接腳，以及兩手之間的一條十芯排線。

[中文手冊](FLEX.zh-TW.md) · [English guide](FLEX.md) · [Board sources and verification](hardware/flex/) · [Flex board files](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-FPC.zip) · [Printable parts](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-print.zip) · [Small custom builder](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-builder.zip)

![Solder-side render of the formed flex circuit with the traces emphasized](docs/images/Grove42-Flex-foil.png)

**Which Grove42 kit fits your build?** Flex uses one shaped circuit per hand. Arc adapts a rigid board with two insulated wires per switch. The flat version mounts switches directly on rigid boards. They share one controller layout, firmware and keymap editor. Use a matching set of boards and switch decks. Changing finger curvature requires fresh Flex artwork, decks and forming beds.

All designs are unbuilt prototypes. Before fabrication, review the [top reinforcement, coverlay and diode notes](hardware/flex/FAB-NOTES.md) with a flex supplier. The pictures show CAD renders. Manufacturing tolerances, durability, comfort and switch retention still need samples.

![Grove42 Flex on 5 degree cradles](docs/images/Grove42-Flex-assembly.png)

## Grove42 Arc · 十指凹面鍵區

[開啟 3D 弧度工坊 · Keywell studio](https://bally65.github.io/cedar-keyboards/arc.html) · [試按架 ZIP](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Arc-print-test.zip) · [原尺寸紙樣](docs/downloads/Grove42-Arc-layout.pdf) · [接線圖](docs/downloads/Grove42-Arc-guide.pdf) · [完整套件](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Arc-kit.zip)

![Grove42 Arc concave finger columns and thumb cluster](docs/images/Grove42-Arc-well.png)

把食指放在 F，伸向 R，再彎回 V。三顆按鍵的高度與軸向沿著同一條弧線排列。每手四指可以各選半徑，拇指另外調整扇形兩端的傾角。每顆鍵帽中央還有淺凹面。先試三顆鍵，再決定整把的曲率。預設尺寸用於試配，尚未做實體手感測試。

[中文組裝手冊](ARC.zh-TW.md) · [English build guide](ARC.md) · [已有 Grove42 的改裝包](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Arc-decks.zip) · [機構與檢查結果](hardware/mechanical/Arc) · [下載離線工坊](https://github.com/bally65/cedar-keyboards/releases/download/rev-e/Grove42-Arc-Offline.html)

![The V, F and R switch seats on a three-key test piece](docs/images/Grove42-Arc-column.png)

Arc is a second mechanical option for the same Grove42 electronics. Pick a finger and a hand in the browser, test the 4 mm movement and download the selected three-switch sample. Save the dimensions to rebuild a pair of personal decks. The full kit uses the default geometry. Both sides keep the Rev D trays and optional cradles. **Each tilted switch needs two insulated wires to the original pads, 84 leads in total.** Follow the Arc bill of materials. The two mounting methods are separate.

![Grove42 Arc with both curved decks on matched 5 degree supports](docs/images/Grove42-Arc.png)

## Grove42 · Rev D 平面鍵區與弧形掌托

[試擺與改鍵](https://bally65.github.io/cedar-keyboards/?model=Grove42) · [兩頁原尺寸試放圖](docs/downloads/Grove42-layout.pdf) · [中文製作手冊](GROVE42.zh-TW.md) · [English instructions](GROVE42.md) · [Grove42 kit](https://bally65.github.io/cedar-keyboards/downloads/Grove42-kit.zip)

左右各 18 顆錯列手指鍵和 3 顆弧形拇指鍵。兩片獨立底殼可以平放，或搭配 5°、10° 內側抬高斜座。兩側各轉 10°、預留 60 mm 間距、配 5° 斜座時，機構約佔 448 mm 桌寬。請先列印兩頁紙樣確認按鍵是否適合自己。

Rev D 把掌側前緣做成寬 32 mm 的淺凹槽，保留 Rev C 的電路、鍵位與定位板。左右底殼各加深約 48.2 mm，請使用新版斜座。先印試片就能確認轉折和層紋。

[試片 STL](https://bally65.github.io/cedar-keyboards/downloads/Grove42-sample.stl) · [剖面圖](docs/downloads/Grove42-profile.pdf) · [外殼升級包](https://bally65.github.io/cedar-keyboards/downloads/Grove42-shells.zip)

![Grove42 split keyboard on 5 degree cradles](docs/images/Grove42.png)

Grove42 uses staggered columns, six thumb keys and an optional pair of removable cradles. Try the footprint controls before printing. One USB-C controller scans both sides through a ten-wire ribbon. A Mac keymap is included.

![Detail of the rounded palm contour](docs/images/Grove42-detail.png)

Rev D keeps the existing PCB, switch plate and firmware. The 32 mm concave section now blends into the leading edge. Print the 62 mm wide coupon before the two larger trays. Rev D needs matching cradles for tented use.

**未製作實物。** 下方圖片與上圖皆為 CAD 組裝示意，鍵帽及電子零件使用簡化外形。已做檔案和程式測試。首次製作請先試裝軸體、平衡桿與外殼，並實測類比訊號與 USB 行為。No physical boards have been built or characterized. Review the [validation limits](VALIDATION.md) before fabrication.

## 選擇型號 · Choose a board

點型號開啟改鍵工坊。右欄可下載完整單款套件，或單獨取得可列印的尺寸圖。型號後的數字是按鍵數，Cedar60 是 60 個等寬按鍵，Classic61 和 Flux61 採用常見的 60% 錯列配置。

| Model | Layout | Input | Kit & scale drawing |
| --- | --- | --- | --- |
| [Grove42](https://bally65.github.io/cedar-keyboards/?model=Grove42) | 人體工學分體 · 21 + 21 | MX, 0° / 5° / 10° | [Flex](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-kit.zip) · [Arc](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Arc-kit.zip) · [Flat](https://bally65.github.io/cedar-keyboards/downloads/Grove42-kit.zip) · [Arc A4](docs/downloads/Grove42-Arc-layout.pdf) |
| [Flux12](https://bally65.github.io/cedar-keyboards/?model=Flux12) | 磁軸試驗小板 · 3 × 4 | Analog Hall | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Flux12-kit.zip) · [A4](docs/downloads/Flux12-fit.pdf) |
| [Flux48](https://bally65.github.io/cedar-keyboards/?model=Flux48) | 磁軸直列 · 4 × 12 | Analog Hall | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Flux48-kit.zip) · [A4](docs/downloads/Flux48-fit.pdf) |
| [Flux61](https://bally65.github.io/cedar-keyboards/?model=Flux61) | 磁軸錯列 · ANSI 60% | Analog Hall | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Flux61-kit.zip) · [A4](docs/downloads/Flux61-fit.pdf) |
| [Classic61](https://bally65.github.io/cedar-keyboards/?model=Classic61) | 精簡錯列 · ANSI 60% | Soldered MX | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Classic61-kit.zip) · [A4](docs/downloads/Classic61-fit.pdf) |
| [Classic87](https://bally65.github.io/cedar-keyboards/?model=Classic87) | 無數字區 · ANSI TKL | Soldered MX | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Classic87-kit.zip) · [A4](docs/downloads/Classic87-fit.pdf) |
| [Classic104](https://bally65.github.io/cedar-keyboards/?model=Classic104) | 全尺寸 · ANSI full size | Soldered MX | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Classic104-kit.zip) · [A4](docs/downloads/Classic104-fit.pdf) |
| [Cedar12](https://bally65.github.io/cedar-keyboards/?model=Cedar12) | 快捷鍵盤 · 3 × 4 | Soldered MX | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Cedar12-kit.zip) · [A4](docs/downloads/Cedar12-fit.pdf) |
| [Cedar16](https://bally65.github.io/cedar-keyboards/?model=Cedar16) | 數字鍵盤 · 4 × 4 | Soldered MX | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Cedar16-kit.zip) · [A4](docs/downloads/Cedar16-fit.pdf) |
| [Cedar48](https://bally65.github.io/cedar-keyboards/?model=Cedar48) | 精簡直列 · 4 × 12 | Soldered MX | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Cedar48-kit.zip) · [A4](docs/downloads/Cedar48-fit.pdf) |
| [Cedar60](https://bally65.github.io/cedar-keyboards/?model=Cedar60) | 獨立數字列 · 5 × 12 | Soldered MX | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Cedar60-kit.zip) · [A4](docs/downloads/Cedar60-fit.pdf) |
| [Cedar72](https://bally65.github.io/cedar-keyboards/?model=Cedar72) | 含功能鍵列 · 6 × 12 | Soldered MX | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Cedar72-kit.zip) · [A4](docs/downloads/Cedar72-fit.pdf) |
| [Swap12](https://bally65.github.io/cedar-keyboards/?model=Swap12) | 熱插拔試軸 · 3 × 4 | Hot-swap MX | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Swap12-kit.zip) · [A4](docs/downloads/Swap12-fit.pdf) |
| [Swap48](https://bally65.github.io/cedar-keyboards/?model=Swap48) | 熱插拔直列 · 4 × 12 | Hot-swap MX | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Swap48-kit.zip) · [A4](docs/downloads/Swap48-fit.pdf) |
| [Breeze48](https://bally65.github.io/cedar-keyboards/?model=Breeze48) | 矮軸 · Low profile | Choc V1 | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Breeze48-kit.zip) · [A4](docs/downloads/Breeze48-fit.pdf) |
| [Duo48](https://bally65.github.io/cedar-keyboards/?model=Duo48) | 左右分體 · 24 + 24 | MX, passive ribbon | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Duo48-kit.zip) · [A4](docs/downloads/Duo48-fit.pdf) |
| [Touch12](https://bally65.github.io/cedar-keyboards/?model=Touch12) | 電容觸控 · 3 × 4 | Capacitive electrodes | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Touch12-kit.zip) · [A4](docs/downloads/Touch12-fit.pdf) |

![Flux61 staggered magnetic keyboard assembly render](docs/images/Flux61.png)

![Classic104 full-size keyboard render](docs/images/Classic104.png)

## Try a layout

1. Open [Keymap Studio](https://bally65.github.io/cedar-keyboards/) or the [standalone HTML editor](https://github.com/bally65/cedar-keyboards/releases/latest/download/Cedar-Keys-Offline.html). Select a model, then a physical position and its new action. Try typing in the preview. The editor works locally, without a keyboard or an account. The standalone file needs a network connection only for external links and downloads.
2. On Flux boards, select **Tune only** to give one physical switch a separate trigger profile. Its thresholds stay with that switch across layers. The UI uses a percentage of calibrated sensor signal. It cannot infer travel in millimeters.
3. Print the A4 sheet at 100% and measure both 100 mm scales. Check the real components. Classic boards and Flux61 take an original RP2040 Raspberry Pi Pico with Micro-USB. Other models take an Adafruit KB2040 with USB-C. The two controllers use different pinouts.
4. Download the matching firmware or board kit. Install the matching CircuitPython build. Copy the five files inside the model's CIRCUITPY directory to the device. Back up the default keymap and replace it with your downloaded keymap.json. Flux requires serial calibration on first use. See the [installation guide](BUILD.md).

![Duo48 split keyboard render](docs/images/Duo48.png)

## Source, checks and license

- [Electronics](hardware/electrical) includes the parametric physical layouts, switch matrices, routing, local symbols and footprints, editable projects, schematic PDFs and Gerber/Excellon archives. Each board has a saved set of checks. The additional tscircuit model covers the Cedar48 baseline.
- [Mechanical CAD](hardware/mechanical) includes generated STEP, STL, cut-layer DXF for flat plates, and [geometry checks](hardware/mechanical/checks/results.json). Wide trays have printable sections. Only Duo48 and Grove42 have separate left and right PCBs.
- [Firmware](firmware) includes input scanners, per-key calibration, a USB HID engine and a serial-only bench check. [Tools](tools) generate the profiles, printable templates, visual previews and archives.
- [Reproduce the checks](VALIDATION.md) or run the unit tests in a fresh checkout with Python 3.10 or later.

```sh
python3 -B -m unittest discover -s tests -v
```

[MIT](LICENSE) covers this project's original designs, code, drawings and documentation. Component drawings, third-party tools and CircuitPython keep their own licenses. The kits contain no third-party firmware binaries. Product names identify intended interfaces. No manufacturer endorsement is implied.

The Arc and Flex viewers bundle [Three.js](docs/three-LICENSE.txt) under its MIT license. Offline files include the license and use no remote scripts. Network access is needed for downloads and external links.
