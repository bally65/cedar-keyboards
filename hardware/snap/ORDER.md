# Grove42 Snap · 工程樣機詢價及裝配要求

**請先回傳可製造性審查與報價，尚未授權投產。** 先做同批板材、膠層、軸座及回焊條件的單鍵試片。確認後才試做左右各一片。每個成品由廠方完成焊接、裝殼、韌體、按鍵測試及包裝。不可只交裸板或分裝焊接元件。

**Request for quotation and first-article review.** Return a marked stack, finished drilling and placement preview, tolerance budget, tooling plan, yield risks and separate prices for a coupon, a complete pair and any proposed batch. This file does not authorize production or substitution. Both hands are active USB devices with their own upright KB2040. Ship assembled, flashed and tested with the two cables, two pullers and swap card. For a Slide order use its trays, saddle and mount instead of the stock stand and trays.

## 要求回覆的規格

| 製程 | 每側要求 | 驗收資料 |
| --- | --- | --- |
| 軟板 | 雙面 PI 成品 0.12 mm，局部 FR-4 加膠共 1.48 mm，軸座區總厚目標 1.60 mm | 含膠實際厚度、熱循環翹曲、覆蓋膜、材料與彎折治具 |
| 補強 | 正面 21 處開關與一處主控。每側 135 處孔位 | fr4t_1.48.gbr 及 FR4-relief.csv 的疊合預覽。固定孔、端子、軸孔加工順序 |
| 軸座 | 背面 21 顆 CPG151101S11，孔和柱須正確，不能強壓 | 來料尺寸與方向、焊片覆蓋、吸嘴點、挖槽、爐溫和載具 |
| 二極體 | 背面 21 顆 1N4148W-7-F，色環朝 K，焊盤 1 為 A、2 為 K | 對照 cathodes.csv、首件影像及導通測試 |
| 主控 | 開關面各一顆 Adafruit KB2040 #5302。兩個 1 × 13 排針，腳距 2.54 mm，排距 15.24 mm | 載入手別、離板高度、USB 正反插、按鍵和睡眠喚醒 |
| 交付 | 同一組設定的左右 FPC、定位架、底托、格架與護蓋。每側各一片共用墊框 | 實測紀錄、夾具、支墊、插拔力及外觀，核對序號與 QC.csv |

## Drawing control

1. Process Grove42SnapL and Grove42SnapR as separate jobs from the **same** fit export. Use each project's own **-fab.zip**. The standard laser centerline envelopes are L 152.21 × 120.38 and R 150.94 × 121.02 mm. Deck envelope is 158 × 124 mm. Do not scale the FPC. Custom contours come from the corresponding Edge_Cuts centerlines.
2. Fabrication data is in a common top view. Board and socket-map.csv use mm, X right, Y toward the operator. KiCad placements.csv uses positive X, negative board Y and KiCad rotation. Confirm machine rotation and tape orientation. The rear inspection pages in the guide already reflect X. Do not mirror the CAM or placement sources to imitate the booklet.
3. F_Cu and B_Cu carry 0.20 mm signal tracks. F_Mask and B_Mask describe openings with nominal expansion 0.10 mm on each side. Cover vias. Verify ENIG, 25 µm PI core, nominal 20 µm finished copper per side and 27.5 µm coverlay per side including adhesive. Agree the actual stack, neutral axis and formed dimensions with the vendor. B_Paste has 84 apertures per hand. B_Silkscreen carries markings.
4. **fr4t_1.48.gbr** is a separate positive reinforcement drawing. Dark retains material. Clear flashes represent relief. KiCad F.Adhes is an inspection guide. Do not combine these flashes with the FPC drill files. The 1.48 mm includes the cured bond allowance. Treat as a custom RFQ, with no approval from a board house. Do not substitute stock 1.20 or 1.50 mm plates without a new stack and gap review.
5. Per hand the FPC job has 66 plated drills including 40 vias, plus 109 unplated drills. Each switch has five NPTHs that continue concentrically through the bond and stiffener. Finish the matched stack in registration. Keep adhesive out. The main post is Ø4.05, lateral posts Ø1.75 at ±5.08 and both contact sleeves Ø3.05 ±0.05. Use the larger reinforcement reliefs at the 26 header pins (+0.50 diameter) and four mounting holes (+0.40). Confirm the smallest remaining web near 0.44 mm. Inspect 100% of holes before inserting parts.

## Socket reference and trial

Top view centered on a switch, Y toward typist. Sleeve 1 is (+2.54, −5.08), sleeve 2 (−3.81, −2.54). Pad 1 center (+6.09, −5.08) goes to the column. Pad 2 (−7.36, −2.54) goes to the local diode anode. Each land is 2.55 × 2.50 mm. The placement datum (−0.635, −3.81) is a project reference, not a verified suction point. Confirm pads, solder volume, pick point and rotational registration on the first article. The exact land centers, insulating seat, standoff and FPC implementation are project choices. The equipment supplier's stock board drawing does not qualify them.

Measure hole and boss pairs before soldering. Fill **a copy** of factory/measurements.csv for all 42 keys in mm. Columns hole1/2 and boss1/2 are diameters. Use sleeve 1 minus sleeve 2 for both spacing vectors in the local top view (nominal +6.35, −2.54). Report effective cured stack at the island, unshimmed back_gap to the plastic bridge and film including bond. Measure all actuals, never fill the table with nominal values. The receiving screen includes project review limits of ±0.05 for hole spacing components and stack, and ±0.10 for boss vector components. A 3.00 hole and 2.95 boss pair leave only 0.05 mm of total relative translation. A 0.10 mm spacing error would prevent seating. Check rotation, solder coverage and actual fit separately.

