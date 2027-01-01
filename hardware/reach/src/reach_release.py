"""Build a fixed part set. Position and curvature are never inputs to the electrical generator."""

import math, json, csv, sys, os, tempfile, zipfile
from pathlib import Path
import reach_board as r
from flex_kicad import emit, inspect, cli, stiff_holes
from flex_release import save, csvfile
from flex_gerber import verify, make_stiffener, compare_layers
from copper import validate
from gerbonara import GerberFile
from export import require, netlist, drills
from shapely import Point, LineString
from shapely.ops import polygonize
from pypdf import PdfReader, PdfWriter


from reach_board import hw


def validate_physical(tag, m, b, out):
    strip = tag == r.STRIP
    data = validate(m, b, outline=m["outline"], pad_rule=0.39)
    lookup = {p["ref"]: p for p in b["parts"]}

    def nets(ref):
        return [p["net"] for p in lookup[ref]["pads"] if p["pin"]]

    for j in range(1 if strip else 7):
        name = f"J{j + 1}"
        require(nets(name) == ["C" if strip else f"C{j}", "", "R2", "R1", "R0", "", ""], "harness")
        pads = lookup[name]["pads"]
        for i, q in enumerate(pads[:5]):
            assert abs(q["x"] - pads[0]["x"] - i * (-1 if strip else 1)) < 1e-5
            assert q["y"] == pads[0]["y"]
    if strip:
        for i in range(3):
            require(
                nets(f"SW{i + 1}") == ["C", f"K{i + 1}"]
                and nets(f"D{i + 1}") == [f"K{i + 1}", f"R{i}"],
                "diode",
            )
        for j, z in enumerate(m["bridges"]):
            require(min(a.distance(z) for a in m["islands"].values()) > 0.79, "stiffener stop")
            walks = []
            for tr in b["traces"]:
                ln = LineString(tr["points"])
                if ln.intersects(z):
                    walks.append((tr["net"], tr["layer"]))
                    assert len(tr["points"]) == 2 and abs(ln.intersection(z).length - r.LINK) < 1e-6
            assert set(walks) == {("C", "F"), ("R" + str(2 * j), "B")}
            for a in b["vias"] + [q for part in b["parts"] for q in part["pads"]]:
                pt = Point(a["x"], a["y"])
                assert z.distance(pt) > 0.8
        csvfile(out / "FR4-relief.csv", [["x_mm", "y_mm", "through_diameter_mm"], *stiff_holes(b)])
        csvfile(
            out / "bends.csv",
            [
                ["from_Y_mm", "to_Y_mm", "length_mm", "angle_min_deg", "angle_max_deg"],
                *[[round(z.bounds[1], 4), round(z.bounds[3], 4), r.LINK, 6, 18] for z in m["bridges"]],
            ],
        )
        csvfile(
            out / "sockets.csv",
            [
                ["switch", "centre_x", "centre_y", "pick_x", "pick_y", "cathode_x", "cathode_y"],
                *[
                    [
                        f"SW{j + 1}",
                        r.FOIL_X,
                        round(r.key_y(j), 4),
                        *lookup[f"SW{j + 1}"]["center"],
                        lookup[f"D{j + 1}"]["pads"][1]["x"],
                        lookup[f"D{j + 1}"]["pads"][1]["y"],
                    ]
                    for j in range(3)
                ],
            ],
        )
    else:
        h = tag[-1]
        pins = hw(h)
        used = {a["label"]: a["net"] for a in lookup["U1"]["pads"] if a["net"]}
        assert used == {
            **{n: f"C{i}" for i, n in enumerate(pins["column_pins"])},
            **{n: f"R{i}" for i, n in enumerate(pins["row_pins"])},
        }
        ids = pins["scan_map"]
        csvfile(
            out / "scan.csv",
            [
                ["harness", "module_switch", "column", "row", "key_number", "column_pin", "row_pin"],
                *[
                    [
                        f"J{j + 1}",
                        f"SW{i + 1}",
                        j,
                        i,
                        ids[7 * i + j] + 1,
                        pins["column_pins"][j],
                        pins["row_pins"][i],
                    ]
                    for j in range(7)
                    for i in range(3)
                ],
            ],
        )
    return data


