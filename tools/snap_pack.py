"""Package the matched Snap stack, separate from flat, hand-wired and soldered versions."""

import base64
from typec_pack import payload as native
from flex_pack import ROOT, WEB, DEST, MECH, SITE, builder as flex_sources

SNAP = ROOT / "hardware/snap"
NAME = "Grove42-Snap-"
MANUALS = ("SNAP.md", "SNAP.zh-TW.md", "TYPEC.md", "TYPEC.zh-TW.md")
BUILD_DOCS = ("ORDER.md", "QC.csv", "Snap-BOM.csv")
PRINTS = ["snap_shim", *[f"snap_{s}_{n}" for s in "lr" for n in ("deck", "bed", "grid", "lid")]]
BROWSER = ["snap-data.js", "flex-core.js", "snap-core.js", "snap-view.js", "snap-ui.js"]


def offline():
    page = (WEB / "snap.html").read_text()
    for prefix in (
        "./?model=",
        "downloads/",
        "gallery.html",
        "slide.html",
        "arc.html",
        "flex.html",
        "three-LICENSE.txt",
    ):
        page = page.replace('href="' + prefix, 'href="' + SITE + prefix)
    for style in ("flex", "snap"):
        page = page.replace(
            f'<link rel="stylesheet" href="{style}.css">',
            "<style>\n" + (WEB / (style + ".css")).read_text() + "</style>",
        )
    for src in BROWSER:
        body = (WEB / src).read_text().replace("</script", "<\\/script")
        page = page.replace(f'<script src="{src}"></script>', "<script>\n" + body + "</script>")
    for name in ("swap", "assembly", "module", "foil", "cover"):
        path = "images/" + NAME + name + ".png"
        encoded = base64.b64encode((WEB / path).read_bytes()).decode("ascii")
        page = page.replace(
            'src="' + path + '"', f'src="data:image/png;base64,{encoded}" data-poster="{name}"'
        )
    rear = "images/Grove42-Snap-ports.png"
    uri = "data:image/png;base64," + base64.b64encode((WEB / rear).read_bytes()).decode("ascii")
    page = page.replace('href="' + rear + '"', 'download="Grove42-Snap-ports.png" href="' + uri + '"')
    prefix = '<script>window.SnapImages=Object.fromEntries(Array.from(document.querySelectorAll("[data-poster]"),image=>[image.dataset.poster,image.src]));</script>'
    page = page.replace("<script>\nconst SNAP=", prefix + "<script>\nconst SNAP=")
    page = page.replace(
        "<head>",
        "<head>\n<!--\n"
        + (ROOT / "LICENSE").read_text()
        + "\n"
        + (WEB / "three-LICENSE.txt").read_text()
        + "-->\n",
    )
    assert all(
        t not in page for t in ("<script src=", 'src="images/', 'rel="stylesheet"', 'href="downloads/')
    )
    assert page.count("data:image/png;base64,") == 6 and "window.SnapImages=" in page
    output = DEST / (NAME + "Offline.html")
    output.write_text(page)
    return output


def builder():
    sources = {
        name: path
        for name, path in flex_sources().items()
        if not name.startswith("FLEX")
        and not name.startswith("hardware/flex/")
        or name.startswith(("hardware/flex/src/", "hardware/flex/checks/"))
    }
    sources.update({n: ROOT / n for n in MANUALS})
    sources.update({"hardware/snap/" + n: SNAP / n for n in (*BUILD_DOCS, "build.py")})
    for d in ("src", "checks"):
        for path in (SNAP / d).glob("*.py"):
            sources[path.relative_to(ROOT).as_posix()] = path
    sources["tools/compare.py"] = ROOT / "tools/compare.py"
    sources["Grove42-Arc-fit.json"] = SNAP / "Grove42-Arc-fit.json"
    sources["START.txt"] = SNAP / "BUILDER.txt"
    return sources


def print_files():
    files = {}
    for fmt in ["STL", "STEP"]:
        for directory, parts in (
            (SNAP / "CAD", PRINTS),
            (MECH, [f"grove42{s}_{n}" for s in "lr" for n in ("tray", "rise05", "rise10")]),
            (MECH / "Arc", ["arc_fit", "arc_cap117", "arc_cap120", "arc_cap125", "arc_lift"]),
        ):
            for stem in parts:
                filename = stem + "." + fmt.lower()
                files["mechanical/" + fmt + "/" + filename] = directory / fmt / filename
    return files


def factory_files():
    files = {}
    for hand in "LR":
        dest = "Grove42Snap" + hand
        for path in (SNAP / "projects" / dest).rglob("*"):
            if path.is_file() and (
                path.suffix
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
                or path.name in ("fp-lib-table", "sym-lib-table")
            ):
                files["electronics/" + path.relative_to(SNAP / "projects").as_posix()] = path
        for name in ("geometry-notes.json", "netlist.txt"):
            files[f"review/{dest}/" + name] = SNAP / "reference" / dest / name
        fpc = f"snap_{hand.lower()}_fpc.step"
        files["review/" + fpc] = SNAP / "CAD/STEP" / fpc
    for name in ("assembly-check.json", "verified.json"):
        files["review/" + name] = SNAP / "CAD" / name
    for name in ("sweep.json", "reproduced.json"):
        files["review/" + name] = SNAP / "checks" / name
    for name in ("accept.py", "verify_ready.py", "measurements.csv", "fit_screen.py"):
        files["factory/" + name] = SNAP / "factory" / name
    files.update({"firmware/" + name: p for name, p in native("Grove42").items()})
    return files


def build_snap(package):
    page = offline()
    result = [page]
    notes = {n: ROOT / n for n in ("LICENSE", *MANUALS)}
    for suffix in ("quick", "guide"):
        path = DEST / (NAME + suffix + ".pdf")
        result.append(path)
        notes[path.name] = path
    notes.update({n: SNAP / n for n in (*BUILD_DOCS, "Grove42-Arc-fit.json")})

    def save(tag, z):
        path = DEST / (NAME + tag + ".zip")
        assert not any(
            n.endswith((".kicad_prl", ".dxf")) or "FlexL" in n or "FlexR" in n or "wire-map" in n
            for n in z
        )
        package(path, z)
        result.append(path)
        print("Snap", tag, len(z), "entries verified", flush=True)
        return path

    src = save("builder", builder())
    prints = print_files()
    save("print", {**notes, **prints})
    fab = {**notes, **factory_files(), **prints}
    save("factory", fab)
    save(
        "kit",
        {
            **fab,
            src.name: src,
            page.name: page,
            "Cedar-Keys-Offline.html": DEST / "Cedar-Keys-Offline.html",
            "three-LICENSE.txt": WEB / "three-LICENSE.txt",
            "review/grove42_snap.step": SNAP / "CAD/STEP/grove42_snap.step",
            "preview.png": WEB / "images/Grove42-Snap-assembly.png",
            "optional/keymap-mac.json": ROOT / "firmware/profiles/Grove42/keymap-mac.json",
            "optional/bench.py": ROOT / "firmware/bench.py",
        },
    )
    return result
