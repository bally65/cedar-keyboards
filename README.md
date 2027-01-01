# Cedar Keys

[17 款鍵盤圖鑑 · Gallery](https://bally65.github.io/cedar-keyboards/gallery.html)　·　[改鍵工坊 · Keymap Studio](https://bally65.github.io/cedar-keyboards/?model=Grove42)　·　[USB-C 製作手冊](TYPEC.zh-TW.md)　·　[English build guide](TYPEC.md)　·　[Downloads](https://github.com/bally65/cedar-keyboards/releases/latest)

**17 款有線鍵盤的開源設計。** 選一把鍵盤就能試排三層鍵位、下載韌體、列印原尺寸核對圖或取得整套硬體設計檔。Flux 系列可為每一顆磁軸單獨設定觸發、釋放和快速觸發。

**Rev I · Engineering prototypes.** The collection includes three Hall-effect designs, three traditional ANSI MX sizes, ortholinear boards, hot-swap and low-profile versions, two split keyboards and a capacitive touch pad. Every recommended keyboard build uses a native USB-C port. See [controller and cable choices](TYPEC.md).

## Grove42 Glide · 滑過護蓋，直接調整音量

[試滑與看內部 · Interactive model](https://bally65.github.io/cedar-keyboards/glide.html)　·　[四頁裝配圖解](docs/downloads/Grove42-Glide-guide.pdf)　·　[中文說明](GLIDE.zh-TW.md)　·　[English](GLIDE.md)

![Dark sloping lens hiding the electrodes on the standard Snap retrofit](docs/images/Grove42-Glide-ink.png)

在螢幕下緣左右滑可以調音量，停住 0.65 秒再滑會調這一手的顯示亮度，原地輕點兩下可切換靜音。護蓋下方的六片電極接到主控空腳。兩手各選 12°、18° 或 24° 斜座，換角度需更換斜座。保留原本的鍵盤電路板，由製作者接線與貼合。

| 下載 | 用途 |
| --- | --- |
| [Glide 整機製作包](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Glide-kit.zip) | 含 Reach 可鎖定的指列、電路、底座、斜面觸控與 3 × 7 韌體 |
| [標準 Snap 加裝包](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Glide-Snap.zip) | 保留 Rev G 軟板，含新上架、觸控護蓋與 4 × 6 韌體，指列固定 |
| [離線工具 ZIP](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Glide-Tools.zip) | 解壓後即可試滑、調指列與改鍵，不連接實體鍵盤 |
| [設計與測試原始檔](hardware/glide/) | 含遮光層及電極圖、接腳、CAD、測試記錄與[韌體](firmware/glide/) |

![Complete adjustable Reach pair fitted with Glide covers](docs/images/Grove42-Glide-pair.png)

A single smooth face covers the OLED and a 29.48 × 7.70 mm capacitive strip on each side. Use one USB-C data port per hand. The six electrodes on each cover tap unused KB2040 pins with individual 1 MΩ pull-downs. Use the correct eleven-file firmware for every hand. These are **unbuilt prototypes**. The pictures are CAD renders. Optical samples, wire routing, signal margins, USB latency, durability and actual typing still need physical checks.

## Grove42 Reach · 手指的位置能改，電路板留著用

[拖動指列 · Try Reach](https://bally65.github.io/cedar-keyboards/reach.html)　·　[改鍵與螢幕預覽 · Remap](https://bally65.github.io/cedar-keyboards/reach-map.html)　·　[七頁圖解](docs/downloads/Grove42-Reach-guide.pdf)　·　[中文手冊](REACH.zh-TW.md)　·　[English](REACH.md)

![Reach split keyboard with thumb groups, two inset OLEDs and two curved palm supports](docs/images/Grove42-Reach-assembly.png)

把左手食指放在 F，試著碰 R 和 V。若三鍵都太遠，鬆開底面兩顆 M3，整列一起移近。若只有 V 不好按，只調近端的弧度，再鎖回兩顆 M2。每側六列手指鍵和一組拇指鍵都可分開調。兩個端座各調 6° 到 18°，同列內鍵距會隨角度改變。預組後可斷電抽換相容的 MX 機械軸。

| 需求 | 下載 | 相容性 |
| --- | --- | --- |
| 初次製作，指列能移動 | [Reach 完整製作包](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Reach-kit.zip) · [電路、機構與驗證](hardware/reach/) | 左右各一片新主板，14 片相同三鍵軟板。做完之後換手型不用重製板子 |
| 沿用標準 Snap，只加螢幕 | [Snap OLED 加裝包](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Snap-OLED.zip) | 保留 Rev G 的兩張軟板和主控。更換有走線槽的上架、護蓋與韌體，鍵距維持固定 |
| 更新 Reach 韌體 | [左右手韌體](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Reach-firmware.zip) · [原始碼](firmware/reach/) | 僅供 Reach。Snap OLED 的掃描接腳不同，請用加裝包內的韌體 |

![An inset status screen in the former blank Snap controller cover](docs/images/Grove42-Reach-oled.png)

Each side has its own rear USB-C data connection and a recessed 128 × 64 OLED behind a flush window. The display shows the hand, Fn layer and held positions. Both controllers remain concealed. Use two host or hub ports. For a new build, start with **one three-key module and one screen stack**. Moving the keys requires the Reach boards once. Only the OLED upgrade reuses standard Snap electronics. The original 42-key layout and the same keymap.json work on both variants.

**尚未實體打樣。** 圖片為 CAD 渲染。先看[首件驗收與料件來源](hardware/reach/ORDER.md)及[設計檢查](VALIDATION.md)，並實測線材、鎖點、插拔力、掌托與螢幕。專案提供原始檔與製作資料，未販售成品。

## Grove42 Snap + Slide · 凹面熱插拔，左右手分開調

[調整間距和掌托 · Live fit](https://bally65.github.io/cedar-keyboards/slide.html)　·　[看換軸 · Switch removal](https://bally65.github.io/cedar-keyboards/snap.html)　·　[設定鍵位](https://bally65.github.io/cedar-keyboards/?model=Grove42)

![Grove42 Slide on the slotted base, two concealed USB controllers and independent palm supports](docs/images/Grove42-Slide-assembly.png)

**想拿到就能用，請委託整機預組。** 每側一顆隱藏式 KB2040，兩條 USB-C 資料線接電腦或集線器。左右手之間無外露排線。42 顆相容的 MX 機械軸可斷電抽換。先由製作者焊好插座、二極體及主控，寫入韌體，裝好支撐件並驗收。此處提供開源製作檔，目前沒有實體成品。

| 要做的事 | 檔案 |
| --- | --- |
| 接線、打字、換軸 | [使用卡](docs/downloads/Grove42-Snap-quick.pdf) · [中文](SNAP.zh-TW.md) · [English](SNAP.md) · [雙手韌體](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Snap-firmware.zip) |
| 完整鍵盤 | [Snap ZIP](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Snap-kit.zip) · [工廠預組包](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Snap-factory.zip) · [裝配圖](docs/downloads/Grove42-Snap-guide.pdf) · [電路與測試](hardware/snap/) |
| 加裝能鎖定的底座 | [Slide ZIP](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Slide-kit.zip) · [鎖點與角度尺](docs/downloads/Grove42-Slide-guide.pdf) · [調整說明](SLIDE.md) · [機構原始碼](hardware/slide/) |
| 製板前改手型 | [曲率設定](https://bally65.github.io/cedar-keyboards/arc.html) · [Snap builder](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Snap-builder.zip) · [原尺寸列印件](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Snap-print.zip) |
| 其他 USB-C 鍵盤 | [17 款對照表](hardware/typec/series.csv) · [電路](hardware/typec/) · [接線與分體 Fn](TYPEC.zh-TW.md) |

![USB-C plug and concealed computer board](docs/images/Grove42-Snap-cover.png)

The Slide option locks spacing and yaw with two clamps per support. Use 0°, 5°, 10°, 15° or 20° shoes. Each curved saddle slides 22 mm with three lateral offsets. The keyboard lifts out of a locating rim. Finger pitch stays fixed. Curvature changes require new matched flex boards and supports. Both hands type without a companion application. Cross-hand Fn uses the optional two-bit relay. The interactive tool saves a local JSON profile and generates an A4 setup card.

The supplied drawings are original project work released under MIT. Commercial switches, components and third-party references retain their own rights. No prototypes, production qualification, safety certification or vendor approval are claimed. Please read the [first-article gates](hardware/snap/ORDER.md) before fabrication. The following older options remain available for service and other builds.

## Grove42 Flex · 每隻手一片凹面軟板

[操作 3D 走線圖 · Interactive circuit](https://bally65.github.io/cedar-keyboards/flex.html) · [1:1 試折紙樣](docs/downloads/Grove42-Flex-paper.pdf) · [五頁圖解](docs/downloads/Grove42-Flex-guide.pdf) · [完整套件](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-kit.zip)

![Grove42 Flex exploded assembly with the continuous amber circuit, green backers, deck and forming bed](docs/images/Grove42-Flex-stack.png)

左手與右手各有一片雙層聚醯亞胺軟板。每片連接 21 顆按鍵，只有鍵間的 14 個區段要彎曲。每個開關下方黏合 FR-4 補強片，上蓋固定軸體，底托支撐軟板。原本要剪的 84 條短線全數省去，保留 84 個直接焊接的開關接腳，以及兩手之間的一條十芯排線。

[中文手冊](FLEX.zh-TW.md) · [English guide](FLEX.md) · [Board sources and verification](hardware/flex/) · [Flex board files](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-FPC.zip) · [Printable parts](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-print.zip) · [Small custom builder](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-builder.zip)

![Solder-side render of the formed flex circuit with the traces emphasized](docs/images/Grove42-Flex-foil.png)

**Which Grove42 kit fits your build?** Flex uses one shaped circuit per hand. Arc adapts a rigid board with two insulated wires per switch. The flat version mounts switches directly on rigid boards. These three earlier builds share one controller layout and firmware. Snap uses two active hands and separate firmware. Use a matching set of boards and switch decks. Changing finger curvature requires fresh Flex artwork, decks and forming beds.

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
| [Grove42](https://bally65.github.io/cedar-keyboards/?model=Grove42) | 人體工學分體 · 21 + 21 | Hot-swap MX · USB-C × 2 | [Glide](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Glide-kit.zip) · [Reach](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Reach-kit.zip) · [Snap](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Snap-kit.zip) · [Slide](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Slide-kit.zip) · [Flex](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-kit.zip) · [Arc](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Arc-kit.zip) · [Flat](https://bally65.github.io/cedar-keyboards/downloads/Grove42-kit.zip) · [Arc A4](docs/downloads/Grove42-Arc-layout.pdf) |
| [Flux12](https://bally65.github.io/cedar-keyboards/?model=Flux12) | 磁軸試驗小板 · 3 × 4 | Analog Hall | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Flux12-kit.zip) · [A4](docs/downloads/Flux12-fit.pdf) |
| [Flux48](https://bally65.github.io/cedar-keyboards/?model=Flux48) | 磁軸直列 · 4 × 12 | Analog Hall | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Flux48-kit.zip) · [A4](docs/downloads/Flux48-fit.pdf) |
| [Flux61](https://bally65.github.io/cedar-keyboards/?model=Flux61) | 磁軸錯列 · ANSI 60% | Analog Hall | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Flux61-TypeC-kit.zip) · [A4](docs/downloads/Flux61-TypeC-fit.pdf) |
| [Classic61](https://bally65.github.io/cedar-keyboards/?model=Classic61) | 精簡錯列 · ANSI 60% | Soldered MX | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Classic61-TypeC-kit.zip) · [A4](docs/downloads/Classic61-TypeC-fit.pdf) |
| [Classic87](https://bally65.github.io/cedar-keyboards/?model=Classic87) | 無數字區 · ANSI TKL | Soldered MX | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Classic87-TypeC-kit.zip) · [A4](docs/downloads/Classic87-TypeC-fit.pdf) |
| [Classic104](https://bally65.github.io/cedar-keyboards/?model=Classic104) | 全尺寸 · ANSI full size | Soldered MX | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Classic104-TypeC-kit.zip) · [A4](docs/downloads/Classic104-TypeC-fit.pdf) |
| [Cedar12](https://bally65.github.io/cedar-keyboards/?model=Cedar12) | 快捷鍵盤 · 3 × 4 | Soldered MX | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Cedar12-kit.zip) · [A4](docs/downloads/Cedar12-fit.pdf) |
| [Cedar16](https://bally65.github.io/cedar-keyboards/?model=Cedar16) | 數字鍵盤 · 4 × 4 | Soldered MX | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Cedar16-kit.zip) · [A4](docs/downloads/Cedar16-fit.pdf) |
| [Cedar48](https://bally65.github.io/cedar-keyboards/?model=Cedar48) | 精簡直列 · 4 × 12 | Soldered MX | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Cedar48-kit.zip) · [A4](docs/downloads/Cedar48-fit.pdf) |
| [Cedar60](https://bally65.github.io/cedar-keyboards/?model=Cedar60) | 獨立數字列 · 5 × 12 | Soldered MX | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Cedar60-kit.zip) · [A4](docs/downloads/Cedar60-fit.pdf) |
| [Cedar72](https://bally65.github.io/cedar-keyboards/?model=Cedar72) | 含功能鍵列 · 6 × 12 | Soldered MX | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Cedar72-kit.zip) · [A4](docs/downloads/Cedar72-fit.pdf) |
| [Swap12](https://bally65.github.io/cedar-keyboards/?model=Swap12) | 熱插拔試軸 · 3 × 4 | Hot-swap MX | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Swap12-kit.zip) · [A4](docs/downloads/Swap12-fit.pdf) |
| [Swap48](https://bally65.github.io/cedar-keyboards/?model=Swap48) | 熱插拔直列 · 4 × 12 | Hot-swap MX | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Swap48-kit.zip) · [A4](docs/downloads/Swap48-fit.pdf) |
| [Breeze48](https://bally65.github.io/cedar-keyboards/?model=Breeze48) | 矮軸 · Low profile | Choc V1 | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Breeze48-kit.zip) · [A4](docs/downloads/Breeze48-fit.pdf) |
| [Duo48](https://bally65.github.io/cedar-keyboards/?model=Duo48) | 左右分體 · 24 + 24 | MX, dual USB-C | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Duo48-TypeC-kit.zip) · [A4](docs/downloads/Duo48-TypeC-fit.pdf) |
| [Touch12](https://bally65.github.io/cedar-keyboards/?model=Touch12) | 電容觸控 · 3 × 4 | Capacitive electrodes | [ZIP](https://bally65.github.io/cedar-keyboards/downloads/Touch12-kit.zip) · [A4](docs/downloads/Touch12-fit.pdf) |

![Flux61 staggered magnetic keyboard assembly render](docs/images/Flux61-TypeC.png)

![Classic104 full-size keyboard render](docs/images/Classic104-TypeC.png)

## Try a layout

1. Open [Keymap Studio](https://bally65.github.io/cedar-keyboards/) or the [standalone HTML editor](https://github.com/bally65/cedar-keyboards/releases/latest/download/Cedar-Keys-Offline.html). Select a model, then a physical position and its new action. Try typing in the preview. The editor works locally, without a keyboard or an account. The standalone file needs a network connection only for external links and downloads.
2. On Flux boards, select **Tune only** to give one physical switch a separate trigger profile. Its thresholds stay with that switch across layers. The UI uses a percentage of calibrated sensor signal. It cannot infer travel in millimeters.
3. Print the A4 sheet at 100% and measure both 100 mm scales. Check the real components. The recommended Classic and Flux61 USB-C builds use Waveshare RP2040-Plus 16MB. Others use KB2040. Confirm the actual board ID and pinout before provisioning.
4. Download the matching firmware or board kit. Install the matching CircuitPython build. Copy the five single-device files, or the seven files from each matching L/R folder for split boards. Back up the default keymap and replace it with your downloaded keymap.json. Flux requires serial calibration on first use. See the [installation guide](TYPEC.md).

![Duo48 split keyboard render](docs/images/Duo48-TypeC.png)

## Source, checks and license

- [Electronics](hardware/electrical) includes the parametric physical layouts, switch matrices, routing, local symbols and footprints, editable projects, schematic PDFs and Gerber/Excellon archives. Each board has a saved set of checks. The additional tscircuit model covers the Cedar48 baseline.
- [Mechanical CAD](hardware/mechanical) includes generated STEP, STL, cut-layer DXF for flat plates, and [geometry checks](hardware/mechanical/checks/results.json). Wide trays have printable sections. Duo48 USB-C uses the same board twice. Grove42 Snap uses handed FPCs.
- [Firmware](firmware) includes input scanners, per-key calibration, a USB HID engine and a serial-only bench check. [Tools](tools) generate the profiles, printable templates, visual previews and archives.
- [Reproduce the checks](VALIDATION.md) or run the unit tests in a fresh checkout with Python 3.10 or later.

```sh
python3 -B -m unittest discover -s tests -v
```

[MIT](LICENSE) covers this project's original designs, code, drawings and documentation. Component drawings, third-party tools and CircuitPython keep their own licenses. The kits contain no third-party firmware binaries. Product names identify intended interfaces. No manufacturer endorsement is implied.

The Arc, Flex, Snap and Slide viewers bundle [Three.js](docs/three-LICENSE.txt) under its MIT license. Offline files include the license and use no remote scripts. Network access is needed for downloads and external links.
