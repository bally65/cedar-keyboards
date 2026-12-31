# Grove42 Flex • Fabrication review / 軟板製造確認單

**Prototype for engineering review. Not a production authorization.**
工程原型，請回傳製前預覽、補強孔位、疊構及可製造性審查，確認前勿逕行投產。

## Identity and datum / 圖檔識別

Submit Grove42FlexL and Grove42FlexR separately. Each order uses the matching `*-fab.zip` only. The halves have different electrical connections. Do not mirror one side to obtain the other. All supplied layers use the common top view and metric coordinates. The B side carries the SOD123 diodes. KiCad's front side carries the switches, J1 and the right-hand U1.

左右分開處理，每手一片連續軟板，補強片採貼合。光繪與覆蓋膜按共同原點疊合，背面資料由 CAM 處理，不得自行將整板鏡射。成形 STEP 僅作檢視，請依平面 Edge_Cuts 裁形。

| Package member | Intended process |
| --- | --- |
| F_Cu, B_Cu | Two signal layers, no planes. Check matrix isolation and continuity. |
| F_Mask, B_Mask | Coverlay openings with 0.10 mm nominal expansion on each side. Cover vias. |
| B_Paste, B_Silkscreen | Backside stencil for 21 diodes and polarity markings. No lettering on the flexible front. |
| Edge_Cuts | One closed laser profile per hand including the open relief slots. |
| PTH.drl, NPTH.drl | Finished plated and non-plated holes. The plated switch holes are 1.50 mm. |
| fr4t_1.2.gbr | Top stiffener, positive material. Clear flashes are separate relief holes, larger than the FPC holes. |
| job.gbrjob | Stack identification and KiCad layer list. Load the separate reinforcement artwork too. |

F.Adhes in KiCad shows local outlines and relief diameters. Use **fr4t_1.2.gbr** for filled stiffener artwork. Check the clearance circles against FR4-relief.csv. Do not combine the stiffener relief drill diameters with the FPC drills. Vias are covered. The extra reinforcement artwork is not copper, paste or an extra flex layer.

補強圖層深色部分保留材料，清除區是補強片避孔。每側 21 個 14.6 × 14.6 mm 圓角補強區，加一個接頭補強區。左片 119 個、右片 145 個補強避孔。補強孔比相應軟板鍍孔大 0.50 mm、比相應非鍍孔大 0.40 mm，均為直徑差。須控制流膠，禁止堵住鍍孔與定位孔。請確認能達成最窄約 0.58 mm 的補強孔間或孔邊餘料。

### Flat size / 軟板展開外形

For the **standard profile only**, the laser centerline bounding box of each FPC is approximately 150.85 × 120.46 mm. KiCad's plotted job extents include a 0.05 mm outline stroke and therefore read 150.90 × 120.51 mm. The 158 × 124 mm rectangle is the printed deck and reference coordinate envelope. Do not scale the flex to that size. For custom profiles, measure that job's actual Edge_Cuts centerline again.

標準版單手軟板攤平後的切割中心線外接尺寸約 150.85 × 120.46 mm。158 × 124 mm 是立體鍵架的外接範圍。實際板形依 Edge_Cuts 中心線切割，不要縮放。自訂版請重新量自己的圖檔。

## Construction / 疊構

- Target finished thickness 0.12 mm outside reinforcement, yellow PI coverlay, two sides, ENIG. Suggested 25 µm PI core, 18 µm starting copper, rolled annealed if available. In KiCad the nominal finished model uses 20 µm per copper side and 27.5 µm per coverlay, totaling 120 µm. Confirm actual copper after plating, adhesive, neutral axis and finished stack before fabrication.
- Top FR-4 reinforcement addition of nominal 1.20 mm including bond allowance in the assembly model. Nominal thickness at supported areas is 1.32 mm. Confirm effective thickness with cured glue, drill registration and relief alignment. Contact the designer if the supplier's convention quotes FR-4 alone. Keep the adhesive out of through-holes and bend zones. The integral switch seat is 5 mm above each reinforcement face.
- Tracks are 0.20 mm nominal. Smallest via is 0.30 mm drill and 0.60 mm pad. Confirm electric test, edge finishing, panel rails or carrier film and tooling holes outside the delivered contour. Confirm that no fragile slot requires an added tab in a bend. Approve panel layout before adding tooling or breakouts.
- Use a reflow support fixture where needed. Diodes Inc. 1N4148W-7-F, bottom, 21 per hand. **Project pad 1 = anode, pad 2 = cathode / stripe**. Match cathodes.csv and the K mark on silk. Verify the actual tape pocket and rotation in a first-article plot. The component table gives raw KiCad coordinates, not a machine-specific placement recipe.
- The form is static after assembly. The target neutral radius is 8.0 mm. No vias, lands, test pads or stiffener edges inside the 14 bend windows per hand. Do not score, perforate, iron-flat or sharply crease. The fold-map.csv boundaries are guides. Verify forming on a coupon and the real tooling before batch release.

軟板完成厚度目標 0.12 mm。接頭和開關面局部增加 1.2 mm，含膠後實際高度請確認。設計為裝配時成形，固定後由開關本體壓縮行程。請勿把線路板作為每次按鍵都需要撓曲的彈簧。請確認貼裝載具、補強膠、過爐條件、分板和定位公差。貼片機座標和旋轉值須依實際設備和來料核對。

## Origin and references / 依據

The layout, forming equations, controller connections, carrier and plate are Cedar Keys project designs. The keywell concept and flexible wiring have prior examples, including [Dactyl flex boards](https://kbd.news/Dactyl-flex-PCBs-931.html). No external keyboard layouts were imported.

- Board construction options, coverlay windows, minimum bend guidance and reinforcement nomenclature were compared against [JLCPCB flex capabilities](https://jlcpcb.com/capabilities/flex-pcb-capabilities/), [FPC layout recommendations](https://jlcpcb.com/blog/must-know-flex-pcb-tips-45) and [stiffener layer naming](https://jlcpcb.com/help/article/fpc-stiffener-emi-guide). The published rules are starting points. No supplier has approved these files.
- Straight, offset conductors and bend keep-outs follow general guidance in [Minco's flex design guide](https://www.minco.com/wp-content/uploads/Designing-a-Flex-Circuit-for-Flexibility.pdf) and [Sierra Circuits' manufacturing guide](https://www.protoexpress.com/blog/flex-pcb-design-guidelines-for-manufacturing/).
- The diode land sizes and package envelope follow [Diodes Incorporated DS30086](https://www.diodes.com/datasheet/download/1N4148W.pdf#page=4). Verify the selected [MX switch](https://www.cherry.de/fileadmin/media/Industrial/Switch/MX_RED/Data_sheet_MX2A_Red.pdf), [mechanical drawing](https://www.maltron.com/uploads/6/1/2/5/61250099/mx1a_11nn_data_sheet.pdf#page=2) and [KB2040](https://learn.adafruit.com/adafruit-kb2040/pinouts) against actual parts.
