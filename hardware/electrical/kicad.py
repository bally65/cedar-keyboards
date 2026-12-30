"""Write deterministic, self-contained KiCad 8+ schematic and board files."""

import json, uuid, math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def uid(s):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "cedar-reva/" + str(s)))


def q(s):
    return json.dumps(str(s), ensure_ascii=False)


def num(n):
    return ("%.5f" % n).rstrip("0").rstrip(".") if abs(n) > 0.000001 else "0"


def coords(p):
    return " ".join(num(z) for z in p)


def line(a, b, layer="F.SilkS", width=0.15, obj="fp_line"):
    return f'({obj} (start {coords(a)}) (end {coords(b)}) (stroke (width {width}) (type default)) (layer "{layer}"))'


def rect(a, b, layer="F.SilkS", width=0.15):
    return f'(fp_rect (start {coords(a)}) (end {coords(b)}) (stroke (width {width}) (type default)) (fill none) (layer "{layer}"))'


def text(t, x, y, l="F.SilkS", h=0.9, w=0.15, angle=0):
    j = "(justify mirror)" if l.startswith("B.") else ""
    return f'(gr_text {q(t)} (at {num(x)} {num(y)} {angle}) (layer "{l}") (effects (font (size {h} {h}) (thickness {w})) {j}))'


def outline(w, h, r):
    a = []
    for p1, p2 in [
        ((r, 0), (w - r, 0)),
        ((w, r), (w, h - r)),
        ((w - r, h), (r, h)),
        ((0, h - r), (0, r)),
    ]:
        a.append(line(p1, p2, "Edge.Cuts", 0.05, "gr_line"))
    for x, y, i in [(r, r, 180), (w - r, r, 270), (w - r, h - r, 0), (r, h - r, 90)]:

        def point(d):
            return coords(
                [x + r * math.cos(math.radians(i + d)), y + r * math.sin(math.radians(i + d))]
            )

        a.append(
            f'(gr_arc (start {point(0)}) (mid {point(45)}) (end {point(90)}) (stroke (width 0.05) (type default)) (layer "Edge.Cuts"))'
        )
    return a


def lib_name(p):
    return "Cedar:" + p.get("fp", p["kind"])


def symbol_name(p):
    return "Cedar:" + p.get("symbol", p["kind"])


