"""Offline tests. No USB events are sent and no physical hardware is required."""

from pathlib import Path
import sys, unittest, json, runpy
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "firmware"), str(ROOT / "tools"), str(ROOT / "hardware/electrical")]
import scanner
from engine import Engine, Travel, validate, decode
from profiles import defaults, hardware, PROFILES
from board import generate


def calm(tag="Flux12", rt=False):
    opt = defaults(tag)["hall"]
    opt["rapid"] = rt
    return opt


class Keys(unittest.TestCase):
    def test_pins_and_downloads(self):
        web = json.loads((ROOT / "docs/data.js").read_text().split("const CEDAR = ")[1].rstrip(";\n"))
        for tag, (rows, cols, typ) in PROFILES.items():
            folder = ROOT / "firmware" / "profiles" / tag
            hw = runpy.run_path(str(folder / "hardware.py"))["HW"]
            self.assertEqual(hw, hardware(tag))
            self.assertEqual(
                hw["key_count"],
                42
                if typ == "Ergo"
                else 61
                if tag == "Flux61"
                else int(tag[7:])
                if typ == "Classic"
                else rows * cols,
            )
            if typ != "Touch":
                self.assertEqual(
                    len(set(hw["row_pins"] + hw["column_pins"])),
                    24 if tag == "Flux61" else 2 * rows + 11 if typ == "Classic" else rows + cols,
                )
            self.assertEqual(json.loads((folder / "keymap.json").read_text()), defaults(tag))
            self.assertEqual(web["models"][tag]["hw"], hw)
            self.assertEqual(web["models"][tag]["keymap"], defaults(tag))
            u = generate(tag + "R" if typ in ("Split", "Ergo") else tag, route=False)["parts"][0][
                "pads"
            ]
            mapping = {p["label"]: p["net"] for p in u}
            if typ == "Touch":
                self.assertEqual(len(set(hw["touch_pins"])), 12)
                for i, v in enumerate(hw["touch_pins"]):
                    self.assertEqual(mapping[v], f"T{i}")
                continue
            for prefix, l in [
                ("E" if hw["analog"] else "C", hw["column_pins"]),
                ("Y" if hw["analog"] else "R", hw["row_pins"]),
            ]:
                for i, v in enumerate(l):
                    self.assertEqual(mapping[v], prefix + str(i))

    def test_every_key_and_layer(self):
        for tag, (r, c, _) in PROFILES.items():
            layers = defaults(tag)["layers"]
            e = Engine(layers)
            for layer in range(3):
                fn = layers[0].index("FN" + str(layer)) if layer else None
                for key in range(hardware(tag)["key_count"]):
                    if fn is not None:
                        e.event(fn, True)
                    e.event(key, True)
                    token = layers[layer][key]
                    if layers[0][key].startswith("FN") or token == "TRNS":
                        token = layers[0][key]
                    mod, k = decode(token)
                    self.assertEqual(
                        e.report(), bytearray([mod, 0, k, 0, 0, 0, 0, 0]), (tag, key, layer)
                    )
                    if fn is not None:
                        e.event(fn, False)
                    e.event(key, False)
                    self.assertEqual(e.report(), bytes(8))
                    self.assertEqual(e.down, {})

    def test_release_and_stacked_layers(self):
        e = Engine(defaults("Cedar48")["layers"])
        e.event(39, True)
        e.event(1, True)
        self.assertEqual(e.report()[2], 30)
        e.event(42, True)
        e.event(2, True)
        self.assertEqual(e.report()[2:4], bytes([30, 60]))
        e.event(42, False)
        e.event(39, False)
        self.assertEqual(e.report()[2:4], bytes([30, 60]))
        e.event(2, False)
        e.event(1, False)
        self.assertEqual(e.report(), bytes(8))

    def test_usb_and_two_spaces(self):
        self.assertEqual(decode("CTRL+SHIFT+Z"), (3, 29))
        self.assertEqual(decode("GUI+C"), (8, 6))
        e = Engine(defaults("Flux48")["layers"])
        for i in (40, 41, 41):
            e.event(i, True)
        e.event(40, False)
        self.assertEqual(e.report()[2:], bytes([44, 0, 0, 0, 0, 0]))
        e.event(41, False)
        self.assertEqual(e.report(), bytes(8))

    def test_six_keys_and_overflow(self):
        e = Engine(defaults("Cedar60")["layers"])
        for i in range(1, 8):
            e.event(i, True)
        self.assertEqual(e.report()[2:], bytes(range(30, 36)))
        e.event(1, False)
        self.assertEqual(e.report()[2:], bytes(range(31, 37)))
        e.clear()
        self.assertEqual(e.report(), bytes(8))

    def test_bad_config(self):
        for key in ("x", "CTRL++A", "CTRL+CTRL+A", "LCTRL+A", "GUI+F56", "a+b", "A+B", "A+CTRL", ""):
            with self.assertRaises(ValueError):
                decode(key)
        for k, v in [("delta", 3), ("press", 29), ("rapid", "false"), ("release", 48)]:
            d = defaults("Flux48")
            d["hall"][k] = v
            with self.assertRaises(ValueError):
                validate(d, "Flux48", 48)
        wrong = defaults("Cedar48")
        with self.assertRaises(ValueError):
            validate(wrong, "Flux48", 48)
        wrong["layers"][0][39] = "Z"
        with self.assertRaises(ValueError):
            validate(wrong, "Cedar48", 48)


