# What was checked

Release scope is **17 configurations, 19 PCB projects, no physical samples**. A passing design check only establishes the tested property. The bundled reports keep KiCad's ignored check list and all findings visible.

| Evidence | Test | Limitation |
| --- | --- | --- |
| KiCad 10.0.9 | Export, schematic ERC, refill and save copper, PCB DRC, unconnected checks, schematic parity, read-back DRC | A fabricator must review its own rules. Passive symbol pins do not validate power consumption. |
| Manufacturing output | Independently compare each plated and unplated drill coordinate and diameter to the model. Check copper-layer count, board edge and analog planes. Check placed SMD designators. | Validate panelization, tolerances, layer stack, stencil apertures and vendor rotations separately. |
| Ortholinear soldered MX + Choc | Recompute connectivity by intersecting trace and pad geometry with Shapely. Verify pitch, keepout spacing and header assignments. | No switch contact resistance, debris or insertion tests. |
| Classic | Check Pico header numbers, switch and diode polarity, key envelopes, screw and support clearances, and 6.25u and 2u stabilizer holes. Test sparse scan translation, F keys, directions, main and keypad Enter. | Fastener and switch fit remain untested. |
| Flux61 | Check 61 distinct sensor addresses, 21 pulldowns, local capacitors and 10 stabilizer windows. Exercise 63 possible channel combinations, without sampling the two empty cells. | The physical bus needs settling, load and interference measurements. |
| tscircuit 0.0.1985 | Cross-check baseline physical coordinates and all logical pin assignments in the 48-key matrix. | Supporting model only. Manufacturing uses KiCad. |
| Hall | Check sensor polarity in the footprint, enable lines, shared ADC paths, four-layer count and isolated EP. Simulate both increasing and decreasing signals, hysteresis, rapid retriggering, record corruption, and a failed ADC read. | No measured magnetic transfer curve, temperature drift, settling margin or end-to-end latency. |
| Touch, socket and split | Check electrode pulldown map, socket hole offsets, ribbon pin order and assembled split net identities. | Cable noise, touch sensitivity, socket fits and mechanical strain need bench testing. |
| Mechanical | Load STEP files, check single valid solids, STL volume and watertightness, compare volumes, count and locate DXF cutouts, check split seam and dimensions. | Process shrinkage, plate stiffness, USB plug fit and switch retention must be prototyped. |
| Firmware | Replay every physical key across three layers. Check modifier handling, release order, repeated keys, six-key overflow, and rejected invalid model/configuration data. | Desktop Python and simulated I/O do not establish CircuitPython timing or real USB enumeration. |
| Editor | Use browser input, export JSON, reimport it, check model rejection and feed a changed binding into the same firmware logic. | The browser sends no OS keyboard events. |

## Rev D release checks

- Nineteen KiCad 10.0.9 projects, including both halves of Duo48 and Grove42, passed ERC, board DRC, netlist comparison and saved-board read-back. There are 948 connected net identities across the projects and 6,312 checked drill coordinates. Excellon coordinates are in mm. For fractional-pitch layouts each center matches uniquely within 0.000501 mm per axis to allow three-decimal rounding. Hole types and diameters are checked separately.
- In a clean output tree, rebuilding produced the same schematic files, parts lists, placements where present, per-board geometry summaries and mechanical inspection report. A [Gerber comparison](hardware/electrical/verified/rebuild.json) checked 163,059 parsed primitives in 151 layers and 38 drill files. It compares geometry within each consecutive dark or clear run. Plot order within that run, internal aperture IDs, timestamps, UUIDs and archive byte order are outside the comparison.
- 29 single-solid STEP parts, 47 distinct STL meshes and 11 DXF drawings passed geometry checks. Classic has no switch plate. The A4 fit templates cover 17 kits on 23 pages, plus two Grove42 hand placement sheets and one contour sheet. Scale bars allow users to check both axes after printing.
- 791 input positions were replayed on each of three layers. Tests cover per-key trigger settings, invalid overrides, switching controllers, calibration record isolation, queue overflow, held keys at startup and serial-only bench mode with synthetic sensor traces. CircuitPython 11.0.1 mpy-cross compiled the four common entry or support modules and the 17 generated controller profiles. Cross-compilation is a syntax and bytecode check.
- The editor was exercised in English and Traditional Chinese, including 320 px and desktop layouts. A downloaded Flux61 keymap set SW17 to 40% with rapid trigger and SW18 to Escape. The Python engine confirmed the per-key difference and USB usage 41. A mismatched Classic104 import was refused.