def make_board(b, folder, title):
    conf = b["config"]
    w, h = conf["width_mm"], conf["height_mm"]
    allnets = {p["net"] for part in b["parts"] for p in part["pads"] if p["net"]}

    def padnet(part, p):
        if p["net"] or not p["pin"]:
            return p["net"]
        return f"unconnected-({part['ref']}-{p['label']}-Pad{p['pin']})"

    def name_of(net):
        return q(net if not net or net.startswith("unconnected-(") else "/" + net)

    allnets.update(padnet(part, p) for part in b["parts"] for p in part["pads"] if p["pin"])
    nets = {name: i for i, name in enumerate([""] + sorted(allnets))}
    buf = [
        '(kicad_pcb (version 20240108) (generator "cedar")',
        f'(general (thickness {conf["pcb_mm"]})) (paper "A3")',
        """(layers (0 "F.Cu" signal) (31 "B.Cu" signal) (32 "B.Adhes" user "B.Adhesive") (33 "F.Adhes" user "F.Adhesive")
     (34 "B.Paste" user) (35 "F.Paste" user) (36 "B.SilkS" user "B.Silkscreen") (37 "F.SilkS" user "F.Silkscreen")
     (38 "B.Mask" user) (39 "F.Mask" user) (40 "Dwgs.User" user "User.Drawings") (41 "Cmts.User" user "User.Comments")
     (44 "Edge.Cuts" user) (45 "Margin" user) (46 "B.CrtYd" user "B.Courtyard") (47 "F.CrtYd" user "F.Courtyard")
     (48 "B.Fab" user) (49 "F.Fab" user))
     (setup (pad_to_mask_clearance 0.04) (solder_mask_min_width 0.10))""",
    ]
    ergo = conf["family"] == "Ergo"
    rev = "C" if ergo else "B" if conf.get("keys") else "A"
    if b.get("signal_inner"):
        buf[1] = buf[1].replace('"A3"', '"A2"')
        buf[2] = buf[2].replace(
            '(31 "B.Cu" signal)', '(1 "In1.Cu" signal) (2 "In2.Cu" signal) (31 "B.Cu" signal)'
        )
    if b.get("planes"):
        buf[2] = buf[2].replace(
            '(31 "B.Cu" signal)', '(1 "In1.Cu" power) (2 "In2.Cu" power) (31 "B.Cu" signal)'
        )
    buf.extend(f"(net {n} {name_of(k)})" for k, n in nets.items())
    if ergo:
        from grove import outline_kicad

        buf += outline_kicad(conf)
    else:
        buf += outline(w, h, conf["corner_mm"])
    label_x = (92 if conf.get("half") == "L" else 66) if ergo else None
    buf.append(text(title + "   /   REV " + rev, label_x or w * 0.26, 4, "F.SilkS", 1.35, 0.24))
    choc = conf.get("family") == "Choc"
    if conf.get("half") != "L":
        buf.append(text("USB", conf["controller_center_x"], 1.55, "F.SilkS", 0.8))
    buf.append(text(title + "    REV " + rev, label_x or w * 0.28, 4, "B.SilkS", 1.3, 0.23))
    if conf["family"] == "Touch":
        buf.append(text("TOUCH", w * 0.55, 4, "B.SilkS", 0.85))
    elif not conf.get("analog"):
        buf.append(
            text(
                "BAND  >  K" if choc else "K  <  BAND",
                (130 if conf.get("half") == "L" else 101)
                if ergo
                else (w * 0.68 if w > 200 else w * 0.55),
                4,
                "B.SilkS",
                0.85,
            )
        )
    else:
        buf.append(text("3V3     HALL", w * 0.62, 4, "B.SilkS", 0.85))
    mods = {}
    for p in b["parts"]:
        ref, kind = p["ref"], p["kind"]
        x, y = p["center"]
        mount = kind in ("Mount", "Magnetic")
        back = p.get("back", False)
        layer = "B" if back else "F"
        smd = p.get("smd", False)
        fp = lib_name(p)
        attr = (
            "smd"
            if smd
            else ("board_only exclude_from_pos_files exclude_from_bom" if mount else "through_hole")
        )
        if kind == "Electrode":
            attr = "smd exclude_from_pos_files exclude_from_bom"
        angle = p.get("angle", 0)

        def mark(s, dx, dy, side, h=0.9, width=0.15):
            from grove import rotate

            pos = rotate((x, y), angle, dx, dy)
            return text(s, *pos, side, h, width, -angle)

        spin = " " + num(-angle) if angle else ""
        header = f'(footprint "{fp}" (layer "{layer}.Cu") (uuid {uid(title + "/pcb/" + ref)}) (at {coords([x, y])}{spin})'
        bits = []
        for key, val, dy in [("Reference", ref, -1.5), ("Value", p["value"], 1.5)]:
            bits.append(
                f'(property "{key}" {q(val)} (at 0 {dy}) (layer "{layer}.Fab") (hide yes) (effects (font (size 0.8 0.8) (thickness 0.13)) {"(justify mirror)" if back else ""}))'
            )
        if not mount:
            bits.append(f'(path "/{uid(title + "/" + ref)}")')
        bits.append(f"(attr {attr})")
        if kind == "Module":
            bits.append(rect((-8.94, -16.53), (8.94, 16.53)))
            bits += [
                line((-5.5, -16.5), (-5.5, -11)),
                line((5.5, -16.5), (5.5, -11)),
                line((-5.5, -11), (5.5, -11)),
            ]
            buf.append(text("U1", x, y - 7.5, "F.SilkS", 1))
            buf.append(text("KB2040", x, y, "F.SilkS", 1))
            buf.append(text("FRONT", x, y + 5))
            buf.append(text("1", x - 5.98, y - 15.2, "F.SilkS", 0.82, 0.12))
            for pin in p["pads"]:
                if pin["net"]:
                    buf.append(
                        text(
                            pin["net"],
                            pin["x"] + (2.94 if pin["x"] < x or pin["net"] == "VCC" else -2.94),
                            pin["y"],
                            "B.SilkS",
                            0.82,
                            0.13,
                        )
                    )
        elif kind == "Pico":
            bits.append(rect((-10.50, -25.50), (10.50, 25.50)))
            buf.extend(
                [
                    text("Pico RP2040", x, y, "F.SilkS", 1),
                    text("U1", x, y - 5),
                    text("1", x - 6.7, 1.9, "F.SilkS", 0.8, 0.13),
                ]
            )
            for pin in p["pads"]:
                if pin["net"]:
                    buf.append(
                        text(
                            pin["net"],
                            pin["x"] + (3 if pin["x"] < x else (3 if pin["net"] == "VCC" else -3)),
                            pin["y"],
                            "B.SilkS",
                            0.8,
                            0.13,
                        )
                    )
        elif kind == "Link":
            bits.append(rect((-1.4, -12.8), (1.4, 12.8)))
            buf.append(text("1", x - 2.7, y - 11.43, "F.SilkS", 1))
            buf.append(text("LINK", x, y + 14.5))
        elif kind == "Electrode":
            bits.append(rect((-7, -7), (7, 7)))
            buf.append(text(ref[2:], x, y - 2.8, "F.SilkS", 1.8, 0.26))
        elif kind == "SenseR":
            buf.append(text(ref, x + 2.4, y, "B.SilkS", 0.83, 0.13))
        elif kind in ("MX", "Choc", "Magnetic", "Socket"):
            bits.append(rect((-7.65, -7.12), (7.65, 8.02), "F.SilkS", 0.12))
            buf.append(mark(ref, 0, 3.55, "F.SilkS", 0.95, 0.16))
            buf.append(mark(ref, -4.25, -6.3, "B.SilkS", 0.82, 0.13))
        elif kind == "D35":
            rev = -1 if choc else 1
            for l in ["F.SilkS", "B.SilkS"]:
                bits += [
                    rect((-2.2, -1.18), (2.2, 1.18), l, 0.16),
                    line((rev * 1.4, -1.16), (rev * 1.4, 1.16), l, 0.48),
                ]
            buf.append(mark(ref, -rev * 0.42, 0, "B.SilkS", 0.8, 0.115))
            buf.append(mark("K", rev * 5.69, 0, "B.SilkS", 0.82, 0.12))
        elif kind == "Hall":
            bits += [
                line((0.54, -1.28), (1.03, -1.28), "B.SilkS", 0.20),
                line((1.03, -1.28), (1.03, -1.78), "B.SilkS", 0.20),
            ]
            buf.append(text(ref, x - 0.4, y + 5.45, "B.SilkS", 0.88, 0.15))
        elif kind == "Cap":
            buf.append(text(ref, x + 1.35, y - 2.58, "B.SilkS", 0.8, 0.13))
        elif kind == "Bulk":
            buf.append(text(ref, x, y - 1.8, "B.SilkS", 0.86, 0.14))
        elif kind == "Pull":
            buf.append(text(ref, x - 0.5, y + 1.95, "B.SilkS", 0.8, 0.13))
        elif kind == "Mount":
            bits.append(
                '(fp_circle (center 0 0) (end 3.15 0) (stroke (width 0.15) (type default)) (fill none) (layer "F.SilkS"))'
            )
        if p.get("draw"):
            bits.extend(p["draw"])
        padlist = []
        plain = []
        for idx, pad in enumerate(p["pads"]):
            pos = coords(p["local"][idx]) if "local" in p else coords((pad["x"] - x, pad["y"] - y))
            if smd and "w" in pad:
                sz = coords([pad["w"], pad["h"]])
                details = f'smd rect (at {pos}) (size {sz}) (layers "{layer}.Cu" "{layer}.Paste" "{layer}.Mask")'
                if kind == "Electrode":
                    details = f'smd rect (at {pos}) (size {sz}) (layers "F.Cu")'
            else:
                ty = "thru_hole" if pad["pin"] else "np_thru_hole"
                details = f'{ty} {pad["shape"]} (at {pos}{spin}) (size {pad["od"]} {pad["od"]}) (drill {pad["drill"]}) (layers "*.Cu" "*.Mask")'
            attached = f" (net {nets[padnet(p, pad)]} {name_of(padnet(p, pad))})" if pad["pin"] else ""
            body = f"(pad {q(pad['pin'])} {details}"
            padlist.append(body + attached + ")")
            if angle:
                body = body.replace("(at " + pos + spin + ")", "(at " + pos + ")")
            plain.append(body + ")")
        buf.append("\n".join([header] + bits + padlist + [")"]))
        if fp not in mods:
            shape = [
                s.replace(q(ref), '"REF**"') if s.startswith('(property "Reference"') else s
                for s in bits
                if not s.startswith("(path ")
            ]
            mods[fp] = "\n".join(
                [
                    f'(footprint {q(fp.split(":")[1])} (version 20240108) (generator "cedar") (layer "{layer}.Cu")'
                ]
                + shape
                + plain
                + [")"]
            )
    for t in b["traces"]:
        for p1, p2 in zip(t["points"], t["points"][1:]):
            if list(p1) == list(p2):
                continue
            buf.append(
                f'(segment (start {coords(p1)}) (end {coords(p2)}) (width {t["width"]}) (layer "{t["layer"]}.Cu") (net {nets[t["net"]]}))'
            )
    for v in b["vias"]:
        buf.append(
            f'(via (at {coords([v["x"], v["y"]])}) (size {v["od"]}) (drill {v["drill"]}) (layers "F.Cu" "B.Cu") (net {nets[v["net"]]}))'
        )
    for layer, net in b.get("planes", {}).items():
        buf.append(
            f'(zone (net {nets[net]}) (net_name {name_of(net)}) (layer "{layer}") (hatch edge 0.5) (connect_pads yes (clearance 0.25)) (min_thickness 0.2) (fill yes (thermal_gap 0.3) (thermal_bridge_width 0.3)) (polygon (pts (xy 0 0) (xy {w} 0) (xy {w} {h}) (xy 0 {h}))))'
        )
    buf.extend(b.get("graphics", []))
    buf.append(")")
    (folder / (title + ".kicad_pcb")).write_text("\n".join(buf) + "\n")
    library = folder / "Cedar.pretty"
    library.mkdir(exist_ok=True)
    for key, val in mods.items():
        (library / (key.split(":")[1] + ".kicad_mod")).write_text(val + "\n")
    (folder / "fp-lib-table").write_text(
        '(fp_lib_table (version 7) (lib (name "Cedar")(type "KiCad")(uri "${KIPRJMOD}/Cedar.pretty")(options "")(descr "Cedar project footprints")))\n'
    )
    pro = {
        "meta": {"filename": title + ".kicad_pro", "version": 1},
        "board": {
            "design_settings": {
                "rules": {
                    "min_clearance": 0.2,
                    "min_track_width": 0.20,
                    "min_copper_edge_clearance": 0.3,
                    "min_hole_clearance": 0.2,
                    "min_via_diameter": 0.6,
                    "min_through_hole_diameter": 0.3,
                    "min_hole_to_hole": 0.25,
                },
                "rule_severities": {},
            }
        },
        "net_settings": {
            "classes": [
                {
                    "name": "Default",
                    "clearance": 0.2,
                    "track_width": 0.25,
                    "via_diameter": 0.7,
                    "via_drill": 0.3,
                    "microvia_diameter": 0.3,
                    "microvia_drill": 0.1,
                    "diff_pair_gap": 0.25,
                    "diff_pair_width": 0.2,
                    "diff_pair_via_gap": 0.25,
                }
            ]
        },
    }
    if conf.get("analog"):
        pro["board"]["design_settings"]["rules"].update(min_clearance=0.16, min_track_width=0.16)
    (folder / (title + ".kicad_pro")).write_text(json.dumps(pro, indent=2) + "\n")


if __name__ == "__main__":
    make_board(json.loads((HERE / "design.json").read_text()), HERE / "kicad", "Cedar48")
