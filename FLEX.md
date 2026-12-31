# Grove42 Flex • Concave split keyboard, Rev F

[Inspect a key or fold the board](https://bally65.github.io/cedar-keyboards/flex.html) · [1:1 paper template](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-paper.pdf) · [Illustrations](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-guide.pdf) · [Complete kit](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-kit.zip) · [繁體中文](https://github.com/bally65/cedar-keyboards/blob/rev-f.1/FLEX.zh-TW.md)

**Unbuilt engineering prototype.** This design has digital checks, no supplier sign-off and no physical typing, fatigue or durability results. Check production artwork, adhesive thickness, registration and fit on a sample first.

One double-sided polyimide flex per hand connects six three-switch columns and a three-switch thumb fan. Two bridges per column plus two at the thumb give 14 bends per half. The printed upper deck captures the switches. The forming bed supports the flexible sections at the intended shape. Key travel is inside the switches. The circuit remains fixed in service.

This removes 84 individually cut wires and their 168 ends. There are still **84 direct switch solder joints**, plus the diodes and headers. A single passive ten-conductor ribbon links the halves. No hot-swap sockets are included.

## Choose a size

Use A4 landscape at 100% on the paper template and measure the two 100 mm scales. Cut out the paper only. Raise both ends of each column, keeping the green areas flat. The amber marked bridges are curved, never scored. Print the [Arc reach template](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Arc-layout.pdf) for the projected fingertip positions.

| Column | Fingertip radius | Tilt | Developed spacing at FPC |
| --- | ---: | ---: | ---: |
| Pinky | 54 mm | 20.66° | 26.598 mm |
| Ring | 64 mm | 17.32° | 25.278 mm |
| Middle | 74 mm | 14.92° | 24.355 mm |
| Index | 66 mm | 16.78° | 25.068 mm |

The 19.05 mm spacing is the projection between fingertip contacts. A circuit farther from the arc center needs extra length. Flex uses an 8 mm neutral bend radius, 0.12 mm nominal thickness and bonded 1.2 mm FR-4 on the switch face. Home seats share the same plane at 20.6 mm. Home contact height is 33.4 mm above the tray underside, 3.0–5.1 mm lower than Arc. The thumb center is level. Both ends incline toward it along their own chords, with 8° and 1.57 mm rise by default. This avoids the shared rake of the older fan. The planar cap coordinates, Rev D trays and cradles, Arc caps, right-hand KB2040, ribbon and Grove42 firmware carry over. The old rigid boards, axial diodes, spacers and switch plates do not.

## Fabrication and assembly

The 158 × 124 mm outline is the deck. Each standard FPC measures approximately 150.85 × 120.46 mm across its laser centerline bounds. Use the actual Edge_Cuts path at full scale. Measure again after changing the profile.

1. Use Flex-BOM.csv for the whole board. The [FPC package](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-FPC.zip) has distinct L and R projects. Submit the two **flat** fab ZIPs separately with the [fabricator notes](https://github.com/bally65/cedar-keyboards/blob/rev-f.1/hardware/flex/FAB-NOTES.md), fold maps and relief tables. The positive top stiffener file fr4t_1.2.gbr is essential. Verify the returned CAM overlay. Make one pair first.
2. Use the [print package](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-print.zip). Print a left and right upper, lower and tray plus two identical flex_shim pieces in mm, flat base down. Check overhangs, clean the windows and preserve the 14 mm openings and 1.5 mm retention shelves. Try arc_fit, then three caps. One, two and three witness holes identify cross slot widths of 1.17, 1.20, 1.25 mm. The 42 printed 1u caps are blank. Recheck other caps against the 17.6 mm assumed envelope.
3. While supported flat, mount 21 bottom-side 1N4148W-7-F diodes per hand. Project pin 1 is anode, pin 2 is cathode. Band to K. Verify the orientation table and actual parts. Fit J1 on both top faces and the KB2040 on the right with USB-C at the rear, components up. Its two 13-pin rows are 15.24 mm apart. Verify the cable pinout, header lengths and switch posts.
4. Place the 2 mm U-spacer between the reinforced connector tab and the upper deck with its opening toward the rear. Fit four M2 × 10 mm sets per hand, head diameter up to 4 mm. Do not overtighten. Gently shape the bridges over the bed. Dry fit this assembly off the tray, retaining access to the solder side.
5. Clip in one home switch and then its two neighbors, checking both contacts and all posts. Align the backer flush with each switch body. Stop if a branch is taut or creased. Use a fine tip through the access openings. Check full travel and return. Complete the other columns and the two thumb clusters. Inspect for shorts, diode direction and correct switch connectivity before installing the assemblies in the trays.
6. Use six M3 fasteners per half. Start with 25 mm and measure the actual stack. Head and washer up to 6.5 mm OD, bottom nut and screw protrusion within 5 mm. Use taller insulated feet for flat use. Remove feet for matched 5° or 10° cradles. The optional 8 mm palm risers are separate.
7. Unplug USB before changing the link. Connect both J1 headers one-to-one, square pad to square pad. Pins 1–6 are C0–C5, pins 7–10 are R0–R3. These carry matrix signals only. For F, SW17 and D17 connect C4 to R1, J1 pins 5 and 8. USB-C belongs on the right.
8. Back up first. Install [CircuitPython for KB2040](https://circuitpython.org/board/adafruit_kb2040/). Copy the five files inside firmware/CIRCUITPY onto the drive root, code.py last. Temporarily substitute optional/bench.py for code.py. Use Y and Q on the serial console. Test all keys, releases, layers and both hands, then restore code.py. The [Grove42 keymap editor](https://bally65.github.io/cedar-keyboards/?model=Grove42) exports keymap.json. A Mac alternative is included.

## Custom shapes

Use the [small builder](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Flex-builder.zip) or [complete source](https://github.com/bally65/cedar-keyboards/tree/rev-f). Export Grove42-Arc-fit.json from the [finger fitting tool](https://bally65.github.io/cedar-keyboards/arc.html). Only the four integer radii (52–90 mm) and thumb end angle (4–12°) per hand carry over. Both index columns use the index value, both pinky columns use the pinky value. The web preview and illustrated pages show standard dimensions. Use Python 3.12 and KiCad CLI 10.0.9. If necessary set KICAD_CLI to its full path.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-design.txt
python hardware/flex/build.py Grove42-Arc-fit.json --out my-flex
```

Use a fresh output directory. Keep the matching projects, fold maps, decks and beds together. The supplied trays, caps, firmware and editor still apply. The fit JSON is for CAD. A new shape requires new parts. See [validation and limitations](https://github.com/bally65/cedar-keyboards/blob/rev-f.1/VALIDATION.md).
