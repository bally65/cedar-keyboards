# Cedar Keys

**[改鍵工坊 / Keymap Studio](https://bally65.github.io/cedar-keyboards/)**　·　[繁體中文組裝手冊](BUILD.zh-TW.md)　·　[English guide](BUILD.md)　·　[Downloads](https://github.com/bally65/cedar-keyboards/releases/latest)

Open keyboard designs with editable KiCad projects, mechanical CAD, CircuitPython firmware and an offline-capable editor. Designed around a USB-C Adafruit KB2040. Pick a layout to get the right files, or explore the keymaps without owning a board.

![Cedar48 enclosure and layout render](docs/images/Cedar48.png)

**Rev A, engineering prototypes.** The illustrations use the saved case and plate meshes with simplified keycaps and electronics. No physical boards, assembled switches, USB compatibility, magnetic travel or latency have been tested. Prototype before ordering a batch.

## Choose a model

The number after each name is a key count. These are ortholinear layouts with a 19.05 mm pitch. MX variants use single-unit keycaps and need no stabilizers.

| Model | Best for | Input | Kit |
| --- | --- | --- | --- |
| Cedar12 | 3 × 4 shortcut pad | Soldered MX | [12 keys](docs/downloads/Cedar12-kit.zip) |
| Cedar16 | Top-row numbers and optional keypad layer | Soldered MX | [16 keys](docs/downloads/Cedar16-kit.zip) |
| Cedar48 | Compact two-thumb layout | Soldered MX | [48 keys](docs/downloads/Cedar48-kit.zip) |
| Cedar60 | Extra number row | Soldered MX | [60 keys](docs/downloads/Cedar60-kit.zip) |
| Cedar72 | Function row and number row | Soldered MX | [72 keys](docs/downloads/Cedar72-kit.zip) |
| Breeze48 | Low-profile keycaps | Kailh Choc V1 | [48 keys](docs/downloads/Breeze48-kit.zip) |
| Swap12 | Switch sampler | MX hot-swap | [12 keys](docs/downloads/Swap12-kit.zip) |
| Swap48 | Switch changes without resoldering | MX hot-swap | [48 keys](docs/downloads/Swap48-kit.zip) |
| Flux12 | Calibrate Hall sensors on a small board first | Analog magnetic | [12 keys](docs/downloads/Flux12-kit.zip) |
| Flux48 | Per-key calibration and relative retriggering | Analog magnetic | [48 keys](docs/downloads/Flux48-kit.zip) |
| Touch12 | Flush, switchless surface | Self-capacitive | [12 zones](docs/downloads/Touch12-kit.zip) |
| Duo48 | Two halves with one USB cable | Soldered MX, passive ribbon | [24 + 24](docs/downloads/Duo48-kit.zip) |

![Duo48 passive split keyboard render](docs/images/Duo48.png)

## Try it

Open [Keymap Studio](https://bally65.github.io/cedar-keyboards/) or download the [single-file editor](docs/downloads/Cedar-Keys-Offline.html). Choose a model, select a keycap and assign a new function. Try the preview or import and export a keymap. The editor uses only local storage. The offline file needs a connection only for external downloads and documentation.

The firmware ZIP for each model includes the five files to place at the root of a matching CircuitPython device. Flux keyboards require serial calibration on first use. Do not copy a matrix profile to a magnetic board. Disconnect USB before interconnecting Duo48 halves. See [assembly and testing](BUILD.md).

## Source and evidence

- [Electronics](hardware/electrical) contains the data model, manual routes, local symbols and footprints, editable projects, PDF schematics, design check reports and Gerber/Excellon packages. The authoritative production geometry lives in the per-model KiCad projects. The additional tscircuit model checks the 48-key baseline.
- [Mechanical](hardware/mechanical) contains STEP, STL and DXF. Large trays also have printable halves for smaller beds. [Geometry checks](hardware/mechanical/checks/results.json) record dimensions, signed volume, openings and topology.
- [Firmware](firmware) separates HID state, scanners and model profiles. No background service or desktop driver is required.
- [Checks and reproduction](VALIDATION.md) documents the design checks and remaining bench work. Run the following from the repository root with Python 3.10 or later for the offline tests.

```sh
python3 -B -m unittest discover -s tests -v
```

[MIT](LICENSE) applies to original design files, documentation, firmware and the editor. Purchased components, external tools, CircuitPython and manufacturer data retain their own licenses. No vendor endorsement is implied.
