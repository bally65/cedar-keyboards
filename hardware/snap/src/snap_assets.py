"""Prepare lightweight preview data. The close-up section uses the SW17 home island."""

import json
import snap_board as g
from snap_frame import housing, pad_shape, DECK_Z
from flex_assets import pack, facet, assets
from cadgen import build123d as bd
from arc_design import level_box, mx_envelope


def tess(s):
    vertices, indices = s.tessellate(tolerance=0.025, angular_tolerance=0.20)
    return pack([list(p) for p in vertices], indices)


def detail():
    k = next(q for q in g.design("L")["keys"] if q["sw"] == 17)
    x, y, z = k["seat"]
    # Clip an actual saved flat middle-key slice, without changing the fabrication data.
    stp = g.BASE / "CAD/STEP"

    def crop(name, dz, region):
        a = bd.import_step(stp / ("snap_l_" + name + ".step")).moved(bd.Pos(-x, -y, dz - z))
        return a.solids()[0] & region

    view = level_box(18.75, 18.25, -20, 4, -0.36, 0)
    deck = crop("deck", DECK_Z, view)
    bed = crop("bed", 9, view)
    plate = bd.import_step(stp / "snap_l_fpc.step")
    core = next(q for q in plate.children if "Continuous" in q.label)
    backing = next(q for q in plate.children if "SW17" in q.label)
    move = bd.Pos(-x, -y, -z)
    return dict(
        pi=tess(core.moved(move).solids()[0] & view),
        fr4=tess(backing.moved(move)),
        deck=tess(deck),
        bed=tess(bed),
    )


def export():
    data = dict(
        L=assets("L", variant=g),
        R=assets("R", variant=g),
        z0=g.Z0,
        deck_z=DECK_Z,
        cap=facet(g.ROOT / "hardware/mechanical/Arc/STL/arc_cap120.stl", 6100),
        shim=facet(g.BASE / "CAD/STL/snap_shim.stl", 2500),
        socket=tess(housing()),
        support=tess(pad_shape()),
        body=tess(mx_envelope()),
        detail=detail(),
    )
    (g.ROOT / "docs/snap-data.js").write_text(
        "const SNAP=" + json.dumps(data, separators=(",", ":")) + ";\n"
    )
    print("Preview matched to", len(data["L"]["switches"]) + len(data["R"]["switches"]), "keys")


if __name__ == "__main__":
    export()
