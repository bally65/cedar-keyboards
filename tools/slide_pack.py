"""A mechanical add-on with a self-contained setup tool. Keep its trays away from stock parts."""

from flex_pack import ROOT, WEB, DEST, SITE

S = ROOT / "hardware/slide"


def offline():
    page = (WEB / "slide.html").read_text()
    for item in [
        "gallery.html",
        "downloads/",
        "snap.html",
        "arc.html",
        "./?model=",
        "three-LICENSE.txt",
    ]:
        page = page.replace('href="' + item, 'href="' + SITE + item)
    for n in ("flex.css", "slide.css"):
        page = page.replace(
            f'<link rel="stylesheet" href="{n}">', "<style>\n" + (WEB / n).read_text() + "</style>"
        )
    for n in ("snap-data.js", "slide-data.js", "slide-core.js", "slide-view.js", "slide-ui.js"):
        body = (WEB / n).read_text().replace("</script", "<\\/script")
        page = page.replace(f'<script src="{n}"></script>', "<script>\n" + body + "</script>")
    page = page.replace(
        "<head>",
        "<head>\n<!--\n"
        + (ROOT / "LICENSE").read_text()
        + "\n"
        + (WEB / "three-LICENSE.txt").read_text()
        + "-->\n",
    )
    assert "<script src=" not in page and '<link rel="stylesheet"' not in page
    dest = DEST / "Grove42-Slide-Offline.html"
    dest.write_text(page)
    return dest


def build_slide(package):
    page = offline()
    items = {
        n: ROOT / n
        for n in ("LICENSE", "SLIDE.md", "SNAP.zh-TW.md", "SNAP.md", "TYPEC.zh-TW.md", "TYPEC.md")
    }
    items.update(
        {
            page.name: page,
            "Slide-BOM.csv": S / "Slide-BOM.csv",
            "three-LICENSE.txt": WEB / "three-LICENSE.txt",
        }
    )
    for fmt in ["STEP", "STL", "DXF"]:
        for path in (S / "CAD" / fmt).glob("*." + fmt.lower()):
            items[fmt + "/" + path.name] = path
    items["verified.json"] = S / "CAD/verified.json"
    for name in ("assembly", "shoe", "grip"):
        items["views/" + name + ".png"] = WEB / "images" / ("Grove42-Slide-" + name + ".png")
    for path in (S / "src").glob("*.py"):
        items["source/hardware/slide/src/" + path.name] = path
    for name in ("build.py", "checks/inspect_slide.py", "README.md"):
        items["source/hardware/slide/" + name] = S / name
    items["Grove42-Slide-fit.json"] = S / "Grove42-Slide-fit.json"
    items["START.txt"] = S / "START.txt"
    guide = DEST / "Grove42-Slide-guide.pdf"
    items[guide.name] = guide
    out = DEST / "Grove42-Slide-kit.zip"
    package(out, items)
    print("Slide", len(items), "entries verified")
    return [page, guide, out]
