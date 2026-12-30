# Cedar Keys build guide

Rev A has passed the documented software and file checks. First articles have not been manufactured. The component envelopes in renders serve as illustrations. Verify fit and electrical behavior on samples before ordering more.

## Hardware

1. Select a model in [Keymap Studio](https://bally65.github.io/cedar-keyboards/). Download its full kit. Inspect the BOM, KiCad project, circuit diagram and actual hole pattern at 1:1. Duo48 needs both board directories. Do not mix drill, stencil or PCB releases.
2. All footprints assume an [Adafruit KB2040](https://learn.adafruit.com/adafruit-kb2040/pinouts) mounted component side up, USB away from you. Fit two 1×13 male headers on 2.54 mm centers, 15.24 mm row spacing. Viewed from above, D+ and D− are the rear left and right pads. Compare the module with the [vendor board](https://github.com/adafruit/Adafruit-KB2040-PCB) before soldering. The module handles USB and power itself. Another Pro Micro shaped board can have different pins.
3. For digital matrices, fit one 1N4148 DO-35 underneath each key on a 7.62 mm pitch. The band faces the K marking. Breeze48 reverses the diode orientation relative to MX. Current flows from column through switch, anode, cathode and row. Solder switches after clipping them into the plate. On Swap boards solder the back-side Kailh CPG151101S11 sockets before inserting switches. Support the socket when pressing a switch in.
4. Pitch is 19.05 mm. Check switch retention with a test cut. The MX and Flux plate is 1.5 mm thick, with 14 mm square openings and a 3.5 mm insulating gap to the PCB. Breeze48 uses a trial 1.2 mm plate, 13.95 mm openings, 1.0 mm spacers and Choc V1 keycaps. Account for process tolerances. Use nonmagnetic materials around magnetic switches.
5. The insulating tray floor is 3 mm, bosses 6 mm and side clearance 0.5 mm. Print flat. Twelve-column trays include optional butt-jointed halves held by the continuous PCB and plate. Choose M3 through-bolts after measuring stack height. Initial lengths are 20 mm for MX or Hall, 18 mm for Breeze and 14 mm for Touch. Add feet taller than the nuts and projecting threads. Check travel, USB plug access, pins, shorts and enclosure clearance before power.
6. The passive Duo48 link is J1 to J1, ten conductors, 2.54 mm straight-through, pin 1 to pin 1. Pins 1–6 carry C0–C5, pins 7–10 carry R0–R3. Only the right board has a controller. Disconnect USB before connecting or disconnecting the ribbon. Check operation with a short cable before increasing separation.
7. Touch12 has twelve insulated copper electrodes and twelve 1 MΩ resistors to ground. Retain solder mask over the electrodes and tent the vias. Omit keys, diodes, upper spacers and plate. Keep your hands off at power-up. Validate response and crosstalk with the actual insulating overlay, humidity and grounding.

## Install firmware

- Back up the KB2040. Use the [CircuitPython build for Adafruit KB2040](https://circuitpython.org/board/adafruit_kb2040/) with a USB data cable. Hold BOOT at power-up and copy the correct UF2 to the bootloader drive.
- Copy the **contents** of the model's CIRCUITPY folder to the CIRCUITPY drive. Place engine.py, scanner.py, hardware.py and keymap.json first, then code.py. Release all keys while the firmware starts. The default keyboard HID endpoint, keypad, touchio, analogio, digitalio and NVM modules are used as needed.
- The browser exports keymap.json without flashing anything. Keep a backup. Copy the new file onto the board with that exact name. A mismatched profile is rejected. To recover, copy the factory keymap from the correct kit.
- Fn 1 and Fn 2 are momentary layers. Keep both on the base layer, add a replacement before moving one. The most recently pressed Fn takes priority, transparency falls through, and held keys retain their press-time bindings. Six non-modifier HID usages plus modifiers fit in one report. The host interprets US key positions with its selected input method. For macOS shortcuts choose GUI instead of Ctrl. The web sandbox previews basic text and displays modifier chords without sending system commands.

## Flux only

The prototype uses a north-facing-down [Magnetic Jade Pro](https://www.gateron.com/u_file/2505/21/file/GateronMagneticJadeProSwitchKS-20TF10B045NW-Y106PRO1.pdf#page=7) style switch with a 1.2 mm PCB. Order the four-layer stack F.Cu, GND, 3V3, B.Cu. Fit one [TMAG5253BA4IQDMRR](https://www.ti.com/lit/ds/symlink/tmag5253.pdf) under each switch on the reverse, pin 1 upper left as viewed from the back. Solder the isolated center pad and check the fine-pitch stencil with the assembler. Fit the 100 nF capacitors, 4.7 µF bulk capacitor and 10 kΩ enable pulldowns per BOM. One column is enabled at a time. Other outputs are high impedance. Verify bus settling, transient overlap, supply noise, ADC loading, temperature drift and magnet alignment on the bench.

Open a serial terminal and reset the board. With all keys released, send Y when prompted. Allow three seconds for baseline acquisition, then press every key fully and release. Check the missing-key list. Send S with all keys released to store and verify both endpoints per key. Send Q to stop before saving. Send C during the first two seconds after a later reset to recalibrate. The firmware uses 63 bytes of nonvolatile memory for Flux12 and 207 for Flux48. Back up existing NVM first. No typing occurs before an initial calibration.

Default actuation and release thresholds are 48% and 31% of measured electrical span. In rapid mode a 12% reversal from a local extremum can release or retrigger a key. Two consecutive samples qualify a transition. Near zero the algorithm rearms the initial threshold. Signal percentages do not establish distance in millimeters. Validate dead zones, noise margins, response and physical travel before making performance claims.

More reference links are available in the [Traditional Chinese guide](BUILD.zh-TW.md).