```sh
python3 factory/fit_screen.py measurements-filled.csv --out lot-result.csv
```

A blank, incomplete, repeated or non-finite entry must be investigated. A file marked DIMENSIONS ONLY describes a geometric screen. Complete the physical checks independently.

## Build sequence / 裝配

1. Support the unformed flex in a proper reflow fixture. Assemble bottom sockets and diodes, then top USB modules. Check all 168 SMT joints across the pair. No loose switch wiring. Do continuity and polarity inspection before powering, especially adjacent holes on the angled thumb tabs. Keep solder and flux away from spring contacts.
2. Seat the KB2040 on two rows of pin headers, component side up. USB faces the rear, top-left square pad 1. Inspect the 15.24 mm separation, effective module underside height 2.43 mm above reinforcement and exposed pin tails. Use insulating support while plugging in. Program the correct hand before fitting the opaque covers. Confirm slim overmold entry in either orientation. A 12 × 6 mm boot is the design gauge. No USB power, data or CC signals go through inter-hand wiring.
3. Form each hand once against its matching bed and deck. Hold rigid islands flat. Align the fourteen flexible windows with fold-map.csv and use an 8 mm neutral bend radius. Do not cut, crease, twist or flex the board as a spring. Keep the four upper stops above each stiffener. The allowance is 0.12 mm. The switch seat is 5.00 mm above the reinforcement.
4. Select a rigid insulating pad at each socket pedestal from the measured gap. Nominal 3.15 × 2.69 × 0.15 mm centered at (−0.635, −4.605) relative to the key. Leave 0 to 0.05 mm remaining gap without preloading the socket. Never load a spring, termination or solder fillet. Check all contact points on a real component. Keep any adhesive on the insulating post.
5. Fit the 2.00 mm U-shim around each module, opening rearward. Tap each opaque solid lid's four Ø1.60 pilots M2 × 0.4 from below. The blind pilot depth is 4.55 mm. Verify ≥3.4 mm of full thread on a coupon. Use machinable insulating stock. Low-density print infill at the bosses is unsuitable. Before closing the bed, use four M2×10 screws from the underside of the reinforced IO tab through 0.40 mm insulating washers into the lid, nominal engagement 3.0 mm. Stop at binding or any curl. The cover hides the controller and those four fasteners. To service it, lift the deck and remove the bed with the unit unplugged.
6. Place the 5.95 mm insulating support grid inside the tray on its three locator bosses. Check the remaining 0.05 mm bed clearance and actual tray flatness. Use six M3×25 fasteners per side, ≤6.5 mm head/washer diameter, ≤5 mm hardware projection under the tray. Dry-fit 14 mm apertures, 1.50 mm latch lips, cap stems using arc_fit and puller jaw access. Only insert switches with the complete support in place.
7. With USB disconnected fit the 42 switches and chosen caps. Record insertion and extraction force and displacement at the outer, middle and thumb positions on each hand. Inspect after cycles for pad lifting, cracks, bent pins, loosened clips, connector movement, wear and intermittence. Agree mechanical, electrical, ESD, endurance and overload acceptance criteria with the builder before any batch.

## Factory test / 出廠測試

Provision each KB2040 with the appropriate seven files under firmware/L/CIRCUITPY or firmware/R/CIRCUITPY. Eject safely and reconnect. Temporarily copy factory/accept.py as code.py, open that board's serial console, release all switches and send Y. Q stops. Follow the printed SW numbers and hold each chord together before releasing it. Save both reports. A local run checks 21 keys and two chords. It sends no HID while testing. Restore the actual code.py and verify each physical mount against the package using a host computer.

```sh
python3 factory/verify_ready.py LEFT_DRIVE L
python3 factory/verify_ready.py RIGHT_DRIVE R
```

Substitute the actual mount directories. Eject, reconnect and retest USB HID, all keys and both layer gestures. Repeat on a USB data hub and directly attached. Test cross-hand Fn and disconnection separately if that optional relay is supplied. Complete QC.csv, including actual measurements and exceptions. Attach the two-sided quick card.

## References and scope

- [Kaihua CPG151101S11 drawing, Rev B, hosted by Keyboardio](https://github.com/keyboardio/keyswitch_documentation/blob/master/datasheets/Kailh/CPG151101S11.pdf), [Kailh product note](https://www.kailhswitch.com/info/kailh-switch-pcb-hot-swapping-socket-33463528.html) and [socket application drawing](https://www.kailhswitch.com/Content/upload/pdf/201815927/PG151101S11.pdf#page=9). Verify the exact current supplier revision.
- [JLCPCB flex capabilities](https://jlcpcb.com/capabilities/flex-pcb-capabilities/) and [reinforcement guide](https://jlcpcb.com/help/article/fpc-stiffener-emi-guide) inform the RFQ. No vendor has committed to this stack.
- [KB2040 pinout](https://learn.adafruit.com/adafruit-kb2040/pinouts), [Diodes 1N4148W](https://www.diodes.com/datasheet/download/1N4148W.pdf) and [MX dimensions](https://www.maltron.com/uploads/6/1/2/5/61250099/mx1a_11nn_data_sheet.pdf#page=2) guide component selection. Purchased parts use clearance models, not production molds.
