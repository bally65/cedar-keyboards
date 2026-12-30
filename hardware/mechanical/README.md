# Mechanical sources

Each drawing and tray is dimensioned in millimeters. CAD looks down +Z with USB at the rear. A PCB coordinate (x, y) becomes (x, board height − y) in CAD. The insulating tray starts at Z=0. Its 3 mm floor and 6 mm internal standoffs put the PCB bottom at Z=9. On builds with a flat plate, its bottom is 3.5 mm above the PCB top for MX or magnetic switches and 1.0 mm for the low-profile edition. Primary 1u columns use a nominal 19.05 mm pitch.

| Keyboard | Tray | Plate and DXF | Printed alternative |
| --- | --- | --- | --- |
| Cedar12, Swap12, Flux12 | cedar12_tray | cedar12_plate, cedar12_cut | One piece |
| Touch12 | cedar12_tray | No plate | One piece |
| Cedar16 | cedar16_tray | cedar16_plate, cedar16_cut | One piece |
| Cedar48, Swap48, Flux48 | cedar48_tray | cedar48_plate, cedar48_cut | cedar48_left + cedar48_right |
| Breeze48 | cedar48_tray | breeze48_plate, breeze48_cut | cedar48_left + cedar48_right |
| Cedar60 | cedar60_tray | cedar60_plate, cedar60_cut | cedar60_left + cedar60_right |
| Cedar72 | cedar72_tray | cedar72_plate, cedar72_cut | cedar72_left + cedar72_right |
| Duo48 | duo48l_tray and duo48r_tray | duo48l_plate and duo48r_plate, both cut files | Two separate halves |
| Grove42 Arc | grove42l_tray and grove42r_tray | Arc/STEP and Arc/STL with tilted seats | Printed decks, no DXF, 3 mm spacers |
| Grove42 | grove42l_tray and grove42r_tray | grove42l_plate and grove42r_plate with matching cut files | Matched rise05 or rise10 supports, or flat feet |
| Classic61 | classic61_tray | No plate | classic61_left + classic61_middle + classic61_right |
| Classic87 | classic87_tray | No plate | classic87_left + classic87_middle + classic87_right |
| Classic104 | classic104_tray | No plate | classic104_left + classic104_middle + classic104_right |
| Flux61 | flux61_tray | flux61_plate, flux61_cut | flux61_left + flux61_middle + flux61_right |

Tray sections have flat butt joints. Align them with the continuous PCB and the one-piece plate where supplied. Duo48 and Grove42 use independent plates. Flux61 needs a 1.2 mm PCB, five stabilizers and ten 7 × 16.5 mm plate windows. Do not swap its shell with Classic61. The three-section Classic and Flux61 designs each fit within 181 × 156 mm per segment. Leave room for a brim.


From this directory, with cadgen 0.6.6, build123d 0.11.1 and trimesh, run `python build.py`. It produces the STEP solids and one CUT layer for each plate DXF. Slotted plate and wide staggered tray STLs are tessellated from the saved STEP solids with OpenCascade. The initial generic mesh export left open triangles at repeated slots and posts. Only checked, closed meshes are included. Use `python checks/geometry.py` to recheck the files without modifying geometry.

Grove42 uses a 6 mm PCB corner radius, mirrored finger stagger, a radius-86 mm thumb fan and tilted removable frames. Rev D trays measure 168.8 × 178.19 × 16.8 mm. The STL and STEP files named grove42_sample contain a 62 mm wide contact sample. The main profile uses two quintics with horizontal, zero-curvature endpoints. Eight de Casteljau spans per ramp improve triangulation at the inflections. The casing and cradles receive tangent fillets. A Rev C PCB and plate fit the new tray. Do not mix tray and support revisions. Print either matching support pair with its flat underside down. Review/grove42_assembly.step is a 5° visual check only. It omits assembly hardware, drilling detail and the cable. Its keycaps, controller and switches are illustrative.

Trays have no commercial switch models embedded. A parts catalog lookup did not return matching controller or switch CAD. Preview renders use the CAD tray and plate, plus illustrative keycaps, USB connector, module, fasteners and switches. Validate actual component clearances before manufacturing. The open controller pocket is intentional. Operate away from conductive surfaces and use insulating feet.

## Rev E · Grove42 Arc

[Build and fitting instructions](../../ARC.md) · [繁體中文](../../ARC.zh-TW.md) · [3D studio](https://bally65.github.io/cedar-keyboards/arc.html)

The Arc assemblies place switches along a circular arc above each rigid backplane. The [layout](src/arc_layout.py) works in tray coordinates. Elevations refer to the contact center, 12.8 mm above the seat along the switch axis. [Solids](src/arc_design.py) are oriented for printing. Add 13.6 mm to deck Z for assembly. Cap files have the bottom edge of the skirt at Z=0. In service, place it 5.7 mm up the local switch axis from the seat. The optional palm lift prints on one short end. Use boost_position for assembly.

Use [Arc/Arc-BOM.csv](Arc/Arc-BOM.csv) for the whole keyboard. The two PCB bills contain the flat mounting hardware. The original 1.5 mm flat plates and 3.5 mm standoffs do not go in the Arc stack. The switch aperture itself still has a 1.5 mm retaining lip. The [review assembly](Arc/Review/grove42_arc_view.step) includes 42 modeled keycaps and simplified electronics, with the case on 5° supports. It omits the optional lifts, wiring and fasteners. Use individual solids for fabrication.

Run `python checks/arc.py` for the default parts and `python checks/arc_range.py` for slider envelopes. From the repository root `python tools/arc_profile.py` regenerates the mechanical settings, 42 poses and 84 wire assignments. Use tools/arc_custom.py for personal parts in a new location. Use tools/arc_trials.py to rebuild the downloadable sample library.
