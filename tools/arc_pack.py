"""Package the non-planar Grove42 mechanical option without the alternate flat plates."""

import base64
from arc_profile import ROOT, TARGET, geom

SITE = "https://bally65.github.io/cedar-keyboards/"
WEB = ROOT / "docs"
DEST = WEB / "downloads"


def offline():
    page = (WEB / "arc.html").read_text()
    # Resolve only external resources. Internal anchors and downloaded blobs stay local.
    for prefix in ("./?model=", "downloads/", "gallery.html", "flex.html", "three-LICENSE.txt"):
        page = page.replace('href="' + prefix, 'href="' + SITE + prefix)
    page = page.replace(
        '<link rel="stylesheet" href="arc.css">',
        "<style>\n" + (WEB / "arc.css").read_text() + "</style>",
    )
    for file in ["arc-data.js", "arc-core.js", "arc-view.js", "arc-ui.js"]:
        text = (WEB / file).read_text().replace("</script", "<\\/script")
        page = page.replace('<script src="' + file + '"></script>', "<script>\n" + text + "</script>")
    for name in ("Grove42-Arc", "Grove42-Arc-well", "Grove42-Arc-column"):
        src = "images/" + name + ".png"
        page = page.replace(
            'src="' + src + '"',
            'src="data:image/png;base64,' + base64.b64encode((WEB / src).read_bytes()).decode() + '"',
        )
    notice = (ROOT / "LICENSE").read_text() + "\n" + (WEB / "three-LICENSE.txt").read_text()
    page = page.replace(
        "<head>", "<head>\n<!--\n" + notice + "\n-->\n<script>window.ARC_OFFLINE=true</script>"
    )
    assert (
        "<script src=" not in page
        and 'src="images/' not in page
        and page.count("data:image/png;base64,") == 3
    )
    out = DEST / "Grove42-Arc-Offline.html"
    out.write_text(page)
    return out


def build_arc(package, kit, payload):
    page = offline()
    docs = {f.name: f for f in [DEST / "Grove42-Arc-guide.pdf", DEST / "Grove42-Arc-layout.pdf"]}
    common = {**docs, **{t: ROOT / t for t in ["LICENSE", "ARC.zh-TW.md", "ARC.md"]}}
    files = [page, *docs.values()]

    def bundle(name, paths):
        path = DEST / ("Grove42-Arc-" + name + ".zip")
        package(path, paths)
        files.append(path)
        print("Arc", name, len(paths), "items verified", flush=True)

    prints = {
        f"Arc/{kind}/{part}.{kind.lower()}": TARGET / kind / (part + "." + kind.lower())
        for part in geom.PARTS
        for kind in ["STL", "STEP"]
    }
    coupons = {
        name: file
        for name, file in prints.items()
        if name.startswith("Arc/STL/arc_") and "lift" not in name
    }
    assert len(coupons) == 10
    bundle("print-test", {**common, **coupons})
    deck_files = {
        **common,
        **prints,
        **{
            "Arc/" + item: TARGET / item
            for item in [
                "switches.json",
                "wire-map.csv",
                "range.json",
                "verified.json",
                "Grove42-Arc-fit.json",
                "Arc-BOM.csv",
            ]
        },
    }
    bundle("decks", deck_files)
    full = dict(deck_files)
    for name, path in kit("Grove42").items():
        if name.startswith("electronics/"):
            # The original PCB BOM specifies flat switch plates and 3.5 mm standoffs.
            if not name.endswith("/BOM.csv"):
                full[name] = path
        elif name.startswith("mechanical/") and ("_tray." in name or "_rise" in name):
            full[name] = path
        elif name in ["optional/bench.py", "optional/keymap-mac.json", "Grove42-fit.pdf"]:
            full[name] = path
    full.update({"firmware/" + name: path for name, path in payload("Grove42").items()})
    full.update(
        {
            page.name: page,
            "three-LICENSE.txt": WEB / "three-LICENSE.txt",
            "Cedar-Keys-Offline.html": DEST / "Cedar-Keys-Offline.html",
            "Arc/Review/grove42_arc_view.step": TARGET / "Review/grove42_arc_view.step",
            "preview.png": WEB / "images/Grove42-Arc.png",
        }
    )
    assert not any("_plate." in n or n.endswith(".dxf") for n in full)
    bundle("kit", full)
    return files
