from pathlib import Path
import sys, unittest
from unittest.mock import patch
import itertools

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "firmware"), str(ROOT / "tools")]
import bench
from profiles import PROFILES, hardware


class FirstArticle(unittest.TestCase):
    def test_digital(self):
        for tag in PROFILES:
            h = hardware(tag)
            if h["analog"]:
                continue
            n = h["key_count"]
            frames = [[(0, True)], [(0, False)], []] + [[(i, True), (i, False)] for i in range(n)]
            ticks = itertools.count()
            with patch("time.monotonic", lambda: next(ticks)), patch("builtins.print"):
                self.assertTrue(bench.button_checks(frames, n, lambda: False))
                self.assertFalse(bench.button_checks(frames[:-1], n, lambda: False))
                self.assertFalse(bench.button_checks([None], n, lambda: False))
                self.assertFalse(bench.button_checks(frames, n, lambda: True))

    def test_magnetic(self):
        for n in (12, 48, 61):

            def simulation(case):
                tick = itertools.count(-64)

                def read(out):
                    step = next(tick)
                    out[:] = [30000] * n
                    if step < 0:
                        if case == "noise" and step == -4:
                            out[-1] = 33000
                        return
                    i, j = divmod(step, 4)
                    if i >= n:
                        raise RuntimeError("Test did not advance")
                    if j == 0:
                        out[i] = 11000 if i % 2 else 46000
                        if case == "cross":
                            out[(i + 1) % n] = 40000
                        if case == "saturated":
                            out[i] = 65535

                return read

            with patch("time.sleep", lambda dt: None), patch("builtins.print"):
                self.assertTrue(bench.hall_checks(simulation("ok"), n, lambda: False))
                for case in ("noise", "cross", "saturated"):
                    self.assertFalse(bench.hall_checks(simulation(case), n, lambda: False))
                self.assertFalse(bench.hall_checks(simulation("ok"), n, lambda: True))
