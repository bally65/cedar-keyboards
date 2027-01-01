"""The split scans independently. The optional two-bit channel cannot carry typing."""

from pathlib import Path
import csv, io, json, runpy, sys, zipfile, unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "firmware"), str(ROOT / "firmware/typec")]
from typec_pack import PLUS, SPLIT, PLUS_ID, profile, files, payload, H, DEST, PROFILES
from profiles import defaults
from keyhalf import Local, Link, packets
from fn_link import Channel, forward, messages
from engine import Engine


class Serial:
    def __init__(self):
        self.inbox = b""
        self.connected = True
        self.out = []

    @property
    def in_waiting(self):
        return len(self.inbox)

    def read(self, n):
        data = self.inbox[:n]
        self.inbox = self.inbox[n:]
        return data

    def write(self, b):
        self.out.append(b)
        return len(b)

    def reset_input_buffer(self):
        self.inbox = b""


def half(tag, side):
    h = profile(tag, side)
    return Local(defaults(tag)["layers"], h["scan_map"])


class Native(unittest.TestCase):
    def test_both_hand_maps(self):
        for tag in SPLIT:
            left, right = [profile(tag, s) for s in "LR"]
            ids = []
            for s, h in zip("LR", (left, right)):
                self.assertEqual(h["side"], s)
                self.assertEqual(len(h["scan_map"]), 24)
                self.assertEqual(len(set(h["column_pins"] + h["row_pins"])), 10)
                for i, k in enumerate(h["scan_map"]):
                    if k < 0:
                        continue
                    ids.append(k)
                    if k < 36 or tag == "Duo48":
                        self.assertEqual(k, 12 * (i // 6) + i % 6 + (6 if s == "R" else 0))
                    else:
                        self.assertEqual(
                            k - 36 + (39 if s == "L" else 39), 12 * 3 + i % 6 + (6 if s == "R" else 0)
                        )
                half(tag, s)
            self.assertEqual(sorted(ids), list(range(left["key_count"])))

    def test_all_local_levels(self):
        for tag in SPLIT:
            layers = defaults(tag)["layers"]
            for side in "LR":
                h = profile(tag, side)
                indices = [i for i in h["scan_map"] if i >= 0]
                own = next(i for i in indices if layers[0][i].startswith("FN"))
                primary = int(layers[0][own][-1])
                for target in indices:
                    if target == own:
                        continue
                    for level in range(3):
                        e = half(tag, side)
                        oracle = Engine(layers)
                        if level:
                            if level != primary:
                                e.change(own, True, 0.01)
                                e.change(own, False, 0.03)
                            e.change(own, True, 0.15)
                            self.assertEqual(e.local_mask(), 1 << (level - 1))
                            oracle.event(layers[0].index("FN" + str(level)), True)
                        oracle.event(target, True)
                        e.change(target, True, 0.17)
                        self.assertEqual(e.report(), oracle.report(), (tag, side, level, target))
                        if level:
                            e.change(own, False, 0.19)
                            self.assertEqual(e.report(), oracle.report())
                        e.change(target, False, 0.21)
                        self.assertEqual(e.report(), bytes(8))
                        self.assertFalse(e.local_mask())

    def test_missing_local_fn_and_early_release(self):
        ls = defaults("Grove42")["layers"]
        ls[0][38] = "A"
        with self.assertRaises(ValueError):
            Local(ls, profile("Grove42", "L")["scan_map"])
        e = half("Grove42", "L")
        for i, state, t in [
            (38, True, 0),
            (1, True, 0.03),
            (38, False, 0.05),
            (1, False, 0.06),
            (38, True, 0.07),
        ]:
            e.change(i, state, t)
        self.assertEqual(e.local_mask(), 1)
        e.clear()
        self.assertEqual(e.report(), bytes(8))
        self.assertFalse(e.peer)

    def test_fn_and_typing_stay_separate(self):
        for name, n in (("Grove42", 42), ("Duo48", 48)):
            for s in "LR":
                self.assertEqual(messages(n, s), packets(n, s))
            a, b = half(name, "L"), half(name, "R")
            x, y = Serial(), Serial()
            left, right = Link(x, n, "L"), Link(y, n, "R")
            fn = defaults(name)["layers"][0].index("FN1")
            a.change(fn, True, 1.0)
            left.tick(1.0, a.local_mask())
            right.tick(1, 0)
            self.assertEqual(x.out, [messages(n, "L")[1]])
            self.assertEqual(y.out, [messages(n, "R")[0]])
            # Route only last complete frames in each direction, with no keyboard events.
            p, q = Serial(), Serial()
            p.inbox = b"garbage\n" + x.out[-1]
            q.inbox = y.out[-1]
            links = [Channel(p, q, n, "L"), Channel(q, p, n, "R")]
            forward(links, 1.001)
            y.inbox = q.out[-1]
            b.remote(right.tick(1.003, 0))
            self.assertEqual(b.peer, 1)
            self.assertEqual(b.report(), bytes(8))
            self.assertEqual(b.local_mask(), 0)
            b.change(6, True, 1.006)
            self.assertEqual(b.report()[2], 35)  # 6
            a.change(fn, False, 1.02)
            x.connected = False
            b.remote(right.tick(1.199, 0))
            self.assertEqual(b.peer, 0)
            self.assertEqual(b.report()[2], 35)
            b.change(6, False, 1.21)
            self.assertEqual(b.report(), bytes(8))
            b.change(6, True, 1.22)
            self.assertEqual(b.report()[2], 28)  # Y
            self.assertTrue(all(q == messages(n, "R")[0] for q in y.out))

    def test_garbage_mismatched_side_model_and_disconnect(self):
        p = Serial()
        l = Link(p, 42, "R")
        p.inbox = b"CK48L3\nCK42R2\nCK42L8\nZK42L2\nCK42L"
        self.assertEqual(l.tick(3, 0), 0)
        p.inbox = b"2\n"
        self.assertEqual(l.tick(3.01, 0), 2)
        p.connected = False
        self.assertEqual(l.tick(3.02, 0), 0)
        p.connected = True
        p.inbox = b"CK42L1\n" * 16
        self.assertEqual(l.tick(3.03, 0), 0)
        self.assertEqual(p.in_waiting, 0)
        self.assertEqual(Link(None, 42, "L").tick(4, 2), 0)

    def test_boms_and_profiles(self):
        for tag in PLUS:
            c = profile(tag)
            self.assertEqual(c["board_id"], PLUS_ID)
            self.assertTrue(
                set(c["row_pins"] + c["column_pins"])
                <= {"GP" + str(i) for i in [*range(23), 26, 27, 28]}
            )
        for name in ["Duo24C", *[v + "C" for v in PLUS]]:
            folder = H / "projects" / name
            stats = json.loads((folder / "checks/summary.json").read_text())
            self.assertFalse(stats["as_built"])
            for metric in "ERC DRC parity unconnected".split():
                self.assertEqual(stats[metric], 0)
            self.assertIn("Errors: 0", (folder / "checks/ts-pins.txt").read_text())
            self.assertNotIn("Micro-USB", (folder / "BOM.csv").read_text())
            self.assertNotIn("J1,", (folder / "BOM.csv").read_text())
            self.assertIn("USB-C", (folder / (name + ".kicad_sch")).read_text())
            self.assertEqual(
                stats["netlist_checked"],
                {"Classic61C": 82, "Classic87C": 110, "Classic104C": 127, "Flux61C": 26, "Duo24C": 34}[
                    name
                ],
            )
        for tag in PROFILES:
            for s in "LR" if tag in SPLIT else [None]:
                f = next(p for name, p in files(tag, s).items() if name.endswith("/hardware.py"))
                self.assertEqual(runpy.run_path(str(f))["HW"], profile(tag, s))

    def test_all_native_archives(self):
        with (H / "series.csv").open() as source:
            rows = list(csv.DictReader(source))
        self.assertEqual({r["keyboard"] for r in rows}, set(PROFILES))
        self.assertEqual(len(rows), 17)
        for r in rows:
            t = r["keyboard"]
            with (
                zipfile.ZipFile(DEST / r["full_kit"]) as z,
                zipfile.ZipFile(DEST / r["firmware"]) as fw,
            ):
                for n, p in payload(t).items():
                    self.assertEqual(z.read("firmware/" + n), p.read_bytes())
                    self.assertEqual(fw.read(n), p.read_bytes())
                for ref in r["circuit"].replace("2 x ", "").split(" + "):
                    folder = "electronics/" + ref + "/"
                    with zipfile.ZipFile(io.BytesIO(z.read(folder + ref + "-fab.zip"))) as fab:
                        self.assertIsNone(fab.testzip())
                    self.assertNotIn("Micro-USB", z.read(folder + "BOM.csv").decode())
                    self.assertNotIn("ribbon", z.read(folder + "BOM.csv").decode())
                self.assertEqual(int(r["usb_c_data_cables"]), 2 if t in SPLIT else 1)
