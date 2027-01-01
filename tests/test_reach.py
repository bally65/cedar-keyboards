"""Portable verification for Reach electrical mapping, user setup and the SSD1306 transaction stream."""

import csv, json, sys, zipfile, tempfile, subprocess, hashlib, math, itertools, struct
from pathlib import Path
import unittest
from unittest.mock import patch
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "hardware/reach"
WEB = ROOT / "docs/downloads"
sys.path[:0] = [
    str(ROOT / x)
    for x in (
        "firmware/reach",
        "firmware/typec",
        "firmware",
        "tools",
        "hardware/reach/src",
        "hardware/reach",
    )
]
import reach_board as b, reach_fit as f, reach_cable as cable, oled, arrange
from keyhalf import Local
from profiles import defaults
from reach_pack import payload


def obj(p):
    return json.loads(p.read_text())


class Bus:
    def __init__(self, addresses):
        self.seen = addresses
        self.ram = bytearray([0xFF] * 1024)
        self.closed = False
        self.locked = False
        self.requests = []
        self.page = self.col = 0
        self.bad = False

    def try_lock(self):
        self.locked = True
        return True

    def scan(self):
        assert self.locked
        return list(self.seen)

    def writeto(self, addr, raw):
        assert self.locked and addr in self.seen
        if self.bad:
            raise OSError("disconnected")
        msg = bytes(raw)
        self.requests.append(msg)
        if msg[0] == 64:
            assert 0 < len(msg) - 1 <= 24
            assert self.col + len(msg) - 1 <= 128
            i = self.page * 128 + self.col
            self.ram[i : i + len(msg) - 1] = msg[1:]
            self.col += len(msg) - 1
        elif msg[0] == 0 and msg[1] & 0xF8 == 0xB0:
            self.page = msg[1] & 7
            self.col = msg[2] | ((msg[3] & 15) << 4)
        else:
            assert msg[0] == 0

    def deinit(self):
        self.closed = True
        self.locked = False


