# Grove42 Flex • Design and reproduction

[中文組裝](../../FLEX.zh-TW.md) · [Assembly](../../FLEX.md) · [CAM notes](FAB-NOTES.md) · [3D inspector](https://bally65.github.io/cedar-keyboards/flex.html)

The geometry starts from the same 42 contacts as the Arc build. Project the home row onto one common plane for routing, and let the two ends of each finger column rise independently. Horizontal XY layout, scan order and the passive link stay unchanged. For the thumb cluster, each end rotates toward the middle along its own chord. Components mount on locally stiffened surfaces. The structural deck carries the switches and the bed supports the stationary bends.

## Mathematics of the blank

The XY datum is the rear left of the original 158 × 124 mm board rectangle, viewed from the key side. Positive Y points toward the typist. In CAD use (x, 124 − y, z) with positive Z upwards. Exported Gerbers and placement tables use the KiCad plotting convention for Y. fold-map.csv, cathodes.csv and FR4-relief.csv use positive Y toward the user.

The developed distance between any two switch centers comes from the end angle θ, contact-plane projected separation p and offset D from the contact center to the flex neutral surface. D is 12.8 + 5 + 1.2 + 0.06 = 19.06 mm. The contact rise is p tan(θ/2), with θ = asin(19.05/R) for each finger. The thumb uses its actual plan chord and the selected end angle. Each branch has two equal straight runs and an arc of radius b = 8 mm.

```text
Projected offset between neutral-surface centers    q = p + D sin θ
Length on either tangent                           t = (q − b sin θ) / (1 + cos θ)
Developed distance                                 L = 2t + bθ   (θ in radians)
```

The web is 7.8 mm wide. Only the interval from t to t + bθ bends. During the web preview the angle is scaled while arc length is fixed. The neutral surface is modeled at the middle of the nominal film. This assumption needs verification for the supplier's stack. There is no stress or life prediction.

## How to reproduce

Use Python 3.12 with the root requirements-design.txt, KiCad CLI 10.0.9 on PATH or set KICAD_CLI. Run from a clean copy of the repository. The standard command rewrites both jobs and CAD data. For a different hand size see the custom build command in the [assembly guide](../../FLEX.md).

```sh
python3 hardware/flex/build.py --standard
python3 hardware/flex/checks/sweep.py
python3 hardware/flex/src/flex_assets.py
python3 hardware/flex/src/flex_book.py
python3 tools/pack.py
python3 -B -m unittest discover -s tests -v
node tools/verify_flex.mjs
```

Run `python3 hardware/flex/checks/reproduce.py ../fresh-copy/hardware/flex` from the reference checkout to compare an independent build. The optional secondary model uses the same pinned tscircuit and Bun dependencies as hardware/electrical. Install them in hardware/electrical and run `python3 hardware/flex/checks/ts_check.py`. Its generated exports under dist are reference-only. The parts API had no matching KB2040, MX switch or 1N4148W assembly. Purchased components use dimensioned envelopes including a generic 10-pin vertical header footprint and cable clearance, independent of any single connector vendor.

For the browser bundle use `bun build-flex.mjs` in tools/arc-browser with its npm dependencies installed. For the illustrations run `blender -b --factory-startup -t 6 --python-exit-code 1 -P tools/flex_render.py -- foil` from the repository root after generating flex-data.js. Repeat with front, stack and assembly before rebuilding the guide. The solder-side render emphasizes tracks. The web overlay combines layers to show the selected switch circuit. The current CAD assembly omits conductive artwork, cabling and fasteners. Its FPC outline, drilled substrate, reinforcements, keycaps and printed structures come from the part models.

## Review before ordering

The upper and lower STEP/STL parts and the shim use print datums. Move the upper up 17.60 mm, the forming bed up 9 mm and the shim to the labeled IO position at 15.60 mm for assembly. The FPC STEP is already in tray coordinates. Order the two flat jobs separately. The [bill of materials](Flex-BOM.csv) covers one keyboard. Use the reinforcement Gerber in each job and confirm the overlay, notches and matching hole clearances with the fabricator.
