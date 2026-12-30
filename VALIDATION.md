# What was checked

Release scope is **12 configurations, 13 PCB projects, no physical samples**. A passing design check only establishes the tested property. The bundled reports keep KiCad's ignored check list and all findings visible.

| Evidence | Test | Limitation |
| --- | --- | --- |
| KiCad 10.0.9 | Export, schematic ERC, refill and save copper, PCB DRC, unconnected checks, schematic parity, read-back DRC | Project rules, not vendor sign-off. Passive symbol pins do not validate power consumption. |
| Manufacturing output | Independently compare each plated and unplated drill coordinate and diameter to the model. Check copper-layer count, board edge and analog planes. Check placed SMD designators. | Validate panelization, tolerances, layer stack, stencil apertures and vendor rotations separately. |
| MX + Choc | Recompute connectivity by intersecting trace and pad geometry with Shapely. Verify pitch, keepout spacing and header assignments. | No switch contact resistance, debris or insertion tests. |
| tscircuit 0.0.1985 | Cross-check baseline physical coordinates and all logical pin assignments in the 48-key matrix. | Supporting model only. Manufacturing uses KiCad. |
| Hall | Check sensor polarity in the footprint, enable lines, shared ADC paths, four-layer count and isolated EP. Simulate both increasing and decreasing signals, hysteresis, rapid retriggering, record corruption, and a failed ADC read. | No measured magnetic transfer curve, temperature drift, settling margin or end-to-end latency. |
| Touch, socket and split | Check electrode pulldown map, socket hole offsets, ribbon pin order and assembled split net identities. | Cable noise, touch sensitivity, socket fits and mechanical strain need bench testing. |
| Mechanical | Load STEP files, check single valid solids, STL volume and watertightness, compare volumes, count and locate DXF cutouts, check split seam and dimensions. | Process shrinkage, plate stiffness, USB plug fit and switch retention must be prototyped. |
| Firmware | Replay every physical key across three layers. Check modifier handling, release order, repeated keys, six-key overflow, and rejected invalid model/configuration data. | Desktop Python and simulated I/O do not establish CircuitPython timing or real USB enumeration. |
| Editor | Use browser input, export JSON, reimport it, check model rejection and feed a changed binding into the same firmware logic. | The browser sends no OS keyboard events. |

Reports are in each project’s `checks/` directory. The mechanical inspection report is in [results.json](hardware/mechanical/checks/results.json). Pin definitions come from the [real KB2040 board](https://github.com/adafruit/Adafruit-KB2040-PCB/blob/main/Adafruit%20KB2040.brd) and [CircuitPython aliases](https://github.com/adafruit/circuitpython/blob/main/ports/raspberrypi/boards/adafruit_kb2040/pins.c). Other component references are in [BUILD.zh-TW.md](BUILD.zh-TW.md).

## Reproduce

The checked environment used Python 3.12, KiCad CLI 10.0.9, cadgen 0.6.6 and tscircuit 0.0.1985. Use a clean checkout.

```sh
python3 -B -m unittest discover -s tests -v
python3 tools/profiles.py
# Install design dependencies only if regenerating geometry
python3 -m pip install -r requirements-design.txt
(cd hardware/electrical && python3 board.py && python3 verify.py && python3 export.py)
python3 hardware/mechanical/build.py
python3 tools/pack.py
```

The optional render tool uses Blender 5.2 in background mode. It takes a profile name. For example, run `blender -b --factory-startup -t 5 -P tools/render.py -- Cedar48`. Renders are illustrative, and assembled component shapes are approximate. No manufacturer STEP files are included.
