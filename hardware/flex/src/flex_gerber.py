"""Positive material stiffener Gerber with reliefs. Cross-check the actual plotted Gerbers."""

import json, math
from collections import Counter
import flex_layout as f
from flex_kicad import stiff_holes
from gerbonara import GerberFile
from shapely import Polygon, LineString
from shapely.ops import polygonize
from export import require

FR4 = "fr4t_1.2.gbr"


def stiff_file(m):
    return "fr4t_1.48.gbr" if m.get("socket") else FR4


def make_stiffener(folder, m, b):
    # Same XY and tool datum as KiCad. Dark = 1.2 mm top stiffener, clear = relief.
    holes = list(stiff_holes(b))
    codes = {d: i + 11 for i, d in enumerate(sorted({q[2] for q in holes}))}
    out = [
        "G04 Reach3 top support 1.48 mm with bond. Drill 15 registered holes.*"
        if m.get("reach")
        else "G04 Grove42 Snap FR4 plus bond 1.48 mm. Dark material clear openings.*"
        if m.get("socket")
        else "G04 Grove42 Flex top FR4 1.2 mm only. Dark material clear openings.*",
        "%FSLAX46Y46*%",
        "%MOMM*%",
        "%LPD*%",
        "%ADD10C,0.080000*%",
    ]
    out += [f"%ADD{i}C,{d:.6f}*%" for d, i in codes.items()]

    def pt(x, y):
        return f"X{round(x * 1000000)}Y{round(-y * 1000000)}"

    out += ["G01*", "D10*"]
    for name, zone in (m["islands"] if m.get("reach") else f.islands(m)).items():
        assert not zone.interiors
        coords = list(zone.exterior.coords)
        out += [f"G04 {name}*", "G36*", pt(*coords[0]) + "D02*"]
        out += [pt(*q) + "D01*" for q in coords[1:]]
        out.append("G37*")
    out.append("%LPC*%")
    for d, i in codes.items():
        out.append(f"D{i}*")
        out.extend(pt(x, y) + "D03*" for x, y, z in holes if z == d)
    out += ["%LPD*%", "M02*"]
    (folder / stiff_file(m)).write_text("\n".join(out) + "\n")


def verify(folder, tag, m, b):
    def ger(s):
        return GerberFile.open(
            folder / (stiff_file(m) if s == "FR4" else tag + "-" + s + ".gbr")
        ).objects

    d = json.loads((folder / (tag + "-job.gbrjob")).read_text())
    mat = d["MaterialStackup"]
    require(any(q.get("Material") == "Polyimide" for q in mat), "PI material lost")
    require(abs(d["GeneralSpecs"]["BoardThickness"] - 0.12) < 1e-6, "flex thickness")
    report = {"substrate": "PI", "board_mm": 0.12}
    edges = ger("Edge_Cuts")
    boundary = list(polygonize([LineString([(v.x1, -v.y1), (v.x2, -v.y2)]) for v in edges]))
    require(len(boundary) == 1 and boundary[0].is_valid, "open board profile")
    error = (m["outline"] if m.get("reach") else f.outline(m)).hausdorff_distance(boundary[0])
    require(error < 0.00002, ("outline shift", error))
    report["max_edge_delta_mm"] = round(error, 7)
    patches = ger("FR4")
    ordered = [Polygon([(x, -y) for x, y in obj.outline]) for obj in patches if obj.polarity_dark]
    require(
        len(ordered) == (3 if m.get("reach") else 22) and all(p.is_valid for p in ordered),
        "stiffener areas",
    )
    for p, q in zip(ordered, (m["islands"] if m.get("reach") else f.islands(m)).values()):
        require(p.hausdorff_distance(q) < 0.000002, "stiffener contour")
    relief = Counter(
        (round(obj.x, 4), round(-obj.y, 4), obj.aperture.diameter)
        for obj in patches
        if not obj.polarity_dark
    )
    require(relief == Counter(stiff_holes(b)), "FR4 clearance hole mismatch")
    report.update(stiffener_profiles=len(ordered), stiffener_clearances=sum(relief.values()))
    pads = {(p["ref"], a["pin"]): a for p in b["parts"] for a in p["pads"] if a["pin"]}
    paste = ger("B_Paste")
    need = [a for a in pads.values() if "w" in a]
    require(
        len(paste) == len(need) == (19 if m.get("reach") else 84 if m.get("socket") else 42),
        "B paste pads",
    )
    for p in paste:
        found = [a for a in need if math.dist((p.x, -p.y), (a["x"], a["y"])) < 0.00009]
        require(len(found) == 1, "back placement")
    return compare_layers(folder, tag, m, b, report, pads, paste, ger, "B")


def compare_layers(folder, tag, m, b, report, pads, paste, ger, component_side):
    for layer in "FB":
        name = layer + "_Cu"

        def seg(n, a, b, w):
            return (
                n,
                tuple(sorted((tuple(round(c, 4) for c in a), tuple(round(c, 4) for c in b)))),
                round(w, 4),
            )

        expected = Counter(
            seg(t["net"], q, r, t["width"])
            for t in b["traces"]
            if t["layer"] == layer
            for q, r in zip(t["points"], t["points"][1:])
            if q != r
        )
        got = Counter()
        seen = set()
        vias = Counter()
        for obj in ger(name):
            nt = obj.attrs.get(".N", ("",))[0].lstrip("/")
            if type(obj).__name__ == "Line":
                got[seg(nt, (obj.x1, -obj.y1), (obj.x2, -obj.y2), obj.aperture.diameter)] += 1
            elif ".P" in obj.attrs:
                id = obj.attrs[".P"]
                pad = pads[id]
                require(math.dist((obj.x, -obj.y), (pad["x"], pad["y"])) < 0.00009, (id, "XY"))
                require(
                    nt == pad["net"] or (not pad["net"] and nt.startswith("unconnected-")),
                    (id, nt, pad["net"]),
                )
                seen.add(id)
            else:
                vias[nt, round(obj.x, 4), round(-obj.y, 4), obj.aperture.diameter] += 1
        require(
            got == expected,
            (
                layer,
                "plotted routing",
                list((expected - got).items())[:2],
                list((got - expected).items())[:2],
            ),
        )
        require(
            seen == {p for p, a in pads.items() if layer == component_side or "w" not in a},
            ("pin set", layer, len(seen)),
        )
        require(
            vias == Counter((a["net"], a["x"], a["y"], a["od"]) for a in b["vias"]),
            ("plotted vias", layer),
        )
        windows = ger(layer + "_Mask")
        require(
            len(windows)
            == sum(1 for p in b["parts"] for a in p["pads"] if layer == component_side or "w" not in a),
            "coverlay windows",
        )
        report[name] = dict(
            segments=sum(got.values()),
            component_lands=len(seen),
            vias=sum(vias.values()),
            coverlay_windows=len(windows),
        )
    report["paste_apertures"] = len(paste)
    if m.get("socket"):
        report["stiffener_gerber"] = stiff_file(m)
        report["nominal_finished_pad_stack_mm"] = round(m["stiff"] + f.THICK, 3)
    return report
