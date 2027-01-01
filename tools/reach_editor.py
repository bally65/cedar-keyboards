"""Build a single-model offline remapper from the shared keymap engine and studio template."""

import json
from flex_pack import ROOT, SITE, WEB


def span(s, begin, end, replacement=""):
    """Fail at build time if the parent template changes."""
    assert s.count(begin) == 1, begin
    a = s.index(begin)
    b = s.index(end, a + len(begin))
    return s[:a] + replacement + s[b:]


def editor():
    d = json.loads((WEB / "data.js").read_text().split("const CEDAR = ", 1)[1].strip().rstrip(";"))
    d["models"] = {"Grove42": d["models"]["Grove42"]}
    q = json.loads((WEB / "reach-data.js").read_text().split("=", 1)[1].strip().rstrip(";"))
    db = {k: q[k] for k in ("profile", "limits", "panels")}
    # No old controller labels or old firmware links on the standalone remapper.
    page = (WEB / "index.html").read_text()
    page = span(page, '<div class="models"', '<section class="stage">')
    page = span(
        page, '  <div id="desk"', '  <div class="keyboard-view"', '<div id="desk" hidden></div>\n'
    )
    page = span(
        page,
        '<section class="palm-card"',
        "<footer>",
        '<p class="muted"><b id="mapPose"></b> · <span id="mapNote"></span></p>\n',
    )
    page = page.replace('href="#guide"', f'href="{SITE}reach.html"')
    page = page.replace("Rev G", "Rev H").replace("OPEN HARDWARE", "GROVE42　REACH　 /　SNAP OLED")
    page = page.replace('data-t="guide"', 'data-t="mapFit"')
    page = page.replace("你的鍵盤，你來排。", "兩手共用一份鍵位表").replace(
        "挑一把鍵盤，點選按鍵就能改功能。設定留在這台裝置。",
        "下載後，把同一份 keymap.json 分別放進左右手。",
    )
    page = page.replace(
        '<link rel="stylesheet" href="studio.css">',
        "<style>\n"
        + (WEB / "studio.css").read_text()
        + "\n#desk{display:none!important}.stage{margin-top:22px}#board{isolation:isolate}</style>",
    )
    main = (WEB / "studio.js").read_text()
    main = span(main, "function guide() {", "function render() {")
    main = span(main, "  $('models').replaceChildren()", "  $('zoom').textContent =")
    main = span(
        main, "  $('matrix').textContent =", "  $('fnHint').textContent =", "  GROVE.explain(s)\n"
    )
    main = span(
        main,
        "  title: [",
        "  guide: [",
        """  title: ['兩手共用一份鍵位表','One keymap for both hands'],
  summary: ['點鍵帽再選功能。下載後，把同一份 keymap.json 分別放進左右手，保留各自的 hardware.py。','Pick a key and a function. Copy the same keymap.json to both halves. Keep each side’s own hardware.py.'],
  mapFit: ['調手型 ↗','Adjust fit ↗'],
""",
    )
    main = main.replace("  guide()\n", "").replace(
        "const requested = new URLSearchParams(location.search).get('model')",
        "const requested = 'Grove42'",
    )
    main = main.replace("function clickKey(i, src) {", "function clickKey(i, src) {\n  GROVE.hit(i+1)")
    main = main.replace("  layer = 0\n  boardUI()", "  layer = 0\n  GROVE.hit(0)\n  boardUI()")
    main = main.replace("  testing = true\n", "  testing = true\n  GROVE.hit(0)\n")
    main = main.replace("BUILD.md", "REACH.md").replace("BUILD.zh-TW.md", "REACH.zh-TW.md")
    main = main.replace("Cedar Keys / ", "Grove42 Reach / ")
    main = main.replace("cedar.settings", "cedar.reach.studio.settings")
    main = main.replace(
        "型號不符，請先切換到設定檔對應的鍵盤。",
        "請選 Grove42 的 keymap.json。手型設定請用調手型頁面。",
    ).replace(
        "Choose the matching model before importing.",
        "Choose Grove42 keymap.json. Use Adjust fit for mechanical profiles.",
    )
    dump = lambda obj: json.dumps(obj, separators=(",", ":"), ensure_ascii=False)
    scripts = [
        "window.CEDAR_OFFLINE=true;\nconst CEDAR = " + dump(d) + ";\nconst REACH=" + dump(db) + ";",
        (WEB / "reach-core.js").read_text(),
        (WEB / "reach-map.js").read_text(),
        main,
    ]
    page = span(
        page,
        '<script src="data.js',
        "</body>",
        "".join("<script>\n" + s.replace("</script", "<\\/script") + "\n</script>\n" for s in scripts),
    )
    page = page.replace(
        "<!doctype html>", "<!doctype html>\n<!--\n" + (ROOT / "LICENSE").read_text().strip() + "\n-->"
    )
    assert not any(
        t in page
        for t in (
            "<script src=",
            'rel="stylesheet"',
            "-firmware.zip",
            "-kit.zip",
            'id="bundle"',
            "function guide()",
            "downloads/",
        )
    )
    target = WEB / "reach-map.html"
    target.write_text(page)
    return target


if __name__ == "__main__":
    editor()
