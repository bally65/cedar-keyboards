"""Portable checks for the installed geometry, user settings and the actual add-on archive."""

from pathlib import Path
import csv, json, unittest, zipfile, struct

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "hardware/slide"
D = ROOT / "docs/downloads"


class Slide(unittest.TestCase):
    def test_travel_and_slots(self):
        p = json.loads((S / "CAD/verified.json").read_text())
        self.assertFalse(p["physical_sample"])
        self.assertEqual(p["assembly"]["caps"], 42)
        self.assertEqual(p["assembly"]["solids"], 113)
        self.assertEqual(p["assembly"]["size_mm"][:2], [620, 300])
        self.assertEqual(p["plate"]["clamp_pitch_mm"], 48)
        a, b = p["plate"]["slot_centres_mm"]
        self.assertLessEqual(a, 94)
        self.assertGreaterEqual(b, 188 + 48)
        for h in "LR":
            self.assertEqual(p[h]["palm_settings"], 69)
            self.assertEqual(p[h]["tent_slots_checked"], 125)
            for angle in range(0, 21, 5):
                v = p[h]["limits"][str(angle)]
                self.assertEqual(len(v), 25)
                for lo, hi, west, east, near, far in v:
                    self.assertGreaterEqual(lo - east, 2.999)
                    self.assertLessEqual(hi - west, 308.001)
                    self.assertLessEqual(far, 110)
                    self.assertGreaterEqual(near, -190)
                    self.assertGreaterEqual(lo, 94)
                    self.assertLessEqual(hi, 188)
            self.assertEqual(p[h]["limits"]["20"][-1][0], 122)

    def test_portable_set(self):
        r = json.loads((S / "CAD/verified.json").read_text())
        with zipfile.ZipFile(D / "Grove42-Slide-kit.zip") as z:
            self.assertEqual(z.testzip(), None)
            self.assertEqual(len(r["parts"]), 15)
            for f in ["Slide-BOM.csv", "Grove42-Slide-fit.json", "START.txt", "CAD/verified.json"]:
                self.assertEqual(z.read(Path(f).name), (S / f).read_bytes())
            for sub, typ, count in [("STEP", "step", 16), ("STL", "stl", 14), ("DXF", "dxf", 1)]:
                items = [n for n in z.namelist() if n.startswith(sub + "/") and n.endswith("." + typ)]
                self.assertEqual(len(items), count)
                for n in items:
                    data = z.read(n)
                    self.assertEqual(data, (S / "CAD" / n).read_bytes())
                    if typ == "stl":
                        self.assertEqual(len(data), 84 + 50 * struct.unpack_from("<I", data, 80)[0])
                        self.assertTrue(r["parts"][Path(n).stem]["watertight"])
            self.assertEqual(
                z.read("Grove42-Slide-Offline.html"), (D / "Grove42-Slide-Offline.html").read_bytes()
            )
            with (S / "Slide-BOM.csv").open() as f:
                self.assertTrue(all(len(q) == 5 for q in csv.reader(f)))
