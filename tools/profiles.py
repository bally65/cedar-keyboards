"""Compile one profile per physical board, with an identical contract for the offline editor."""

import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "firmware"), str(ROOT / "hardware/electrical")]
from variants import PROFILES, profile
from engine import MODS, SIMPLE, SHIFTED, validate


def flex_dimensions(snap=False):
    """Read laser path centerlines. KiCad job extents include the 0.05 mm plot stroke."""
    from zipfile import ZipFile
    import re

    dest = ROOT / ("hardware/snap" if snap else "hardware/flex")
    parts = json.loads((dest / "CAD/verified.json").read_text())["parts"]
    results = []
    for s in "LR":
        name = ("Grove42Snap" if snap else "Grove42Flex") + s
        with ZipFile(dest / "projects" / name / (name + "-fab.zip")) as z:
            layer = z.read(name + "-Edge_Cuts.gbr")
            job = json.loads(z.read(name + "-job.gbrjob"))["GeneralSpecs"]
        if b"%FSLAX46Y46*%" not in layer or b"%MOMM*%" not in layer:
            raise ValueError("Use metric KiCad profile Gerbers with six decimal places")
        coords = re.findall(rb"^X(-?[0-9]+)Y(-?[0-9]+)D0[12][*]", layer, re.M)
        extent = [
            round((max(vals) - min(vals)) / 1e6, 2)
            for col in zip(*coords)
            if (vals := list(map(int, col)))
        ]
        if len(extent) != 2:
            raise ValueError("Missing profile coordinates")
        results.append(
            dict(
                flat=extent,
                thickness=job["BoardThickness"],
                deck=parts["snap_" + s.lower() + "_deck" if snap else "grove42" + s.lower() + "_upper"][
                    "size_mm"
                ][:2],
            )
        )
    if snap:
        return dict(zip("LR", results))
    if results[0] != results[1]:
        raise ValueError("Check each stock hand separately")
    return results[0]


