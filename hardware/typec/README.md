# Native USB-C variants

See [series.csv](series.csv) and [assembly and controls](../../TYPEC.md). This directory supplies five distinct rigid jobs in addition to the two Snap FPCs. Eleven unmodified KB2040 designs already have native Type-C. All 17 recommended builds are listed separately from the archived single-controller and Micro-USB versions.

The C-suffix Classic and Flux61 layouts retain the Pico-format 40 header contacts. Their module, board legend, BOM, schematic, host fit sheet, controller ID and firmware refer to Waveshare RP2040-Plus 16MB. Compare against the [published dimensions](https://docs.waveshare.com/RP2040-Plus) and [schematic](https://files.waveshare.com/upload/d/d1/RP2040_Plus.pdf). USB CC and data routing stay on the module. Check actual pin height, rear overmold, board orientation and analog behavior before ordering. No battery is fitted. Duo24C removes the ribbon, stubs and remote signals, reindexes the 24 local positions and fits the right-hand tray on both hands. Its local scan addresses become 48 unique keys through the paired L and R firmware.

The secondary tscircuit proof covers U1 pin identity and hole centers for each 40-pin variant. The Duo24C proof additionally checks every contact, via and routed segment. KiCad provides all manufacturing output. The pin proofs do not establish USB compliance.

```sh
python3 -B hardware/typec/build.py
python3 -B hardware/typec/ts_check.py
python3 -B hardware/typec/paper.py
python3 -B tools/typec_pack.py
python3 -B tools/pack.py
```

Use the dependencies and caveats from [validation](../../VALIDATION.md). The first command invokes the existing PCB exporters under hardware/electrical with separate output roots. Regenerate the alternate previews via tools/render.py in Blender with the logical model name followed by --typec.