def rigid_art(folder, tag, m, b):
    def ger(s):
        return GerberFile.open(folder / (tag + "-" + s + ".gbr")).objects

    outlines = list(polygonize([LineString([(o.x1, -o.y1), (o.x2, -o.y2)]) for o in ger("Edge_Cuts")]))
    require(
        len(outlines) == 1 and outlines[0].hausdorff_distance(m["outline"]) < 0.00002, "cut contour"
    )
    j = json.loads((folder / (tag + "-job.gbrjob")).read_text())
    assert j["GeneralSpecs"]["BoardThickness"] == 1.6
    pads = {(p["ref"], a["pin"]): a for p in b["parts"] for a in p["pads"] if a["pin"]}
    paste = ger("F_Paste")
    assert len(paste) == 49
    for p in paste:
        assert (
            len(
                [
                    a
                    for a in pads.values()
                    if "w" in a and math.dist([p.x, -p.y], [a["x"], a["y"]]) < 0.00009
                ]
            )
            == 1
        )
    return compare_layers(folder, tag, m, b, dict(board_mm=1.6), pads, paste, ger, "F")


def run(tag, root):
    folder = root / "projects" / tag
    folder.mkdir(exist_ok=True, parents=True)
    m = r.model(tag)
    b = r.board(tag)
    thin = tag == r.STRIP
    info = dict(
        name=tag,
        physical_sample=False,
        KiCad=cli("version"),
        copper=validate_physical(tag, m, b, folder),
    )
    emit(m, b, folder, tag)
    for key, detail in inspect(folder, tag):
        problems = (
            [v for sh in detail["sheets"] for v in sh["violations"]]
            if key == "erc"
            else [a for k in ["violations", "unconnected_items", "schematic_parity"] for a in detail[k]]
        )
        require(not problems, (key, problems[:2]))
        info[key] = 0
    pcb = folder / (tag + ".kicad_pcb")
    sch = folder / (tag + ".kicad_sch")
    with tempfile.TemporaryDirectory() as td:
        temp = Path(td)
        plots = temp / "out"
        plots.mkdir()
        cli("sch", "export", "netlist", "--format", "kicadxml", "-o", temp / "electrical.xml", sch)
        info["nets"] = netlist(b, temp / "electrical.xml")
        layers = "F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts," + (
            "B.Paste" if thin else "F.Paste"
        )
        cli("pcb", "export", "gerbers", "--no-protel-ext", "-l", layers, "-o", str(plots) + os.sep, pcb)
        cli("pcb", "export", "drill", "--excellon-separate-th", "-o", str(plots) + os.sep, pcb)
        info["drills"] = drills(b, plots, tag)
        if thin:
            make_stiffener(plots, m, b)
        info["artwork"] = (verify if thin else rigid_art)(plots, tag, m, b)
        with zipfile.ZipFile(folder / (tag + "-fab.zip"), "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(plots.iterdir()):
                z.write(f, f.name)
        cli(
            "sch",
            "export",
            "pdf",
            "--exclude-pdf-property-popups",
            "--exclude-pdf-hierarchical-links",
            "--exclude-pdf-metadata",
            "-o",
            temp / "sch.pdf",
            sch,
        )
        pdf = PdfWriter()
        for page in PdfReader(temp / "sch.pdf").pages:
            pdf.add_page(page, excluded_keys=("/AA", "/Annots"))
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
    devices = {q["ref"]: q for q in b["parts"] if q.get("smd")}
    with (folder / "placements.csv").open() as f:
        rows = list(csv.DictReader(f))
    require(
        {q["Ref"] for q in rows} == set(devices) and len(devices) == len(rows) == 7,
        "placement identity",
    )
    for row in rows:
        x, y = devices[row["Ref"]]["center"]
        require(
            row["Side"] == ("bottom" if thin else "top")
            and abs(float(row["PosX"]) - x) < 0.0001
            and abs(float(row["PosY"]) + y) < 0.0001,
            "placement",
        )
    kit = [["Refs", "Quantity", "Part", "Installation"]]
    kit += (
        [
            ["SW1 SW2 SW3", 3, oldpn(), "Bottom. MX hot-swap"],
            [
                "D1 D2 D3",
                3,
                "Diodes Inc 1N4148W-7-F SOD123",
                "Bottom. Anode pin 1 and band toward pin 2",
            ],
            ["J1", 1, r.JST, "Bottom. Check pin 1 and both mounting tabs"],
        ]
        if thin
        else [
            ["U1", 1, "Adafruit KB2040 5302", "Top. USB to rear. Fit both 13-position risers"],
            ["J1-J7", 7, r.JST, "Top. Matrix signals only. Check pin 1"],
        ]
    )
    csvfile(folder / "BOM.csv", kit)
    save(folder / "checks" / "summary.json", info)
    print(tag, info["nets"], info["drills"], info["artwork"]["paste_apertures"], "open=0", flush=True)


def oldpn():
    return r.old.PN


if __name__ == "__main__":
    for n in sys.argv[1:] or r.BOARDS:
        run(n, r.HERE)
