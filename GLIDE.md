# Grove42 Glide

[Preview the controls](https://bally65.github.io/cedar-keyboards/glide.html) · [Fit and electrode guide](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Glide-guide.pdf) · [Reach + Glide](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Glide-kit.zip) · [Snap retrofit](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Glide-Snap.zip) · [中文手冊](https://github.com/bally65/cedar-keyboards/blob/main/GLIDE.zh-TW.md)

**Unbuilt hardware prototype.** A smooth cover hides a narrow six-pad capacitive strip below a 128 × 64 OLED on each half. It uses existing unassigned pins on the two KB2040 controllers. A builder terminates and insulates the leads before assembly. The actual keyboard matrices and the three Reach manufacturing archives stay unchanged. The alternative Snap kit retains both Rev G boards.

## Controls

Swipe toward the right along the lower edge to increase volume or toward the left to decrease it. A single tap wakes the display. Two short taps in the same place toggle mute. Hold for 650 ms until LIGHT appears, slide to set local OLED brightness, and lift to return to volume control. Each side starts at level 8 of 16 at power-up. The display dims after 12 seconds and blanks at 75 seconds. Only relative commands go to the host. The firmware cannot query host volume or mute state. Holding a key on the local hand suspends gestures until release and a clear strip.

## Build choices

Use one 12°, 18° or 24° cradle per side, independently. The larger angle raises the back toward a shallower viewing angle. Changing the angle requires an unpowered cradle swap, lead inspection and a new optical fit check. Nothing projects from the control surface. The reference assembly uses 18° on both hands. Ink and Mist are finish targets, subject to window samples.

- Use the complete kit for adjustable Reach columns. Keep the two handed hubs, 14 common strips and the existing adjustable hardware. The Glide BOM replaces the earlier display BOM. Do not count the same controllers, displays or fasteners twice.
- For standard Snap with two USB controllers, use the retrofit kit and its relieved upper decks. Recheck custom switch wells. Use the original fasteners and insulating shims. The board profiles for the two variants are different.
- The original Reach documents refer to flat lids and an eight-file installation. Use this guide for the sloped parts, wiring and eleven-file firmware. The old stock assembly remains a reference for the base only.

## Optical and sensing stack

All artwork is a front view, cable exit at top. Measure in mm. Mirror the process artwork if necessary to keep E1 on the user's left on either hand. Use hard-coated nonconductive PMMA, 37.32 × 46.80 × 1.00, radius 3.28. A 0.04 nominal reverse mask leaves a 23.84 × 12.90 aperture, centered 15.749 from the rear lens edge. The outline is black ink reference and the white aperture means unprinted. Use insulating, non-metallized ink and test its opacity and light loss.

Bond six separate foils without air pockets at 5.00 pitch below the window. Each pad measures 4.48 × 7.70 and the full 29.48 × 7.70 band is centered 41.10 from the lens rear edge. The touch band does not cover the display pixels. Target 0.035 foil and 0.060 continuous dielectric bond. Use insulated terminations on a prepared carrier. Avoid heating the installed window. Isolate the rear and secure short leads. No exposed electrodes. Inspect resistance between pads and clearance to nearby metal. Keep leads clear of the USB, display and key wiring.

Each electrode has a separate input and an individual 1 MΩ drain to the local ground. Reach L/R and Snap L use D0, D1, D9, A0, A1, A2 in order. Snap R uses D0 through D5. See overlay/electrodes.csv. Wire the existing keyed four-pin plug on the KB2040 to the display's JP2 solder pads using overlay/display.csv. Inspect the actual 326 QT revision, pin 1 and continuity before power. Do not route power to any touch electrode. The assembly gauges do not show every wire, solder tail or adhesive. Dry fit before specifying lengths or closing the lens. The four M2 blind pilots measure Ø1.60 × 4.55. Check tapping depth and fastener engagement in actual material.

## Installation and verification

Back up each controller first. Install [CircuitPython for KB2040](https://circuitpython.org/board/adafruit_kb2040/) 11 series. Use the matching kit and individual L and R folders. Copy the **eleven** files inside each CIRCUITPY folder to the drive root, code.py last. Eject, reconnect and keep the panel untouched for two seconds. Connect each hand to a separate computer or hub data port. Do not connect the halves directly to each other.

To commission the passive strips, temporarily use factory/check_touch.py as code.py with the serial console. Assess individual channel margins, taps, wet fingers, noise, multi-touch rejection and bright-display interference. A single finger should progress from 0 to 5, then return to -1 for idle. The value -2 indicates an ambiguous contact. Calibrate against the actual material before shipping. Use accept.py to check the switches. Restore the matching shipping code.py before running factory/verify_ready.py on the host. Do not distribute a factory program in the shipping drive root.

The package includes a local preview and an independent keymap editor. The Reach offline studio adjusts the columns and shows the earlier flat-lid reference. In the full kit, use the following command to position the new optical parts in the saved hand layout. Requires Python 3.12 and requirements-design.txt for STEP. Choose a new output directory.

```sh
python3 -B hardware/glide/arrange_glide.py examples-asymmetric.json --left 12 --right 24 --out placed
```

## Design references

- [KB2040 capacitive touch](https://learn.adafruit.com/adafruit-kb2040/capacitive-touch), [touchio](https://docs.circuitpython.org/en/11.0.0/shared-bindings/touchio/index.html) and [Microchip AN2934](https://ww1.microchip.com/downloads/en/AppNotes/AN2934-Capacitive-Touch-Sensor-Design-Guidelines-00002934A.pdf#page=8) inform the passive inputs, pitch and interpolation. The six-pad layout, calibration, gesture logic, display rendering, housing and tools are project designs.
- [Adafruit 326 QT](https://www.adafruit.com/product/326), [OLED board](https://github.com/adafruit/Adafruit-128x64-Monochrome-OLED-PCB/blob/51ef8e242dcf460d5effc298d8565110624e6b23/Adafruit%200.96in%20128x64%20OLED%20STEMMA%20QT.brd) and [KB2040 pinout](https://learn.adafruit.com/adafruit-kb2040/pinouts) provide component references.
- [Vitsœ on Dieter Rams](https://www.vitsoe.com/gb/about/good-design), [Naoto Fukasawa](https://naotofukasawa.com/about/) and [LAYER's Balance](https://layerdesign.com/project/balance/) informed the visual study. These references do not imply participation or endorsement.

Request one three-key article and one cover first. Confirm the 0.12 flex with 1.48 bonded reinforcement meets 1.60 ± 0.05 at the switch seats. Verify material, lead strain, optical performance, ESD, noise, latency, mechanical fit and durability before expanding to a pair.
