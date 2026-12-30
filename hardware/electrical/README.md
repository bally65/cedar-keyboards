# Electrical design

The authoritative per-board projects live in **projects/**. All geometry is in mm as viewed from above, USB toward the top, +y toward the user. Keep the project, libraries and library tables together. The switch, diode, magnetic and sensor pads have explicit pin definitions. The data-model generator writes the schematic, routed board, libraries, BOM, KiCad checks, Gerber/Excellon archive, exported schematic PDF, and position file for boards with fitted SMDs.

Each build regenerates its target project directory. Commit manual changes or work on a copy. The manufacturing archives use KiCad geometry. They never come from the illustrative web keyboard.

```sh
# KiCad 10.0.9 CLI on PATH. KICAD_CLI can specify a different executable path.
python3 board.py
python3 verify.py
python3 export.py Cedar48
# All 19 PCBs
python3 export.py
```

**Grove42.** Run `python3 export.py Grove42L Grove42R` for the two halves. With the tscircuit dependencies installed, `python3 ts_grove.py` also checks their netlists, holes and trace coordinates and exports reference drawings into dist. These extra tscircuit plots use a rectangular envelope and circular pads. Only KiCad defines the final board perimeter and pads. The rotating switches use local coordinates and whole-footprint rotations. J1 is straight-through, and the controller is on the right only.

**Staggered variants.** The original Pico uses its own USB and regulator. The Classic boards fold each physical row over eleven shared columns. Their four copper layers are signals. Flux61 uses an enable bus, ground and 3V3 planes, and analog returns. Its 21 × 3 table has two unused cells. The firmware builder emits a physical switch lookup, skipping those cells. Each profile records switch positions in mm from the upper-left board corner. Its array index plus one equals the SW reference.

Classic routing uses scikit-image for short runs around physical obstacles. Install the pinned design packages in the repository root before rebuilding. The analog sensor cell is common to all three Flux sizes. The calibration data and the code for a given PCB remain model-specific.

**Cedar48 reference.** To compare the separate tscircuit implementation, install Node, Bun and the dependencies in package.json. Use the pinned tscircuit version. Its CAD attributes, generic parts and circular fallback pads do not encode all KiCad mask, board edge or legend details.

```sh
npm install
npx tsci check netlist index.circuit.tsx > netlist.txt
npx tsci build index.circuit.tsx
python3 validate_ts.py netlist.txt
```

The check reads every pin assignment and compares generated drill locations, all twelve via centers, 124 explicit trace paths, trace widths and layer assignments. The KB2040 carries its own power and USB connector. Digital switch boards intentionally route only matrix signals. A generic chip symbol therefore produces informational power-pin metadata messages in tscircuit. React may log a list key warning. Inspect the resulting circuit JSON for actual errors.

See [validation](../../VALIDATION.md) and [build guide](../../BUILD.md) for remaining prototype work. Geometry checks do not certify a ribbon harness, sensor, touch threshold, commercial switch or assembly process.
