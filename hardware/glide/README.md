# Glide design records

[中文說明](../../GLIDE.zh-TW.md) · [English manual](../../GLIDE.md) · [Slide preview](https://bally65.github.io/cedar-keyboards/glide.html) · [Source drawings](CAD/STEP/) · [Electrode and mask outlines](overlay/) · [Physical checks](factory/first-article.csv)

The sloped housing replaces the flat Rev H covers. It retains the four mounting axes per hand. Cables are enclosed and the grip surface has no projecting control. Two physical hands take two separate choices of 12°, 18° or 24°. The electrode order is always from the typist's left to right. All SVGs share the same face-up origin in millimetres. The copper and mask artwork are separate operations. White in the mask means unprinted.

## Reproduce

Use Python 3.12 with the pinned project CAD dependencies in a fresh source checkout. Work from the repository root. For existing projects keep backups of your own manufacturing and inspection data.

```sh
python3 -B hardware/glide/build.py
(cd tools/arc-browser && bun install && bun build-glide.mjs)
python3 -B hardware/glide/src/glide_book.py
python3 -B tools/glide_pack.py
python3 -B -m unittest discover -s tests -v
node tools/verify_glide.mjs
```

The personal layout export works on a complete checkout or the Reach + Glide kit. Replace the second argument with the downloaded JSON and choose a new output directory. Use --chart-only for standard-library operation.

```sh
python3 -B hardware/glide/arrange_glide.py hardware/reach/examples-asymmetric.json --left 12 --right 24 --out placed
```

## Limits

The fit check reads all six printed seats and both optical stacks, includes the two host designs, key envelopes, USB boot and optical aperture, and checks 42 key centers in the assembled view. The input check compares planned wires to the original unconnected controller lands in the four host board files. It does not qualify wires, contact positions, solder joints, timing, noise, electrical isolation, coatings, sight lines or physical fit. The unaltered manufacture archives still require approval for their nonstandard stiffeners and switch geometry. The simulation uses artificial signals and a software display. The test scripts deliberately identify physical measurements as absent.