class Reach(unittest.TestCase):
    def test_real_pads_through_harness_to_hid(self):
        module = {p["ref"]: p for p in b.strip()["parts"]}
        nets = lambda p: [a["net"] for a in p["pads"] if a["pin"]]
        self.assertEqual(nets(module["J1"]), ["C", "", "R2", "R1", "R0", "", ""])
        allkeys = []
        codes = defaults("Grove42")["layers"][0]
        for h in "LR":
            hw = b.hw(h)
            parts = {p["ref"]: p for p in b.hub(h)["parts"]}
            pins = {p["net"]: p["label"] for p in parts["U1"]["pads"] if p["net"]}
            self.assertEqual(set(pins.values()), set(hw["row_pins"] + hw["column_pins"]))
            self.assertTrue(set(["3V3", "D+", "D-", "RAW", "SDA", "SCL"]).isdisjoint(pins.values()))
            with (BASE / "projects" / ("ReachHub" + h) / "scan.csv").open() as file:
                scan = list(csv.DictReader(file))
            for j, k in itertools.product(range(7), range(3)):
                i = j * 3 + k
                col = nets(parts["J" + str(j + 1)])[0]
                a = nets(module["SW" + str(k + 1)])
                d = nets(module["D" + str(k + 1)])
                self.assertEqual(a, ["C", "K" + str(k + 1)])
                self.assertEqual(d, [a[1], "R" + str(k)])
                plug = nets(module["J1"]).index(d[1])
                row = nets(parts["J" + str(j + 1)])[plug]
                address = 7 * hw["row_pins"].index(pins[row]) + hw["column_pins"].index(pins[col])
                sw = 1 + hw["scan_map"][address]
                self.assertEqual(int(scan[i]["key_number"]), sw)
                self.assertEqual(sw, f.swno(h, j, k))
                self.assertTrue(codes[sw - 1])
                allkeys.append(sw)
        self.assertEqual(sorted(allkeys), list(range(1, 43)))

    def test_cad_and_artwork(self):
        d = obj(BASE / "checks/assembly.json")
        self.assertEqual((d["keys"], d["solids"]), (42, 239))
        self.assertLess(d["sphere_max_error_mm"], 0.0001)
        for n, sha in d["board_sha256"].items():
            p = next((BASE / "projects").glob("*/" + n))
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(), sha)
        for name in b.BOARDS:
            folder = BASE / "projects" / name
            q = obj(folder / "checks/summary.json")
            self.assertEqual(q["drc"] + q["erc"] + q["reread"], 0)
            self.assertFalse(q["physical_sample"])
            self.assertEqual(q["nets"], 7 if name == b.STRIP else 10)
            self.assertEqual(q["artwork"]["paste_apertures"], 19 if name == b.STRIP else 49)
            self.assertFalse(q["copper"]["violations"])
            self.assertEqual(obj(BASE / "reference" / name / "geometry-notes.json"), [])
            self.assertIn("Errors: 0", (BASE / "reference" / name / "netlist.txt").read_text())
        self.assertEqual(obj(BASE / "checks/reproduced.json")["plot_primitives"], 2486)
        self.assertEqual(len(obj(BASE / "checks/parts.json")["printed"]), 26)
        for h in "LR":
            m = obj(BASE / "checks/hands.json")[h]
            self.assertGreaterEqual(m["pairs"], 422)
            self.assertEqual(m["overlaps"], 0)

    def test_arc_geometry_and_harness(self):
        self.assertAlmostEqual(f.LINK, 7.2)
        for j in range(60, 181):
            d = j / 10
            for sign in (1, -1):
                y, z, a = f.frame(d, sign)
                radius = 7.2 / abs(a)
                self.assertAlmostEqual(abs(y) - 9.2 * (1 + math.cos(a)), radius * abs(math.sin(a)))
                self.assertAlmostEqual(z - 9.2 * abs(math.sin(a)), radius * (1 - math.cos(a)))
                center = f.moved(d, sign, 0, f.TIP)
                self.assertGreater(abs(center[0]), 19.05)
                self.assertLess(abs(center[0]), 23.52)
        q = obj(BASE / "checks/motion.json")
        self.assertEqual(q["looms"]["samples"], 1914)
        self.assertGreater(q["motion"]["cap_stroke_gap_mm"], 1.30)
        self.assertGreater(q["motion"]["min_guide_radial_reserve_mm"], 0.17)
        for h, j in itertools.product("LR", range(7)):
            for x, y in itertools.product((-1, 0, 1), repeat=2):
                v = [(5 if j == 6 else 6) * x, (4 if j == 6 else 5) * y, 12, 12]
                pts = cable.path(h, j, v, 40)
                self.assertLess(
                    abs(sum(math.dist(p, q) for p, q in zip(pts, pts[1:])) - (30 if j == 6 else 25.6)),
                    0.005,
                )

    def test_profiles_and_non_rewrite(self):
        for fn in ("examples-asymmetric.json", "Grove42-Reach-fit.json"):
            with tempfile.TemporaryDirectory() as tmp:
                before = arrange.digests()
                dest = Path(tmp) / "result"
                subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        BASE / "arrange.py",
                        BASE / fn,
                        "--out",
                        dest,
                        "--chart-only",
                    ],
                    capture_output=True,
                    check=True,
                )
                self.assertEqual(before, obj(dest / "verified.json")["board_sha256"])
                self.assertEqual(before, arrange.digests())
                self.assertEqual(len((dest / "contact-points.csv").read_text().splitlines()), 43)
                again = subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        BASE / "arrange.py",
                        BASE / fn,
                        "--out",
                        dest,
                        "--chart-only",
                    ],
                    capture_output=True,
                )
                self.assertNotEqual(again.returncode, 0)
        for change in [
            [0.08, 0, 15, 14],
            [6, 0, 15, 14],
            [0, -6, 12, 6],
            [0, 0, 19, 7],
            [0, 0, float("nan"), 7],
        ]:
            d = f.defaults()
            d["L"][0] = change
            with self.assertRaises(ValueError):
                f.validate(d)
        d = f.defaults()
        d["mount"]["L"] = [94, 20, 20, 0, 0]
        with self.assertRaises(ValueError):
            f.validate(d)
        with self.assertRaises(ValueError):
            f.validate(defaults("Grove42"))

    def test_display_addresses_offline_and_fault(self):
        for ids in [[0x3D], [0x3C], [], [0x3C, 0x3D], [0x44]]:
            stub = Bus(ids)
            with patch.dict(
                sys.modules,
                {
                    "board": SimpleNamespace(SDA=12, SCL=13),
                    "busio": SimpleNamespace(I2C=lambda *a, **kw: stub),
                },
            ):
                port = oled.open_screen("R", 0)
            if ids not in ([0x3C], [0x3D]):
                self.assertIsNone(port)
                self.assertTrue(stub.closed)
            else:
                stub.bad = True
                port.tick(Local(defaults("Grove42")["layers"], b.hw("R")["scan_map"]), False, 1.0)
                self.assertFalse(port.ok)
                self.assertTrue(stub.closed)
        ds = obj(BASE / "checks/display.json")
        self.assertFalse(ds["sample"])
        self.assertEqual(ds["pixel_grid"], [128, 64])
        self.assertEqual(ds["conflicts"], 0)

    def test_display_bus_replay(self):
        for h in "LR":
            stub = Bus([0x3C])
            stub.try_lock()
            d = oled.Screen(stub, h, 0x3C, 0.0)
            hw = b.hw(h)
            engine = Local(defaults("Grove42")["layers"], hw["scan_map"])
            time = 0.0

            def drained():
                nonlocal time
                for _ in range(90):
                    n = len(stub.requests)
                    time += 0.002
                    d.tick(engine, False, time)
                    self.assertLessEqual(len([q for q in stub.requests[n:] if q[0] == 64]), 1)
                    self.assertTrue(d.ok)

            drained()
            self.assertEqual(stub.ram, oled.image(h, 0))
            self.assertIn(bytes([0, 0xAF]), stub.requests)
            for i in hw["scan_map"]:
                engine.change(i, True, time)
                d.tick(engine, True, time)
                drained()
                layer = engine.fn[-1][1] if engine.fn else 0
                self.assertEqual(stub.ram, oled.image(h, layer, [i + 1]))
                engine.change(i, False, time)
                d.tick(engine, True, time)
                drained()
            d.tick(engine, False, time + 13)
            self.assertEqual(d.mode, 1)
            d.tick(engine, False, time + 80)
            self.assertEqual(d.mode, 2)
            self.assertEqual(stub.requests[-1], bytes([0, 0xAE]))
            d.tick(engine, True, time + 81)
            self.assertEqual(d.mode, 0)
            self.assertEqual(stub.requests[-1][-1], 0xAF)
            d.close()
            self.assertTrue(stub.closed)

    def test_full_editor_harness_bounds(self):
        q = obj(BASE / "checks/cable-field.json")
        self.assertEqual(q["positions"], 12 * 121 * 101 + 2 * 101 * 81)
        self.assertEqual(q["pairs"], 42)
        self.assertGreater(q["xy_envelope_gap_mm"], 4.4)
        self.assertFalse(q["physical_sample"])
        for h, j in itertools.product("LR", range(7)):
            box = q[h][j]
            for u, v in itertools.product((-1, 0, 1), repeat=2):
                position = [(5 if j == 6 else 6) * u, (4 if j == 6 else 5) * v, 6, 18]
                for point in cable.path(h, j, position, 12):
                    for k in [0, 1]:
                        self.assertGreaterEqual(point[k] - cable.R_BUNDLE + 1e-6, box["min_mm"][k])
                        self.assertLessEqual(point[k] + cable.R_BUNDLE - 1e-6, box["max_mm"][k])

    def test_remap_editor_and_cad_dependencies(self):
        html = (WEB.parent / "reach-map.html").read_bytes()
        self.assertIn(b"Grove42", html)
        self.assertNotIn(b"-firmware.zip", html)
        self.assertNotIn(b"<script src=", html)
        for f in ("Grove42-Reach-kit", "Grove42-Snap-OLED"):
            with zipfile.ZipFile(WEB / (f + ".zip")) as z:
                self.assertEqual(z.read("Cedar-Keys-Offline.html"), html)
                if f.endswith("kit"):
                    for n in (
                        "mechanical/checks/arc.py",
                        "mechanical/checks/arc_mesh.py",
                        "snap/checks/snap_fit.py",
                        "mechanical/STEP/grove42l_tray.step",
                        "mechanical/STEP/grove42r_tray.step",
                        "reach/checks/cable_field.py",
                    ):
                        self.assertEqual(z.read("hardware/" + n), (ROOT / "hardware" / n).read_bytes())

    def test_packaged_firmware(self):
        for name, retro in [("Grove42-Reach-kit", False), ("Grove42-Snap-OLED", True)]:
            with zipfile.ZipFile(WEB / (name + ".zip")) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(
                    len([n for n in z.namelist() if n.endswith("-fab.zip")]), 0 if retro else 3
                )
                for h in "LR":
                    cfg = b.hw(h) if not retro else None
                    prefix = "firmware/" + h + "/CIRCUITPY/"
                    self.assertEqual(len([n for n in z.namelist() if n.startswith(prefix)]), 8)
                    self.assertEqual("Reach" in z.read(prefix + "hardware.py").decode(), bool(cfg))
                for n, file in payload(retro).items():
                    self.assertEqual(z.read("firmware/" + n), file.read_bytes())
                self.assertNotIn("firmware/L/CIRCUITPY/accept.py", z.namelist())
                self.assertEqual("CAD/STEP/oled_l_deck.step" in z.namelist(), retro)
                for n in [x for x in z.namelist() if x.endswith(".stl")]:
                    data = z.read(n)
                    self.assertEqual(len(data), 84 + 50 * struct.unpack_from("<I", data, 80)[0])
