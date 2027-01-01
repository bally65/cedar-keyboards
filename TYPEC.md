# Cedar Keys USB-C edition

[All 17 models](https://bally65.github.io/cedar-keyboards/gallery.html) · [Build table](https://github.com/bally65/cedar-keyboards/blob/main/hardware/typec/series.csv) · [Keymap Studio](https://bally65.github.io/cedar-keyboards/)

Use a finished USB data cable on the native module port. No keyboard GPIO or private signaling runs through a Type-C connector. All versions are unbuilt engineering prototypes.

## Pick the matching boards

- Grove42 Snap uses a left and a right shaped FPC, one [KB2040](https://learn.adafruit.com/adafruit-kb2040/pinouts) per hand, two USB data cables and separate L/R firmware. Follow the Snap instructions.
- Duo48 Type-C uses **two identical Duo24C boards**. Build the single-board BOM twice. Use the duo48r tray and switch plate twice, both upright with USB at the rear. Each half has one KB2040, soldered MX switches and its own local SW1–24. Load the appropriate L or R profile. There is no ribbon connector. The original passive Duo48L cannot run this firmware.
- Classic61C, Classic87C, Classic104C and Flux61C use the [Waveshare RP2040-Plus 16MB](https://docs.waveshare.com/RP2040-Plus). Check [the module schematic](https://files.waveshare.com/upload/d/d1/RP2040_Plus.pdf). The generic Pico symbol is the two-row contact numbering convention. Use the Plus 16MB module specified on the BOM. Fit two 20-position strips on 2.54 mm centers, spaced 17.78 mm. GP0 aligns with pin 1. Component side up, USB toward rear. Check the 21 × 51 mm envelope, body and cable clearances. Leave the battery connector empty. Use USB power only. Classic uses five-pin MX and PCB stabilizers. Flux61 requires the specified magnetic switches, 1.2 mm board, compatible stabilizers, nonmagnetic plate and [Hall calibration](https://github.com/bally65/cedar-keyboards/blob/main/BUILD.md). Recalibrate after replacing analog hardware.
- The eleven other models already use KB2040 USB-C. Use the included build notes for each. Original versions remain available for service. Check your board ID before installing firmware.

## Connect and use

On a split, both halves are USB devices. Use separate computer data ports or two downstream USB-C data ports on a conventional hub with one upstream cable. Never connect the halves to each other or use a passive splitter. Leave strain relief and slack for desk adjustments. The host sees two HID keyboards. Test modifier combinations, gaming, wake, login and boot behavior on your own system.

Install the matching CircuitPython 11 build for [KB2040](https://circuitpython.org/board/adafruit_kb2040/) or [RP2040-Plus 16MB](https://circuitpython.org/board/waveshare_rp2040_plus_16mb/). Back up first. Copy the contents of CIRCUITPY (five files) or, for dual devices, L/CIRCUITPY and R/CIRCUITPY (seven files each) to each drive root separately. Copy hardware.py first and code.py last. Eject safely and reconnect so boot.py takes effect. Keep each side’s hardware.py. Copy the same complete keymap.json onto both drives. Keep an Fn key on each side.

Hold the local Fn for the labeled layer. Tap and release it within 220 ms and hold it again within 220 ms for the other layer. On Snap, left Fn with Q–T gives 1–5. Tap then hold right Fn with Y–P for 6–0. Hold right Fn with H/J/K/L for arrows. The browser previews a unified keymap. Sharing Fn between hands requires the optional relay.

## Optional Fn sync

From the extracted firmware directory, identify each hand’s **data** serial port by attaching one half at a time. Avoid the console port. Substitute actual port names and use 48 for Duo48.

```sh
python3 -m pip install pyserial
python3 -m serial.tools.list_ports -v
python3 optional/fn_link.py 42 LEFT_DATA_PORT RIGHT_DATA_PORT
```

The relay forwards two bits of Fn state, with hand and model checks. It reads no HID reports, ordinary keystrokes or clipboard. Keep it running only while needed. Ctrl+C ends it. Establish Fn before the other key. Local layers take precedence. The target refresh is 35 ms with immediate changes, with a 180 ms timeout on stale peer state. USB timing, connector loads, current, hub compatibility, power sequencing and switch reliability need physical trials.
