# Grove42 · Fitting and building the split keyboard

**For the curved option see [Grove42 Arc](https://github.com/bally65/cedar-keyboards/blob/main/ARC.md).** The Grove42 instructions below apply to the flat version. Arc uses separate decks, 3 mm spacers and 84 wire leads.

[Desk preview and editor](https://bally65.github.io/cedar-keyboards/?model=Grove42) · [Full kit](https://bally65.github.io/cedar-keyboards/downloads/Grove42-kit.zip) · [A4 hand templates](https://bally65.github.io/cedar-keyboards/downloads/Grove42-layout.pdf) · [Front view at 10°](https://bally65.github.io/cedar-keyboards/images/Grove42-tilt.png)

Grove42 is a wired split keyboard. Each side has eighteen staggered finger keys and a three-key thumb fan. The two halves can be positioned independently within the cable's reach. Two optional pairs of removable supports lift the center edges. The outer columns sit closer to the palm than the middle column.

**Rev D is an unbuilt engineering prototype.** The geometry was checked digitally. Comfort, contact tolerances, electrical behavior, actual cable reach, noise, wear and USB performance remain unmeasured. The geometry uses fixed starting dimensions. We have no individual measurements of the intended user's hands.

## A sculpted front edge

[Dimensioned section](https://bally65.github.io/cedar-keyboards/downloads/Grove42-profile.pdf) · [Test piece](https://bally65.github.io/cedar-keyboards/downloads/Grove42-sample.stl) · [Case upgrade](https://bally65.github.io/cedar-keyboards/downloads/Grove42-shells.zip)

The first 20 mm of the palm surface falls 4 mm from a 16.8 mm high rim. The next 12 mm rises 1.5 mm from the 12.8 mm valley to a 14.3 mm lip. Both ramps meet with zero slope and zero second derivative at the trough. They begin and end level. The edge rolls are tangent to their neighboring faces. The outer radius is 3.4 mm and the plate-side radius is 1.2 mm. Both front plan corners have a 24 mm radius. The rim is 1.2 mm above the original plate surface. Both edges of the cradle lip have 1.05 mm rounds.

To upgrade a Rev C build, keep both PCBs, plates, switches, keycaps, firmware and fasteners. Replace both trays and use matching Rev D supports if tenting. The new trays are about 48.2 mm deeper. The electronics retain their Rev C labels. The [old compact case](https://github.com/bally65/cedar-keyboards/releases/tag/rev-c) remains available.

Print grove42_sample.stl first, flat base down. The coupon measures 62 × 40.5 × 16.8 mm. Print it in the intended material and layer height, for example 0.12–0.16 mm as a trial. Keep seam marks off the contact surface. Remove burrs and check the central section in both directions. The side edges on this short sample have extra rounding. The design is a rigid contour with no added padding.

## Start with paper

Print both pages of Grove42-layout.pdf on A4 portrait at actual size. Disable page fitting. Each horizontal and vertical reference must measure 100 mm. Cut along the dashed outlines. Rest your fingers on A S D F and J K L semicolon. F and J have reference bars. Check that your thumbs can reach Space and Backspace without moving the whole hand. Try the other thumb keys and both outer columns.

Adjust separation first, then yaw. Start flat and try the two support angles separately on a prototype. No single angle is assumed to suit everyone. A paper trial checks horizontal reach only. See the [OSHA workstation keyboard guide](https://www.osha.gov/etools/computer-workstations/components/keyboards/) for general positioning considerations. The pitch, fan and angle choices are project design values.

With a 60 mm clear gap and each half rotated 10°, estimated desk width is about 431 mm flat, 448 mm with the 5° cradles and 453 mm with the 10° cradles, excluding cables. The editor projects the printed rims at 25 yaw values and three tent settings. The rise readout uses the 158 mm board width. Pose stays in the local browser and does not affect the firmware. Tent raises the inner edges about the front-to-back axis.

## Thumbs and layers

| Physical order, viewed by user | SW37 | SW38 | SW39 | SW40 | SW41 | SW42 |
| --- | --- | --- | --- | --- | --- | --- |
| Default | Ctrl | Space | Fn 1 | Fn 2 | Backspace | Enter |
| Mac option | Command | Space | Fn 1 | Fn 2 | Backspace | Enter |

- Left Fn 1 plus Q through P gives 1 to 0. Use A through semicolon for shifted number symbols. Fn 1 + Backspace gives Delete.
- Right Fn 2 plus H J K L gives left, down, up, right. S D F G offers the same sequence to the opposite hand. The top row sends F1 through F12.
- Import optional/keymap-mac.json to swap Ctrl and GUI and use Command with Z, X, C, V on Fn 2. Use the filename keymap.json on the device. The host controls the input language.
- Add each replacement Fn before removing its old position. Physical Fn keys are momentary. The web sandbox latches a modifier or Fn with a tap, then releases it with a second tap.

## Parts for one keyboard

| Qty | Item |
| ---: | --- |
| 2 | Grove42L and Grove42R, one of each, 2-layer 1.6 mm PCBs, each bounded by 158 × 124 mm |
| 1 | [Adafruit KB2040 #5302](https://learn.adafruit.com/adafruit-kb2040/pinouts), two 1×13 male headers at 2.54 mm pitch and 15.24 mm between rows, USB-C data cable |
| 2 + 1 | Two vertical 1×10 headers, 2.54 mm pitch, and a short straight-through female-to-female ten-wire ribbon with slack |
| 42 | Soldered five-pin MX switches with 1u MX keycaps. Uniform profile caps are easiest to rearrange. Checked envelope 18.4 mm square |
| 42 | Axial 1N4148 DO-35 diodes at 7.62 mm lead spacing |
| 2 | Nonmagnetic 1.5 mm plates with 14 mm square openings. Verify a test cut |
| 2 | Insulating trays, 168.8 × 178.2 × 16.8 mm each |
| 12 | Sets of low round-head M3 bolts, nuts, insulating washers and 3.5 mm insulating spacers. Keep head and washer diameter within 6.5 mm |
| Optional | Rubber feet for flat mode or a matched pair of printed cradles for 5° or 10° tenting |

## Files and build sequence

1. Check each half's kit directory under electronics. Only the switch centers mirror. Copper, diode direction, the controller and plate openings are side specific. Fabricate both KiCad fab archives individually. Compare real parts against Grove42-fit.pdf, derived from drill coordinates and printed on A4 landscape. Use the cut DXFs for plates and the tray STLs for printing. The review assembly under preview uses simplified key and controller envelopes. It omits cables, hardware and PCB drill detail. Do not print or fabricate that model as a single part.
2. Solder the diodes on the reverse, bands at K. Trim leads clear of the switch housings. Mount J1 on each side. Fit the KB2040 on the right only, components facing up and USB toward the rear. The upper left and right pads are D+ and D− when looking down. Do not substitute another Pro Micro pinout.
3. Clip the switches into their corresponding plates. Keep the 0°, 15° and 30° thumb orientations aligned with the drawings. Seat the assemblies against the PCBs and solder. The PCB bottom is 9 mm above the tray underside. The plate bottom is 3.5 mm above the PCB top. Use six mounting points per side. Start with M3 × 20 mm bolts and verify stack height. Fit the nuts below the case.
4. Use feet taller than all protruding hardware for flat use. For tenting remove the feet. Print the selected rise05 or rise10 files flat side down. The largest support needs about 179.8 × 184.8 mm plus brim allowance. The high edges face each other. The tray sits in a 3.8 mm lip with 0.6 mm nominal clearance on each side. Check that nuts and protruding threads stay inside a 7 mm diameter by 5 mm deep envelope. Check desk stability and print shrinkage.
5. Disconnect USB. Wire each J1 position directly to the same position on the other board, with pin 1 at the square pad. Pins 1–6 carry columns C0–C5 and pins 7–10 carry R0–R3. These are passive matrix signals only. Keep USB, power and audio connectors away from J1. Meter each strand and check adjacent pins for shorts before powering up. Test long cables again after changing the spacing.
6. Back up the controller. Install [CircuitPython for Adafruit KB2040](https://circuitpython.org/board/adafruit_kb2040/) using BOOT and USB. Copy the five files inside firmware/CIRCUITPY to the device root, code.py last. The software checks controller identity but cannot determine the carrier. Do not mix Grove42 and Duo48 profiles.
7. For commissioning, back up code.py and temporarily replace it with optional/bench.py. Reset with a serial console open. Send Y to start and Q to stop. Match each switch number to the paper sheet. Restore normal firmware. Test keys, thumb layers, cross-half chords and releasing a key after the Fn layer has changed. Six standard non-modifier USB usages and modifier bits fit in one report.

For a dead left half, check the cable and pin order first. For a dead row, check the shared row line. For an isolated switch, check its diode and solder joints.