class Hall(unittest.TestCase):
    def test_sparse_hall_ignores_float_and_tracks_switch_id(self):
        from variants import profile
        from types import SimpleNamespace

        hw = hardware("Flux61")
        pins = [SimpleNamespace(value=False) for _ in hw["column_pins"]]
        seen = []
        case = self

        class ADC:
            def __init__(self, row):
                self.row = row

            @property
            def value(self):
                active = [i for i, pin in enumerate(pins) if pin.value]
                case.assertEqual(len(active), 1)
                scan = self.row * 21 + active[0]
                case.assertNotIn(scan, [41, 55])
                seen.append(scan)
                return 1000 + scan

        buf = [0] * 61
        with patch.object(scanner.time, "sleep", lambda dt: None):
            scanner.sample_matrix(pins, [ADC(i) for i in range(3)], buf, hw["scan_map"])
        self.assertEqual(len(seen), 122)
        self.assertEqual(buf, [1000 + k["scan"] for k in profile("Flux61")["keys"]])
        self.assertFalse(any(p.value for p in pins))
        data = scanner.encode_cal("Flux61", buf, [i + 3000 for i in buf])
        self.assertEqual(len(data), 259)
        self.assertEqual(scanner.decode_cal("Flux61", 61, data)[0], buf)

    def test_per_switch_settings(self):
        for tag in ["Flux12", "Flux48", "Flux61"]:
            d = defaults(tag)
            n = hardware(tag)["key_count"]
            o = d["hall"]
            o["keys"] = {str(n): dict(press=25, release=15, rapid=True, delta=6)}
            validate(d, tag, n)
            t = Travel([5000] * n, [15000] * n, o)
            for _ in range(2):
                t.update(n - 1, 8000)
                t.update(0, 8000)
            self.assertEqual(t.active, [False] * (n - 1) + [True])
            for _ in range(2):
                t.update(n - 1, 7300)
            self.assertFalse(t.active[-1])
            for _ in range(2):
                t.update(n - 1, 7900)
            self.assertTrue(t.active[-1])
            for key in ("0", "01", "-1", "1.5", str(n + 1), "__proto__"):
                o["keys"] = {key: dict(press=30, release=10, rapid=False, delta=7)}
                with self.assertRaises(ValueError):
                    validate(d, tag, n)
            o["keys"] = {"1": dict(press=40, release=44, rapid=False, delta=6)}
            with self.assertRaises(ValueError):
                validate(d, tag, n)
        d = defaults("Classic61")
        d["hall"]["keys"] = {"2": calm()}
        with self.assertRaises(ValueError):
            validate(d, "Classic61", 61)

    def test_polarity_and_jitter(self):
        for rest, full in [(10000, 50000), (50000, 10000)]:
            t = Travel([rest], [full], calm())
            self.assertEqual(t.percent(0, full), 100)
            self.assertEqual(t.percent(0, rest), 0)
            path = [0, 49, 47, 51, 51, 47, 44, 31, 50, 27, 27]
            seq = [t.update(0, rest + (full - rest) * p // 100) for p in path]
            self.assertEqual([i for i, k in enumerate(seq) if k is not None], [4, 10])

    def test_rapid_retrigger(self):
        t = Travel([10000], [50000], calm(rt=True))
        seq = [
            t.update(0, 10000 + p * 400) for p in (0, 50, 51, 95, 90, 81, 81, 20, 32, 32, 0, 0, 29, 29)
        ]
        self.assertEqual([i for i, k in enumerate(seq) if k is not None], [2, 6, 9, 11])
        self.assertFalse(t.active[0])

    def test_calibration_storage(self):
        a, b = [12000] * 48, [58000] * 48
        d = scanner.encode_cal("Flux48", a, b)
        self.assertEqual(scanner.decode_cal("Flux48", 48, d), (a, b))
        self.assertIsNone(scanner.decode_cal("Flux12", 12, d))
        d[-8] ^= 64
        self.assertIsNone(scanner.decode_cal("Flux48", 48, d))
        with self.assertRaises(ValueError):
            scanner.encode_cal("Flux48", a, a)

    def test_one_active_column(self):
        class Pin:
            value = False

        pins = [Pin() for i in range(12)]

        class Reader:
            def __init__(self, r):
                self.r = r

            @property
            def value(self):
                active = [i for i, p in enumerate(pins) if p.value]
                if len(active) != 1:
                    raise AssertionError("shared ADC bus contention")
                return self.r * 12 + active[0]

        out = [None] * 48
        with patch.object(scanner.time, "sleep", lambda *_: None):
            scanner.sample_matrix(pins, [Reader(i) for i in range(4)], out)
            self.assertEqual(out, list(range(48)))
            self.assertFalse(any(p.value for p in pins))
            with self.assertRaises(AttributeError):
                scanner.sample_matrix(pins, [object()], out)
            self.assertFalse(any(p.value for p in pins))


if __name__ == "__main__":
    unittest.main()
