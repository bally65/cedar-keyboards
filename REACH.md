# Grove42 Reach • Rev H

[Fit studio](https://bally65.github.io/cedar-keyboards/reach.html) · [Full build](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Reach-kit.zip) · [Retrofit for standard Snap](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Snap-OLED.zip) · [中文手冊](https://github.com/bally65/cedar-keyboards/blob/main/REACH.zh-TW.md)

**Unbuilt engineering prototype.** These designs retain solder-free switch replacement after professional preassembly. The builder mounts and inspects all soldered parts, dedicates a native USB-C KB2040 to each half, fits the supports, installs each hand's firmware and performs the bench checks. Only contact MX switches with matching pins, posts and 1.5 mm clips are intended. Always unplug both cables before touching the mechanisms.

## Pick one package

- **Reach** moves and locks three keys together. Each hand has six finger units and one rotated thumb unit. A complete build needs fourteen identical Reach3 flex strips and one each of ReachHubL and ReachHubR. The same three pieces of artwork serve every setting. This architecture replaces the one-piece per-hand Snap boards once. A stock Snap cannot be converted into moving columns by installing different firmware.
- **Snap OLED** keeps the two Rev G circuits and original 4 × 6 scan per hand. Change both upper plates to the provided standard-profile relief plates. Fit the display assembly in place of the original covers. No new switch PCB is needed. This option retains fixed columns. Do not assume the relief plates match a custom Rev G keywell.

## Set the positions

In the studio drag a cap or select its group. The orange group moves as a unit. Start with 19.6, 22 or 24.4 mm horizontal pitch. The minimum adjacent center spacing is 19.6 mm. Pick Curve for each end and Locks to inspect the underside. The lower controls adjust the clamped stand and palm support. The optional mirror control copies a whole hand. Save a JSON profile or an A4 PDF. The studio does not measure hands, control motors or obtain keystrokes from the computer.

| Setting | Travel | Lock |
| --- | --- | --- |
| J1–J6 from inner index to outer little finger | ±6 mm laterally and ±5 mm fore/aft | Two M3 screws from underneath |
| J7 horizontal thumb group | ±5 mm laterally and ±4 mm fore/aft | Two M3 screws with the rail rotated 90° |
| Each end relative to the center | 6–18° independently | Two lateral M2 fasteners per end |
| Each hand | Pivot 104–188 mm from center subject to clearance, yaw −4° to 20° | Two M5 screws, 48 mm apart |
| Tenting and palm | Five shoes in 5° steps from 0° to 20°, 20 mm fore/aft, ±6 mm indexed offset | Exchange a shoe, or move the two M3 saddle screws |

Positive lateral movement goes toward the little finger. U is measured from each hub's inner PCB edge. A measurement from the straight tray edge includes 5 mm of additional margin. Positive Y goes toward the rear. Y zero is 60 mm in from the rear PCB edge. Thumb Y starts at −69 mm. A is the far key or the left thumb key. B is near or the right thumb key. The middle seat stays level relative to its carrier. Projected distance within one module follows the bend angle, approximately 23.51 mm at 6° and 19.06 mm at 18°. Independent changes to this distance at a fixed angle would require a different mechanism.

Lift each keyboard body off the locating shoe. Loosen both position screws without dropping the captive square nuts, move the unit straight and tighten alternately. To change end angles, support the seat, clear the adjoining rail and use a driver and nut tool on the two cross-locks. Return the group to mid travel. For a tightly packed build, have the builder remove the unit first, gripping the plug housings and never pulling a harness. Do not force the end to the metal stops. Measure against the middle plate and tighten both fasteners. Inspect the free loop and support, then check the complete stroke, switch removal, slippage and adjacent corners before reconnecting. This is for occasional fitting. During daily use the switch mechanism supplies the travel. Tested cycling life is unknown.

## Displays, USB and firmware

Both USB-C leads run to host data ports or a data-capable USB hub. Do not connect the two devices together. Use the [KB2040 CircuitPython build](https://circuitpython.org/board/adafruit_kb2040/), 11 series. Back up the drives. Install one hand at a time. Copy the eight files inside its own L/CIRCUITPY or R/CIRCUITPY directory to the root, hardware.py first and code.py last. Eject and reconnect. Reach and Snap OLED have **different** hardware.py files. Use the [dedicated keymap editor](https://bally65.github.io/cedar-keyboards/reach-map.html) or Cedar-Keys-Offline.html from this kit. Copy the same keymap.json to both sides. The browser shows the saved finger placements on level decks. The firmware does not load fit files. Hold Fn for the local labeled layer or tap, release and hold it again within 220 ms for the other layer. The optional [cross-hand Fn relay](https://github.com/bally65/cedar-keyboards/blob/main/TYPEC.md) runs on a computer. Basic typing needs no relay.

Each cover fits one Adafruit #326 QT 128 × 64 monochrome SSD1306. The separate **four-pin** QT lead connects to the KB2040. The **five-position** signal connectors are only for Reach3. The display shows L or R, the layer, and a miniature map of held keys. It does not report physical angles. It dims after 12 seconds and blanks after 75 seconds of local inactivity. No display logging. The driver addresses one attached display at 0x3C or 0x3D. On failure the firmware skips subsequent display updates. Power down before servicing. Controller, display, FPC, connector, battery-free USB power and real-time behavior require a first article.

## Optional mechanical export

For coordinates use Python 3.12 with a new destination. To produce an assembled STEP also install the dependencies in requirements-design.txt and omit the last flag. The geometry export reads the supplied parts, selects the correct shoes and positions the key modules. Circuit archives are hashed before and after.

```sh
python3 hardware/reach/arrange.py Grove42-Reach-fit.json --out personal --chart-only
```

The desk STEP uses simplified display, switch and cable envelopes. See reach_unit.step for the working three-key section and oled_section.step for the module stack. Confirm all tolerances, hardware, cable handling and friction on real parts. Refer to ORDER.md, the BOMs and factory/checklist.csv before requesting a quote.
