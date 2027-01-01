# What was checked

Release scope is **17 keymaps, 26 rigid PCB projects, 5 flexible PCB projects, no physical samples**. A passing design check only establishes the tested property. The bundled reports keep KiCad's ignored check list and all findings visible.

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

## Rev I · Glide optical cover and touch controls

- [Geometry](hardware/glide/checks/fit.json) checks both hands at 12°, 18° and 24° against the existing Reach and standard Snap structures. It evaluates 1,826 pairs, including 288 solid intersections after bounding-box filtering. No nominal overlap was found in those checks. All 42 cap centers in the 293-solid reference assembly matched the existing placement. The seven separate meshes were read back for volume and closure. The adjustable columns and the interchangeable display housings have separate settings.
- [Wiring](hardware/glide/checks/pins.json) checks 24 pad assignments across four board profiles against unused U1 pins. Each half needs six separate 1 MΩ drain paths. Individual wire, bond and solder shapes require a physical sample. The existing Reach artwork still needs approval for the nonstandard local reinforcement.
- [Synthetic contacts](hardware/glide/checks/gestures.json) cover 192 directional swipes with modeled noise and 10,000 idle frames. Browser checks compare 126 OLED frames with native byte arrays. The host tests use synthetic USB and touch devices. They exercise double-tap, hold, input gating, fault recovery and the packaged keyboard scanners. These are not measurements of real touch sensitivity, latency, optical quality or fatigue.
- See the [fabrication notes](GLIDE.md) and [first-article plan](hardware/glide/factory/first-article.csv). The alternative smoke colors require real samples.

```sh
python3 -B -m unittest discover -s tests -v
node tools/verify_glide.mjs
```

## Rev H · Reach and the Snap OLED retrofit

- The [universal strip](hardware/reach/projects/Reach3/checks/summary.json), [left hub](hardware/reach/projects/ReachHubL/checks/summary.json) and [right hub](hardware/reach/projects/ReachHubR/checks/summary.json) passed KiCad 10.0.9 ERC, DRC, parity, connection and saved-board read-back checks. Independent checks cover pin order, drill locations, paste apertures, actual copper and separation from the flex bands. The secondary tscircuit model checks 15/37/37 component holes, 19/49/49 surface pads, 9/30/30 vias and 26/43/43 trace paths respectively. Its exports are for reference only. [Rebuilding](hardware/reach/checks/reproduced.json) matched 25 plotted layers, 2,486 graphical primitives, 6 drill files and 17 source or check artifacts across the three jobs.
- [Saved CAD](hardware/reach/checks/parts.json) includes 26 individually closed meshes. The 239-solid [assembly](hardware/reach/checks/assembly.json) has 42 measured cap centers. The [hand check](hardware/reach/checks/hands.json) exercised 422 interference pairs per side including plugs, height supports, lock heads and supports. [Motion checks](hardware/reach/checks/motion.json) include 197 solid comparisons, 2,402 guide and cap-envelope samples, 1,914 sampled cable lengths and five flex-volume comparisons. The nominal minimum cap stroke gap in that sweep was 1.33 mm. These are specified tests of ideal geometry. Full tolerances, moving all parts simultaneously and manufacturing variation have not been qualified.
- [Harness field](hardware/reach/checks/cable-field.json) computes XY bounds of the modeled three-arc wires including 1 mm bundle radius for each of 163,014 individual placements on the 0.1 mm editor grid. The 42 same-hand pairs of independent wire envelopes have a minimum projected separation of at least 4.42 mm. These envelopes exclude plug bodies. Neither bundle stiffness nor contact retention or cable life is inferred. Use a physical routing fixture.
- [OLED assembly](hardware/reach/checks/display.json) covers the active area, 78 component comparisons, mirrored housings, the lead and relief, the stock G retrofit decks, extraction envelope and both former trays. Firmware replay checks initial screen clears, 42 single-key images, addressing, short transfer sizes, dim, sleep, wake and bus disconnects. [Archived boot tests](tests/test_reach_boot.py) run both hands of both variants with responding, missing and interrupted simulated displays. No timing, brightness, power or USB hardware result is claimed.
- [Browser checks](tools/verify_reach.mjs) compare 42 native cap placements, 42 framebuffer hashes, 3,388 end poses and 250 base limits against the Python model. Both the standard and asymmetric settings have been used to check coordinate export and unchanged hashes of all three board archives. The fitter and the editor exchange no USB reports and collect no keystroke history. See the [build steps](hardware/reach/) and [physical acceptance plan](hardware/reach/ORDER.md).

```sh
python3 -B -m unittest discover -s tests -v
python3 -IB tests/test_reach_boot.py
node tools/verify_reach.mjs
```

## Rev G · Snap, Slide and native USB-C