def defaults(tag):
    nr, nc, fam = PROFILES[tag]
    count = nr * nc
    if fam == "Ergo":
        count = 42
        base = " ".join(k["code"] for k in profile(tag)["ergokeys"])
        lower = """GRAVE 1 2 3 4 5   6 7 8 9 0 TRNS
            CAPS EXCL AT HASH DOLLAR PERCENT    CARET AMP STAR LP RP BSL
            TRNS LB RB MINUS EQUAL PIPE    LC RC UNDER PLUS TILDE TRNS
            TRNS TAB TRNS   TRNS DEL TRNS"""
        upper = """F1 F2 F3 F4 F5 F6   F7 F8 F9 F10 F11 F12
            TRNS HOME LEFT DOWN UP RIGHT    LEFT DOWN UP RIGHT END PRT
            TRNS CTRL+Z CTRL+X CTRL+C CTRL+V PGDN   PGUP INS LT GT QMARK TRNS
            TRNS TRNS TRNS   TRNS DEL TRNS"""
    elif fam == "Classic" or tag == "Flux61":
        keys = [k["code"] for k in profile(tag)["keys"]]
        count = len(keys)
        nav = {
            "ESC": "GRAVE",
            "BSP": "DEL",
            "H": "LEFT",
            "J": "DOWN",
            "K": "UP",
            "L": "RIGHT",
            "U": "HOME",
            "I": "PGUP",
            "O": "PGDN",
            "P": "END",
            "T": "INS",
            "Y": "PRT",
            "RALT": "RGUI",
            "RCTRL": "APP",
        }
        nav.update({s: "F" + str(i + 1) for i, s in enumerate("1234567890")})
        nav.update({"MINUS": "F11", "EQUAL": "F12"})
        shortcuts = {s: "CTRL+" + s for s in "AZXCVSFPRT"}
        shortcuts.update(
            {
                "ESC": "TILDE",
                "Q": "ALT+F4",
                "TAB": "CTRL+TAB",
                "BSP": "CTRL+BSP",
                "W": "CTRL+W",
                "D": "CTRL+D",
                "H": "HOME",
                "L": "END",
                "J": "PGDN",
                "K": "PGUP",
            }
        )
        base = " ".join(keys)
        lower = " ".join(nav.get(s, "TRNS") for s in keys)
        upper = " ".join(shortcuts.get(s, "TRNS") for s in keys)
    elif nc == 4:
        if nr == 3:
            base = "CTRL+Z CTRL+X CTRL+C CTRL+V CTRL+S CTRL+F CTRL+A CTRL+P FN1 TAB ENTER FN2"
            lower = "F1 F2 F3 F4 F5 F6 F7 F8 TRNS F9 F10 TRNS"
            upper = "HOME UP END PGUP LEFT DOWN RIGHT PGDN TRNS DEL BSP TRNS"
        else:
            base = "7 8 9 FN1 4 5 6 FN2 1 2 3 BSP 0 DOT EQUAL ENTER"
            lower = "LP RP SLASH TRNS HOME UP STAR TRNS LEFT DOWN RIGHT MINUS TRNS TRNS PLUS ENTER"
            upper = "N7 N8 N9 TRNS N4 N5 N6 TRNS N1 N2 N3 NUM N0 NDOT NADD NENTER"
    else:
        base = """TAB Q W E R T Y U I O P BSP
        ESC A S D F G H J K L SEMI ENTER
        SHIFT Z X C V B N M COMMA DOT UP SLASH
        CTRL GUI ALT FN1 SPACE SPACE FN2 QUOTE LEFT DOWN RIGHT DEL"""
        lower = """GRAVE 1 2 3 4 5 6 7 8 9 0 TRNS
        CAPS EXCL AT HASH DOLLAR PERCENT CARET AMP STAR LP RP TRNS
        TRNS TILDE UNDER MINUS PLUS EQUAL LB RB LC RC PGUP PIPE
        TRNS TRNS TRNS TRNS TRNS TRNS TRNS BSL HOME PGDN END INS"""
        upper = """F1 F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12
        TRNS CTRL+A CTRL+S CTRL+D CTRL+F CTRL+G LEFT DOWN UP RIGHT COLON TRNS
        TRNS CTRL+Z CTRL+X CTRL+C CTRL+V CTRL+B CTRL+N CTRL+M LT GT PGUP QMARK
        TRNS TRNS TRNS TRNS TRNS TRNS TRNS DQUOTE HOME PGDN END PRT"""
        if nr >= 5:
            base = "GRAVE 1 2 3 4 5 6 7 8 9 0 MINUS " + base
            lower = "TILDE EXCL AT HASH DOLLAR PERCENT CARET AMP STAR LP RP UNDER " + lower
            upper = "ESC TRNS TRNS TRNS TRNS TRNS TRNS TRNS TRNS TRNS TRNS EQUAL " + upper
        if nr >= 6:
            base = "F1 F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12 " + base
            lower = "HOME END PGUP PGDN LEFT RIGHT UP DOWN INS DEL BSP PRT " + lower
            upper = "CAPS TRNS TRNS TRNS TRNS TRNS TRNS TRNS TRNS TRNS TRNS PAUSE " + upper
    data = {
        "schema": 1,
        "model": tag,
        "layers": [s.split() for s in (base, lower, upper)],
        "hall": {"press": 48, "release": 31, "rapid": False, "delta": 12},
    }
    return validate(data, tag, count)


