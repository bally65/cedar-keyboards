"""CircuitPython host checks for both hand matrices, modeled contacts and optional panels."""

import hashlib, sys, json, os, struct, runpy, tempfile, zipfile, unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

DIR = Path(__file__).resolve().parents[1]
G = DIR / "hardware/glide"
SITE = DIR / "docs"
sys.path[:0] = [
    str(DIR / k)
    for k in [
        "firmware/glide",
        "firmware/reach",
        "firmware/typec",
        "firmware",
        "hardware/glide/checks",
        "tools",
        "tests",
    ]
]
import surface as sw, panel, glyphs
from verify_pins import wires, profile
from gestures import exercise, screen_refs
from test_reach_boot import replay
from test_reach import Bus


def obj(key):
    return json.loads((G / "checks" / (key + ".json")).read_text())


class Device:
    usage_page = 12
    usage = 1

    def __init__(self):
        self.reports = []
        self.fault = False

    def send_report(self, buf):
        if self.fault:
            self.fault = False
            raise OSError("host is busy")
        self.reports.append(bytes(buf))


class Pad:
    def __init__(self, name):
        self.raw_value = 600
        self.name = name
        self.ended = False

    def deinit(self):
        self.ended = True


class Glide(unittest.TestCase):
    def test_nc_headers(self):
        self.assertEqual(len(wires()), 24)
        for variant in ("Snap", "Reach"):
            for h in "LR":
                p = profile(h, variant)
                pins = sw.pin_order(p)
                self.assertEqual(len(set(pins)), 6)
                self.assertFalse(set(pins).intersection(p["row_pins"] + p["column_pins"]))
                trial = dict(p)
                trial["row_pins"] = list(p["row_pins"])
                trial["row_pins"][0] = pins[0]
                with self.assertRaises(ValueError):
                    sw.pin_order(trial)

    def test_framebuffer(self):
        h = obj("gestures")
        self.assertEqual(h["frame_hashes"], screen_refs())
        self.assertEqual(len(h["frame_hashes"]), 126)
        for n in range(42):
            hand = "R" if (n < 36 and n % 12 >= 6) or n >= 39 else "L"
            a = glyphs.pixels(hand)
            b = glyphs.pixels(hand, 0, [n + 1])
            self.assertGreater(sum(x.bit_count() for x in b), sum(x.bit_count() for x in a))

    def test_sensor_direction(self):
        q = exercise()
        report = obj("gestures")
        self.assertTrue(all(report[k] == v for k, v in q.items()))
        self.assertEqual(q["swipes"], 192)

    def test_false_trigger_and_disconnect(self):
        a = sw.Sensors()
        for i in range(sw.SAMPLES):
            self.assertEqual(a.position([600] * 6), -1)
        self.assertEqual(a.position([830, 600, 600, 600, 600, 850]), -2)
        self.assertEqual(a.position([830] * 6), -2)
        with self.assertRaises(ValueError):
            a.position([10000] * 6)
        d = sw.Gesture()
        for k, n in enumerate([0, 0, 0, 5, 4, 3, 2, 1, -1, -1, -1]):
            event = d.feed(n, k * 0.02)
            self.assertIn(event, (None, ("WAKE", 0)))
        self.assertFalse(d.rearm)
        self.assertIsNone(d.feed(4, 0.81))
        self.assertTrue(d.rearm)

    def test_tap_release_and_brightness(self):
        dev = Device()
        c = sw.Control(dev)
        self.now = 0

        def go(samples):
            for n in samples:
                self.now += 0.015
                c.expire(self.now)
                c.change(n, self.now)
                c.flush(self.now)

        go([-1] * 5 + [2] * 5 + [-1] * 6)
        self.assertEqual(dev.reports, [])
        go([2] * 5 + [-1] * 6)
        self.assertEqual(dev.reports, [bytes([sw.MUTE, 0]), sw.RELEASE])
        dev.reports.clear()
        go([1] * 52 + [2, 3, 4, 5] + [-1] * 5)
        self.assertGreater(c.level, 8)
        self.assertEqual(dev.reports, [])
        go([5, 5, 4, 3, 2, 1, 0] + [-1] * 28)
        self.assertTrue(dev.reports)
        self.assertEqual(dev.reports, [bytes([sw.VOL_DOWN, 0]), sw.RELEASE] * (len(dev.reports) // 2))
        go([-1] * 75)
        self.assertIsNone(c.hint)

    def test_release_retry(self):
        dev = Device()
        c = sw.Control(dev)
        for i, n in enumerate([-1, -1, -1, 0, 0, 0, 1]):
            c.change(n, i * 0.02)
            c.flush(i * 0.02)
        self.assertTrue(c.pending_release)
        dev.fault = True
        c.flush(0.14)
        self.assertTrue(c.pending_release)
        c.flush(0.16)
        self.assertFalse(c.pending_release)
        self.assertEqual(dev.reports[-1], sw.RELEASE)
        c = sw.Control(None)
        for i, n in enumerate([-1, -1, -1, 0, 0, 0, 1]):
            c.change(n, i * 0.02)
            c.flush(i * 0.02)
        self.assertEqual(c.hint, "NO USB")

    def test_display_and_combined_scans(self):
        for hand in "LR":
            for family in ["Reach", "Snap"]:
                h = profile(hand, family)
                pins = sw.pin_order(h)
                bus = Bus([0x3C])
                dev = Device()
                m = {
                    "board": SimpleNamespace(SCL=13, SDA=12, **{name: name for name in pins}),
                    "touchio": SimpleNamespace(TouchIn=Pad),
                    "busio": SimpleNamespace(I2C=lambda *a, **kw: bus),
                }
                with patch.dict(sys.modules, m):
                    d = panel.Panel(h, [dev], 0)
                self.assertEqual([q.name for q in d.electrodes], list(pins))
                engine = SimpleNamespace(down={}, fn=[])
                self.now = 0

                def step(pos, count):
                    for q in d.electrodes:
                        q.raw_value = 600
                    if pos is not None:
                        d.electrodes[pos].raw_value = 900
                    for i in range(count):
                        self.now += 0.002
                        d.tick(engine, False, self.now)

                step(None, 280)
                self.assertEqual(bus.ram, glyphs.pixels(hand))
                for k in range(6):
                    step(k, 25)
                step(None, 120)
                self.assertEqual(bus.ram, glyphs.pixels(hand, hint="VOL +"))
                self.assertEqual(dev.reports, [bytes([sw.VOL_UP, 0]), sw.RELEASE] * 6)
                dev.reports.clear()
                step(1, 372)
                step(3, 92)
                step(None, 100)
                self.assertEqual(d.control.level, 10)
                self.assertEqual(bus.ram, glyphs.pixels(hand, hint="LIGHT", level=10))
                self.assertIn(bytes((0, 0x81, 159, 0xAF)), bus.requests)
                self.assertFalse(dev.reports)
                engine.down[0] = (0, 4)
                for k in range(6):
                    step(k, 22)
                self.assertFalse(dev.reports)
                engine.down.clear()
                step(None, 100)
                self.now += 13
                step(None, 60)
                self.assertEqual(d.screen.mode, 1)
                self.now += 80
                step(None, 60)
                self.assertEqual(d.screen.mode, 2)
                step(2, 85)
                self.assertEqual(d.screen.mode, 0)
                step(None, 20)
                d.electrodes[2].raw_value = 10000
                for i in range(14):
                    self.now += 0.002
                    d.tick(engine, False, self.now)
                self.assertFalse(d.electrodes)
                self.assertTrue(d.screen.ok)
                d.close()

    def test_physical_records(self):
        q = obj("fit")
        self.assertFalse(q["sample"])
        self.assertEqual(q["overlaps"], 0)
        self.assertEqual(len(q["poses"]), 6)
        self.assertEqual(q["assembly"]["keys"], 42)
        self.assertEqual(q["assembly"]["sphere_max_error_mm"], 0)
        self.assertEqual(q["strip_mm"], 29.48)
        for f in (G.parent / "reach/projects").glob("*/*-fab.zip"):
            self.assertEqual(hashlib.sha256(f.read_bytes()).hexdigest(), q["board_sha256"][f.name])
        for part, details in obj("parts").items():
            self.assertTrue(details["closed"])
            self.assertLess(details["mesh_error"], 0.0006)
            m = (G / "CAD/STL" / (part + ".stl")).read_bytes()
            self.assertEqual(len(m), 84 + 50 * struct.unpack_from("<I", m, 80)[0])

    def test_kits(self):
        from glide_pack import firmware

        for name, snap in [("kit", False), ("Snap", True)]:
            with zipfile.ZipFile(SITE / "downloads" / ("Grove42-Glide-" + name + ".zip")) as pkg:
                self.assertIsNone(pkg.testzip())
                contents = pkg.namelist()
                self.assertEqual(len([p for p in contents if p.endswith("-fab.zip")]), 0 if snap else 3)
                for n, source in firmware(snap).items():
                    self.assertEqual(pkg.read("firmware/" + n), source.read_bytes())
                for h in "LR":
                    with tempfile.TemporaryDirectory() as wd:
                        folder = Path(wd)
                        prefix = "firmware/" + h + "/CIRCUITPY/"
                        for n in contents:
                            if n.startswith(prefix):
                                p = n[len(prefix) :]
                                self.assertEqual(Path(p).name, p)
                                (folder / p).write_bytes(pkg.read(n))
                        self.assertEqual(len(list(folder.iterdir())), 11)
                        old = Path.cwd()
                        try:
                            os.chdir(folder)
                            with (
                                patch.object(sys, "path", [str(folder), *sys.path]),
                                patch.dict(sys.modules, {}),
                            ):
                                for mod in ["surface", "glyphs", "panel"]:
                                    sys.modules.pop(mod, None)
                                for display in ("ok", "off", "fault"):
                                    f = replay(folder, name, h, display)
                                    self.assertEqual(f["scanned"], 21)
                                    self.assertTrue(f["fn"] and f["final_idle"])
                        finally:
                            os.chdir(old)


if __name__ == "__main__":
    unittest.main()
