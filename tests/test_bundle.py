"""Test what a person actually gets, not just the source tree."""

import unittest, zipfile, json, subprocess, sys, hashlib, tempfile, io
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "firmware"), str(ROOT / "tools")]
from profiles import PROFILES, defaults
from variants import HALVES

TEST = """from hardware import HW
from engine import Engine,validate
import scanner,json
config=validate(json.load(open('keymap.json')),HW['model'],HW['key_count'])
e=Engine(config['layers'])
for i in range(HW['key_count']):
    e.event(i,True)
    assert len(e.report())==8
    e.event(i,False)
    assert e.report()==bytes(8)
print(HW['model'])
"""


class Kits(unittest.TestCase):
    def test_every_kit_matches(self):
        for tag in PROFILES:
            with self.subTest(name=tag):
                d = ROOT / "docs/downloads"
                with (
                    zipfile.ZipFile(d / (tag + "-kit.zip")) as kit,
                    zipfile.ZipFile(d / (tag + "-firmware.zip")) as fw,
                ):
                    self.assertIsNone(kit.testzip())
                    self.assertIsNone(fw.testzip())
                    pdf = tag + "-fit.pdf"
                    self.assertEqual(kit.read(pdf), (d / pdf).read_bytes())
                    self.assertTrue(kit.read(pdf).startswith(b"%PDF"))
                    self.assertEqual(
                        set(fw.namelist()),
                        {
                            "CIRCUITPY/" + n
                            for n in [
                                "code.py",
                                "scanner.py",
                                "hardware.py",
                                "engine.py",
                                "keymap.json",
                            ]
                        }
                        | {"LICENSE"},
                    )
                    for n in fw.namelist():
                        if n != "LICENSE":
                            self.assertEqual(fw.read(n), kit.read("firmware/" + n))
                    self.assertEqual(json.loads(fw.read("CIRCUITPY/keymap.json")), defaults(tag))
                    boards = HALVES.get(tag, [tag])
                    for pcb in boards:
                        path = "electronics/" + pcb + "/"
                        for suff in (
                            ".kicad_pcb",
                            ".kicad_sch",
                            ".kicad_pro",
                            "-fab.zip",
                            "-schematic.pdf",
                        ):
                            self.assertIn(path + pcb + suff, kit.namelist())
                        with zipfile.ZipFile(io.BytesIO(kit.read(path + pcb + "-fab.zip"))) as gerbers:
                            self.assertIsNone(gerbers.testzip())
                    self.assertTrue(any(f.endswith("_tray.stl") for f in kit.namelist()))
                    self.assertEqual(
                        sum(f.endswith(".dxf") for f in kit.namelist()),
                        0 if tag == "Touch12" or tag.startswith("Classic") else len(boards),
                    )
                    self.assertEqual(
                        kit.read("preview.png"), (ROOT / "docs/images" / (tag + ".png")).read_bytes()
                    )
                    for f in ["code.py", "engine.py", "scanner.py"]:
                        self.assertEqual(
                            fw.read("CIRCUITPY/" + f), (ROOT / "firmware" / f).read_bytes()
                        )
                    with tempfile.TemporaryDirectory() as td:
                        fw.extractall(td)
                        r = subprocess.check_output(
                            [sys.executable, "-B", "-S", "-c", TEST], cwd=Path(td) / "CIRCUITPY"
                        )
                        self.assertEqual(r.decode().strip(), tag)

    def test_download_hashes(self):
        d = ROOT / "docs/downloads"
        lines = (d / "SHA256SUMS").read_text().splitlines()
        self.assertEqual(len(lines), 3 * len(PROFILES) + 53)
        for line in lines:
            sha, f = line.split("  ", 1)
            self.assertEqual(sha, hashlib.sha256((d / f).read_bytes()).hexdigest())