def hardware(tag):
    p = profile(tag)
    controller = "raspberry_pi_pico" if p.get("keys") else "adafruit_kb2040"
    if p.get("touch_pins"):
        return dict(
            model=tag,
            board_id=controller,
            analog=False,
            touch_pins=p["touch_pins"],
            key_count=len(p["touch_pins"]),
        )
    extra = {}
    if p.get("keys") or p.get("ergokeys"):
        lookup = [-1] * (len(p["row_pins"]) * len(p["column_pins"]))
        for i, k in enumerate(p.get("ergokeys") or p["keys"]):
            if lookup[k["scan"]] != -1:
                raise ValueError("ambiguous key position")
            lookup[k["scan"]] = i
        extra["scan_map"] = lookup
    return dict(
        model=tag,
        board_id=controller,
        row_pins=p["row_pins"],
        column_pins=p["column_pins"],
        analog=p["analog"],
        key_count=p.get("key_count", p["rows"] * p["columns"]),
        **extra,
    )


def main():
    models = {}
    for tag in PROFILES:
        p = profile(tag)
        k = defaults(tag)
        folder = ROOT / "firmware" / "profiles" / tag
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "hardware.py").write_text(
            "# Generated by tools/profiles.py. Verify the printed PCB ID before loading.\nHW = "
            + repr(hardware(tag))
            + "\n"
        )
        (folder / "keymap.json").write_text(json.dumps(k, indent=2) + "\n")
        if tag == "Grove42":
            mac = json.loads(json.dumps(k))
            mac["layers"] = [
                [
                    "GUI"
                    if name == "CTRL"
                    else "CTRL"
                    if name == "GUI"
                    else name.replace("CTRL+", "GUI+")
                    for name in layer
                ]
                for layer in k["layers"]
            ]
            validate(mac, tag, 42)
            (folder / "keymap-mac.json").write_text(json.dumps(mac, indent=2) + "\n")
        models[tag] = {
            "hw": hardware(tag),
            "keymap": k,
            "rows": p["rows"],
            "columns": p["columns"],
            "family": p["family"],
            "w": p["width_mm"],
            "h": p["height_mm"],
            "xy": p["first_center"],
            "pitch": p["unit_mm"],
            "mounts": p["mounts"],
            "ctrl": p["controller_center_x"],
            "thickness": p["pcb_mm"],
        }
        if "keys" in p:
            models[tag]["positions"] = p["keys"]
        if p["family"] == "Ergo":
            from grove import rounds

            sys.path.insert(0, str(ROOT / "hardware/mechanical/src"))
            import palm, math, arc_layout

            measured = json.loads((ROOT / "hardware/mechanical/checks/results.json").read_text())
            models[tag]["desk"] = measured["desk_bounds"]
            models[tag]["flex"] = flex_dimensions()
            models[tag]["snap"] = flex_dimensions(snap=True)

            # Position and slope along the same design profile used by the solids.
            def sample(t):
                h = 0.0001
                grade = (palm.profile(t + h) - palm.profile(t - h)) / (2 * h)
                return [round(palm.profile(t), 5), round(math.degrees(math.atan(grade)), 3)]

            models[tag]["contour"] = [sample(4 + i / 8) for i in range(257)]

            # Project Arc finger contacts. Matrix order and physical PCB pads are unchanged.
            models[tag]["positions"] = [
                dict(k, x=round(q["contact"][0], 4), y=round(p["height_mm"] - q["contact"][1], 4))
                for k, q in zip(p["ergokeys"], arc_layout.locations(p))
            ]
            models[tag]["halves"] = {
                side: dict(
                    outline=rounds(profile(tag + side)),
                    palm=[
                        [a, round(p["height_mm"] - b, 4)] for a, b in palm.boundary(profile(tag + side))
                    ],
                    mounts=profile(tag + side)["mounts"],
                    link=profile(tag + side)["link_x"],
                )
                for side in ("L", "R")
            }
    blob = {"models": models, "simple": SIMPLE, "mods": MODS, "shifted": SHIFTED}
    (ROOT / "docs/data.js").write_text(
        "// Generated from the electronics profiles and USB engine.\nconst CEDAR = "
        + json.dumps(blob, separators=(",", ":"))
        + ";\n"
    )
    print("Built", len(models), "firmware profiles.")


if __name__ == "__main__":
    main()