- The seven new KiCad projects have zero ERC findings, DRC findings, unconnected items and schematic parity discrepancies on save and read-back. The existing rule exclusions are preserved in the reports. For the Plus modules the independent TS reference covers all 40 U1 positions and nets. For Duo24C the full second model covers 199 component drills, six vias and 64 routed paths.
- Each [Snap FPC](hardware/snap/) has 31 named nets, 26 controller contacts, 21 MX receptacles, 21 diodes, 84 paste apertures, 40 vias, 109 NPTHs, 22 stiffeners and 14 bend regions. A clean build matched 16 Gerber layers, 4 drill files, 8,201 graphical primitives and 20 drawings or reports. The secondary model checks every pin, pad center, drill, trace and via. It reports three rectangular overlaps at the left thumb. [Measured circular gaps](hardware/snap/reference/Grove42SnapL/geometry-notes.json) are positive, about 1.0291, 0.4398 and 0.4398 mm. The selected part, stack, copper and tooling require supplier review.
- [CAD read-back](hardware/snap/CAD/verified.json) checks 76 interference groups per side, each lid, the 12 × 6 mm USB boot gauge, individual extraction envelopes, 4 mm of travel and probe points at each body support. The 442-solid STEP contains 42 cap centers. Check real clip geometry and tool access. The 39 fit pairs are sampled, not an exhaustive search over all hand shapes. Only the supplied settings have full reports in the standard project. Custom builders run checks again.
- [Slide](hardware/slide/CAD/verified.json) checks 15 structural STEP parts, 14 meshes, sheet DXF, 113 solids in the mounting view, 250 per-hand angle cases and projected moving clearances. The UI tests 34,500 combinations at allowed spacing edges. The fixture depends on preload, material, friction, levelness and grip. No load, impact, slip, comfort, durability or fatigue tests have been performed.
- Split firmware has a local layer gesture plus optional Fn-only data sharing. The two USB HID devices do not share a USB report. Host simulations exercise both maps, combinations, disconnects and wrong-device frames. The factory scan and dimension screens reject simulated faults. No real USB enumeration, NKRO, timing, analog or manufacturing acceptance is inferred.

Use [Type-C build notes](hardware/typec/), [Snap source](hardware/snap/) and [Slide source](hardware/slide/) in addition to the archived build instructions below. Run the portable tests after rebuilding the archives.

```sh
python3 -B -m unittest discover -s tests -v
node tools/verify_arc.mjs
node tools/verify_flex.mjs
node tools/verify_snap.mjs
node tools/verify_slide.mjs
```

## Rev F · Grove42 Flex

[Architecture and reproduction](hardware/flex/README.md) · [Left job](hardware/flex/projects/Grove42FlexL/checks/summary.json) · [Right job](hardware/flex/projects/Grove42FlexR/checks/summary.json) · [Assembly fits](hardware/flex/CAD/verified.json) · [CAD read-back](hardware/flex/CAD/assembly-check.json)

- **Electrical.** Both new jobs passed KiCad 10.0.9 ERC, trace DRC, schematic parity, unconnected checks and saved-board reread. The reports retain KiCad's own ignored-check list. The independent pin contract covers 31 net identities on the left and 37 on the right. Shared J1 labels occur in both counts. The tscircuit 0.0.1985 cross-check covers 119 and 145 component holes, 42 bottom SMD pads and 19 vias on each hand, plus 121 and 131 trace paths. It verifies pin nets and XY centers. KiCad defines actual rotated pads, mask, outline and fabrication files.
- **Fabrication data.** The flat pattern checker recomputes clearance and connectivity from intersecting copper. On the standard pattern distinct conductors are at least 0.27 mm apart and copper-to-outline is at least 0.47 mm. The plotted data check reads all 930 individual copper segments, flashed contacts, via locations, 84 paste apertures, two closed profiles and separate FR4 reinforcement regions. The two jobs have 168 plated drills including 38 vias and 134 non-plated drills. The 264 clearance holes on the stiffener layer are separate. A [fresh rebuild](hardware/flex/checks/reproduced.json) matched 7,864 parsed primitives across 16 Gerber layers, four Excellon files and 18 saved drawings or reports, ignoring volatile metadata.
- **Bends.** Each of 28 hinges carries two straight, laterally staggered tracks with no changes of direction within the bend. No lands or vias are in these regions. Default nearest stiffener distance is 3.836 mm, nearest via center 5.816 mm. A [screen of 78 flat patterns](hardware/flex/checks/sweep.json) covers every discrete value of every finger control in 39 mixed pairs. It does not enumerate every combination or replace a check on the generated parts.
- **Mechanical.** Each reimported formed circuit has one continuous substrate and 22 reinforcement pieces. Flex volume was compared to flat area less drills times 0.12 mm. Five new single-body structural part designs have watertight STLs. The checks include 168 retaining-lip probes, all 210 switch hole centers and sizes, header and fastener registration, and 41 sets of solid comparisons per hand. A straight solder-tool envelope tapers from 3.70 mm in diameter at 14 mm reach to a 1.30 mm tip. In the default model the 4 mm cap stroke envelope gives 1.27034 mm minimum lateral clearance between caps. The 270-solid reference assembly has 42 spherical contact surfaces transformed to within 0.0001 mm of their expected centers.
- **Custom export.** In addition to the default, complete boards, decks, beds and checks were generated for 52 mm left and 90 mm right with opposing 4°/12° thumb angles in both orders, and for an asymmetric example with a 53 mm left pinky and thumb angles of 9°/7°. The small builder regenerated this last example after extraction, matching the physical reports, switch poses and fold maps.
- **Digital limits.** There is no vendor-confirmed CAM, coupon, solder process, thermal fatigue result or fabricated prototype. The 8 mm neutral radius is a modeled static bend. Actual neutral axis, adhesive flow, coverlay webs, local curvature between supports, polarity and feeder rotation, plug and pin envelopes, printed warpage and fatigue require real process and fit checks. This is a geometric design. No force, lifetime, comfort, latency or cost measurements were made.

