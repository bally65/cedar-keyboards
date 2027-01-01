"""Emit a fully editable KiCad sheet, one labeled cell per physical key."""

from kicad import HERE, uid, q, coords, lib_name, symbol_name
import json

FX = "(effects (font (size 1 1)))"
HIDE = "(effects (font (size 1 1)) (hide yes))"
P = 1.27


def prop(label, v, x, y, hide=False):
    return f"(property {q(label)} {q(v)} (at {coords([x, y])} 0) {HIDE if hide else FX})"


def poly(*p):
    return (
        "(polyline (pts "
        + " ".join("(xy " + coords(t) + ")" for t in p)
        + ") (stroke (width 0.22) (type default)) (fill (type none)))"
    )


def symbol(part):
    k = part.get("symbol", part["kind"])
    ref = part["ref"].rstrip("0123456789")
    pins = []

    def add(pin, x, y, face):
        pins.append((pin["pin"], pin.get("label", pin["pin"]), x, y, face))

    pts = []
    if k == "Module":
        pts = [
            "(rectangle (start -8.89 17.78) (end 8.89 -17.78) (stroke (width 0.25) (type default)) (fill (type background)))"
        ]
        for i, p in enumerate(part["pads"]):
            add(p, 11.43 if i >= 13 else -11.43, (6 - i % 13) * 2.54, 180 if i >= 13 else 0)
    elif k == "Pico":
        pts = [
            "(rectangle (start -8.89 26.67) (end 8.89 -26.67) (stroke (width 0.25) (type default)) (fill (type background)))"
        ]
        for i, p in enumerate(part["pads"]):
            add(p, 11.43 if i >= 20 else -11.43, (9.5 - i % 20) * 2.54, 180 if i >= 20 else 0)
    elif k == "Link":
        pts = [
            "(rectangle (start -3.81 13.97) (end 3.81 -13.97) (stroke (width 0.25) (type default)) (fill (type background)))"
        ]
        for j, p in enumerate(part["pads"]):
            add(p, 6.35, 11.43 - j * 2.54, 180)
    elif k == "Electrode":
        pts = [poly((-2, -1.27), (1.27, -1.27), (1.27, 1.27), (-2, 1.27), (-2, -1.27))]
        add(part["pads"][0], 3.81, 0, 180)
    elif k == "Hall":
        pts = [
            "(rectangle (start -6.35 5.08) (end 6.35 -5.08) (stroke (width 0.22) (type default)) (fill (type background)))"
        ]
        for p, (x, y, d) in zip(
            part["pads"],
            [(-8.89, 2.54, 0), (-8.89, 0, 0), (-8.89, -2.54, 0), (8.89, 2.54, 180), (8.89, -2.54, 180)],
        ):
            add(p, x, y, d)
    elif k not in ("Mount", "Magnetic"):
        for i, p in enumerate(part["pads"][:2]):
            add(p, 5.08 if i else -5.08, 0, 180 if i else 0)
        if k in ("MX", "Choc", "Socket"):
            pts = [poly((-2.54, 0), (1.9, 1.6))] + [
                f"(circle (center {x} 0) (radius 0.45) (stroke (width 0.2) (type default)) (fill (type none)))"
                for x in (-2.54, 2.54)
            ]
        elif k == "D35":
            pts = [
                poly((-2.54, 0), (2.54, 0)),
                poly((-1.27, 1.27), (-1.27, -1.27), (1.27, 0), (-1.27, 1.27)),
                poly((1.27, -1.27), (1.27, 1.27)),
            ]
        elif k in ("Cap", "Bulk"):
            pts = [poly((-2.54, 0), (-0.55, 0)), poly((0.55, 0), (2.54, 0))] + [
                poly((a, -1.5), (a, 1.5)) for a in (-0.55, 0.55)
            ]
        else:
            pts = [
                poly((-2.54, 0), (-1.7, 0), (-1.7, 1), (1.7, 1), (1.7, -1), (-1.7, -1), (-1.7, 0)),
                poly((1.7, 0), (2.54, 0)),
            ]
    prefix = f"(symbol {q(symbol_name(part))} "
    if k not in ("Module", "Pico", "Hall", "Link"):
        prefix += "(pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) "
    else:
        prefix += "(pin_names (offset 0.6)) "
    prefix += "(exclude_from_sim no) (in_bom yes) (on_board yes) "
    if k == "Electrode":
        prefix = prefix.replace("(in_bom yes)", "(in_bom no)")
    lib = [
        prefix,
        prop("Reference", ref, 0, 2.54),
        prop("Value", part["value"], 0, -2.54),
        prop("Footprint", lib_name(part), 0, 0, True),
        prop("Datasheet", "", 0, 0, True),
    ]
    lib.append(f'(symbol "{k}_0_1" ' + " ".join(pts) + ")")
    lib.append(f'(symbol "{k}_1_1"')
    for nr, label, x, y, d in pins:
        lib.append(
            f"(pin passive line (at {coords((x, y, d))}) (length 2.54) (name {q(label)} {FX}) (number {q(nr)} {FX}))"
        )
    return "\n".join(lib + ["))"]), pins


