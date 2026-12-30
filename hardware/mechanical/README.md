# Mechanical sources

Each drawing and tray is dimensioned in millimeters. CAD looks down +Z with USB at the rear. A PCB coordinate (x, y) becomes (x, board height − y) in CAD. The insulating tray starts at Z=0. Its 3 mm floor and 6 mm internal standoffs put the PCB bottom at Z=9. The plate bottom is 3.5 mm above the PCB top for MX or magnetic switches and 1.0 mm for the low-profile edition. All 1u key positions are 19.05 mm apart.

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

The optional left/right STLs are coplanar butt joints, not snap fits. Use the full one-piece plate and PCB to locate these two tray pieces. Duo48 uses two independent plates.

From this directory, with cadgen 0.6.6, build123d 0.11.1 and trimesh, run `python build.py`. It produces the STEP solids and one CUT layer for each plate DXF. Slotted plate STLs are tessellated from the saved STEP solids with OpenCascade. The initial generic mesh export left open triangles at repeated slots. Only checked, closed meshes are included. Use `python checks/geometry.py` to recheck the files without modifying geometry.

Trays have no commercial switch models embedded. A parts catalog lookup did not return matching controller or switch CAD. Preview renders use the CAD tray and plate, plus illustrative keycaps, USB connector, module, fasteners and switches. Validate actual component clearances before manufacturing. The open controller pocket is intentional. Operate away from conductive surfaces and use insulating feet.
