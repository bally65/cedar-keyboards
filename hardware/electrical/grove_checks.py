"""Independent logical and physical checks for Grove42. Distances use mm."""

from itertools import combinations
from math import dist


def verify(board, *, geometry=True):
    def need(value, note):
        if not value:
            raise ValueError(note)

    c = board["config"]
    left = c["half"] == "L"
    p = {part["ref"]: part for part in board["parts"]}
    need(len(p) == len(board["parts"]) == 49 + (not left), "part count")
    need(("U1" in p) == (not left), "exactly one USB module, right half")

    def nets(ref):
        return [pad["net"] for pad in p[ref]["pads"] if pad["pin"]]

    need(nets("J1") == "C0 C1 C2 C3 C4 C5 R0 R1 R2 R3".split(), "harness order")
    for i, pad in enumerate(p["J1"]["pads"]):
        need(
            pad["pin"] == str(i + 1)
            and abs(pad["y"] - 6 - i * 2.54) < 1e-5
            and pad["x"] == (150 if left else 8),
            "harness pad",
        )
    if not left:
        pinout = {int(a["pin"]): a["net"] for a in p["U1"]["pads"] if a["net"]}
        expected = {pin: f"C{i}" for i, pin in enumerate([2, 3, 6, 7, 8, 9, 24, 23, 22, 21, 20, 19])}
        expected.update({i + 10: f"R{i}" for i in range(4)})
        need(pinout == expected, "KB2040 header map")
        for i, a in enumerate(p["U1"]["pads"]):
            need(
                dist((a["x"], a["y"]), (20.38 if i < 13 else 35.62, 1.9 + i % 13 * 2.54)) < 1e-5,
                "controller pitch",
            )
    need(len(c["ergokeys"]) == 21 and len(c["mounts"]) == 6, "half size")
    for k in c["ergokeys"]:
        idx = k["index"]
        row, col = divmod(idx, 12) if idx < 36 else (3, idx - 33)
        need(k["scan"] == 12 * row + col and left == (col < 6), "physical side")
        sw = "SW" + str(idx + 1)
        di = "D" + str(idx + 1)
        node = "K%02d" % (idx + 1)
        need(nets(sw) == [f"C{col}", node] and nets(di) == [node, f"R{row}"], sw + " polarity")
        need(
            p[sw]["center"] == [k["x"], k["y"]] and p[sw]["angle"] == p[di]["angle"] == k["angle"],
            sw + " angle",
        )
        for name in (di, sw):
            from grove import rotate

            part = p[name]
            for pad, xy in zip(part["pads"], part["local"]):
                need(
                    dist(rotate(part["center"], part["angle"], *xy), (pad["x"], pad["y"])) < 0.00021,
                    name + " pad offset",
                )
    result = dict(keys=21, bridge_pins=10, matrix="PASS", physical_measurements=False)
    if not geometry:
        return result
    from shapely import Polygon, box, Point
    from shapely.affinity import rotate
    from verify import geometry_checks

    radius = c["corner_mm"]
    shape = Polygon(c["outline"]).buffer(-radius, join_style="mitre").buffer(radius, quad_segs=64)
    cap = [
        rotate(box(k["x"] - 9.2, k["y"] - 9.2, k["x"] + 9.2, k["y"] + 9.2), k["angle"])
        for k in c["ergokeys"]
    ]
    gap = min(a.distance(b) for a, b in combinations(cap, 2))
    head = min(k.distance(Point(x, y)) - 3.25 for k in cap for x, y in c["mounts"])
    margin = min(k.distance(shape.exterior) for k in cap)
    need(all(shape.contains(k) for k in cap) and margin > 3 and head > 1 and gap > 0.60, "cap envelope")
    accessories = [box(c["link_x"] - 2.5, 4, c["link_x"] + 2.5, 31)]
    if not left:
        accessories.append(box(19.11, 0.63, 36.89, 33.65))
    module_gap = min(k.distance(o) for k in cap for o in accessories)
    need(module_gap > 1.5, "cap to hardware")
    back = min(
        Point(x, y).distance(Point(a["x"], a["y"])) - a["od"] / 2 - 3.5
        for x, y in c["mounts"]
        for part in p.values()
        if part["kind"] != "Mount"
        for a in part["pads"]
    )
    need(back > 1, "underside post clearance")
    result.update(
        min_cap_gap_mm=round(gap, 3),
        cap_to_head_mm=round(head, 3),
        cap_to_pcb_edge_mm=round(margin, 3),
        cap_to_header_mm=round(module_gap, 3),
        post_to_pad_mm=round(back, 3),
        cap_envelope_mm=18.4,
    )
    result.update(geometry_checks(board, shape, p, 21))
    return result
