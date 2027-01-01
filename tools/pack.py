"""Assemble one hardware kit and one firmware-only ZIP per model. No repo metadata or personal paths."""

import hashlib, zipfile, json, shutil
from profiles import PROFILES, ROOT, hardware
from engine import validate
from variants import HALVES

fw = ROOT / "firmware"
web = ROOT / "docs"
target = web / "downloads"
elec = ROOT / "hardware/electrical/projects"
mech = ROOT / "hardware/mechanical"


def payload(tag):
    paths = {}
    for fn in ["code.py", "engine.py", "scanner.py"]:
        paths["CIRCUITPY/" + fn] = fw / fn
    for fn in ["hardware.py", "keymap.json"]:
        paths["CIRCUITPY/" + fn] = fw / "profiles" / tag / fn
    validate(json.loads(paths["CIRCUITPY/keymap.json"].read_text()), tag, hardware(tag)["key_count"])
    return paths


def package(archive, paths):
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name, p in sorted(paths.items()):
            if p.is_symlink() or not p.is_file():
                raise ValueError(p)
            info = zipfile.ZipInfo(name, (2026, 12, 30, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, p.read_bytes())
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:
            raise ValueError(archive)
        for name, p in paths.items():
            if z.read(name) != p.read_bytes():
                raise ValueError(name)


def kit(tag):
    nr, nc, family = PROFILES[tag]
    assets = {name: ROOT / name for name in ["LICENSE", "BUILD.md", "BUILD.zh-TW.md"]}
    assets["optional/bench.py"] = fw / "bench.py"
    assets[tag + "-fit.pdf"] = target / (tag + "-fit.pdf")
    assets["preview.png"] = web / "images" / (tag + ".png")
    if family == "Ergo":
        for name in ("GROVE42.md", "GROVE42.zh-TW.md"):
            assets[name] = ROOT / name
        assets["Grove42-layout.pdf"] = target / "Grove42-layout.pdf"
        assets["Grove42-profile.pdf"] = target / "Grove42-profile.pdf"
        for form in ["STEP", "STL"]:
            sample = mech / form / ("grove42_sample." + form.lower())
            assets["mechanical/" + sample.name] = sample
        for picture in ["Grove42-detail.png", "Grove42-sample.png"]:
            assets[picture] = web / "images" / picture
        assets["optional/keymap-mac.json"] = fw / "profiles" / tag / "keymap-mac.json"
        assets["Grove42-tilt.png"] = web / "images" / "Grove42-tilt.png"
        assets["preview/Grove42-assembly.step"] = mech / "Review/grove42_assembly.step"
    for board in HALVES.get(tag, [tag]):
        project = elec / board
        for item in project.rglob("*"):
            if (
                item.is_file()
                and item.suffix
                in {
                    ".kicad_pro",
                    ".kicad_sch",
                    ".kicad_pcb",
                    ".kicad_mod",
                    ".kicad_sym",
                    ".json",
                    ".zip",
                    ".csv",
                    ".pdf",
                }
                or item.name in ("fp-lib-table", "sym-lib-table")
            ):
                assets["electronics/" + item.relative_to(elec).as_posix()] = item
        case = (
            board.lower()
            if family in ("Split", "Classic", "Ergo") or tag == "Flux61"
            else "cedar" + str(nr * nc)
        )
        for fmt in ("STEP", "STL"):
            names = [case + "_tray"]
            if family == "Ergo":
                names.extend([case + "_rise05", case + "_rise10"])
            if fmt == "STL" and (family == "Classic" or tag == "Flux61"):
                names.extend([case + "_" + s for s in ("left", "middle", "right")])
            if family not in ("Touch", "Classic"):
                names += [("breeze48" if family == "Choc" else case) + "_plate"]
            if fmt == "STL" and nc == 12 and family not in ("Split", "Ergo"):
                names += [case + "_left", case + "_right"]
            for n in names:
                file = mech / fmt / (n + "." + fmt.lower())
                assets["mechanical/" + file.name] = file
        if family not in ("Touch", "Classic"):
            cut = mech / "DXF" / (("breeze48" if family == "Choc" else case) + "_cut.dxf")
            assets["mechanical/" + cut.name] = cut
    return assets


def main():
    target.mkdir(exist_ok=True)
    sample = target / "Grove42-sample.stl"
    shutil.copyfile(mech / "STL/grove42_sample.stl", sample)
    expected = [target / "Grove42-layout.pdf", target / "Grove42-profile.pdf", sample]
    for tag in PROFILES:
        expected.append(target / (tag + "-fit.pdf"))
        firmware = payload(tag)
        files = dict(kit(tag), **{"firmware/" + name: p for name, p in firmware.items()})
        if tag == "Grove42":
            # The parts that replace a Rev C shell. Keep soldered parts and plates intact.
            replacement = {
                k: v
                for k, v in files.items()
                if (
                    k.startswith("mechanical/") and k.endswith((".step", ".stl")) and "_plate." not in k
                )
                or k
                in (
                    "GROVE42.md",
                    "GROVE42.zh-TW.md",
                    "Grove42-profile.pdf",
                    "Grove42-layout.pdf",
                    "Grove42-sample.png",
                    "Grove42-detail.png",
                    "Grove42-tilt.png",
                    "preview.png",
                    "LICENSE",
                )
            }
            replacement["README.txt"] = ROOT / "Grove42-upgrade.txt"
            archive = target / "Grove42-shells.zip"
            package(archive, replacement)
            expected.append(archive)
        firmware["LICENSE"] = ROOT / "LICENSE"
        for suffix, z in [("firmware", firmware), ("kit", files)]:
            fn = target / (tag + "-" + suffix + ".zip")
            package(fn, z)
            expected.append(fn)
        print(tag, "verified", len(files), "kit entries")
    h = (web / "index.html").read_text()
    for path in ("arc.html", "flex.html", "slide.html", "snap.html", "downloads/"):
        h = h.replace('href="' + path, 'href="https://bally65.github.io/cedar-keyboards/' + path)
    h = h.replace(
        '<link rel="stylesheet" href="studio.css">',
        "<style>" + (web / "studio.css").read_text() + "</style>",
    )
    h = h.replace(
        '<script src="data.js?rev=g"></script>',
        "<script>window.CEDAR_OFFLINE=true;\n" + (web / "data.js").read_text() + "</script>",
    )
    h = h.replace(
        '<script src="grove.js?rev=g"></script>',
        "<script>\n" + (web / "grove.js").read_text() + "</script>",
    )
    h = h.replace(
        '<script src="studio.js?rev=g"></script>',
        "<script>\n" + (web / "studio.js").read_text() + "</script>",
    )
    h = h.replace(
        "<!doctype html>", "<!doctype html>\n<!--\n" + (ROOT / "LICENSE").read_text().strip() + "\n-->"
    )
    f = target / "Cedar-Keys-Offline.html"
    f.write_text(h)
    expected.append(f)
    from arc_pack import build_arc

    from flex_pack import build_flex

    expected.extend(build_arc(package, kit, payload))
    expected.extend(build_flex(package, payload))
    from snap_pack import build_snap

    from typec_pack import build_typec

    expected.extend(build_typec(package))
    expected.extend(build_snap(package))
    from slide_pack import build_slide

    expected.extend(build_slide(package))
    from reach_pack import build_reach

    expected.extend(build_reach(package))
    from glide_pack import build_glide

    expected.extend(build_glide(package))
    (target / "SHA256SUMS").write_text(
        "".join(
            hashlib.sha256(n.read_bytes()).hexdigest() + "  " + n.name + "\n" for n in sorted(expected)
        )
    )


if __name__ == "__main__":
    main()
