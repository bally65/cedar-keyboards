# Grove42 Reach · Rev H

[中文調整與裝配](../../REACH.zh-TW.md) · [English](../../REACH.md) · [Interactive fit](https://bally65.github.io/cedar-keyboards/reach.html) · [Keymap editor](https://bally65.github.io/cedar-keyboards/reach-map.html) · [Factory notes and sources](ORDER.md) · [Verification](../../VALIDATION.md)

![One flex circuit and three lockable switch positions](../../docs/images/Grove42-Reach-cassette.png)

Choose the [Reach kit](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Reach-kit.zip) for a new adjustable keyboard. Each hand has six vertical three-key groups and one horizontal thumb group. The center seat translates with the whole group. Two curved slots guide each end seat. Set position with two M3 clamps per group, then the end angles with two M2 locks per end. The lock hardware bears the loads. The 0.12 mm thick PI assembly has three rigidly reinforced islands and two 7.2 mm flexible spans. Side access to locks may require temporarily moving or removing adjacent groups.

The [Snap OLED kit](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Snap-OLED.zip) is for the standard Rev G upper structure only. It includes two replacement decks with a wire recess. Both stock electronics stay in place. This option keeps Snap's fixed positions and 4 × 6 scanner. The [Reach firmware](../../firmware/reach/) uses a 3 × 7 matrix per hand and different profiles. Each half plugs into its own USB host or hub port.

| Part | Quantity | Source |
| --- | --- | --- |
| Reach3 | 14 identical flex strips | [KiCad and fabrication output](projects/Reach3/) · [Three-key assembly](CAD/STEP/reach_unit.step) |
| ReachHubL and ReachHubR | one per hand | [Left](projects/ReachHubL/) · [Right](projects/ReachHubR/) |
| Switch carriers, trays and mounts | [Reach-BOM.csv](Reach-BOM.csv) | [STEP](CAD/STEP/) · [STL](CAD/STL/) · [base sheet](../slide/CAD/DXF/slide_cut.dxf) |
| OLED and concealed controller | [OLED-BOM.csv](OLED-BOM.csv) | [Section](CAD/STEP/oled_section.step) · [Fit report](checks/display.json) |
| Standard mounting view | both hands | [Assembly](CAD/STEP/grove42_reach.step) · [Reference pose](Grove42-Reach-fit.json) |
| Production checks | one record per article | [Checklist](factory/checklist.csv) · [Read-only file comparison](factory/verify_ready.py) |

Each manufacturing ZIP represents a single flattened board. Use the companion BOM, placement and bend specifications. Select a qualified flex fabricator before building a sample. The supports, adhesives, fasteners and cable bends need physical review. The CAD models include simplified purchased-part gauges. These designs have no measured lifetime or ergonomic validation.

## Reproduce a personal position

Save a profile in the browser. In an unpacked Reach kit, run the following in the top directory. In the source repository, prefix the example file with `hardware/reach/`. Give each build a new destination. The optional CSV-only mode uses the standard library. Full STEP needs Python 3.12 and the packages in requirements-design.txt.

```sh
python3 -B hardware/reach/arrange.py examples-asymmetric.json --out chart --chart-only
python3 -B hardware/reach/arrange.py examples-asymmetric.json --out placed
```

The file records lateral shift, longitudinal shift, A angle and B angle in mm and degrees. Positive lateral means outward on both hands. The remote key is A except on the thumb group where A is the left key. Placement verification reads the saved STEP, measures all 42 cap centers and checks that the board archive hashes remain unchanged. Use keymap.json separately for remapping.

## Rebuild the standard design

Work in a fresh source checkout with KiCad 10.0.9. Set the environment variable KICAD_CLI to its CLI path if it is outside PATH. Run in the project root. The geometry command regenerates all 32 STEP files and 26 STL meshes in the Reach directory. Two old rigid tray files in the kit are used solely to check the Snap display retrofit. Rebuilding electric projects is a separate operation and replaces the project outputs.

```sh
python3 -m pip install -r requirements-design.txt
python3 -B hardware/reach/checks/check_jobs.py
python3 -B hardware/reach/build.py --geometry
```

Use `python3 -B hardware/reach/build.py --boards` only to deliberately regenerate the boards. Run the independent comparison and geometry build again afterward to refresh evidence tied to specific ZIP files. The website, guide artwork and packaging steps require the full repository. Use the pinned versions in hardware/electrical and tools/arc-browser. The secondary model validates connectivity. Manufacture from the KiCad project outputs.

```sh
(cd hardware/electrical && bun install)
python3 -B hardware/reach/build.py --ts
(cd tools/arc-browser && bun install && bun build-reach.mjs)
python3 -B hardware/reach/src/reach_book.py
python3 -B tools/reach_pack.py
python3 -B -m unittest discover -s tests -v
node tools/verify_reach.mjs
(cd docs/downloads && shasum -a 256 -c SHA256SUMS)
```

The OLED placement is derived from Adafruit's QT board drawing. The curved carriers, lock geometry, PCB layouts, firmware UI, online position controls and verification sources are original project work. Component data, tools and third-party licenses remain with their authors. [MIT](../../LICENSE) covers this project's contributions.
