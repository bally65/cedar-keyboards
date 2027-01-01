"""Rebuild editable KiCad projects and make release artifacts for selected layouts.
Usage: KICAD_CLI=kicad-cli python export.py [Cedar48 Flux12 ...]
KiCad 10 is the validated CLI release. Run on a copy to preserve any manual changes.
"""

from pathlib import Path
import collections, csv, json, os, subprocess, sys, tempfile, zipfile, xml.etree.ElementTree as ET, re
from board import generate
from variants import BOARDS, HERE
from kicad import make_board
from schematic import schematic
from verify import check

CLI = os.environ.get("KICAD_CLI", "kicad-cli")


def require(x, detail):
    if not x:
        raise RuntimeError(str(detail))


def k(*a):
    p = subprocess.run([CLI, *map(str, a)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    require(p.returncode == 0, (a, p.stdout[-420:], p.stderr[-300:]))
    return p.stdout.strip()


def netlist(b, xml):
    got = collections.defaultdict(set)
    for n in ET.parse(xml).findall("nets/net"):
        if n.get("name").startswith("unconnected-("):
            continue
        got[n.get("name").lstrip("/")].update((v.get("ref"), v.get("pin")) for v in n)
    expected = collections.defaultdict(set)
    for part in b["parts"]:
        for pad in part["pads"]:
            if pad["net"]:
                expected[pad["net"]].add((part["ref"], pad["pin"]))
    require(expected == got, "schematic pin or label mismatch")
    return len(got)


def drills(b, folder, name):
    expected = {"PTH": [], "NPTH": []}
    for item in b["parts"]:
        for p in item["pads"]:
            if "drill" in p:
                expected["PTH" if p["pin"] else "NPTH"].append((p["x"], p["y"], p["drill"]))
    expected["PTH"] += [(v["x"], v["y"], v["drill"]) for v in b["vias"]]
    for what, pts in expected.items():
        tools = {}
        got = []
        for s in (folder / f"{name}-{what}.drl").read_text().splitlines():
            m = re.fullmatch(r"(T\d+)C([.0-9]+)", s)
            if m:
                tools[m[1]] = float(m[2])
            if s in tools:
                dia = tools[s]
            m = re.fullmatch(r"X([-0-9.]+)Y([-0-9.]+)", s)
            if m:
                got.append((float(m[1]), -float(m[2]), dia))
        # Metric Excellon stores three decimal places. Quarter-unit switch
        # centres can land between them. Match every hit exactly once.
        if b["config"].get("keys") or b["config"].get("ergokeys"):
            hits = list(got)
            for x, y, d in pts:
                idx = next(
                    (
                        i
                        for i, (a, v, dia) in enumerate(hits)
                        if dia == d and abs(a - x) <= 0.000501 and abs(v - y) <= 0.000501
                    ),
                    None,
                )
                require(idx is not None, (what, name, x, y, d, "missing drill"))
                hits.pop(idx)
            require(not hits, (what, name, "extra drills"))
            continue
        require(
            collections.Counter(got) == collections.Counter(pts),
            (
                what,
                name,
                len(got),
                len(pts),
                list((collections.Counter(pts) - collections.Counter(got)).items())[:4],
            ),
        )
    return {k: len(v) for k, v in expected.items()}


def analog(b):
    c = b["config"]
    u = {p["label"]: p["net"] for p in b["parts"][0]["pads"]}
    nx, ny = c["columns"], c["rows"]
    for i, n in enumerate(
        ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9", "MOSI", "D10"][:nx]
    ):
        require(u[n] == f"E{i}", n)
    for i, n in enumerate(["A3", "A2", "A1", "A0"][:ny]):
        require(u[n] == f"Y{i}", n)
    require(u["3V3"] == "VCC" and u["RAW"] == u["D-"] == u["D+"] == "", "power or USB breakout")
    require(all(u[g] == "GND" for g in ["GND1", "GND2", "GND3"]), "return")
    sensors = [p for p in b["parts"] if p["kind"] == "Hall"]
    require(len(sensors) == nx * ny, "sensor count")
    for i, s in enumerate(sensors):
        row, col = divmod(i, nx)
        require(
            s["back"] and [p["net"] for p in s["pads"]] == ["VCC", "GND", f"E{col}", f"Y{row}", ""],
            "X2SON connectivity",
        )
        require(
            s["pads"][0]["x"] > s["center"][0] and s["pads"][0]["y"] < s["center"][1], "back-side pin 1"
        )
        sw = next(x for x in b["parts"] if x["ref"] == f"SW{i + 1}")
        require(tuple(sw["center"]) == tuple(s["center"]), "sensor location")
    return dict(matrix="PASS", sensor_count=len(sensors), physical_measurements=False)


def bom(b, folder):
    conf = b["config"]
    by_kind = collections.defaultdict(list)
    for p in b["parts"]:
        by_kind[p["kind"]].append(p["ref"])
    items = {
        "Socket": "Kailh CPG151101S11 socket on back + compatible MX switch",
        "SenseR": "1 MOhm 0603 1%, pulldown",
        "Electrode": "Insulated electrode, etched top copper only",
        "Link": "2.54 mm 1x10 vertical header for 1:1 ribbon harness",
        "Pico": "Raspberry Pi Pico (original RP2040), Micro-USB toward back",
        "Module": "Adafruit KB2040 5302, populated board, USB toward back",
        "MX": "5-pin PCB-mount MX, soldered, 1u",
        "Choc": "Kailh Choc V1 PG1350, soldered, 1u",
        "D35": "1N4148 DO-35, 7.62 mm axial pitch, fit on reverse",
        "Magnetic": "Gateron Magnetic Jade Pro KS-20T family, N down, 1.2 mm PCB",
        "Hall": "TMAG5253BA4IQDMRR, DMR0004A, back, solder isolated EP",
        "Cap": "100 nF 0603 X7R 10 V, reverse",
        "Pull": "10 kOhm 0603 1%, EN to GND, reverse",
        "Bulk": "4.7 uF 0805 X7R 10 V, reverse",
        "Mount": "M3 through-bolt and nut, see mechanical guide",
    }
    if conf["family"] == "Classic":
        items["MX"] = "5-pin PCB-mount MX, soldered, plate-free"
    with (folder / "BOM.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["Designators", "Qty", "Part"])
        for kind, refs in by_kind.items():
            writer.writerow([" ".join(refs), len(refs), items[kind]])
        if conf.get("half") == "L":
            writer.writerow(
                ["Harness", 1, "1:1 10-way short female cable, J1.1 to J1.1, passive signals only"]
            )
        rows = [
            ["Headers", 2, "1x13 male 2.54 mm for KB2040"],
            [
                "Caps",
                conf.get("key_count", conf["columns"] * conf["rows"]),
                "Choc V1 1u" if conf["family"] == "Choc" else "MX-stem 1u",
            ],
            ["Plate", 1, "Nonmagnetic, " + str(conf["plate_mm"]) + " mm"],
            ["Tray", 1, "Printed, insulated"],
            ["Spacers", len(conf["mounts"]), "Nylon M3 x " + str(conf["plate_gap_mm"]) + " mm"],
            ["Feet", 4, "Rubber, height to clear nuts and screw ends"],
        ]
        if conf.get("half") == "L":
            rows = [r for r in rows if r[0] != "Headers"]
        if conf["family"] == "Ergo":
            rows.extend(
                [
                    ["Washers", 6, "M3 insulating washers, screw head <= 6.5 mm OD"],
                    ["Cradle", 1, "Optional left/right-specific open cradle. Choose 5 or 10 degrees."],
                ]
            )
            rows[-3][2] = "Flat-only rubber feet > hardware protrusion. Remove before fitting cradle."
        if conf["family"] == "Touch":
            rows = [r for r in rows if r[0] not in ("Caps", "Spacers", "Plate")]
        if conf.get("keys"):
            n = conf["key_count"]
            rows = [
                r
                for r in rows
                if r[0]
                in (("Tray", "Feet", "Plate", "Spacers") if conf["analog"] else ("Tray", "Feet"))
            ]
            if conf["analog"]:
                rows.append(
                    [
                        "Stab fit",
                        5,
                        "Use 1.2 mm compatible PCB stabilizer hardware or matching manufacturer shims",
                    ]
                )
            rows.extend(
                [
                    ["Headers", 2, "1x20 male 2.54 mm for original RP2040 Pico"],
                    ["Caps", 1, f"ANSI US {n}-key set, 6.25u spacebar and seven 1.25u modifiers"],
                    ["Stab625", 1, "6.25u Cherry-style PCB-mount stabilizer (100 mm)"],
                    ["Stab2", 7 if n == 104 else 4, "2u Cherry-style PCB-mount stabilizer (23.8 mm)"],
                    ["Washers", len(conf["mounts"]), "Insulating M3 washers under screw heads"],
                ]
            )
        writer.writerows(rows)


def build(tag, *, board=None, projects=None, validator=None, prepare=None):
    # A variant can supply its own routing, destination and independent checker.
    b = generate(tag) if board is None else board
    conf = b["config"]
    he = conf["analog"]
    four = he or b.get("signal_inner", False)
    folder = (HERE / "projects" if projects is None else projects) / tag
    folder.mkdir(exist_ok=True, parents=True)
    make_board(b, folder, tag)
    schematic(b, folder, tag)
    bom(b, folder)
    if prepare:
        prepare(b, folder, tag)
    pcb = folder / (tag + ".kicad_pcb")
    sch = folder / (tag + ".kicad_sch")
    checks = folder / "checks"
    checks.mkdir(exist_ok=True)
    if validator:
        a = validator(b)
    elif tag.startswith("Grove42"):
        from grove_checks import verify

        a = verify(b)
    elif tag == "Flux61":
        from staggered_hall import verify_flux61

        a = verify_flux61(b)
    elif conf["family"] == "Classic":
        from classic import verify_classic

        a = verify_classic(b)
    elif conf["family"] in ("Socket", "Split", "Touch"):
        from extra_checks import verify_variant

        a = verify_variant(b)
    else:
        a = analog(b) if he else check(b)
    summary = {
        "id": tag,
        "KiCad": k("version"),
        "geometry": a,
        "board_mm": [conf["width_mm"], conf["height_mm"], conf["pcb_mm"]],
        "layers": 4 if four else 2,
    }
    k("sch", "erc", "--format", "json", "-o", checks / "erc.json", sch)
    k(
        "pcb",
        "drc",
        "--refill-zones",
        "--save-board",
        "--all-track-errors",
        "--schematic-parity",
        "--format",
        "json",
        "-o",
        checks / "drc.json",
        pcb,
    )
    # Check once more from the saved, filled board without rebuilding its zones.
    k(
        "pcb",
        "drc",
        "--all-track-errors",
        "--schematic-parity",
        "--format",
        "json",
        "-o",
        checks / "reread.json",
        pcb,
    )
    er = json.loads((checks / "erc.json").read_text())
    require(not any(s["violations"] for s in er["sheets"]), tag + " ERC")
    for n in ["drc", "reread"]:
        dr = json.loads((checks / (n + ".json")).read_text())
        for key in ("unconnected_items", "schematic_parity", "violations"):
            require(not dr[key], (tag, key, dr[key][:2]))
    with tempfile.TemporaryDirectory() as tmp:
        output = Path(tmp)
        ger = output / "ger"
        ger.mkdir()
        k("sch", "export", "netlist", "--format", "kicadxml", "-o", output / "netlist.xml", sch)
        summary["netlist_checked"] = netlist(b, output / "netlist.xml")
        layers = (
            "F.Cu,"
            + ("In1.Cu,In2.Cu," if four else "")
            + "B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,"
            + ("B.Paste," if he or conf["family"] in ("Touch", "Socket") else "")
            + "Edge.Cuts"
        )
        k("pcb", "export", "gerbers", "--no-protel-ext", "-l", layers, "-o", str(ger) + os.sep, pcb)
        k("pcb", "export", "drill", "--excellon-separate-th", "-o", str(ger) + os.sep, pcb)
        summary["verified_drill_hits"] = drills(b, ger, tag)
        require(len(list(ger.glob("*.gbr"))) == len(layers.split(",")), tag + " layer count")
        if he:
            for n in ("In1", "In2"):
                require(
                    (ger / (tag + "-" + n + "_Cu.gbr")).stat().st_size > 7500, "power plane missing"
                )
        if he or conf["family"] in ("Touch", "Socket"):
            k(
                "pcb",
                "export",
                "pos",
                "--format",
                "csv",
                "--units",
                "mm",
                "--smd-only",
                "-o",
                folder / "placements.csv",
                pcb,
            )
            with (folder / "placements.csv").open() as pos:
                fit = {row["Ref"] for row in csv.DictReader(pos)}
            require(
                fit == {p["ref"] for p in b["parts"] if p.get("smd") and p["kind"] != "Electrode"},
                "position file contents",
            )
        with zipfile.ZipFile(folder / (tag + "-fab.zip"), "w", zipfile.ZIP_DEFLATED) as z:
            for fn in sorted(ger.iterdir()):
                z.write(fn, fn.name)
    # Ship static vector pages, without KiCad's generic popup and file-link scripts.
    from pypdf import PdfReader, PdfWriter

    with tempfile.TemporaryDirectory() as outdir:
        tmp_pdf = Path(outdir) / "drawing.pdf"
        k(
            "sch",
            "export",
            "pdf",
            "--exclude-pdf-property-popups",
            "--exclude-pdf-hierarchical-links",
            "--exclude-pdf-metadata",
            "-o",
            tmp_pdf,
            sch,
        )
        source = PdfReader(tmp_pdf)
        pdf = PdfWriter()
        for page in source.pages:
            pdf.add_page(page, excluded_keys=("/Annots", "/AA"))
        public_pdf = folder / (tag + "-schematic.pdf")
        pdf.write(public_pdf)
        require(
            b"/JavaScript" not in public_pdf.read_bytes() and len(PdfReader(public_pdf).pages) == 1,
            tag + " static schematic",
        )
    (folder / "profile.json").write_text(json.dumps(conf, indent=2) + "\n")
    for p in folder.glob("*.csv"):
        p.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
    summary.update(ERC=0, DRC=0, parity=0, unconnected=0, as_built=False)
    (checks / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(tag, summary["netlist_checked"], "nets;", summary["verified_drill_hits"], "OK", flush=True)


if __name__ == "__main__":
    for item in sys.argv[1:] or BOARDS:
        build(item)