### Grove42 Rev D contour

The Rev C electronics, plates, cut drawings and switch positions are retained. Only the new profile, enclosures, cradles, test coupon and their presentation changed. The clean mechanical rebuild was compared with the previously rebuilt fabrication archives.

- Horizontal curvature-continuous quintic ramps span 20 and 12 mm. Their maximum nominal grades are approximately 20.56° and 13.19°. The circular edge rolls are tangent. The surface has a 4 mm drop from the rear shoulder and a 1.5 mm rise to the front lip.
- CAD files were reimported. Six sections of each tray and three of the coupon were measured using STEP rays and triangle-plane cuts. Across all 9,615 STL samples on the 32 mm central ramps the maximum deviation from the analytical profile was below 0.01 mm. These are checks of the files. Actual surface finish and dimensions depend on the printer.
- The geometry checks include the original PCB envelope and plate, four 0.4 mm lateral plate shifts, a 4 mm down-travel envelope for 18.4 mm keycaps, the USB pocket and the radii of the raised cradle rims. The desk preview was recalculated for all 75 configurations. Real cable boots, caps, burrs and fastener heights need physical checks.

### Grove42 checks

- The new halves have 364 holes including 12 vias. The tscircuit model checked pin assignments, holes, six vias per half and 164 explicit trace paths using the generator data. Its standalone header symbols have generic power metadata warnings. The KiCad projects define the production outline and fabrication plots.
- Rotated 18.4 mm square keycap envelopes have a minimum 0.65 mm separation. The model keeps them 3.95 mm from screw heads of up to 6.5 mm diameter. The closest KB2040 envelope has 1.86 mm of room. Check real parts and tolerances before fabricating.
- STEP Boolean checks covered four tray and support combinations at 5° and 10°. Each had zero detected solid overlap, positive desk contact and space for six nuts. A 0.05 mm controlled penetration checked the bearing surface. The desk preview reads projections of both matching meshes at 25 rotations and three support settings. The review assembly contains 96 solids including simplified envelopes.
- Physical positions SW1–SW42 map to a sparse 4 × 12 matrix with six holes in the bottom row. Both thumb layers, the Mac option, corruption of connector order and reverse diode assignments were tested. A browser export changing SW42 to Escape was read by the same HID logic, yielding usage 41. No test has measured wrist posture, fatigue or physical typing performance.

Reports are in each project’s `checks/` directory. The mechanical inspection report is in [results.json](hardware/mechanical/checks/results.json). Pin definitions come from the [real KB2040 board](https://github.com/adafruit/Adafruit-KB2040-PCB/blob/main/Adafruit%20KB2040.brd) and [CircuitPython aliases](https://github.com/adafruit/circuitpython/blob/main/ports/raspberrypi/boards/adafruit_kb2040/pins.c). Other component references are in [BUILD.zh-TW.md](BUILD.zh-TW.md).

## Reproduce

The checked environment used Python 3.12, KiCad CLI 10.0.9, cadgen 0.6.6 and tscircuit 0.0.1985. Use a clean checkout.

```sh
python3 -B -m unittest discover -s tests -v
# Install design dependencies only if regenerating geometry
python3 -m pip install -r requirements-design.txt
(cd hardware/electrical && python3 board.py && python3 verify.py && python3 export.py)
python3 hardware/mechanical/build.py
python3 tools/profiles.py
python3 tools/fit.py
python3 tools/pack.py
python3 -B -m unittest discover -s tests -v
```

Keep a separate unmodified checkout of the release to compare plots. Run the following from that checkout after rebuilding its sibling.

```sh
python3 tools/compare.py ../fresh-copy/hardware --report comparison.json
```

The optional render tool uses Blender 5.2 in background mode. It takes a profile name. For example, run `blender -b --factory-startup -t 5 -P tools/render.py -- Cedar48`. Renders are illustrative, and assembled component shapes are approximate. No manufacturer STEP files are included.
