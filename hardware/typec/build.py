"""Native USB-C variants. No USB traces on a switch carrier. Ship two upright Duo24C copies."""

from pathlib import Path
import sys, math, csv

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "electrical"))
from board import generate
from export import build, require
from classic import verify_classic
from staggered_hall import verify_flux61
from verify import geometry_checks

PICO = ("Classic61", "Classic87", "Classic104", "Flux61")
PLUS = "Waveshare RP2040-Plus 16MB"
DUO = "Duo24C"


def strip_link():
    """Reuse the Duo right case on both hands. Remove every J1 pad and trace.
    Renumber local pairs row-major 1..24. The two different scan maps set handedness.
    """
    b = generate("Duo48R")
    f = b["config"]
    f.pop("half")
    f.update(id="duo24c-revG", column_pins=f["column_pins"][6:], usb="KB2040", handedness="firmware")
    b["parts"] = [p for p in b["parts"] if p["kind"] != "Link"]

    def local(n):
        r, c = divmod(n - 1, 12)
        assert c >= 6 and 0 <= r < 4
        return r * 6 + c - 5

    def net(s):
        if s.startswith("K"):
            return "K%02d" % local(int(s[1:]))
        if s.startswith("C"):
            return "C" + str(int(s[1:]) - 6) if int(s[1:]) >= 6 else ""
        return s

    for part in b["parts"]:
        if part["kind"] in ("MX", "D35"):
            stem = "SW" if part["kind"] == "MX" else "D"
            part["ref"] = stem + str(local(int(part["ref"][len(stem) :])))
        for pad in part["pads"]:
            pad["net"] = net(pad["net"])
    b["traces"] = [t for t in b["traces"] if net(t["net"])]
    for t in b["traces"]:
        t["net"] = net(t["net"])
        if t["net"].startswith("R") and t["points"][0][0] == 8:
            p = t["points"]
            start = next(i for i, pt in enumerate(p) if abs(pt[0] - 36.01) < 0.0001)
            t["points"] = p[start:]
    for v in b["vias"]:
        v["net"] = net(v["net"])
        require(v["net"], "Unassigned via")
    return b


def duo_check(b):
    from shapely import box

    f = b["config"]
    parts = {p["ref"]: p for p in b["parts"]}
    require(len(parts) == 54 and "J1" not in parts, "active half, no passive header")
    u1 = parts["U1"]["pads"]
    expected = {str(i + 8): "C" + str(i) for i in range(6)}
    expected.update({str(23 + i): "R" + str(i) for i in range(4)})
    require({p["pin"]: p["net"] for p in u1 if p["net"]} == expected, "local pin map")
    for i in range(24):
        r, c = divmod(i, 6)
        sw, d = parts["SW" + str(i + 1)], parts["D" + str(i + 1)]
        need = ["C" + str(c), "K%02d" % (i + 1), "K%02d" % (i + 1), "R" + str(r)]
        require(
            [a["net"] for ele in [sw, d] for a in ele["pads"] if a["net"]] == need,
            (sw["ref"], "circuit"),
        )
        require(math.dist(sw["center"], [32.2 + c * 19.05, 25 + r * 19.05]) < 1e-4, "center")
    return geometry_checks(b, box(3, 3, f["width_mm"] - 3, f["height_mm"] - 3).buffer(3), parts, 24)


def plus(model):
    obj = generate(model)
    obj["config"].update(usb=PLUS, id=model.lower() + "c-revG")
    unit = next(p for p in obj["parts"] if p["ref"] == "U1")
    require(unit["kind"] == "Pico" and len(unit["pads"]) == 40, "Pico footprint")
    unit.update(value="RP2040-Plus 16MB", fp="RP2040_Plus_USB_C")
    for pad in unit["pads"]:
        i = int(pad["pin"])
        x = obj["config"]["controller_center_x"] + (-8.89 if i <= 20 else 8.89)
        y = 1.90 + 2.54 * (i - 1 if i <= 20 else 40 - i)
        require(math.dist((pad["x"], pad["y"]), (x, y)) < 1e-5, ("header pitch", i))
    return obj


def prepare(b, folder, tag):
    for path in [folder / (tag + ".kicad_sch"), folder / (tag + ".kicad_pcb")]:
        text = (
            path.read_text()
            .replace("REV B", "REV G")
            .replace("REV A", "REV G")
            .replace("Rev B", "Rev G")
            .replace("Rev A", "Rev G")
            .replace('(rev "B")', '(rev "G")')
            .replace('(rev "A")', '(rev "G")')
        )
        text = (
            text.replace('"Pico RP2040"', '"RP2040-Plus"')
            .replace("USB at top. Pico RP2040.", "USB-C at top. RP2040-Plus 16MB.")
            .replace("USB at top. Original RP2040 Pico,", "USB-C at top. RP2040-Plus 16MB,")
        )
        if path.suffix == ".kicad_pcb":
            text = text.replace(tag + "    REV G", tag + " G").replace(
                tag + "   /   REV G", tag + " / G"
            )
        if tag == DUO:
            text = text.replace(
                "USB at top. The KB2040 supplies power. See hardware notes for assembly and tests.",
                "USB-C at top. Build two matching boards. Fit a KB2040 on each. No ribbon. Load L and R separately.",
            )
        path.write_text(text)
    path = folder / "BOM.csv"
    with path.open() as f:
        rows = list(csv.reader(f))
    if tag != DUO:
        for row in rows:
            if row[0] == "U1":
                row[2] = PLUS + " USB-C toward back. No battery."
            if row[0] == "Headers":
                row[2] = "1x20 2.54 mm pitch. Row separation 17.78 mm."
    rows.append(["USB-C", 1, "Factory-terminated USB-C data cable per PCB"])
    with path.open("w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


def main():
    for name in (DUO, *PICO):
        board = strip_link() if name == DUO else plus(name)
        check = duo_check if name == DUO else verify_flux61 if name == "Flux61" else verify_classic
        build(
            name if name == DUO else name + "C",
            board=board,
            projects=HERE / "projects",
            validator=check,
            prepare=prepare,
        )


if __name__ == "__main__":
    main()
