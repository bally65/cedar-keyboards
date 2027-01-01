"""Editable KiCad projects for the two-layer flex and separate FR4 reinforcement artwork.
Top is the switch and connector side. B.Cu receives SOD123 diodes. Pad 1 is A, pad 2 is K.
"""

import json
import flex_layout as f
from kicad import coords, q, uid, num, line, text, rect, lib_name
from schematic import schematic
from export import k as cli


def polygon(poly, layer, width=0.10):
    v = " ".join("(xy " + coords(p) + ")" for p in list(poly.exterior.coords)[:-1])
    return f'(gr_poly (pts {v}) (stroke (width {width}) (type default)) (fill none) (layer "{layer}"))'


def stiff_holes(b):
    for p in b["parts"]:
        for a in p["pads"]:
            if "drill" in a:
                # Oversize machined stiffener relief. Holes in the FPC remain at pin dimensions.
                # The hot-swap island NPTHs are finished through the bonded stack in registration.
                extra = (
                    0
                    if p.get("fp") in ("MX_CPG151101S11", "CPG151101S11")
                    else 0.50
                    if a["pin"]
                    else 0.40
                )
                yield (a["x"], a["y"], round(a["drill"] + extra, 3))


def emit(m, b, folder, tag):
    folder.mkdir(parents=True, exist_ok=True)
    schematic(b, folder, tag)
    hot = m.get("socket", False)
    reach = b["config"].get("family") == "Reach"
    rigid = reach and not hot
    series, revision = ("Snap", "G") if hot else ("Flex", "F")
    for dest in (folder / (tag + ".kicad_sch"), folder / "Cedar.kicad_sym"):
        content = (
            dest.read_text()
            .replace("Grove42   /   Rev C", f"{series}   /   Rev {revision}")
            .replace('(rev "C")', f'(rev "{revision}")')
        )
        content = (
            content.replace("Cedar:D35", "Cedar:SmallSignal")
            .replace('(symbol "D35"', '(symbol "SmallSignal"')
            .replace('(symbol "D35_', '(symbol "SmallSignal_')
        )
        if hot:
            content = (
                content.replace(
                    "Passive left half. J1 connects to J1 on the right, pin for pin.",
                    "USB-C on each hand. Use separate USB data ports or a USB hub.",
                )
                .replace(
                    "USB at top. The KB2040 supplies power. See hardware notes for assembly and tests.",
                    "USB-C on each hand. Use separate USB data ports or a USB hub.",
                )
                .replace(
                    "J1.1-6 = C0-5, J1.7-10 = R0-3", "USB device - independent 4 x 6 scan per side"
                )
            )
        dest.write_text(content)

    def signal(p, a):
        if not a["pin"]:
            return ""
        return ("/" + a["net"]) if a["net"] else f"unconnected-({p['ref']}-{a['label']}-Pad{a['pin']})"

    nets = {
        net: i
        for i, net in enumerate(sorted({signal(p, a) for p in b["parts"] for a in p["pads"]} | {""}))
    }
    lines = [
        """(kicad_pcb (version 20240108) (generator "cedar")
(general (thickness 0.12)) (paper "A3")
(layers (0 "F.Cu" signal) (31 "B.Cu" signal) (32 "B.Adhes" user "B.Adhesive")
(33 "F.Adhes" user "F.Adhesive") (34 "B.Paste" user) (35 "F.Paste" user)
(36 "B.SilkS" user "B.Silkscreen") (37 "F.SilkS" user "F.Silkscreen")
(38 "B.Mask" user) (39 "F.Mask" user) (40 "Dwgs.User" user "User.Drawings")
(41 "Cmts.User" user "User.Comments") (44 "Edge.Cuts" user) (45 "Margin" user)
(46 "B.CrtYd" user "B.Courtyard") (47 "F.CrtYd" user "F.Courtyard")
(48 "B.Fab" user) (49 "F.Fab" user))
(setup (stackup
(layer "F.SilkS" (type "Top Silk Screen"))
(layer "F.Paste" (type "Top Solder Paste"))
(layer "F.Mask" (type "Top Solder Mask") (color "Yellow") (thickness 0.0275))
(layer "F.Cu" (type "copper") (thickness 0.020))
(layer "dielectric 1" (type "core") (thickness 0.025) (material "Polyimide") (epsilon_r 3.4) (loss_tangent 0.004))
(layer "B.Cu" (type "copper") (thickness 0.020))
(layer "B.Mask" (type "Bottom Solder Mask") (color "Yellow") (thickness 0.0275))
(layer "B.Paste" (type "Bottom Solder Paste"))
(layer "B.SilkS" (type "Bottom Silk Screen") (color "Black"))
(copper_finish "ENIG") (dielectric_constraints no))
(pad_to_mask_clearance 0.10) (solder_mask_min_width 0.10))"""
    ]
    if rigid:
        lines[0] = (
            lines[0].split("(setup (stackup")[0].replace("(thickness 0.12)", "(thickness 1.6)")
            + "(setup (pad_to_mask_clearance 0.04) (solder_mask_min_width 0.10))"
        )
    lines.extend(f"(net {idx} {q(n)})" for n, idx in nets.items())
    outline = list((m["outline"] if reach else f.outline(m)).exterior.coords)
    for a, d in zip(outline, outline[1:]):
        lines.append(line(a, d, "Edge.Cuts", 0.05, "gr_line"))
    if reach:
        if hot:
            for patch in m["islands"].values():
                lines.append(polygon(patch, "F.Adhes", 0.08))
            for zone in m["bridges"]:
                lines.append(polygon(zone, "Dwgs.User", 0.08))
            lines.append(text("REACH3 H", 12.25, 66.2, "B.SilkS", 0.83, 0.14))
            lines.append(
                text(
                    "Rear key SW1  /  Do not crease  /  JST SH-5 only",
                    9.55,
                    -4.5,
                    "Cmts.User",
                    1.15,
                    0.15,
                )
            )
        else:
            lines.append(
                text(tag + "  REV H", 20 if tag.endswith("R") else 164, 43.2, "F.SilkS", 1.15, 0.20)
            )
            lines.append(
                text(
                    "7 x 3   /   SIGNAL ONLY",
                    111 if tag.endswith("R") else 73,
                    65.3,
                    "F.SilkS",
                    1.25,
                    0.21,
                )
            )
    else:
        for part in f.islands(m).values():
            lines.append(polygon(part, "F.Adhes", 0.08))
        for x, y, d in stiff_holes(b):
            lines.append(
                f'(gr_circle (center {coords((x, y))}) (end {coords((x + d / 2, y))}) (stroke (width 0.08) (type default)) (fill none) (layer "F.Adhes"))'
            )
        for seg in f.segments(m):
            lines.append(polygon(f.region(seg), "Dwgs.User", 0.10))
        lines += [
            text(
                f"Grove42 {series} / " + m["side"] + f" / Rev {revision}",
                137 if m["side"] == "L" else 21.0,
                42.4,
                "B.SilkS",
                0.95,
                0.16,
            ),
            text(
                (
                    "F.Adhes = FR4 + bond 1.48 mm   |   1.60 mm finished lands   |   Dwgs.User = static bends   |   B.Cu = sockets + diodes"
                    if hot
                    else "F.Adhes = FR4 1.2 mm (switch side)    |    Dwgs.User = static bends    |    B.Cu = diode side"
                ),
                79,
                129,
                "Cmts.User",
                1.3,
                0.2,
            ),
            text(
                "DO NOT CREASE   /   see manufacturing notes and separate stiffener Gerber",
                79,
                133,
                "Cmts.User",
                1.3,
                0.2,
            ),
        ]
    library = folder / "Cedar.pretty"
    library.mkdir(exist_ok=True)
    emitted = set()
    for p in b["parts"]:
        ref = p["ref"]
        kind = p["kind"]
        x, y = p["center"]
        back = p.get("back", False)
        smd = p.get("smd")
        side = "B" if back else "F"
        angle = p.get("angle", 0.0)
        flip = " (justify mirror)" if back else ""
        spin = " " + num(-angle) if angle else ""
        lib = lib_name(p)
        mount = kind == "Mount"
        attrs = (
            "board_only exclude_from_pos_files exclude_from_bom"
            if mount
            else "smd"
            if smd
            else "through_hole"
        )

        def label(s, dx, dy, h=0.95):
            z = f.xy((x, y), dx, dy, angle)
            return text(s, *z, "B.SilkS", h, 0.155, -angle)

        def prop(name, val, dy):
            return f'(property "{name}" {q(val)} (at 0 {dy}) (layer "{side}.Fab") (hide yes) (effects (font (size 0.8 0.8) (thickness 0.13)){flip}))'

        header = f'(footprint {q(lib)} (layer "{side}.Cu") (uuid {uid(tag + "/pcb/" + ref)}) (at {coords([x, y])}{spin})'
        bits = [prop("Value", p["value"], 1.5), "(attr " + attrs + ")"]
        if reach and kind == "Link":
            bits.append(rect((-3.5, -1.75), (3.5, 1.15), side + ".Fab", 0.10))
            if back:
                lines.append(label("1", 4.15, 1.25, 0.85))
            else:
                lines.append(text(ref, x, y - 3.85, "F.SilkS", 0.93, 0.16))
                lines.append(text("1", x - 4.8, y + 1.3, "F.SilkS", 0.83, 0.14))
        elif kind == "MX" and hot:
            # Local origin is the assembly pick point, 0.635 mm left of the switch center.
            bits.append(rect((-6.365, -3.19), (7.635, 10.81), "F.Fab", 0.10))
            sleeve = [
                (-5.45, -0.95),
                (-5.15, -2.05),
                (-4.40, -2.73),
                (-3.45, -2.95),
                (5.45, -2.95),
                (5.45, 1.05),
                (0.635, 1.05),
                (-0.55, 1.36),
                (-1.44, 2.06),
                (-1.98, 2.94),
                (-5.45, 2.94),
            ]
            bits.extend(line(q1, q2, "B.Fab", 0.10) for q1, q2 in zip(sleeve, sleeve[1:] + sleeve[:1]))
            if not reach:
                lines.append(label(ref, 0.635, 10.06))
            lines.append(label("1", 7.12, 1.62, 0.84))
        elif kind == "MX":
            bits.append(rect((-7, -7), (7, 7), "F.Fab", 0.1))
            lines.append(label(ref, 0, 6.25))
        elif kind == "D35":
            bits.append(rect((-1.43, -0.85), (1.43, 0.85), "B.Fab", 0.1))
            bits.append(line((2.62, -0.93), (2.62, 0.93), "B.SilkS", 0.32))
            bits.append(line((-0.72, -0.86), (-0.72, 0.86), "B.Fab", 0.10))
            if reach:
                lines.append(label(ref, -0.1, 2.04, 0.82))
            else:
                lines.append(label("K", 3.80, 0, 0.82))
                lines.append(label(ref, -4.68, 0, 0.85))
        elif kind == "Module":
            bits.append(rect((-8.89, -16.51), (8.89, 16.51), "F.Fab", 0.1))
            lines += [
                label("KB2040", 0, -4, 1.25),
                label("USB", 0, -14.45),
                label("1", -5.45, -15.24),
                label("TOP SIDE", 0, 0),
            ]
        elif kind == "Link":
            bits.append(rect((-1.27, -12.70), (1.27, 12.70), "F.Fab", 0.1))
            lines += [label("1", -2.30, -11.43), label("10", -2.52, 11.43), label("J1", 0, 14.35)]
        pins = []
        template = []
        for i, a in enumerate(p["pads"]):
            if "local" in p:
                pos = coords(p["local"][i])
            else:
                pos = coords((a["x"] - x, a["y"] - y))
            if smd and "w" in a:
                detail = f'smd rect (at {pos}{spin}) (size {a["w"]} {a["h"]}) (layers "{side}.Cu" "{side}.Paste" "{side}.Mask")'
            else:
                hole = "thru_hole" if a["pin"] else "np_thru_hole"
                detail = f'{hole} {a["shape"]} (at {pos}{spin}) (size {a["od"]} {a["od"]}) (drill {a["drill"]}) (layers "*.Cu" "*.Mask")'
            net = signal(p, a)
            conn = f" (net {nets[net]} {q(net)})" if a["pin"] else ""
            body = f"(pad {q(a['pin'])} " + detail
            pins.append(body + conn + ")")
            template.append(body.replace(f"(at {pos}{spin})", f"(at {pos})") + ")")
        path = [] if mount else [f'(path "/{uid(tag + "/" + ref)}")']
        lines += [header, prop("Reference", ref, -1.5), *bits, *path, *pins, ")"]
        if lib not in emitted:
            name = lib.split(":")[-1]
            hdr = f'(footprint {q(name)} (version 20240108) (generator "cedar") (layer "{side}.Cu")'
            (library / (name + ".kicad_mod")).write_text(
                "\n".join([hdr, prop("Reference", "REF**", -1.5), *bits, *template, ")", ""])
            )
            emitted.add(lib)
    for t in b["traces"]:
        for a, d in zip(t["points"], t["points"][1:]):
            if a == d:
                continue
            lines.append(
                f'(segment (start {coords(a)}) (end {coords(d)}) (width {t["width"]}) (layer "{t["layer"]}.Cu") (net {nets["/" + t["net"]]}))'
            )
    for v in b["vias"]:
        lines.append(
            f'(via (at {coords((v["x"], v["y"]))}) (size {v["od"]}) (drill {v["drill"]}) (layers "F.Cu" "B.Cu") (net {nets["/" + v["net"]]}))'
        )
    lines.append(")")
    (folder / (tag + ".kicad_pcb")).write_text("\n".join(lines) + "\n")
    (folder / "fp-lib-table").write_text(
        '(fp_lib_table (version 7) (lib (name "Cedar")(type "KiCad")(uri "${KIPRJMOD}/Cedar.pretty")(options "")(descr "Project footprints")))\n'
    )
    data = {
        "meta": {"filename": tag + ".kicad_pro", "version": 1},
        "board": {
            "design_settings": {
                "rules": dict(
                    min_clearance=0.20,
                    min_track_width=0.20,
                    min_copper_edge_clearance=0.30,
                    min_hole_clearance=0.20,
                    min_via_diameter=0.60,
                    min_through_hole_diameter=0.30,
                    min_hole_to_hole=0.25,
                ),
                "rule_severities": {},
            }
        },
        "net_settings": {
            "classes": [
                dict(name="Default", clearance=0.2, track_width=0.2, via_diameter=0.60, via_drill=0.30)
            ]
        },
    }
    (folder / (tag + ".kicad_pro")).write_text(json.dumps(data, indent=2) + "\n")


def inspect(folder, tag):
    sch = folder / (tag + ".kicad_sch")
    pcb = folder / (tag + ".kicad_pcb")
    checks = folder / "checks"
    checks.mkdir(exist_ok=True)
    cli("sch", "erc", "--format", "json", "-o", checks / "erc.json", sch)
    for fn, flags in [("drc", ["--refill-zones", "--save-board"]), ("reread", [])]:
        cli(
            "pcb",
            "drc",
            *flags,
            "--all-track-errors",
            "--schematic-parity",
            "--format",
            "json",
            "-o",
            checks / (fn + ".json"),
            pcb,
        )
    return [(fn, json.loads((checks / (fn + ".json")).read_text())) for fn in ("erc", "drc", "reread")]
