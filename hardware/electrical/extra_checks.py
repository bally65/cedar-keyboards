"""Cross-check the three alternative electrical topologies without relying on DRC output."""

from collections import defaultdict
from math import dist


def verify_variant(b):
    c = b["config"]
    side = c.get("half")
    parts = {p["ref"]: p for p in b["parts"]}
    nets = defaultdict(set)

    def must(expr, detail):
        if not expr:
            raise ValueError(detail)

    def net(ref, pad):
        return next(p["net"] for p in parts[ref]["pads"] if p["pin"] == str(pad))

    for ref, p in parts.items():
        for a in p["pads"]:
            if a["net"]:
                nets[a["net"]].add((ref, a["pin"]))
    if c["family"] == "Touch":
        pins = [2, 20, 8, 11, 3, 6, 9, 12, 19, 7, 10, 13]
        for i, pin in enumerate(pins):
            n = "T" + str(i)
            ref = "TP" + str(i + 1)
            must(nets[n] == {("U1", str(pin)), (ref, "1"), ("R" + str(i + 1), "1")}, n)
            must(net("R" + str(i + 1), 2) == "GND", n + " pulldown")
            must(parts[ref]["pads"][0]["w"] == 13.5, "electrode width")
        must(len(nets) == 13 and len(nets["GND"]) == 15, "return and pulldowns")
        return {"touch_count": 12, "touch_pinout_checked": True}
    if side:
        pins = [f"C{i}" for i in range(6)] + [f"R{i}" for i in range(4)]
        must([p["net"] for p in parts["J1"]["pads"]] == pins, "J1 order")
        must(("U1" in parts) == (side == "R"), "single USB controller")
    if side != "L":
        for i, name in enumerate(c["column_pins"]):
            p = next(p for p in parts["U1"]["pads"] if p["label"] == name)
            must(p["net"] == "C" + str(i), "column mapping")
        for i, name in enumerate(c["row_pins"]):
            p = next(p for p in parts["U1"]["pads"] if p["label"] == name)
            must(p["net"] == "R" + str(i), "row mapping")
    for i in range(c["rows"] * c["columns"]):
        r, col = divmod(i, c["columns"])
        cc = col + (6 if side == "R" else 0)
        idx = r * (12 if side else c["columns"]) + cc + 1
        sw = "SW" + str(idx)
        d = "D" + str(idx)
        must(net(sw, 1) == "C" + str(cc) and net(d, 2) == "R" + str(r), sw + " polarity")
        must(nets["K%02d" % idx] == {(sw, "2"), (d, "1")}, sw + " diode")
        expected = [c["first_center"][0] + col * 19.05, c["first_center"][1] + r * 19.05]
        must(dist(parts[sw]["center"], expected) < 1e-4, sw + " position")
        if not side:
            must(parts[sw]["back"], "socket layer")
            holes = [x for x in parts[sw]["pads"] if x.get("drill") == 3.05]
            must(
                len(holes) == 2
                and abs(holes[0]["x"] - holes[1]["x"] - 6.35) < 0.001
                and abs(holes[1]["y"] - holes[0]["y"] - 2.54) < 0.001,
                "socket holes",
            )
    return dict(matrix="PASS", switches=c["rows"] * c["columns"], bridge_pins=10 if side else 0)
