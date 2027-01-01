"""Portable Snap checks on native drawings, exported jobs, actual packages and factory guards."""

from pathlib import Path
import csv, itertools, json, math, re, sys, tempfile, zipfile, unittest, collections

ROOT = Path(__file__).resolve().parents[1]
G = ROOT / "hardware/snap"
D = ROOT / "docs/downloads"
sys.path[:0] = [str(G / "src"), str(G / "factory"), str(ROOT / "tools")]
import snap_board as board
import accept, fit_screen, verify_ready
from typec_pack import profile
from profiles import flex_dimensions


def js(p):
    return json.loads(p.read_text())


def rows(p):
    with p.open() as stream:
        return list(csv.DictReader(stream))


def folder(h):
    return G / "projects" / ("Grove42Snap" + h)


class Snap(unittest.TestCase):
    def test_well_and_native_headers(self):
        for h in "LR":
            model = board.design(h)
            orig = js(ROOT / f"hardware/flex/projects/Grove42Flex{h}/formed-poses.json")
            saved = js(folder(h) / "formed-poses.json")
            self.assertEqual(model["usb_x"], 134.2 if h == "L" else 23.8)
            for before, after, k in zip(orig["keys"], saved["keys"], model["keys"]):
                for field in ("axis", "seat", "contact"):
                    self.assertLess(math.dist(before[field], after[field]), 1e-6)
                    self.assertLess(math.dist(after[field], k[field]), 1e-6)
            parts = {p["ref"]: p for p in board.circuit(model)["parts"]}
            self.assertEqual(len(parts), 47)
            self.assertNotIn("J1", parts)
            hw = profile("Grove42", h)
            pins = {a["label"]: a["net"] for a in parts["U1"]["pads"]}
            self.assertEqual(len([p for p in pins.values() if p]), 10)
            for n in ("D+", "D-", "RAW", "3V3", "GND1", "GND2", "RESET"):
                self.assertEqual(pins[n], "")
            for index in range(24):
                r, c = divmod(index, 6)
                sw = hw["scan_map"][index] + 1
                if not sw:
                    continue
                first, second = parts["SW" + str(sw)]["pads"][:2]
                a, k = parts["D" + str(sw)]["pads"]
                self.assertEqual(first["net"], pins[hw["column_pins"][c]])
                self.assertEqual(second["net"], a["net"])
                self.assertEqual((a["label"], k["label"]), ("A", "K"))
                self.assertEqual(k["net"], pins[hw["row_pins"][r]])

    def test_contacts_and_real_drill_locations(self):
        for h in "LR":
            b = folder(h)
            model = board.design(h)
            name = b.name
            expected = collections.Counter()
            index = {int(r["socket"][2:]): r for r in rows(b / "socket-map.csv")}
            positions = {r["Ref"]: r for r in rows(b / "placements.csv")}
            self.assertEqual(len(positions), 42)
            self.assertEqual(len(index), 21)
            self.assertEqual(len(rows(b / "FR4-relief.csv")), 135)
            self.assertEqual(len(rows(b / "fold-map.csv")), 14)
            for k in model["keys"]:
                rec = index[k["sw"]]
                p = positions[rec["socket"]]
                self.assertEqual((p["Side"], p["Val"]), ("bottom", "CPG151101S11"))
                a = math.radians(k["angle"])

                def shift(x, y):
                    return (
                        k["center"][0] + x * math.cos(a) - y * math.sin(a),
                        k["center"][1] + y * math.cos(a) + x * math.sin(a),
                    )

                for name0, x, y in [
                    ("pick", -0.635, -3.81),
                    ("switch", 0, 0),
                    ("sleeve1", 2.54, -5.08),
                    ("sleeve2", -3.81, -2.54),
                    ("pad1", 6.09, -5.08),
                    ("pad2", -7.36, -2.54),
                ]:
                    self.assertLess(
                        math.dist(shift(x, y), [float(rec[name0 + u]) for u in ("_x", "_y")]), 0.0001
                    )
                self.assertLess(
                    math.dist(shift(-0.635, -3.81), (float(p["PosX"]), -float(p["PosY"]))), 0.0001
                )
                for n, d in zip(("sleeve1", "sleeve2"), [3.05] * 2):
                    expected[(round(float(rec[n + "_x"]), 4), round(float(rec[n + "_y"]), 4), d)] += 1
            with zipfile.ZipFile(b / (name + "-fab.zip")) as z:
                self.assertEqual(len(z.namelist()), 11)
                self.assertIn("fr4t_1.48.gbr", z.namelist())
                drill = z.read(name + "-NPTH.drl").decode()
                tools = {n: float(d) for n, d in re.findall("^(T[0-9]+)C([0-9.]+)", drill, re.M)}
                got = collections.Counter()
                for line in drill.splitlines():
                    if line in tools:
                        diam = tools[line]
                    m = re.fullmatch("X([-0-9.]+)Y([-0-9.]+)", line)
                    if m:
                        got[(round(float(m[1]), 4), round(-float(m[2]), 4), diam)] += 1
                self.assertEqual(sum(got.values()), 109)
                # Excellon rounds metric coordinates to 0.001 mm. Assign each
                # nominal sleeve exactly one equal-diameter hit within half a unit.
                free = [v for v in got.elements() if v[2] == 3.05]
                for x, y, dia in expected.elements():
                    hits = [
                        v
                        for v in free
                        if v[2] == dia and max(abs(x - v[0]), abs(y - v[1])) <= 0.00050001
                    ]
                    self.assertEqual(len(hits), 1, (h, x, y))
                    free.remove(hits[0])
                self.assertFalse(free)
                self.assertEqual(
                    collections.Counter(k[2] for k in got), {1.75: 42, 3.05: 42, 4.05: 21, 2.30: 4}
                )
            self.assertEqual(42, sum(expected.values()))

    def test_mechanical_limits_and_quality(self):
        v = js(G / "CAD/verified.json")
        self.assertFalse(v["physical_sample"])
        self.assertEqual(len(v["parts"]), 9)
        self.assertTrue(all(x["watertight"] and x["solids"] == 1 for x in v["parts"].values()))
        for h in "LR":
            q = v["fit"][h]
            self.assertEqual(
                (
                    q["overlaps"],
                    q["pairs_checked"],
                    q["capture_faces"],
                    q["aligned_switch_holes"],
                    q["header_contacts"],
                    q["blind_holes"],
                ),
                (0, 76, 84, 105, 26, 4),
            )
            self.assertEqual(q["usb_boot_mm"], [12, 21, 6])
            self.assertGreater(q["min_cap_gap_mm"], 1.25)
            self.assertGreater(q["removal"]["margins"]["switch"]["gap_mm"], 3.40)
            self.assertGreater(q["removal"]["margins"]["puller"]["gap_mm"], 0.10)
            self.assertEqual(q["removal"]["lift_mm"], 16)
            s = js(folder(h) / "checks/summary.json")
            self.assertEqual(s["netlist_checked"], 31)
            self.assertEqual(s["drill_hits"], {"PTH": 66, "NPTH": 109})
            self.assertEqual(s["plotted"]["paste_apertures"], 84)
            self.assertEqual(s["plotted"]["stiffener_profiles"], 22)
            for f in ["drc", "reread"]:
                d = js(folder(h) / "checks" / (f + ".json"))
                self.assertFalse(d["violations"] or d["unconnected_items"] or d["schematic_parity"])
            self.assertFalse(
                any(data["violations"] for data in js(folder(h) / "checks/erc.json")["sheets"])
            )
            al = js(G / "reference" / ("Grove42Snap" + h) / "geometry-notes.json")
            self.assertEqual(len(al), 3 if h == "L" else 0)
            self.assertTrue(
                all(x["circle_gap_mm"] > 0.43 and x["projected_boxes_intersect"] for x in al)
            )
        a = js(G / "CAD/assembly-check.json")
        self.assertEqual((a["solids"], a["usb_devices"], a["caps_verified"]), (442, 2, 42))

    def test_reproduction_and_shape_cases(self):
        a = js(G / "checks/reproduced.json")
        self.assertEqual(
            (a["plots"], a["drills"], a["primitives"], len(a["matched"])), (16, 4, 8201, 20)
        )
        c = js(G / "checks/sweep.json")["profiles"]
        self.assertEqual(len(c), 39)
        dims = flex_dimensions(snap=True)
        for s in "LR":
            self.assertEqual(dims[s]["flat"], [152.21, 120.38] if s == "L" else [150.94, 121.02])
            self.assertEqual(dims[s]["deck"], [158, 124])
            self.assertGreater(min(x[s]["land_to_bend_mm"] for x in c), 3.2)
            self.assertGreater(min(x[s]["trace_gap_mm"] for x in c), 0.25)

    def test_measurement_screen(self):
        table = rows(G / "factory/measurements.csv")
        self.assertEqual(len(table), 42)
        with self.assertRaises(ValueError):
            list(fit_screen.inspect(table))
        for row in table:
            row.update(
                dict(
                    zip(
                        fit_screen.FIELDS[2:],
                        [3.05, 3.05, 2.90, 2.90, 6.35, -2.54, 6.35, -2.54, 1.6, 0.16, 0.15],
                    )
                )
            )
        self.assertTrue(all(t["result"] == "DIMENSIONS ONLY" for t in fit_screen.inspect(table)))
        probe = fit_screen.check(dict(table[0], boss_dx=6.45, hole1=3, hole2=3, boss1=2.95, boss2=2.95))
        self.assertEqual(probe["result"], "REVIEW")
        self.assertAlmostEqual(probe["pair_margin_mm"], -0.05)
        for fault in (dict(film=0.18), dict(film=0.08), dict(stack=1.30), dict(boss_dy=2.54)):
            self.assertEqual(fit_screen.check(dict(table[0], **fault))["result"], "REVIEW")
        for bad in (table[1:], table + [table[0]], [dict(table[0], stack="nan")] + table[1:]):
            with self.assertRaises(ValueError):
                list(fit_screen.inspect(bad))
        self.assertEqual({r["status"] for r in rows(G / "QC.csv")}, {"待檢"})

    def test_factory_replay(self):
        for h in "LR":
            tests = accept.sequence(h)
            self.assertEqual(len(tests), 23)
            self.assertEqual(
                sorted(r[0] - 1 for r in tests[:21]),
                sorted(i for i in profile("Grove42", h)["scan_map"] if i >= 0),
            )

            def ok(frames, cancel=False):
                return accept.exercise(
                    frames, lambda: cancel, h, clock=itertools.count().__next__, send=lambda *args: None
                )

            frames = (
                [[], []]
                + [[(i - 1, down) for down in (True, False) for i in seq] for seq in tests]
                + [[]]
            )
            self.assertTrue(ok(frames))
            for fault in (
                [None],
                frames[:9],
                [[], [(33, True)]],
                frames[:-2] + [[(tests[-1][0] - 1, True), (tests[-1][0] - 1, False)]],
                frames[:-1] + [[(1, True)]],
            ):
                self.assertFalse(ok(fault))
            self.assertFalse(ok(frames, True))

    def test_archives_and_service_exit(self):
        for suffix, count in [("print", 51), ("factory", 126), ("kit", 134), ("builder", 96)]:
            with zipfile.ZipFile(D / f"Grove42-Snap-{suffix}.zip") as z:
                self.assertEqual(len(z.namelist()), count)
                self.assertIsNone(z.testzip())
                self.assertFalse(
                    any(n.endswith((".kicad_prl", ".pyc")) or "_plate." in n for n in z.namelist())
                )
                if suffix != "builder":
                    self.assertEqual(len([n for n in z.namelist() if n.endswith(".stl")]), 20)
                    self.assertIn("mechanical/STL/snap_l_lid.stl", z.namelist())
                if suffix == "kit":
                    self.assertEqual(
                        z.read("Grove42-Snap-builder.zip"),
                        (D / "Grove42-Snap-builder.zip").read_bytes(),
                    )
                if suffix == "factory":
                    with tempfile.TemporaryDirectory() as tmp:
                        p = Path(tmp)
                        for hand in "LR":
                            for f in verify_ready.FILES:
                                z.extract("firmware/" + hand + "/CIRCUITPY/" + f, p)
                        root = p / "firmware"
                        with self.assertRaises(ValueError):
                            verify_ready.verify(root / "L/CIRCUITPY", root / "R/CIRCUITPY")
                        import shutil

                        target = p / "mounted"
                        source = root / "L/CIRCUITPY"
                        shutil.copytree(source, target)
                        self.assertEqual(len(verify_ready.verify(source, target)), 7)
                        (target / "code.py").write_bytes(z.read("factory/accept.py"))
                        with self.assertRaises(ValueError):
                            verify_ready.verify(source, target)
