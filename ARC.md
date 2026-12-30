# Grove42 Arc · Build and fit

[Keywell studio](https://bally65.github.io/cedar-keyboards/arc.html) · [Two hand templates](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Arc-layout.pdf) · [Diagrams and wiring](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Arc-guide.pdf) · [Test kit](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Arc-print-test.zip) · [Full kit](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Arc-kit.zip) · [繁體中文](https://github.com/bally65/cedar-keyboards/blob/main/ARC.zh-TW.md)

Put your left index finger on F. Reach forward for R and curl back for V. The three contact points lie on a circular arc. Both end switches lean toward F at rest, and the keys move down along their own tilted axes. Each half has 18 finger keys and a three-key thumb fan. The caps also have a spherical fingertip dish.

**Rev E is an engineering prototype.** No physical sample has been built or tested. The dimensions are starting points for fitting. A real fingertip follows a path shaped by several joints, hand size and posture. A circular guide cannot establish an ideal fit.

## Try three switches

1. Print both pages of Grove42-Arc-layout.pdf on A4 portrait at 100%. Measure the two 100 mm scales, cut out the halves and adjust their spacing and rotation. Rest on A/S/D/F and J/K/L/semicolon. Try Space, Backspace and both Fn keys. These are contact center projections. The outlines and arrows illustrate the key faces and their inward tilt.
2. In the studio, choose a hand, a finger and a dimension. The button below the section downloads that exact three-key trial as an STL in a ZIP. The test kit includes the four default finger strips, left and right thumb pieces, a socket gauge and three alternative caps. Print at 1:1 in mm with flat bases down. Strips measure 27 × 76 mm. Thumb pieces measure 78 × 42 mm with the inner end closer to the user. Test with no power.
3. Start with arc_fit. One, two and three witness holes correspond to 1.17, 1.20 and 1.25 mm cross slot widths and arc_cap117, arc_cap120 and arc_cap125. The cross spans 4.16 mm with 3.75 mm engagement. Try gently. Gauge and cap print orientations differ. Test three actual caps and check release, play, clip retention, full travel and pin clearance before printing more. Remove supports and burrs without cutting the lips. Keep the dish and socket clear of support scars.
4. Reuse the same switches and caps. Change one setting at a time. Check both ends from the center without shifting the whole hand. Try a larger radius if the ends crowd your finger. Try a separate sideways sweep for the thumb. The trial base will be 13.6 mm above the tray underside in the assembled board. Use a stable spacer of that thickness if comparing heights.
5. Save your dimensions. Settings stay in your browser and the file you export. Reopen that file with **Open fit**. The hardware ZIPs contain the standard parts.

| Digit | Example, palm to monitor | Radius | End rise | Inward tilt |
| --- | --- | ---: | ---: | ---: |
| Pinky | Z · A · Q | 54 mm | 3.47 mm | 20.7° |
| Ring | X · S · W | 64 mm | 2.90 mm | 17.3° |
| Middle | C · D · E | 74 mm | 2.49 mm | 14.9° |
| Index | V · F · R | 66 mm | 2.81 mm | 16.8° |
| Thumb | Ctrl · Space · Fn 1, sideways | Fan | 1.80 mm | 8° |

Each hand has four independently selected radii from 52 to 90 mm in 1 mm steps. Both pinky columns share a setting, as do both index columns. The inner index home key is 0.1 mm higher. The front-to-back projected spacing is 19.05 mm. End angle is asin(19.05/R), rise is R − √(R² − 19.05²). The thumb fan has an 86 mm plan radius and a shared −4° rake. Each hand's end tilt β ranges from 4° to 12° in 1° steps. Its design rise is 1.8 × tan(β/2) / tan(4°) mm.

## Select your parts

- **New build** — Follow Arc/Arc-BOM.csv in the full kit. Use one left and one right PCB, tray and deck, 42 plate-clip MX switches, 42 caps, 84 flexible insulated leads, controller, diodes, headers, ribbon and fasteners. Make both sides from their own files. The R36 mm cap dish rises 0.69 mm at 7 mm from center. Its top roll is R0.63 mm. The printable caps are blank. Lettering appears in the preview only.
- **Existing Rev D board** — Get the [conversion](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Arc-decks.zip). Reuse both PCBs, trays, compatible cradles, ribbon and firmware. Desolder any board-mounted switches and remove the flat plates. An earlier Rev C build also needs the [Rev D trays](https://bally65.github.io/cedar-keyboards/downloads/Grove42-shells.zip). The PCB project's original flat plate, spacer and switch installation notes apply to the [flat option](https://bally65.github.io/cedar-keyboards/downloads/Grove42-kit.zip) only.
- **Personal decks** — Download the [complete source](https://github.com/bally65/cedar-keyboards/releases/download/rev-e/Cedar-Keys-Rev-E.zip) and place Grove42-Arc-fit.json in its top directory alongside requirements-design.txt. Use Python 3.12 and new output directories. The first CAD command produces ten personal three-key trials. The second builds, reimports and checks two decks and exports their own wiring coordinates. Substitute the two personal decks after fitting. The assembly preview remains the default.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-design.txt
python tools/arc_custom.py Grove42-Arc-fit.json --trials --out my-tests
python tools/arc_custom.py Grove42-Arc-fit.json --out my-decks
```

## Assemble

1. Disconnect USB. See pages 3–5 of Grove42-Arc-guide.pdf. Check PCB drills only with Grove42-fit.pdf. Keep the PCBs flat as wiring backplanes. Print Arc/STL/grove42l_arc.stl and grove42r_arc.stl flat side down. The default parts measure about 158 × 124 × 19.81 mm each. Use part STEP files for edits. The Review assembly is for inspection. Each 14 mm square is cut on the switch axis with a 1.5 mm retention lip. Check clearances and overhang support on a sample.
2. Solder 42 reverse-side 1N4148 diodes with bands toward K. Fit both J1 headers and a single KB2040 on the right with components up and USB-C at the rear. The PCB bottom and top are at 9.0 and 10.6 mm above the tray bottom. The new deck base runs from 13.6 to 16.6 mm. Fit **six 3.0 mm insulating standoffs per half**. Remove the old 3.5 mm ones.
3. Clip each switch into its seat. Follow the individual angles including the yaw of each thumb. Connect two insulated flexible leads to the same numbered SW pads. For example F goes to SW17.1 on C4 and SW17.2 on K17, then D17 to R1. K17 names the individual net to the diode anode. The diode cathode has the band. Keep every diode in circuit and isolate adjacent leads. Each side has 21 switches and 42 leads.
4. Arc/wire-map.csv lists both ends. switches.json has axes and contact locations. Use the lower left of each PCB bounding box viewed from the cap side as the XY origin. X points right, Y toward the monitor, Z up from the tray underside, all in mm. The solder reference on the tail is 7.3 mm along the negative switch axis. direct_gap_mm gives straight distance only. Allow extra for insulation, bending, strain relief and servicing. Check actual wire clearance before closing.
5. Home contacts sit 36.4–38.5 mm above the tray base before feet or tenting. Start flat. Fit six M3 sets per side. Measure before selecting 20–22 mm length. Keep head and washer diameters at or below 6.5 mm and underside protrusion within 5 mm. Use taller insulating feet for flat use. Remove feet for the matching 5° or 10° cradles with high sides facing in. Optional arc_lift adds 8 mm along 98 mm of the palm contour. Print on its short end, 98 mm tall, with a brim. Dry fit centrally with the high shoulder facing the keys. Secure it with a removable layer about 0.4 mm thick after checking the fit.
6. Before applying power, check continuity at each switch, release and adjacent shorts. Connect J1 square pad to square pad. Pins 1–6 carry C0–C5 and 7–10 carry R0–R3. Only passive matrix signals belong here. Leave cable slack. Connect USB-C on the right only.
7. Back up first. Install [CircuitPython for KB2040](https://circuitpython.org/board/adafruit_kb2040/). Put the five files inside firmware/CIRCUITPY on the drive root, code.py last. Temporarily substitute optional/bench.py for code.py to test every key over serial with Y to start and Q to finish. Restore the original and test cross-half chords. Use [Keymap Studio](https://bally65.github.io/cedar-keyboards/?model=Grove42) or Cedar-Keys-Offline.html for keymap.json. Hold left Fn 1 with Q–P for 1–0 and right Fn 2 with H/J/K/L for arrows. A Mac layout is included. The separate fit JSON is for CAD only.

## Evidence and limits

All 13 default STEP parts are valid single solids with closed STL meshes. The 4 mm swept envelope check used 17.6 mm caps and returned a minimum projected cap gap around 1.27 mm. Across all allowed settings the conservative lower bound is about 1.26 mm. Recheck larger third-party caps. Wire bends, solder, printing distortion, wear and switch tolerances need physical trials. Use STEP parts for critical dimensions. See the [checks](https://github.com/bally65/cedar-keyboards/blob/main/VALIDATION.md).

Concave wells have precedents including [Kinesis Advantage360](https://kinesis-ergo.com/shop/adv360/). Arc's surfaces, fit parameters, coordinates and samples were drawn for this project. Assumptions use [CHERRY travel data](https://www.cherry.de/fileadmin/media/Industrial/Switch/MX_RED/Data_sheet_MX2A_Red.pdf), an [MX drawing](https://www.maltron.com/uploads/6/1/2/5/61250099/mx1a_11nn_data_sheet.pdf#page=2), [plate dimensions](https://wiki.ai03.com/books/case-and-plate-design/page/switch-dimensions-and-physical-specifications/revisions/97) and [stem references](https://deskthority.net/wiki/Keycap_mount). Confirm the actual part revision.
