"""Inspectable electrical and mechanical stack. Manufacturing body is handed.
The resistor sleeves, mounting foam, collector and pigtail are nominal fit gauges.
"""

from pathlib import Path
import importlib, sys, math
from cadgen import build123d as bd
import glide_shape as g
from glide_lens import glide_lens
from glide_l_12 import glide_l_12
from glide_l_18 import glide_l_18
from glide_l_24 import glide_l_24
from glide_r_12 import glide_r_12
from glide_r_18 import glide_r_18
from glide_r_24 import glide_r_24

PARTS = {
    ("R", 12): glide_r_12,
    ("R", 18): glide_r_18,
    ("R", 24): glide_r_24,
    ("L", 12): glide_l_12,
    ("L", 18): glide_l_18,
    ("L", 24): glide_l_24,
}


def fixed(side):
    def place(q):
        # The KB2040 always faces the rear USB opening.
        return q.moved(bd.Pos(-47.6 if side == "L" else 0, 0, 0))

    items = {f"KB{i}": place(q) for i, q in enumerate(g.orig.cpu())}
    items["QT input"] = place(g.orig.connectors()[0])
    # Insulated 1M comb; the space for six axial bodies is reserved inside the shell.
    for i in range(g.PADS):
        x = 10.98 if side == "R" else -10.98
        yc = -10.0 - i * 3.16
        k = f"R{i + 1}"
        items[k] = g.label(
            bd.Cylinder(1.00, 3.80, rotation=(0, 90, 0)).moved(bd.Pos(x, yc, 3.26)),
            k + " | 1 Mohm sleeve",
            "#356E81",
        )
    return items


def optic(side, angle):
    turn = g.pose(angle, side)
    # Reading order is E1 to E6 from the user's left. Never mirror the circuitry.
    items = {f"E{i + 1}": g.electrode(i) for i in range(6)}
    items.update(oled=g.display(), foam=g.rings(), mask=g.mask())
    return {k: v.moved(turn) for k, v in items.items()}


def head(side, angle):
    a = PARTS[(side, angle)]()
    items = {**fixed(side), **optic(side, angle)}
    return bd.Compound(
        label="Glide " + side + " | " + str(angle) + " deg",
        children=[a, *items.values(), glide_lens().moved(g.pose(angle, side))],
    )


def adapt(side, angle):
    # The Reach assembly normally carries its three interchangeable cover items
    # at the bases of its shell, mask, and window. Offset those datums exactly once.
    def core():
        return bd.Compound(
            label=side + " receiver", children=[PARTS[(side, angle)](), *fixed(side).values()]
        )

    def display():
        content = list(optic(side, angle).values())
        return bd.Compound(label=side + " display and electrodes", children=content).moved(
            bd.Pos(0, 0, -12.9)
        )

    def cover():
        return glide_lens().moved(bd.Pos(41 if side == "L" else 0, 0, -14.15) * g.pose(angle, side))

    return dict(holder=core, trim=display, lens=cover)


def pair(settings, left=g.REF, right=g.REF):
    import grove42_reach as r

    def foot(h):
        stem = "reach_" + h.lower() + "_shoe" + str(settings["mount"][h][2]).zfill(2)
        return getattr(importlib.import_module(stem), stem)

    core = dict(
        plate=r.reach_plate,
        wing=r.reach_wing,
        rail=r.reach_rail,
        cap=r.arc_cap120,
        saddle=r.slide_saddle,
    )
    sources = {
        "L": dict(
            core,
            tray=r.reach_l_tray,
            rim=r.reach_l_rim,
            hub=r.reach_l_hub,
            pod=r.reach_l_pod,
            **adapt("L", left),
        ),
        "R": dict(
            core,
            tray=r.reach_r_tray,
            rim=r.reach_r_rim,
            hub=r.reach_r_hub,
            pod=r.reach_r_pod,
            **adapt("R", right),
        ),
    }
    assembly = r.make(settings, sources, {s: foot(s) for s in "LR"}, r.slide_base, r.slide_anchor)
    assembly.label = "Grove42 Glide | hidden capacitive strips"
    return assembly
