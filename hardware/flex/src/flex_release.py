"""Emit and check one complete FPC job per hand. No upload or order is performed."""

import csv, sys, json, tempfile, zipfile, os
from pathlib import Path
import flex_layout as f
from flex_board import circuit
from flex_kicad import emit, inspect, cli, stiff_holes
from flex_gerber import make_stiffener, verify
from export import netlist, drills, require
from pypdf import PdfReader, PdfWriter

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / "checks"))
from pattern import net_checks, survey, verify_copper


def clean(obj):
    if isinstance(obj, (tuple, list)):
        return [clean(s) for s in obj]
    if isinstance(obj, dict):
        return {n: clean(t) for n, t in obj.items()}
    if isinstance(obj, float):
        return round(obj, 8)
    return obj


def save(p, obj):
    p.write_text(json.dumps(clean(obj), indent=2, ensure_ascii=False) + "\n")


def csvfile(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerows(rows)


def release(hand, base, fit, *, profile=None):
    hot = profile is not None
    tag = (profile.NAME if hot else "Grove42Flex") + hand
    m = profile.design(hand, fit) if hot else f.design(hand, fit)
    b = profile.circuit(m) if hot else circuit(m)
    folder = base / tag
    summary = dict(
        name=tag,
        physical_sample=False,
        KiCad=cli("version"),
        scan=net_checks(m, b),
        copper=verify_copper(m, b),
        bend_check=survey(m, b),
    )
    if hot:
        summary["socket"] = profile.check_lands(m, b)
    emit(m, b, folder, tag)
    for fn, d in inspect(folder, tag):
        findings = (
            [x for sheet in d["sheets"] for x in sheet["violations"]]
            if fn == "erc"
            else [x for key in ("violations", "unconnected_items", "schematic_parity") for x in d[key]]
        )
        require(not findings, (fn, findings[:3]))
        summary[fn] = "PASS"
    sch = folder / (tag + ".kicad_sch")
    pcb = folder / (tag + ".kicad_pcb")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        plots = tmp / "plots"
        plots.mkdir()
        xml = tmp / "schematic.xml"
        cli("sch", "export", "netlist", "--format", "kicadxml", "-o", xml, sch)
        summary["netlist_checked"] = netlist(b, xml)
        cli(
            "pcb",
            "export",
            "gerbers",
            "--no-protel-ext",
            "-l",
            "F.Cu,B.Cu,F.Mask,B.Mask,B.Paste,B.Silkscreen,Edge.Cuts",
            "-o",
            str(plots) + os.sep,
            pcb,
        )
        cli("pcb", "export", "drill", "--excellon-separate-th", "-o", str(plots) + os.sep, pcb)
        summary["drill_hits"] = drills(b, plots, tag)
        make_stiffener(plots, m, b)
        summary["plotted"] = verify(plots, tag, m, b)
        require(len(list(plots.glob("*.gbr"))) == 8, "plot count")
        with zipfile.ZipFile(folder / (tag + "-fab.zip"), "w", zipfile.ZIP_DEFLATED) as z:
            for path in sorted(plots.iterdir()):
                z.write(path, path.name)
        cli(
            "sch",
            "export",
            "pdf",
            "--exclude-pdf-property-popups",
            "--exclude-pdf-hierarchical-links",
            "--exclude-pdf-metadata",
            "-o",
            tmp / "sheet.pdf",
            sch,
        )
        pdf = PdfWriter()
        for page in PdfReader(tmp / "sheet.pdf").pages:
            pdf.add_page(page, excluded_keys=("/Annots", "/AA"))
        pdf.write(folder / (tag + "-schematic.pdf"))
    cli(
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
    with (folder / "placements.csv").open() as file:
        placements = list(csv.DictReader(file))
    devices = {p["ref"]: p for p in b["parts"] if p.get("smd")}
    diode = {n: p for n, p in devices.items() if p["kind"] == "D35"}
    if hot:
        profile.placement_notes(folder, m, b, placements)
    require(
        len(placements) == len(devices) == (42 if hot else 21)
        and len(diode) == 21
        and set(t["Ref"] for t in placements) == set(devices),
        "placement count",
    )
    for v in placements:
        p = devices[v["Ref"]]
        require(
            v["Side"] == "bottom"
            and abs(float(v["PosX"]) - p["center"][0]) < 0.0001
            and abs(float(v["PosY"]) + p["center"][1]) < 0.0001,
            ("placement", v),
        )
    # A cathode marker table independent of feeder-specific rotation conventions.
    csvfile(
        folder / "cathodes.csv",
        [["ref", "assembly", "A_pad", "K_pad", "K_x_top_view", "K_y_top_view", "row"]]
        + [
            [p["ref"], "B", 1, 2, p["pads"][1]["x"], p["pads"][1]["y"], p["pads"][1]["net"]]
            for p in diode.values()
        ],
    )
    csvfile(folder / "FR4-relief.csv", [["x_mm", "y_mm", "relief_diameter_mm"]] + list(stiff_holes(b)))
    csvfile(
        folder / "BOM.csv",
        [
            ["Refs", "Quantity", "Part", "Installation"],
            [
                " ".join("SW" + str(k["sw"]) for k in m["keys"]),
                21,
                profile.PN if hot else "MX 1u plate clip",
                "BOTTOM socket. Check shell and sleeve orientation against socket-map.csv before placement"
                if hot
                else "F side. Solder two pins from the back after forming",
            ],
            [
                " ".join(diode),
                21,
                "1N4148W-7-F SOD123",
                "Bottom. Band to K on pad 2. Verify with cathodes.csv",
            ],
            *([] if hot else [["J1", 1, "Straight 1x10 2.54 mm", "Top. Square pad = pin 1"]]),
            *(
                [["U1", 1, "Adafruit KB2040 #5302", "Top. 2x 1x13 headers. USB to rear"]]
                if hot or hand == "R"
                else [["J1-J1", 1, "10-conductor female ribbon", "1:1 passive link"]]
            ),
            [
                "H1-H4",
                4,
                "M2x10 + 0.40 insulating washer" if hot else "M2x10 through sets",
                "Head under IO island. Engage blind tapped cover"
                if hot
                else "Hold reinforced IO tab to upper plate",
            ],
        ],
    )
    csvfile(
        folder / "fold-map.csv",
        [
            [
                "toward",
                "from",
                "angle_deg",
                "bend_radius_mm",
                "arc_length_mm",
                "flat_pitch_mm",
                "line1_start_x",
                "line1_start_y",
                "line1_end_x",
                "line1_end_y",
                "line2_start_x",
                "line2_start_y",
                "line2_end_x",
                "line2_end_y",
            ]
        ]
        + [
            [
                g["id"],
                g["anchor"],
                round(g["deg"], 5),
                f.RB,
                round(g["arc"], 6),
                round(g["blank"], 6),
                *[
                    round(v, 5)
                    for t in [g["t"], g["t"] + g["arc"]]
                    for w in [-f.HALF_NECK, f.HALF_NECK]
                    for v in f.point(g["root"], g["d"], t, w)
                ],
            ]
            for g in f.segments(m)
        ],
    )
    save(folder / "formed-poses.json", m)
    save(folder / "checks/summary.json", summary)
    for p in folder.glob("*.csv"):
        p.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
    print(
        tag,
        summary["netlist_checked"],
        "nets",
        summary["drill_hits"],
        "drills, 14 bridges. Electrical and plot checks passed.",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    for side in "LR":
        release(side, BASE / "projects", f.factory())
