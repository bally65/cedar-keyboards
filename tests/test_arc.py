"""Arc fit, physical and electronic contracts, catalog, and actual exported archives."""

import csv
from hashlib import sha256
from pathlib import Path
import itertools
import json
import math
import struct
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from arc_profile import TARGET, factory, geom, records, validate, write, generate
from arc_trials import choices
from profiles import hardware, defaults

WEB = ROOT / "docs"
DIST = WEB / "downloads"


def read(path):
    return json.loads(path.read_text())


class Arc(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.keys = records(factory())
        cls.reports = read(TARGET / "verified.json")

    def test_all_three_centers_lie_on_same_arc(self):
        self.assertEqual([k["sw"] for k in self.keys], list(range(1, 43)))
        for side in "LR":
            for k in (p for p in self.keys if p["side"] == side and p["row"] < 3):
                home = self.keys[k["col"] + 12]
                r = k["radius"]
                center = [*home["contact"][:2], home["contact"][2] + r]
                self.assertAlmostEqual(math.dist(k["contact"], center), r, 7)
                for j in range(3):
                    self.assertAlmostEqual(k["contact"][j] + k["axis"][j] * r, center[j], 7)
                    self.assertAlmostEqual(k["contact"][j] - k["axis"][j] * 12.8, k["seat"][j], 7)
                self.assertAlmostEqual(k["contact"][1] - home["contact"][1], 19.05 * (1 - k["row"]), 6)
                self.assertAlmostEqual(
                    k["contact"][2] - home["contact"][2],
                    0 if k["row"] == 1 else r - math.sqrt(r * r - 19.05**2),
                    6,
                )
                pressed = [x - 4 * n for x, n in zip(k["contact"], k["axis"])]
                self.assertAlmostEqual(math.dist(pressed, center), r + 4, 6)

    def test_mirror_and_thumb(self):
        self.assertEqual([int(k["roll"]) for k in self.keys[-6:]], [8, 0, -8, 8, 0, -8])
        for row, g in itertools.groupby(self.keys, key=lambda k: k["row"]):
            keys = list(g)
            for a, b in zip(keys, reversed(keys)):
                self.assertAlmostEqual(a["pitch"], b["pitch"])
                self.assertAlmostEqual(a["roll"], -b["roll"])
                self.assertAlmostEqual(a["yaw"], -b["yaw"])
                for name in ["seat", "contact", "axis"]:
                    self.assertAlmostEqual(a[name][0] + b[name][0], 0 if name == "axis" else 158, 4)
                    self.assertAlmostEqual(a[name][1], b[name][1], 4)
                    self.assertAlmostEqual(a[name][2], b[name][2], 4)
        for side in "LR":
            p = [k for k in self.keys if k["side"] == side and k["row"] == 3]
            for end in [p[0], p[2]]:
                self.assertAlmostEqual(end["contact"][2] - p[1]["contact"][2], 1.8)
                self.assertTrue((p[1]["contact"][0] - end["contact"][0]) * end["axis"][0] > 0)
                self.assertEqual(end["pitch"], -4)

    def test_asymmetric_dimensions_and_invalid_input(self):
        d = factory()
        d["L"].update(index=90, pinky=52, thumb=4)
        d["R"].update(index=52, ring=89, thumb=12)
        rows = records(d)
        self.assertEqual((rows[4]["radius"], rows[5]["radius"], rows[6]["radius"]), (90, 90, 52))
        self.assertEqual((rows[0]["radius"], rows[1]["radius"]), (52, 52))
        self.assertEqual([k["roll"] for k in rows[-6:]], [4, 0, -4, 12, 0, -12])
        for k, old in zip(rows, self.keys):
            for prop in ["sw", "scan", "row", "col", "code", "side"]:
                self.assertEqual(k[prop], old[prop])
            for u, v in zip(k["links"], old["links"]):
                self.assertEqual(u["pad_xyz"], v["pad_xyz"])
        for key, bad in [
            ("index", 51),
            ("pinky", 91),
            ("ring", True),
            ("index", 62.1),
            ("middle", None),
            ("thumb", 3),
            ("thumb", 13),
            ("thumb", 8.1),
            ("invalid", 59),
        ]:
            d = factory()
            d["R"][key] = bad
            with self.assertRaises(ValueError):
                validate(d)
        for bad in [
            [],
            {},
            defaults("Grove42"),
            {**factory(), "version": True},
            {**factory(), "model": "Grove42"},
        ]:
            with self.assertRaises(ValueError):
                validate(bad)
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            write(factory(), out)
            for name in ("switches.json", "wire-map.csv", "Grove42-Arc-fit.json"):
                self.assertEqual((out / name).read_bytes(), (TARGET / name).read_bytes())

    def test_map_and_pads(self):
        models = json.loads((WEB / "data.js").read_text().split("const CEDAR = ")[1].rstrip(";\n"))[
            "models"
        ]
        f = models["Grove42"]
        mapping = hardware("Grove42")["scan_map"]
        with (TARGET / "wire-map.csv").open() as table:
            rows = list(csv.DictReader(table))
        self.assertEqual(len(rows), 84)
        self.assertEqual(len({q["pcb_pad"] for q in rows}), 84)
        parts = {side: {p["ref"]: p for p in generate("Grove42" + side)["parts"]} for side in "LR"}
        for k, p in zip(self.keys, f["positions"]):
            i = k["sw"]
            self.assertEqual(mapping[k["scan"]], i - 1)
            self.assertEqual(p["index"], i - 1)
            self.assertEqual(k["code"], defaults("Grove42")["layers"][0][i - 1])
            self.assertAlmostEqual(p["x"], k["contact"][0], 4)
            self.assertAlmostEqual(124 - p["y"], k["contact"][1], 4)
            ref = parts[k["side"]]
            diode = ref["D" + str(i)]["pads"]
            for n in [1, 2]:
                pad = ref["SW" + str(i)]["pads"][n - 1]
                q = rows[2 * (i - 1) + n - 1]
                self.assertEqual(q["pcb_pad"], f"SW{i}.{n}")
                self.assertEqual(q["net"], pad["net"])
                self.assertAlmostEqual(float(q["pad_x"]), pad["x"], delta=0.00051)
                self.assertAlmostEqual(float(q["pad_y"]), 124 - pad["y"], delta=0.00051)
                start = [float(q["tail_" + j]) for j in "xyz"]
                end = [float(q["pad_" + j]) for j in "xyz"]
                self.assertAlmostEqual(math.dist(start, end), float(q["direct_gap_mm"]), delta=0.007)
                if n == 1:
                    self.assertEqual(q["net"], q["column"])
                else:
                    self.assertEqual((q["net"], q["row"]), (diode[0]["net"], diode[1]["net"]))
                    self.assertEqual([p["label"] for p in diode], ["A", "K"])

    def test_saved_inspections(self):
        rep = self.reports
        self.assertIs(rep["physical_sample"], False)
        self.assertEqual(set(rep["meshes"]), set(geom.PARTS))
        self.assertEqual(len(rep["meshes"]), 13)
        self.assertEqual(rep["review"]["sphere_centers"], 42)
        self.assertLess(rep["review"]["max_projection_error_mm"], 0.0001)
        self.assertEqual(rep["review"]["solids"], 96)
        for name, o in rep["meshes"].items():
            self.assertTrue(o["watertight"])
            self.assertEqual(o["solids"], 1)
            self.assertLess(o["relative_volume_error"], 0.0005)
            for fmt in ["STEP", "STL"]:
                self.assertTrue((TARGET / fmt / (name + "." + fmt.lower())).is_file())
        for name, width in geom.STEMS.items():
            cap = rep["caps"][name]
            self.assertEqual(cap["cross_arm_mm"], width)
            self.assertAlmostEqual(cap["rise_at_7_mm"], 36 - math.sqrt(36**2 - 7**2), 5)
            self.assertEqual(cap["socket_depth_mm"], 3.75)
        self.assertEqual(len(rep["strips"]), 6)
        envelope = read(TARGET / "range.json")
        self.assertEqual(envelope["combinations_per_hand"], 39**4 * 9)
        for side in "LR":
            h = rep["sides"][side]
            self.assertEqual(
                [h[n] for n in ["seats", "travel_mm", "lip_probes", "projected_pairs"]],
                [21, 4, 84, 210],
            )
            for key, minimum in [
                ("swept_cap_gap_mm", 1.25),
                ("cap_to_neighboring_seat_mm", 0.9),
                ("tail_to_backplane_mm", 4.29),
            ]:
                self.assertGreater(h[key], minimum)
            bounds = envelope["sides"][side]
            self.assertEqual(bounds["key_poses"], 18 * 39 + 3 * 9)
            self.assertGreater(bounds["caps"]["gap_mm"], 1.25)
            self.assertLessEqual(bounds["caps"]["gap_mm"], h["swept_cap_gap_mm"])
            self.assertGreater(bounds["cap_to_other_tower"]["gap_mm"], 0.9)
            self.assertGreater(bounds["bolt_gap_mm"], 0.6)

    def test_all_135_downloadable_trials(self):
        catalog = read(WEB / "trials/catalog.json")
        self.assertEqual(set(catalog), {k[0] + ".zip" for k in choices()})
        self.assertEqual(len(catalog), 135)
        for name, hand, col, r, t in choices():
            filename = name + ".zip"
            check = catalog[filename]
            path = WEB / "trials" / filename
            self.assertEqual(sha256(path.read_bytes()).hexdigest(), check["sha256"])
            self.assertTrue(check["watertight"])
            self.assertLess(check["relative_volume_error"], 0.0005)
            self.assertGreater(check["tail_to_desk_mm"], 1.2)
            self.assertAlmostEqual(
                check["tilt_deg"],
                t if col is None else math.degrees(math.asin(19.05 / r)),
                delta=0.000051,
            )
            self.assertAlmostEqual(
                check["end_rise_mm"],
                geom.thumb_rise(t) if col is None else r - math.sqrt(r * r - 19.05**2),
                delta=0.000051,
            )
            with zipfile.ZipFile(path) as z:
                self.assertEqual(set(z.namelist()), {name + ".stl", "LICENSE", "README.txt"})
                mesh = z.read(name + ".stl")
                self.assertEqual(len(mesh), 84 + 50 * struct.unpack_from("<I", mesh, 80)[0])

    def test_kit_boundaries(self):
        offline = (DIST / "Grove42-Arc-Offline.html").read_text()
        self.assertIn("window.ARC_OFFLINE=true", offline)
        self.assertNotIn("<script src=", offline)
        self.assertIn("three.js authors", offline)
        self.assertEqual(offline.count("data:image/png;base64,"), 3)
        for name in ["print-test", "decks", "kit"]:
            with zipfile.ZipFile(DIST / ("Grove42-Arc-" + name + ".zip")) as z:
                files = z.namelist()
                self.assertIsNone(z.testzip())
                self.assertEqual(len(files), len(set(files)))
                self.assertFalse(any(n.endswith(".dxf") or "_plate." in n for n in files))
                for base in ["guide", "layout"]:
                    pdf = "Grove42-Arc-" + base + ".pdf"
                    self.assertEqual(z.read(pdf), (DIST / pdf).read_bytes())
                for part in [*geom.STEMS, *geom.STRIPS, *geom.THUMB_TRIALS, "arc_fit"]:
                    self.assertEqual(
                        z.read("Arc/STL/" + part + ".stl"),
                        (TARGET / "STL" / (part + ".stl")).read_bytes(),
                    )
                self.assertEqual(any(n.startswith("electronics/") for n in files), name == "kit")
                self.assertEqual(any(n.startswith("firmware/") for n in files), name == "kit")
                if name == "print-test":
                    self.assertEqual(sum(n.endswith(".stl") for n in files), 10)
                    continue
                for n in [
                    "wire-map.csv",
                    "Arc-BOM.csv",
                    "range.json",
                    "verified.json",
                    "Grove42-Arc-fit.json",
                    "switches.json",
                ]:
                    self.assertEqual(z.read("Arc/" + n), (TARGET / n).read_bytes())
                self.assertEqual(sum(n.startswith("Arc/STEP/") for n in files), 13)
                for side in "LR":
                    self.assertIn("Arc/STL/grove42" + side.lower() + "_arc.stl", files)
                if name == "kit":
                    self.assertIn("Arc/Review/grove42_arc_view.step", files)
                    self.assertIn("Grove42-Arc-Offline.html", files)
                    self.assertIn("Cedar-Keys-Offline.html", files)
                    for side in "LR":
                        tag = "Grove42" + side
                        for ext in [".kicad_pcb", ".kicad_sch", "-fab.zip"]:
                            entry = f"electronics/{tag}/{tag}{ext}"
                            self.assertEqual(
                                z.read(entry),
                                (
                                    ROOT / "hardware/electrical/projects" / tag / (tag + ext)
                                ).read_bytes(),
                            )
                    with zipfile.ZipFile(DIST / "Grove42-firmware.zip") as fw:
                        for path in fw.namelist():
                            if path != "LICENSE":
                                self.assertEqual(fw.read(path), z.read("firmware/" + path))


if __name__ == "__main__":
    unittest.main()
