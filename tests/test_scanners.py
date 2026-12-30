"""Exercise the firmware entry point against deterministic, in-process peripherals."""

from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import json
import sys
import unittest
import runpy
import os
import tempfile
import itertools

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "firmware"), str(ROOT / "tools")]
import scanner
from profiles import defaults, hardware, PROFILES
from engine import Engine


@contextmanager
def cwd(path):
    start = Path.cwd()
    try:
        os.chdir(path)
        yield
    finally:
        os.chdir(start)


class StandInKeyboard:
    usage_page = 1
    usage = 6

    def __init__(self):
        self.reports = []

    def send_report(self, buf):
        self.reports.append(bytes(buf))


class ScannerTest(unittest.TestCase):
    def test_button_on_boot_and_queue_recovery(self):
        # Includes a key held at power-up and a simulated queue overflow with a held key.
        for tag, (_, _, family) in PROFILES.items():
            with self.subTest(tag=tag), tempfile.TemporaryDirectory() as d, cwd(d):
                hw = hardware(tag)
                config = defaults(tag)
                Path("keymap.json").write_text(json.dumps(config))
                out = StandInKeyboard()
                frames = [
                    [(0, True)],
                    [],
                    [(0, False)],
                    [],
                    [],
                    [(1, True)],
                    None,
                    [],
                    [],
                    [(2, True)],
                    [(2, False)],
                ]
                setup = {"usb_hid": SimpleNamespace(devices=[out]), "hardware": SimpleNamespace(HW=hw)}
                name = {"Hall": "magnetic", "Touch": "capacitive"}.get(family, "mechanical")
                flags = itertools.count()
                with (
                    patch.dict(sys.modules, setup),
                    patch.object(scanner, name, return_value=iter(frames)),
                    patch("time.monotonic", lambda: next(flags) / 10),
                ):
                    runpy.run_path(str(ROOT / "firmware/code.py"))
                expected = []
                for i in [1, 2]:
                    e = Engine(config["layers"])
                    e.event(i, True)
                    expected.append(bytes(e.report()))
                self.assertEqual([r for r in out.reports if any(r)], expected)
                self.assertEqual(out.reports[-1], bytes(8))

    def test_touch_noise_suppression(self):
        hw = hardware("Touch12")
        sensor = [SimpleNamespace(value=False) for _ in range(12)]
        setup = {
            "board": SimpleNamespace(**{pin: i for i, pin in enumerate(hw["touch_pins"])}),
            "touchio": SimpleNamespace(TouchIn=lambda i: sensor[i]),
        }
        with patch.dict(sys.modules, setup), patch("time.sleep", lambda *_: None):
            scan = scanner.capacitive(hw)
            events = []
            for v in [0, 1, 0, 1, 1, 1, 1, 0, 0, 0]:
                sensor[4].value = bool(v)
                events.append(next(scan))
            self.assertEqual(
                [(n, x) for n, x in enumerate(events) if x], [(5, [(4, True)]), (9, [(4, False)])]
            )

    def test_hall_record_retains_prior_contents_on_abort(self):
        for n in (12, 48):
            data = bytearray([255] * 256)
            hw = SimpleNamespace(nvm=data)
            import io

            with (
                patch.dict(
                    sys.modules,
                    {
                        "microcontroller": hw,
                        "supervisor": SimpleNamespace(
                            runtime=SimpleNamespace(serial_bytes_available=True)
                        ),
                    },
                ),
                patch("sys.stdin", io.StringIO("YQ")),
                patch("time.sleep", lambda *_: None),
                patch("builtins.print"),
            ):

                def read(values):
                    for i in range(len(values)):
                        values[i] = 25000

                with self.assertRaisesRegex(RuntimeError, "cancelled"):
                    scanner.calibrate(read, "Flux" + str(n), n)
            self.assertEqual(data, bytearray([255] * 256))

    def test_hall_per_key_initial_calibration(self):
        import io

        for n in (12, 48):
            tag = "Flux" + str(n)
            hw = SimpleNamespace(nvm=bytearray([255] * 512))
            series = iter([22000] * 48 + [37000, 22000])

            def read(values):
                v = next(series)
                for i in range(n):
                    values[i] = v + i

            with (
                patch.dict(
                    sys.modules,
                    {
                        "microcontroller": hw,
                        "supervisor": SimpleNamespace(
                            runtime=SimpleNamespace(serial_bytes_available=True)
                        ),
                    },
                ),
                patch("sys.stdin", io.StringIO("Y S")),
                patch("time.sleep", lambda *_: None),
                patch("builtins.print"),
            ):
                a, b = scanner.calibrate(read, tag, n)
            self.assertEqual(a, list(range(22000, 22000 + n)))
            self.assertEqual(b, list(range(37000, 37000 + n)))
            self.assertEqual(scanner.decode_cal(tag, n, hw.nvm), (a, b))
            size = 6 + len(tag) + 1 + 4 * n + 2
            self.assertEqual(set(hw.nvm[size:]), {255})


if __name__ == "__main__":
    unittest.main()
