# Grove42 Snap engineering source

[User guide](../../SNAP.md) · [使用與換軸](../../SNAP.zh-TW.md) · [Factory drawing notes](ORDER.md) · [Slide mounts](../slide)

Two active, independently enumerated USB devices. The native KB2040 ports carry all external signals. Unlike the earlier Flex job, this revision contains no J1. A side scans four rows of six, with three unused thumb cells. Each switch position has two electrical contacts and five unplated holes through its backed island.

| Hand | Local R0 through R3 | Local column order | Global SW positions |
| --- | --- | --- | --- |
| L | SCK, MISO, MOSI, D10 | D2, D3, D4, D5, D6, D7 | 1–6, 13–18, 25–30, 37–39 |
| R | D6, D7, D8, D9 | MISO, SCK, A0, A1, A2, A3 | 7–12, 19–24, 31–36, 40–42 |

The 1.48 mm top reinforcement includes adhesive. The 0.12 mm PI core assembly, neutral radius of 8 mm, 1.60 mm local stack, 0.12 mm upper stops and nominal 0.15 mm lower pads must be verified together. Do not assume a stock quick-turn stack. The assembly STEP represents the nominal curve on 5° cradles. It omits solder, routing, internal contact springs, cables and threaded hardware. The simplified USB, switch and socket shapes are inspection envelopes. Catalog searches found no exact STEP for KB2040 or CPG151101S11. The left thumb's three tscircuit rectangular overlaps remain documented under reference/Grove42SnapL. The round holes have positive nominal separation.

## Rebuild

Run in a full scratch checkout from the repository root, Python 3.12, dependencies from requirements-design.txt and KiCad 10.0.9 with KICAD_CLI set if necessary. The code shares mathematical and plotting primitives with Flex. Keep its source directories intact.

```sh
python3 -B hardware/snap/build.py --standard
python3 -B hardware/snap/checks/snap_sweep.py
python3 -B hardware/snap/checks/ts_check.py
python3 -B hardware/snap/src/snap_assets.py
python3 -B hardware/snap/src/snap_book.py
python3 -B tools/typec_pack.py
python3 -B tools/pack.py
node tools/verify_snap.mjs
```

Install the pinned tscircuit dependencies in hardware/electrical first for the secondary check. For the 3D browser build, use the dependencies in tools/arc-browser and run bun build-snap.mjs there. The render entry is tools/flex_render.py under Blender with an image mode followed by --snap. For a second checkout's independent output compare with checks/reproduce.py and its absolute path to hardware/snap. The personal CLI is described in BUILDER.txt. Assembly notes and actual board files take precedence over the browser illustration.

Do not ship factory/accept.py as code.py. Repeat all hardware tests on real parts and restore each hand's seven files. The measurement sheets intentionally contain no claimed factory results.