def schematic(b, folder, title):
    root = uid(title)
    libs = {}
    buf = []
    conf = b["config"]
    analog = conf.get("analog")
    small = conf["columns"] <= 6
    classic = bool(conf.get("keys"))
    paper = "A1" if classic and conf["columns"] > 18 else "A2" if classic else "A4" if small else "A3"
    ergo = conf["family"] == "Ergo"
    rev = "H" if conf.get("family") == "Reach" else "C" if ergo else "B" if classic else "A"

    def txt(x, y, s, sz):
        buf.append(
            f"(text {q(s)} (exclude_from_sim no) (at {x} {y} 0) (effects (font (size {sz} {sz})) (justify left bottom)) (uuid {uid(title + s)}))"
        )

    txt(
        16,
        21,
        title
        + "  /  "
        + (
            "HALL   ·   SELECT ONE COLUMN AT A TIME"
            if analog
            else (
                "CAPACITIVE INPUTS   ·   1M PULLDOWN"
                if conf["family"] == "Touch"
                else "SWITCH MATRIX   ·   BAND TOWARD ROW"
            )
        ),
        2.54,
    )
    if conf["family"] == "Reach":
        txt(16, 28, conf["description"], 1.45)
        txt(
            16,
            35,
            "5-pin SH:  1 column    2 NC    3 near    4 home    5 far    |    6/7 isolated mounting lands    |    No power on SH5",
            1.25,
        )
    else:
        txt(
            16,
            28,
            "Passive left half. J1 connects to J1 on the right, pin for pin."
            if conf.get("half") == "L"
            else "USB at top. Pico RP2040. GP0 to GP20 select sensors. Y0 to Y2 connect to GP28 to GP26 in that order."
            if classic and analog
            else "USB at top. Original RP2040 Pico, GP0 to GP10 = C0 to C10. Two electrical rows per physical row."
            if classic
            else "USB at top. The KB2040 supplies power. See hardware notes for assembly and tests.",
            1.27,
        )
        txt(
            16,
            35,
            "Grove42   /   Rev C     |     18 staggered keys and 3 thumb keys     |     J1.1-6 = C0-5, J1.7-10 = R0-3"
            if ergo
            else "Cedar  /  Rev B     |     61 sensors     |     21 enables and 3 ADC lines     |     leave unused addresses 41 and 55 out of calibration"
            if classic and analog
            else f"Cedar  /  Rev B     •     {conf['key_count']} keys, {len(conf['row_pins'])} rows x 11 columns     •     research prototype"
            if classic
            else "Cedar  /  Rev A     •     "
            + str(conf["rows"])
            + " rows x "
            + str(conf["columns"])
            + " columns     •     research prototype",
            1.27,
        )
    for p in b["parts"]:
        ref = p["ref"]
        kind = p["kind"]
        if kind in ("Mount", "Magnetic"):
            continue
        lib, pins = symbol(p)
        libs[symbol_name(p)] = lib
        n = int(ref.lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ")) - 1
        if kind == "Hall":
            n -= 1  # U1 is the controller. U2 and C1 share the first switch.
        r, c = divmod(n, 12 if conf.get("half") else conf["columns"])
        if ergo and kind in ("MX", "D35"):
            key = next(k for k in conf["ergokeys"] if k["index"] == n)
            r, c = key["r"], key["c"]
        if classic and kind in ("Hall", "Cap", "MX", "D35"):
            r, c = conf["keys"][n]["r"], conf["keys"][n]["c"]
        if conf.get("half"):
            c %= 6
        x = (66.04 + 34.29 * c) if small else (62.23 + 29.21 * c)
        y = (52.07 + r * 31.75) if small else (59.69 + r * (39.37 if conf["rows"] == 4 else 33.02))
        if classic:
            y = 62.23 + r * (73.66 if paper == "A1" else 55.88)
            x = 71.12 + c * (33.02 if paper == "A1" else 30.48)
        offset = 3.81
        if kind == "Pico":
            x = 34.29
            y = 80.01
            offset = 29.21
        elif kind == "Module":
            x = 34.29
            y = 80.01
            offset = 20.32
        elif kind == "Link":
            x = 34.29
            y = 139.7
            offset = 16.51
        elif kind == "SenseR":
            x += 13.97
        elif kind == "D35":
            x += 12.7
        elif kind == "Hall":
            x += 5.08
            offset = 6.35
        elif kind == "Cap":
            x += 5.08
            y += 15.24
            offset = 2.54
        elif kind == "Bulk":
            x = 34.29
            y = 120.65
        elif kind == "Pull":
            if classic:
                r, c = divmod(n, 11)
                x = 76.2 + 39.37 * c
                y = 332.74 + 25.4 * r
            else:
                y = 149.86 if small else 215.9
                x += 5.08
        elif kind == "PullADC":
            y = 236.22
            x += 5.08
        if conf["family"] == "Reach":
            if kind == "Link":
                x, y = (
                    (43.18, 86.36)
                    if conf["id"] == "Reach3"
                    else (101.60 + (n % 4) * 43.18, 68.58 + (n // 4) * 49.53)
                )
            elif kind in ("MX", "D35"):
                x, y = (
                    116.84 + (12.7 if kind == "D35" else 0),
                    60.96 + 31.75 * (n if kind != "Hall" else n // 2),
                )
            elif kind == "Module":
                x, y = 48.26, 90.17
        sf = uid(title + "/" + ref)
        buf += [
            f'(symbol (lib_id "{symbol_name(p)}") (at {coords((x, y))} 0) (unit 1) (exclude_from_sim no) (in_bom {"no" if kind == "Electrode" else "yes"}) (on_board yes) (dnp no) (uuid {sf})',
            prop("Reference", ref, x, y - offset),
            prop("Value", p["value"], x, y + offset),
            prop("Footprint", lib_name(p), x, y, True),
            prop("Datasheet", "", x, y, True),
        ]
        for nr, *_ in pins:
            buf.append(f'(pin "{nr}" (uuid {uid(title + ref + nr + "pin")}))')
        buf.append(f'(instances (project "{title}" (path "/{root}" (reference "{ref}") (unit 1)))))')
        for nr, _, px, py, face in pins:
            pin = next(k for k in p["pads"] if k["pin"] == nr)
            point = coords((x + px, y - py))
            key = uid(title + ref + "net" + nr)
            if not pin["net"]:
                buf.append(f"(no_connect (at {point}) (uuid {key}))")
                continue
            net = pin["net"]
            sp = "right" if face == 0 else "left"
            if kind == "D35" and nr == "1":
                continue
            if kind in ("MX", "Choc", "Socket") and nr == "2":
                buf.append(
                    f"(wire (pts (xy {point}) (xy {coords((x + 7.62, y))})) (stroke (width 0) (type default)) (uuid {uid(key + 'wire')}))"
                )
                sp = "left"
                # Label at start rather than the middle of a segment.
                point = coords((x + 5.08, y))
            buf.append(
                f"(label {q(net)} (at {point} {180 if sp == 'right' else 0}) (effects (font (size 0.95 0.95)) (justify {'right' if sp == 'right' else 'left'} bottom)) (uuid {key}))"
            )
    start = f'(kicad_sch (version 20231120) (generator "cedar") (uuid {root}) (paper "{paper}") (title_block (title "{title}") (rev "{rev}") (company "Cedar Keys") (comment 1 "Prototype  /  Validate before manufacture"))'
    (folder / (title + ".kicad_sch")).write_text(
        "\n".join(
            [start, "(lib_symbols"]
            + list(libs.values())
            + [")"]
            + buf
            + ['(sheet_instances (path "/" (page "1"))) (embedded_fonts no))']
        ).replace(" (embedded_fonts no)", "")
        + "\n"
    )
    (folder / "Cedar.kicad_sym").write_text(
        '(kicad_symbol_lib (version 20231120) (generator "cedar")\n'
        + "\n".join(l.replace('(symbol "Cedar:', '(symbol "', 1) for l in libs.values())
        + ")\n"
    )
    (folder / "sym-lib-table").write_text(
        '(sym_lib_table (version 7) (lib (name "Cedar")(type "KiCad")(uri "${KIPRJMOD}/Cedar.kicad_sym")(options "")(descr "Cedar project symbols")))\n'
    )


if __name__ == "__main__":
    schematic(json.loads((HERE / "design.json").read_text()), HERE / "kicad", "Cedar48")
