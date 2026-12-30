"""Offline acceptance checks on the saved PCB exports, plus negative tests for wrong wiring."""

from pathlib import Path
import collections, json, sys, unittest, zipfile

ROOT = Path(__file__).resolve().parents[1]
EC = ROOT / "hardware/electrical"
sys.path[:0] = [str(EC), str(ROOT / "tools")]
from variants import BOARDS, profile
from board import generate
from extra_checks import verify_variant
from profiles import hardware


class Boards(unittest.TestCase):
    def test_all_boards(self):
        for tag in BOARDS:
            p = EC / "projects" / tag
            with self.subTest(name=tag):
                b = generate(tag, route=False)
                cfg = b["config"]
                self.assertEqual(cfg, json.loads((p / "profile.json").read_text()))
                self.assertGreater((p / (tag + ".kicad_pcb")).stat().st_size, 5000)
                self.assertGreater((p / (tag + ".kicad_sch")).stat().st_size, 3000)
                for n in ["drc", "reread"]:
                    findings = json.loads((p / "checks" / (n + ".json")).read_text())
                    for key in ["violations", "unconnected_items", "schematic_parity"]:
                        self.assertEqual(findings[key], [])
                findings = json.loads((p / "checks/erc.json").read_text())
                self.assertTrue(findings["sheets"])
                for entry in findings["sheets"]:
                    self.assertEqual(entry["violations"], [])
                with zipfile.ZipFile(p / (tag + "-fab.zip")) as z:
                    self.assertIsNone(z.testzip())
                    self.assertEqual(
                        sum(n.endswith("_Cu.gbr") for n in z.namelist()),
                        4 if cfg["analog"] or b.get("signal_inner") else 2,
                    )
                    self.assertEqual(sum(n.endswith(".drl") for n in z.namelist()), 2)
                    self.assertTrue(any(n.endswith("Edge_Cuts.gbr") for n in z.namelist()))
                if cfg["family"] in ("Touch", "Socket", "Split"):
                    verify_variant(b)

    def test_split_matches_full(self):
        left, right = generate("Duo48L"), generate("Duo48R")
        ref = generate("Cedar48")

        def pads(b):
            return {
                (p["ref"], a["pin"]): a["net"]
                for p in b["parts"]
                for a in p["pads"]
                if a["net"] and p["ref"] != "J1"
            }

        self.assertEqual(pads(left) | pads(right), pads(ref))
        self.assertFalse(set(pads(left)) & set(pads(right)))

        def pinout(b):
            return [(a["pin"], a["net"]) for p in b["parts"] if p["ref"] == "J1" for a in p["pads"]]

        self.assertEqual(pinout(left), pinout(right))
        self.assertEqual(len(pinout(right)), 10)

    def test_variant_checks_reject_crosswire(self):
        for tag in ["Duo48R", "Swap48", "Touch12"]:
            b = generate(tag)
            part = next(p for p in b["parts"] if p["kind"] in ("Link", "Socket", "Electrode"))
            part["pads"][0]["net"] = "X"
            with self.assertRaises((ValueError, KeyError)):
                verify_variant(b)

    def test_mechanical_keys(self):
        report = json.loads((ROOT / "hardware/mechanical/checks/results.json").read_text())
        for name in BOARDS:
            c = profile(name)
            tag = (
                name
                if name.startswith(("Duo", "Classic", "Flux61", "Grove42"))
                else "Cedar" + str(c["rows"] * c["columns"])
            )
            shape = report["parts"][tag.lower() + "_tray"]
            self.assertTrue(shape["watertight"])
            if c["family"] == "Ergo":
                self.assertEqual(shape["size"], [168.8, 178.1869, 16.8])
            else:
                self.assertEqual(
                    shape["size"][:2], [round(c["width_mm"] + 6, 4), round(c["height_mm"] + 6, 4)]
                )
            if c["family"] not in ("Touch", "Classic"):
                if c["family"] == "Choc":
                    tag = "Breeze48"
                self.assertEqual(
                    report["dxfs"][tag]["apertures"],
                    c.get("key_count", c["rows"] * c["columns"]),
                )
                self.assertEqual(report["dxfs"][tag]["screw_holes"], len(c["mounts"]))
                self.assertEqual(report["parts"][tag.lower() + "_plate"]["size"][2], c["plate_mm"])

    def test_staggered_keys(self):
        from classic import verify_classic

        for tag in ("Classic61", "Classic87", "Classic104"):
            b = generate(tag, route=False)
            summary = verify_classic(b, routed=False)
            checks = EC / "projects" / tag / "checks" / "summary.json"
            self.assertEqual(summary, json.loads(checks.read_text())["geometry"])
            for p in b["parts"]:
                if p["ref"] == "D1":
                    p["pads"][0]["net"] = "R1"
            with self.assertRaises(ValueError):
                verify_classic(b, routed=False)
            b = generate(tag, route=False)
            sw = next(x for x in b["parts"] if x.get("fp") == "MX625")
            sw["pads"][-1]["x"] += 0.4
            with self.assertRaises(ValueError):
                verify_classic(b, routed=False)

    def test_reference_is_current(self):
        self.assertEqual(
            json.loads((EC / "design.json").read_text()), json.loads(json.dumps(generate("Cedar48")))
        )

    def test_flux61_crosswire(self):
        from staggered_hall import verify_flux61

        b = generate("Flux61")
        a = verify_flux61(b)
        self.assertEqual(
            a, json.loads((EC / "projects/Flux61/checks/summary.json").read_text())["geometry"]
        )
        next(p for p in b["parts"] if p["ref"] == "U3")["pads"][2]["net"] = "E0"
        with self.assertRaises(ValueError):
            verify_flux61(b)

    def test_hall_power_and_topology(self):
        for tag in ["Flux12", "Flux48", "Flux61"]:
            b = generate(tag)
            n = len(hardware(tag)["column_pins"])
            self.assertEqual(b["planes"], {"In1.Cu": "GND", "In2.Cu": "VCC"})
            kinds = collections.Counter(p["kind"] for p in b["parts"])
            self.assertEqual(kinds["Hall"], kinds["Cap"])
            self.assertEqual(kinds["Hall"], kinds["Magnetic"])
            self.assertEqual(kinds["Pull"], n)
            self.assertEqual(kinds["Bulk"], 1)
            for p in b["parts"]:
                if p["kind"] != "Hall":
                    continue
                self.assertTrue(p["back"])
                self.assertEqual([pad["label"] for pad in p["pads"]], ["VCC", "GND", "EN", "OUT", "EP"])
                self.assertEqual([v["net"] for v in p["pads"]][:2], ["VCC", "GND"])
                self.assertEqual(p["pads"][4]["net"], "")


if __name__ == "__main__":
    unittest.main()
