# Slide mechanical source

Use the repository root and the dependencies in requirements-design.txt. Start from a fresh checkout with the Snap generation already present. Run the following to generate the mechanical set and the interactive geometry.

```sh
python3 -B hardware/slide/build.py
python3 -B hardware/slide/src/slide_book.py
node tools/verify_slide.mjs
```

The mechanism uses the existing mechanical profiles, the Snap geometry and shared mesh helpers. Full reproduction requires the complete repository. The 3 mm sheet is defined by slide_cut.dxf. All output units are mm. The two machined bars use M5 holes and both saddles M3 tapped pilots. Fasteners in the assembly are clearance gauges with cosmetic heads. Purchased hardware has no modeled threads. The mounting STEP omits the circuit, cable, screw tips and small electronics. See the independent Snap assembly for the detailed keyboard core.

Read-back tests check the DXF slot endings, STL topology, STEP bodies, moving pad envelopes, center alignment over the entire mm grid and radial clearance every degree. The 3D page uses actual meshed parts and keeps the two sides separated via projected bounds. The locks rely on friction and the tray is lift-off. Test slip, wear, strength, heat and tolerances before use.
