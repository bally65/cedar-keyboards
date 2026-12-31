"""Portable checks for the two Flex boards. Full physical verification uses hardware/flex/build.py."""

from pathlib import Path
from math import dist, pi, cos, sin
import json, csv, sys, zipfile, struct, unittest

ROOT = Path(__file__).resolve().parents[1]
F = ROOT / "hardware/flex"
D = ROOT / "docs/downloads"
sys.path.insert(0, str(F / "src"))
import flex_layout as g
from flex_board import circuit
from profiles import hardware, defaults


def data(f):
    return json.loads(f.read_text())


def board(s):
    return F / "projects" / ("Grove42Flex" + s)


def readcsv(file):
    with file.open() as lines:
        return list(csv.DictReader(lines))


class Flex(unittest.TestCase):
    def test_studio_uses_flat_fpc_not_deck_dimensions(self):
        from profiles import flex_dimensions

        view = json.loads((ROOT / "docs/data.js").read_text().split("const CEDAR = ")[1].rstrip(";\n"))
        sizes = view["models"]["Grove42"]["flex"]
        self.assertEqual(sizes, flex_dimensions())
        self.assertEqual(sizes, dict(deck=[158.0, 124.0], flat=[150.85, 120.46], thickness=0.12))
        for s in "LR":
            tag = "Grove42Flex" + s
            with zipfile.ZipFile(board(s) / (tag + "-fab.zip")) as z:
                ext = json.loads(z.read(tag + "-job.gbrjob"))["GeneralSpecs"]["Size"]
                self.assertAlmostEqual(ext["X"] - 0.05, sizes["flat"][0], delta=0.005)
                self.assertAlmostEqual(ext["Y"] - 0.05, sizes["flat"][1], delta=0.005)

    def test_contact_heights_and_curvature(self):
        prior = data(ROOT / "hardware/mechanical/Arc/switches.json")
        for hand in "LR":
            saved = data(board(hand) / "formed-poses.json")
            model = g.design(hand)
            self.assertEqual(len(saved["keys"]), 21)
            self.assertEqual(len(g.segments(model)), 14)
            for k, v in zip(model["keys"], saved["keys"]):
                sw = k["sw"]
                for field in ["axis", "seat", "contact", "target", "center"]:
                    self.assertLess(dist(k[field], v[field]), 1e-7)
                self.assertLess(dist(k["contact"][:2], prior[sw - 1]["contact"][:2]), 0.0001)
                self.assertAlmostEqual(dist(k["contact"], k["seat"]), 12.8)
                b = k["bend"]
                if b:
                    a = b["rad"]
                    self.assertAlmostEqual(b["arc"], 8 * a)
                    self.assertAlmostEqual(b["blank"], b["arc"] + 2 * b["t"])
                    self.assertAlmostEqual(g.frame(b, k["center"])[0], b["blank"])
                    self.assertGreater(b["blank"], b["chord"])
                    self.assertAlmostEqual(
                        b["chord"], (b["blank"] - b["arc"]) * (1 + cos(a)) / 2 + (8 - g.DEPTH) * sin(a)
                    )
                    if k["r"] != 3:
                        j = k["c"] if hand == "L" else 11 - k["c"]
                        R = [54, 54, 64, 74, 66, 66][j]
                        self.assertAlmostEqual(sin(a) * R, 19.05)
                        self.assertAlmostEqual(k["contact"][2] - 33.4, R * (1 - cos(a)))
                    else:
                        self.assertAlmostEqual(a, pi / 180 * 8)
                        self.assertAlmostEqual(k["contact"][2], 34.96989, places=4)
                else:
                    self.assertAlmostEqual(k["seat"][2], 20.6)

    def test_unfolded_and_bent_length(self):
        for hand in "LR":
            for b in g.segments(g.design(hand)):
                for progress in [0, 0.25, 0.5, 0.75, 1]:

                    def pos(s):
                        return g.formed(b, s, 0, 0, progress)

                    t, arc = b["t"], b["arc"]
                    pts = [pos(0)] + [pos(t + i * arc / 128) for i in range(129)] + [pos(b["blank"])]
                    self.assertLess(
                        abs(sum(dist(p, q) for p, q in zip(pts, pts[1:])) - b["blank"]), 0.000002
                    )
                    for s in [0, t, t + arc / 2, t + arc, b["blank"]]:
                        self.assertAlmostEqual(dist(pos(s), g.formed(b, s, 0, 1, progress)), 1.0)

    def test_pin_mapping_and_headers(self):
        keymap = defaults("Grove42")["layers"][0]
        scan = hardware("Grove42")["scan_map"]
        allSwitches = []
        for s in "LR":
            m = g.design(s)
            b = circuit(m)
            p = {a["ref"]: a for a in b["parts"]}

            def pins(name):
                return [a["net"] for a in p[name]["pads"] if a["pin"]]

            self.assertEqual(pins("J1"), "C0 C1 C2 C3 C4 C5 R0 R1 R2 R3".split())
            self.assertEqual("U1" in p, s == "R")
            if s == "R":
                cols = [2, 3, 6, 7, 8, 9, 24, 23, 22, 21, 20, 19]
                self.assertEqual([pins("U1")[k - 1] for k in cols], [f"C{i}" for i in range(12)])
                self.assertEqual(pins("U1")[9:13], ["R0", "R1", "R2", "R3"])
            for k in m["keys"]:
                num = k["sw"]
                allSwitches.append(num)
                idx = scan[k["r"] * 12 + k["c"]]
                self.assertEqual(idx, num - 1)
                self.assertEqual(keymap[idx], k["code"])
                self.assertEqual(pins(f"SW{num}"), [f"C{k['c']}", f"K{num:02d}"])
                self.assertEqual(pins(f"D{num}"), [f"K{num:02d}", f"R{k['r']}"])
                cath = p[f"D{num}"]["pads"][1]
                self.assertEqual((cath["pin"], cath["label"]), ("2", "K"))
                self.assertTrue(p[f"D{num}"]["back"])
            self.assertEqual(len(b["vias"]), 19)
            self.assertEqual(len([p for p in b["parts"] if p["kind"] == "MX"]), 21)
        self.assertEqual(sorted(allSwitches), list(range(1, 43)))

    def test_asymmetric_settings_change_both_board_and_deck(self):
        fit = g.factory()
        fit["L"].update(index=89, pinky=52, thumb=4)
        for hand in "LR":
            a = g.design(hand)
            b = g.design(hand, fit)
            if hand == "R":
                # Both exports retain both hands' input metadata. The physical result is hand-specific.
                self.assertEqual(b["fit"], fit)
                self.assertEqual(a["keys"], b["keys"])
                self.assertEqual(circuit(a), circuit(b))
                continue
            changed = [
                j for j, (k, v) in enumerate(zip(a["keys"], b["keys"])) if k["center"] != v["center"]
            ]
            self.assertEqual(len(changed), 10)
            for j in changed:
                self.assertGreater(dist(a["keys"][j]["seat"], b["keys"][j]["seat"]), 0.005)
                self.assertEqual(a["keys"][j]["target"], b["keys"][j]["target"])
            self.assertEqual(a["bolts"], b["bolts"])
        fit["R"]["thumb"] = 3
        with self.assertRaises(ValueError):
            g.design("R", fit)
        with self.assertRaises(ValueError):
            g.design("R", defaults("Grove42"))

    def test_checked_fabrication_files(self):
        total = 0
        for side in "LR":
            root = board(side)
            tag = root.name
            p = root / "checks"
            s = data(p / "summary.json")
            self.assertFalse(s["physical_sample"])
            self.assertFalse(any(a["violations"] for a in data(p / "erc.json")["sheets"]))
            for fname in ("drc", "reread"):
                dr = data(p / (fname + ".json"))
                for key in ["violations", "unconnected_items", "schematic_parity"]:
                    self.assertEqual(dr[key], [])
            self.assertEqual(s["netlist_checked"], 31 if side == "L" else 37)
            self.assertEqual(s["drill_hits"], {"PTH": 71 if side == "L" else 97, "NPTH": 67})
            self.assertEqual(s["plotted"]["stiffener_profiles"], 22)
            self.assertEqual(s["plotted"]["paste_apertures"], 42)
            self.assertEqual(len(readcsv(root / "placements.csv")), 21)
            self.assertEqual(
                len(readcsv(root / "FR4-relief.csv")), s["plotted"]["stiffener_clearances"]
            )
            for q in readcsv(root / "cathodes.csv"):
                self.assertEqual((q["assembly"], q["A_pad"], q["K_pad"]), ("B", "1", "2"))
            self.assertEqual(len(readcsv(root / "fold-map.csv")), 14)
            self.assertGreater(s["bend_check"]["min_island_to_bend_mm"], 3.8)
            self.assertGreater(s["bend_check"]["min_via_center_to_bend_mm"], 5.8)
            for c in s["bend_check"]["zones"]:
                self.assertEqual([p[0] for p in c["nets"]], ["B", "F"])
            total += sum(s["plotted"][c]["segments"] for c in ["F_Cu", "B_Cu"])
            with zipfile.ZipFile(root / (tag + "-fab.zip")) as z:
                self.assertIsNone(z.testzip())
                names = set(z.namelist())
                self.assertEqual(sum(n.endswith(".gbr") for n in names), 8)
                fr = z.read("fr4t_1.2.gbr")
                self.assertEqual(fr.count(b"G36*"), 22)
                self.assertEqual(fr.count(b"D03*"), 119 if side == "L" else 145)
                job = json.loads(z.read(tag + "-job.gbrjob"))
                self.assertTrue(any(a.get("Material") == "Polyimide" for a in job["MaterialStackup"]))
                self.assertAlmostEqual(job["GeneralSpecs"]["BoardThickness"], 0.12)
                for suffix in [
                    "-PTH.drl",
                    "-NPTH.drl",
                    "-F_Cu.gbr",
                    "-B_Cu.gbr",
                    "-F_Mask.gbr",
                    "-B_Mask.gbr",
                    "-B_Silkscreen.gbr",
                    "-B_Paste.gbr",
                    "-Edge_Cuts.gbr",
                ]:
                    self.assertIn(tag + suffix, names)
        self.assertEqual(total, 930)

    def test_geometric_inspection_and_assembly(self):
        results = data(F / "CAD/verified.json")
        self.assertEqual(len(results["parts"]), 5)
        for name, v in results["parts"].items():
            self.assertTrue(v["watertight"])
            self.assertLess(v["mesh_volume_error"], 0.0006)
            self.assertEqual(v["Euler"], -6 if "shim" in name else -88 if "upper" in name else -52)
            mesh = (F / "CAD/STL" / (name + ".stl")).read_bytes()
            self.assertEqual(len(mesh), 84 + 50 * struct.unpack_from("<I", mesh, 80)[0])
        for side in "LR":
            check = results["fit"][side]
            self.assertEqual(check["overlaps"], 0)
            self.assertEqual(check["pairs_checked"], len(set(check["tested_pairs"])))
            self.assertIn("FPC / tray", check["tested_pairs"])
            self.assertEqual(check["solder_tool_envelopes"], 42)
            self.assertEqual(check["lip_checks"], 84)
            self.assertEqual(check["aligned_switch_holes"], 105)
            self.assertEqual(check["flex_pieces"], 1)
            self.assertLess(check["flex_volume_error_mm3"], 0.001)
            self.assertGreater(check["min_cap_gap_mm"], 1.25)
        comp = data(F / "CAD/assembly-check.json")
        self.assertEqual(comp["caps_verified"], 42)
        self.assertEqual(comp["solids"], 270)
        self.assertLess(comp["sphere_center_max_error_mm"], 0.0001)
        reports = data(F / "checks/reproduced.json")
        self.assertEqual([reports[k] for k in ["plots", "drills"]], [16, 4])

    def test_mixed_pattern_screen(self):
        runs = data(F / "checks/sweep.json")["profiles"]
        self.assertEqual(len(runs), 39)
        for side in "LR":
            for digit in g.factory()[side]:
                seen = {r[side]["fit"][digit] for r in runs}
                self.assertEqual(seen, set(range(4, 13) if digit == "thumb" else range(52, 91)))
            for r in runs:
                self.assertGreaterEqual(r[side]["edge_clearance_mm"], 0.3)
                self.assertGreaterEqual(r[side]["copper_clearance_mm"], 0.2)
                self.assertGreater(r[side]["stiffener_to_bend_mm"], 3.50)

    def test_builder_and_full_kit(self):
        with zipfile.ZipFile(D / "Grove42-Flex-builder.zip") as z:
            self.assertIsNone(z.testzip())
            self.assertIn("hardware/flex/build.py", z.namelist())
            for name in [
                "hardware/flex/src/flex_board.py",
                "hardware/flex/checks/fit.py",
                "hardware/mechanical/STEP/grove42r_tray.step",
            ]:
                self.assertEqual(z.read(name), (ROOT / name).read_bytes())
        for kind in ["FPC", "print", "kit"]:
            with zipfile.ZipFile(D / f"Grove42-Flex-{kind}.zip") as z:
                self.assertIsNone(z.testzip())
                files = set(z.namelist())
                self.assertFalse(
                    any("_arc.stl" in s or s.endswith(".dxf") or "wire-map.csv" in s for s in files)
                )
                self.assertEqual(sum(n.endswith(".stl") for n in files), 0 if kind == "FPC" else 16)
                self.assertEqual(
                    sum(n.endswith(".kicad_pcb") for n in files), 0 if kind == "print" else 2
                )
                self.assertEqual(z.read("Flex-BOM.csv"), (F / "Flex-BOM.csv").read_bytes())
                if kind != "print":
                    for s in "LR":
                        tag = "Grove42Flex" + s
                        self.assertEqual(
                            z.read(f"electronics/{tag}/{tag}-fab.zip"),
                            (board(s) / (tag + "-fab.zip")).read_bytes(),
                        )
                if kind == "kit":
                    self.assertIn("review/grove42_flex.step", files)
                    self.assertEqual(
                        z.read("Grove42-Flex-builder.zip"),
                        (D / "Grove42-Flex-builder.zip").read_bytes(),
                    )
                    self.assertIn("Cedar-Keys-Offline.html", files)
                    html = z.read("Grove42-Flex-Offline.html")
                    self.assertIn(b"three.js authors", html)
                    self.assertNotIn(b"<script src=", html)
                    with zipfile.ZipFile(D / "Grove42-firmware.zip") as firmware:
                        for p in firmware.namelist():
                            if p != "LICENSE":
                                self.assertEqual(z.read("firmware/" + p), firmware.read(p))


if __name__ == "__main__":
    unittest.main()
