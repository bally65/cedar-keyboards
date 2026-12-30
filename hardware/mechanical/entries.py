"""Regenerate the thin standalone CAD entrypoints in src/."""

from pathlib import Path

src = Path(__file__).parent / "src"


def entry(name, tag, expr, formats):
    name = name.lower()
    types = ", ".join(formats)
    lines = ["from cadgen import " + types, "from geometry import params, tray, plate, outline", "", ""]
    if tag.startswith("Grove"):
        lines[1] = "from geometry import params, tray, plate, outline, cradle"
    if name == "grove42_sample":
        lines[1] = "from geometry import sample"
    for k in formats:
        lines.append(f'@{k}(out="../{k.upper()}/{name}.{k}")')
    lines += [
        f"def {name}():",
        "    return " + expr.replace("TAG", repr(tag)),
        "",
        "",
        'if __name__ == "__main__":',
        f"    {name}()",
        "",
    ]
    (src / (name + ".py")).write_text("\n".join(lines))


for tag in ["Cedar12", "Cedar16", "Cedar48", "Cedar60", "Cedar72", "Breeze48", "Duo48L", "Duo48R"]:
    entry(tag + "_plate", tag, "plate(TAG)", ["step"])
    entry(tag + "_cut", tag, "outline(params(TAG))", ["dxf"])
    if tag.startswith(("Cedar", "Duo")):
        entry(tag + "_tray", tag, "tray(TAG)", ["step", "stl"])
        if tag in ("Cedar48", "Cedar60", "Cedar72"):
            for side in ("left", "right"):
                entry(tag + "_" + side, tag, f'tray(TAG, "{side}")', ["stl"])

entry("flux61_plate", "Flux61", "plate(TAG)", ["step"])
entry("flux61_cut", "Flux61", "outline(params(TAG))", ["dxf"])

for tag in ["Classic61", "Classic87", "Classic104", "Flux61"]:
    entry(tag + "_tray", tag, "tray(TAG)", ["step"])
    for side in ("left", "middle", "right"):
        entry(tag + "_" + side, tag, f'tray(TAG, "{side}")', ["stl"])


for tag in ("Grove42L", "Grove42R"):
    entry(tag + "_plate", tag, "plate(TAG)", ["step"])
    entry(tag + "_tray", tag, "tray(TAG)", ["step"])
    entry(tag + "_cut", tag, "outline(params(TAG))", ["dxf"])
    for rise in (5, 10):
        entry(tag + f"_rise{rise:02d}", tag, f"cradle(TAG,{rise})", ["step"])

entry("grove42_sample", "Grove42L", "sample()", ["step"])


# Non-planar switch seats are true solids, so there are no planar DXFs here.
def arc_entry(name, func, expr):
    lines = ["from cadgen import step", "from arc_design import " + func]
    if "params(" in expr:
        lines.append("from geometry import params")
    lines += [
        "",
        "",
        f'@step(out="../Arc/STEP/{name}.step")',
        f"def {name}():",
        "    return " + expr,
        "",
        "",
        'if __name__ == "__main__":',
        f"    {name}()",
        "",
    ]
    (src / (name + ".py")).write_text("\n".join(lines))


from src.arc_layout import STEMS, STRIPS, THUMB_TRIALS

for side in ("L", "R"):
    arc_entry("grove42" + side.lower() + "_arc", "deck", 'deck(params("Grove42' + side + '"))')
for stem, opening in STEMS.items():
    arc_entry(stem, "keycap", f"keycap({opening})")
for trial, col in STRIPS.items():
    arc_entry(trial, "gauge_plate", f'gauge_plate(params("Grove42L"),{col})')
for trial, hand in THUMB_TRIALS.items():
    arc_entry(trial, "gauge_plate", f'gauge_plate(params("Grove42{hand}"),None)')
arc_entry("arc_fit", "stem_gauge", "stem_gauge()")

arc_entry("arc_lift", "boost", "boost()")