## Rev E · Grove42 Arc

Arc is an additional mechanical configuration of Grove42. The original 19 board designs and all firmware files are unchanged. Earlier Rev D results below apply to the shared electronics and flat build. Arc uses a separate mechanical stack and bill of materials.

- [Default geometry report](hardware/mechanical/Arc/verified.json) covers 13 valid STEP solids, their single-body watertight STLs, 42 tilted switch axes and 168 retaining lip probes. A separate 96-solid assembly was reopened. The sphere centers on its 42 actual dished keycaps match the contact transforms within 0.0001 mm. The same four strips, two thumb fans and three socket clearances are in the test kit.
- A conservative swept box per cap covers independent 0–4 mm travel. All 210 pairs on each side were checked in projection. The default projected minima are 1.2703 mm between caps, 0.9203 mm to a neighboring seat and 0.8144 mm to the assumed screw heads. The simplified switch housing check samples 17 heights in 0.25 mm steps. The 0.21 mm nominal minimum there needs real tolerance testing.
- [Range report](hardware/mechanical/Arc/range.json) combines all supported settings of each key into one convex hull of projected footprints. Disjoint hulls bound any independent choices, including mixed left and right settings. The conservative cap separation is 1.25781 mm. This is a projection argument across 729 poses per hand. It does not claim millions of CAD rebuilds or physical tests. Switch wobble and manufacturing tolerances lie outside the bounds.
- Independent rebuilds matched the default inspection data, 42 poses, 84 assignments, PCB fabrication geometry and drilled positions. Both limit pairs were built with left radii 52 mm and right radii 90 mm, swapping 4° and 12° thumb tilts. A browser download with left pinky 53 mm and thumb angles 9° and 7° was reimported in the browser and used to generate ten individual trial builds and two complete checked decks. These are test values only.
- [Sample catalog](docs/trials/catalog.json) records 39 radii at three primary home heights and nine thumb angles for each hand. The 135 individual trial STLs are checked for one closed volume, three openings, clip shelves and nominal tail clearance. Their individual ZIPs include SHA-256 digests in the catalog. The ring and index trials share their primary home height. The inner index position in the actual deck is 0.1 mm higher.
- Desktop and narrow-screen checks covered the WebGL preview, section, both hands, depth and radius sliders, per-finger download, fit-file export and reimport. The browser uses lightweight meshes, with a schematic sectional view. A Node check compares the 42 standard positions to the CAD export, exercises 486 hand and column settings and tests all 135 trial links against the catalog.
- Model assumptions include 17.6 mm cap envelopes, 13.7 mm switch lower bodies, a nominal pin-tip depth of 8.6 mm and insulated lead exit cylinders. There is no detailed cable harness, solder or manufacturer switch STEP. Verify actual component sizes, strength, switch hold, headroom, electrical isolation, lead routing, physical fit and comfort before committing to a full build.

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
python3 tools/arc_profile.py
python3 tools/arc_paper.py
python3 tools/arc_web.py
python3 tools/arc_trials.py
python3 hardware/flex/build.py --standard
python3 hardware/flex/checks/sweep.py
python3 hardware/flex/src/flex_assets.py
python3 hardware/flex/src/flex_book.py
python3 tools/pack.py
node tools/verify_arc.mjs
node tools/verify_flex.mjs
python3 -B -m unittest discover -s tests -v
```

Keep a separate unmodified checkout of the release to compare plots. Run the following from that checkout after rebuilding its sibling.

```sh
python3 tools/compare.py ../fresh-copy/hardware --report comparison.json
```

The optional render tool uses Blender 5.2 in background mode. It takes a profile name. For example, run `blender -b --factory-startup -t 5 -P tools/render.py -- Cedar48`. Renders are illustrative, and assembled component shapes are approximate. No manufacturer STEP files are included.


The browser renderer is built separately with Node, npm and Bun. From tools/arc-browser run `npm install --ignore-scripts`, then `npm run build`. Keep the accompanying Three.js license and repeat packaging after any browser change. Set CEDAR_TTF to a Traditional Chinese TrueType font for embedded CJK glyphs in the paper guides. The clean design environment used Python 3.12. For a render, pass `Grove42 --arc` after the Blender separator. Use one of `--column`, `--well` or `--tilt` for the other views.
