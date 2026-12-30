"""Exercise the hand layout independently of the board renderer. Standard library only."""

import csv
import io
import json
from math import dist
from pathlib import Path
import sys
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
E = ROOT / "hardware/electrical"
sys.path[:0] = [str(E), str(ROOT / "tools"), str(ROOT / "firmware")]
from board import generate
from profiles import defaults, hardware
from engine import Engine, validate
from grove import profile
from grove_checks import verify


class Grove(unittest.TestCase):
    def test_mirrors_and_fans(self):
        whole = profile("Grove42")
        left, right = (profile("Grove42" + side) for side in "LR")
        keys = whole["ergokeys"]
        self.assertEqual(sorted(left["ergokeys"] + right["ergokeys"], key=lambda k: k["index"]), keys)
        self.assertEqual(len({p["scan"] for p in keys}), 42)
        self.assertEqual([k["angle"] for k in keys[-6:]], [0, 15, 30, -30, -15, 0])
        for row in [keys[:12], keys[12:24], keys[24:36], keys[36:]]:
            for a, b in zip(row, reversed(row)):
                self.assertAlmostEqual(a["x"] + b["x"], 158, 4)
                self.assertEqual(a["angle"], -b["angle"])
                self.assertEqual(a["y"], b["y"])
        for i in range(12):
            self.assertAlmostEqual(keys[i + 12]["y"] - keys[i]["y"], 19.05)
        for k in keys[36:]:
            x = k["x"] if k["side"] == "L" else 158 - k["x"]
            self.assertAlmostEqual(dist([x, k["y"]], [92.65, 179.45]), 86, 3)

    def test_wiring_and_reversed_cable_rejection(self):
        seen = set()
        for hand in "LR":
            b = generate("Grove42" + hand)
            self.assertEqual(verify(b, geometry=False)["keys"], 21)
            seen.update(p["ref"] for p in b["parts"] if p["kind"] == "MX")
            link = next(p for p in b["parts"] if p["kind"] == "Link")
            link["pads"].reverse()
            with self.assertRaises(ValueError):
                verify(b, geometry=False)
            link["pads"].reverse()
            next(p for p in b["parts"] if p["kind"] == "D35")["pads"].reverse()
            with self.assertRaises(ValueError):
                verify(b, geometry=False)
        self.assertEqual(seen, {f"SW{i + 1}" for i in range(42)})

    def test_keymap_and_mac(self):
        stock = defaults("Grove42")
        alternate = json.loads((ROOT / "firmware/profiles/Grove42/keymap-mac.json").read_text())
        self.assertEqual(stock["layers"][0][-6:], "CTRL SPACE FN1 FN2 BSP ENTER".split())
        for d, copy_mod, meta in [(stock, 1, 8), (alternate, 8, 1)]:
            validate(d, "Grove42", 42)
            e = Engine(d["layers"])
            for i, mod, usage in [
                (36, copy_mod, 0),
                (37, 0, 44),
                (40, 0, 42),
                (41, 0, 40),
                (11, meta, 0),
            ]:
                e.event(i, True)
                self.assertEqual([e.report()[j] for j in [0, 2]], [mod, usage])
                e.event(i, False)
            for fn, ix, expected in [
                (38, 1, 30),
                (39, 18, 80),
                (39, 21, 79),
                (38, 40, 76),
                (39, 11, 69),
            ]:
                e.event(fn, True)
                e.event(ix, True)
                e.event(fn, False)
                self.assertEqual(e.report()[2], expected)
                e.event(ix, False)
                self.assertEqual(bytes(e.report()), bytes(8))
            e.event(39, True)
            e.event(27, True)
            self.assertEqual(e.report()[0], copy_mod)
            self.assertEqual(e.report()[2], 6)

    def test_cross_half_chords_and_holes(self):
        hw = hardware("Grove42")
        slots = hw["scan_map"]
        self.assertEqual([i for i, x in enumerate(slots) if x < 0], [36, 37, 38, 45, 46, 47])
        self.assertEqual(sorted(x for x in slots if x >= 0), list(range(42)))
        e = Engine(defaults("Grove42")["layers"])
        e.event(slots[39], True)
        e.event(slots[19], True)
        self.assertEqual(e.report()[:3], bytes([1, 0, 13]))
        e.event(slots[39], False)
        e.event(slots[19], False)
        self.assertEqual(bytes(e.report()), bytes(8))

    def test_assembly_and_desk(self):
        report = json.loads((ROOT / "hardware/mechanical/checks/results.json").read_text())
        self.assertEqual(len(report["tent"]), 4)
        for t in report["tent"].values():
            self.assertEqual(t["tray_overlap_mm3"], 0)
            self.assertGreater(t["nut_to_desk_min_mm"], 3)
            self.assertGreater(t["bearing_mm2"], 1500)
        self.assertEqual(report["review"]["grove42_assembly"]["solids"], 96)
        for tilt, ref in [(0, 164), (5, 172.2347), (10, 175.1094)]:
            bounds = report["desk_bounds"][str(tilt)]
            self.assertEqual(len(bounds), 25)
            self.assertAlmostEqual(bounds[0][1] - bounds[0][0], ref, 1)
            for a, b in bounds:
                self.assertLess(a, -70)
                self.assertGreater(b, 70)

    def test_kit_contents(self):
        with zipfile.ZipFile(ROOT / "docs/downloads/Grove42-kit.zip") as kit:
            names = kit.namelist()
            for suffix, n in [
                (".step", 9),
                (".dxf", 2),
                (".stl", 8),
                (".kicad_sch", 2),
                (".kicad_pcb", 2),
                (".pdf", 4),
            ]:
                self.assertEqual(sum(f.endswith(suffix) for f in names), n)
            for name in (
                "GROVE42.zh-TW.md",
                "GROVE42.md",
                "optional/keymap-mac.json",
                "Grove42-layout.pdf",
                "Grove42-tilt.png",
            ):
                self.assertIn(name, names)
            for side in "LR":
                rows = list(
                    csv.DictReader(io.StringIO(kit.read(f"electronics/Grove42{side}/BOM.csv").decode()))
                )
                self.assertEqual(
                    sum(int(r["Qty"]) for r in rows if r["Designators"].startswith("SW")), 21
                )
                self.assertEqual(sum(int(r["Qty"]) for r in rows if r["Designators"] == "Caps"), 21)
                self.assertEqual(any(r["Designators"] == "U1" for r in rows), side == "R")
