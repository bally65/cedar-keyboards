"""Ship matched circuits, passive overlays and two possible key scanners. No uploads."""

from pathlib import Path
import hashlib, base64, tempfile
from reach_pack import boards, extras, design_files, pathmap, payload
from flex_pack import ROOT, WEB, DEST, SITE

G = ROOT / "hardware/glide"
H = ROOT / "hardware/reach"
T = ROOT / "firmware/glide"
guide = DEST / "Grove42-Glide-guide.pdf"


def firmware(snap):
    data = payload(snap)
    for h in "LR":
        for f in ["code.py", "surface.py", "glyphs.py", "panel.py"]:
            data[h + "/CIRCUITPY/" + f] = T / f
    return data


def inline(dest):
    html = (WEB / "glide.html").read_text()
    title = "Grove42-Glide-Offline.html"
    html = html.replace(
        "<head>",
        "<head>\n<!--\n"
        + (ROOT / "LICENSE").read_text()
        + "\n"
        + (WEB / "three-LICENSE.txt").read_text()
        + "-->",
    )
    for prefix in ["gallery.html", "downloads/", "three-LICENSE.txt", "reach.html", "reach-map.html"]:
        html = html.replace('href="' + prefix, 'href="' + SITE + prefix)
    html = html.replace(
        '<link rel="stylesheet" href="glide.css">',
        "<style>\n" + (WEB / "glide.css").read_text() + "</style>",
    )
    photos = {}
    for code in ["ink", "mist", "side", "keys", "pair"]:
        f = WEB / f"images/Grove42-Glide-{code}.png"
        photos[code] = "data:image/png;base64," + base64.b64encode(f.read_bytes()).decode("ascii")
    html = html.replace('src="images/Grove42-Glide-ink.png"', 'src="' + photos["ink"] + '"')
    # The same ink image is the starting hero and the return destination.
    html = html.replace(
        "</figure>",
        "".join(f'<img hidden id="ref-{k}" src="{s}" alt="">' for k, s in photos.items() if k != "ink")
        + "</figure>",
    )
    for mode in ("data", "view", "ui"):
        script = (WEB / f"glide-{mode}.js").read_text()
        html = html.replace(
            f'<script src="glide-{mode}.js"></script>',
            "<script>\n" + script.replace("</script", "<\\/script") + "</script>",
        )
    assert html.count("data:image/png;base64,") == 5
    assert all(
        n not in html for n in ("<script src=", 'src="images/', 'rel="stylesheet"', 'href="downloads/')
    )
    p = dest / title
    p.write_text(html)
    return p


def build_glide(package):
    result = [guide]

    def archive(name, data):
        p = DEST / ("Grove42-Glide-" + name + ".zip")
        package(p, data)
        print(p.name, len(data), "entries checked")
        result.append(p)

    def bundle(files):
        return {p.name: p for p in files}

    with tempfile.TemporaryDirectory() as td:
        folder = Path(td)
        web = inline(folder)
        helpers = bundle(
            [
                web,
                ROOT / "LICENSE",
                WEB / "three-LICENSE.txt",
                DEST / "Grove42-Reach-Offline.html",
                H / "Grove42-Reach-fit.json",
                H / "examples-asymmetric.json",
            ]
        )
        helpers["Cedar-Keys-Offline.html"] = WEB / "reach-map.html"
        readme = folder / "START.txt"
        readme.write_text(
            """解壓後開啟 Grove42-Glide-Offline.html，選顯示感應區，再沿面板下緣滑動。\nGrove42-Reach-Offline.html 調整指列與掌托，顯示原來的平蓋。Cedar-Keys-Offline.html 只用來編輯鍵位。\n三個工具可離線使用。外部連結及其他下載需要網路。工具不會改變主機音量。\n\nOpen Grove42-Glide-Offline.html for the touch preview. The other two tools cover mechanical positions and key assignments. The original flat display in the fit studio is only a reference.\n"""
        )
        archive("Tools", {**helpers, "START.txt": readme})
        common = bundle(
            [
                ROOT / "LICENSE",
                ROOT / "GLIDE.zh-TW.md",
                ROOT / "GLIDE.md",
                guide,
                G / "START.txt",
                G / "Glide-BOM.csv",
                WEB / "three-LICENSE.txt",
                web,
            ]
        )
        common["Cedar-Keys-Offline.html"] = WEB / "reach-map.html"
        common.update(
            {
                p.relative_to(G).as_posix(): p
                for d in ["overlay", "factory"]
                for p in (G / d).iterdir()
                if p.is_file() and p.suffix in (".svg", ".csv", ".py")
            }
        )
        common["factory/accept.py"] = ROOT / "hardware/snap/factory/accept.py"
        common.update(
            pathmap(
                p
                for p in (G / "CAD").rglob("*")
                if p.suffix in (".stl", ".step") and p.stem != "grove42_glide"
            )
        )
        common.update(pathmap(p for p in (G / "checks").glob("*.json")))
        snap = {**common, **{"firmware/" + k: v for k, v in firmware(True).items()}}
        snap["preview.png"] = WEB / "images/Grove42-Glide-ink.png"
        snap.update(
            pathmap(p for p in (H / "CAD").rglob("oled_?_deck.*") if p.suffix in (".step", ".stl"))
        )
        archive("Snap", snap)
        fresh = {
            **helpers,
            **common,
            **{"firmware/" + k: v for k, v in firmware(False).items()},
            **boards(),
            **extras(),
            **design_files(),
        }
        fresh.update(
            bundle(
                [
                    H / "Reach-BOM.csv",
                    H / "ORDER.md",
                    ROOT / "REACH.md",
                    ROOT / "REACH.zh-TW.md",
                    DEST / "Grove42-Reach-guide.pdf",
                ]
            )
        )
        fresh.update(
            pathmap(
                p
                for p in (H / "CAD").rglob("*")
                if p.suffix in (".stl", ".step") and p.name.startswith("reach_")
            )
        )
        fresh.update(
            pathmap(
                [
                    G / "CAD/STEP/grove42_glide.step",
                    G / "arrange_glide.py",
                    *list((G / "src").glob("*.py")),
                ]
            )
        )
        fresh["preview.png"] = WEB / "images/Grove42-Glide-pair.png"
        for f in ["fit_screen.py", "measurements.csv"]:
            fresh["factory/" + f] = ROOT / "hardware/snap/factory" / f
        archive("kit", fresh)
    return result


if __name__ == "__main__":
    from pack import package

    build_glide(package)
    paths = sorted(
        f
        for f in DEST.iterdir()
        if f.suffix in (".zip", ".pdf", ".html", ".stl") and not f.name.startswith(".")
    )
    (DEST / "SHA256SUMS").write_text(
        "".join(hashlib.sha256(f.read_bytes()).hexdigest() + "  " + f.name + "\n" for f in paths)
    )
