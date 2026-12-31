"""Distribute matching Flex files, keeping the two non-Flex mounting stacks separate."""

from pathlib import Path
import base64

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "docs"
DEST = WEB / "downloads"
FLEX = ROOT / "hardware/flex"
MECH = ROOT / "hardware/mechanical"
SITE = "https://bally65.github.io/cedar-keyboards/"


def offline():
    page = (WEB / "flex.html").read_text()
    for prefix in ("./?model=", "downloads/", "gallery.html", "arc.html", "three-LICENSE.txt"):
        page = page.replace('href="' + prefix, 'href="' + SITE + prefix)
    page = page.replace(
        '<link rel="stylesheet" href="flex.css">',
        "<style>\n" + (WEB / "flex.css").read_text() + "</style>",
    )
    for src in ["flex-data.js", "flex-core.js", "flex-view.js", "flex-ui.js"]:
        body = (WEB / src).read_text().replace("</script", "<\\/script")
        page = page.replace('<script src="' + src + '"></script>', "<script>\n" + body + "</script>")
    for tail in ["front", "stack", "assembly", "foil"]:
        path = "images/Grove42-Flex-" + tail + ".png"
        uri = "data:image/png;base64," + base64.b64encode((WEB / path).read_bytes()).decode("ascii")
        page = page.replace('src="' + path + '"', 'src="' + uri + '" data-poster="' + tail + '"')
    prefix = '<script>window.FlexImages=Object.fromEntries(Array.from(document.querySelectorAll("[data-poster]"),image=>[image.dataset.poster,image.src]));</script>'
    page = page.replace("<script>\nconst FLEX=", prefix + "<script>\nconst FLEX=")
    page = page.replace(
        "<head>",
        "<head>\n<!--\n"
        + (ROOT / "LICENSE").read_text()
        + "\n"
        + (WEB / "three-LICENSE.txt").read_text()
        + "-->\n",
    )
    assert (
        "<script src=" not in page
        and 'src="images/' not in page
        and page.count("data:image/png;base64,") == 4
        and "window.FlexImages=" in page
    )
    path = DEST / "Grove42-Flex-Offline.html"
    path.write_text(page)
    return path


def builder():
    # Include only the code and shared datum solids the custom geometry command actually needs.
    sources = [
        ROOT / n
        for n in [
            "LICENSE",
            "requirements-design.txt",
            "tools/arc_profile.py",
            "hardware/layout.json",
            "FLEX.md",
            "FLEX.zh-TW.md",
        ]
    ]
    sources.extend([FLEX / n for n in ["build.py", "Flex-BOM.csv", "FAB-NOTES.md"]])
    sources += list((FLEX / "src").glob("*.py")) + list((FLEX / "checks").glob("*.py"))
    sources += list((ROOT / "hardware/electrical").glob("*.py"))
    sources += [ROOT / f"hardware/electrical/projects/Grove42{s}/profile.json" for s in "LR"]
    sources += [
        MECH / "src" / (n + ".py")
        for n in [
            "geometry",
            "palm",
            "arc_layout",
            "arc_design",
            "arc_cap120",
            "grove42l_tray",
            "grove42r_tray",
            "grove42l_rise05",
            "grove42r_rise05",
        ]
    ]
    sources += [MECH / "checks" / n for n in ["arc.py", "arc_mesh.py"]]
    sources += [MECH / "STEP" / ("grove42" + s + "_tray.step") for s in "lr"] + [
        MECH / "Arc/STEP/arc_lift.step"
    ]
    result = {f.relative_to(ROOT).as_posix(): f for f in sources}
    result["Grove42-Arc-fit.json"] = FLEX / "Grove42-Arc-fit.json"
    result["START.txt"] = FLEX / "BUILDER.txt"
    return result


def build_flex(package, payload):
    page = offline()
    result = [page]
    notes = {n: ROOT / n for n in ["LICENSE", "FLEX.md", "FLEX.zh-TW.md"]}
    for tail in ("guide", "paper"):
        q = DEST / ("Grove42-Flex-" + tail + ".pdf")
        result.append(q)
        notes[q.name] = q
    for n in ["FAB-NOTES.md", "Flex-BOM.csv", "Grove42-Arc-fit.json"]:
        notes[n] = FLEX / n

    def save(tag, z):
        fn = DEST / ("Grove42-Flex-" + tag + ".zip")
        package(fn, z)
        result.append(fn)
        print("Flex", tag, len(z), "files verified", flush=True)
        return fn

    source = save("builder", builder())
    board_files = {}
    for hand in "LR":
        name = "Grove42Flex" + hand
        for p in sorted((FLEX / "projects" / name).rglob("*")):
            if p.is_file() and (
                p.suffix
                in {
                    ".kicad_pro",
                    ".kicad_sch",
                    ".kicad_pcb",
                    ".kicad_mod",
                    ".kicad_sym",
                    ".json",
                    ".csv",
                    ".zip",
                    ".pdf",
                }
                or p.name in ("fp-lib-table", "sym-lib-table")
            ):
                board_files["electronics/" + p.relative_to(FLEX / "projects").as_posix()] = p
    for p in (FLEX / "CAD/STEP").glob("*_fpc.step"):
        board_files["review/" + p.name] = p
    save("FPC", {**notes, **board_files})
    print_files = {}
    for form in ["STL", "STEP"]:
        ext = "." + form.lower()
        for stem in ["flex_shim"] + ["grove42" + s + "_" + p for p in ("upper", "lower") for s in "lr"]:
            print_files[f"mechanical/{form}/" + stem + ext] = FLEX / "CAD" / form / (stem + ext)
        for s in "lr":
            for tail in ["tray", "rise05", "rise10"]:
                n = "grove42" + s + "_" + tail + ext
                print_files[f"mechanical/{form}/" + n] = MECH / form / n
        for stem in ["arc_fit", "arc_cap117", "arc_cap120", "arc_cap125", "arc_lift"]:
            print_files[f"mechanical/{form}/" + stem + ext] = MECH / "Arc" / form / (stem + ext)
    save("print", {**notes, **print_files})
    z = {
        **board_files,
        **notes,
        **print_files,
        source.name: source,
        "Cedar-Keys-Offline.html": DEST / "Cedar-Keys-Offline.html",
        page.name: page,
        "three-LICENSE.txt": WEB / "three-LICENSE.txt",
        "review/grove42_flex.step": FLEX / "CAD/STEP/grove42_flex.step",
        "review/assembly-check.json": FLEX / "CAD/assembly-check.json",
        "review/verified.json": FLEX / "CAD/verified.json",
        "review/sweep.json": FLEX / "checks/sweep.json",
        "review/reproduced.json": FLEX / "checks/reproduced.json",
        "preview.png": WEB / "images/Grove42-Flex-assembly.png",
        "optional/bench.py": ROOT / "firmware/bench.py",
        "optional/keymap-mac.json": ROOT / "firmware/profiles/Grove42/keymap-mac.json",
    }
    z.update({"firmware/" + name: p for name, p in payload("Grove42").items()})
    assert not any(
        "_plate." in x or x.endswith(".dxf") or "wire-map.csv" in x or "_arc.stl" in x for x in z
    )
    save("kit", z)
    return result
