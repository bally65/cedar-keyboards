"""Assembly preview using the actual formed PI, reinforcements and printed parts.
Purchased parts use check envelopes. Omits solder, traces, cable and screws.
"""

from math import sin, cos, radians
from cadgen import build123d as bd, step
from snap_board import design
from snap_frame import DECK_Z, GRID_Z, housing as socket_shell, pad_shape, solder_tab
from flex_layout import W, H
from snap_l_lid import snap_l_lid
from snap_r_lid import snap_r_lid
from snap_l_grid import snap_l_grid
from snap_r_grid import snap_r_grid
from flex_frame import LO, shim_placement
from flex_form import label
from arc_design import axial, mx_envelope
from snap_l_fpc import snap_l_fpc
from snap_r_fpc import snap_r_fpc
from snap_l_deck import snap_l_deck
from snap_r_deck import snap_r_deck
from snap_l_bed import snap_l_bed
from snap_r_bed import snap_r_bed
from snap_shim import snap_shim
from grove42l_tray import grove42l_tray
from grove42r_tray import grove42r_tray
from grove42l_rise05 import grove42l_rise05
from grove42r_rise05 import grove42r_rise05
from arc_cap120 import arc_cap120


@step(out="../CAD/STEP/grove42_snap.step")
def grove42_snap():
    pairs = []
    housing = mx_envelope()
    cap = arc_cap120()
    socket = socket_shell()
    seat_pad = pad_shape()
    tabs = [solder_tab(s) for s in [-1, 1]]
    diode = bd.Box(3.85, 1.70, 1.35).moved(bd.Pos(0, -3.65, -7.275))
    for side, s, tray, support, plate, base, sub in [
        ("L", 1, grove42l_tray, grove42l_rise05, snap_l_deck, snap_l_bed, snap_l_fpc),
        ("R", -1, grove42r_tray, grove42r_rise05, snap_r_deck, snap_r_bed, snap_r_fpc),
    ]:
        m = design(side)
        xy = bd.Pos(-126 * s, 0, 0) * bd.Rot(Z=-s * 10) * bd.Pos(-W * cos(radians(5)) / 2, -H / 2, 0)
        z = bd.Pos(0, 0, 8 + (0 if s == 1 else W * sin(radians(5)))) * bd.Rot(Y=-s * 5)
        elements = [
            tray(),
            (snap_l_grid() if side == "L" else snap_r_grid()).moved(bd.Pos(0, 0, GRID_Z)),
            base().moved(bd.Pos(0, 0, LO)),
            sub(),
            snap_shim().moved(shim_placement(m)),
            (snap_l_lid() if side == "L" else snap_r_lid()).moved(bd.Pos(0, 0, 20.6)),
            plate().moved(bd.Pos(0, 0, DECK_Z)),
        ]
        ux = m["usb_x"]
        elements += [
            label(
                bd.Box(17.78, 33.02, 1.44).moved(bd.Pos(ux, H - 17.14, 18.75)),
                "U1 KB2040 envelope",
                "#344444",
            ),
            label(bd.Box(9, 7.6, 3.15).moved(bd.Pos(ux, H - 3.28, 21.045)), "USB C", "#ACBBC4"),
        ]
        keys = []
        switches = []
        diodes = []
        contacts = []
        sockets = []
        terminations = []
        shims = []
        for k in m["keys"]:
            i = k["sw"]
            name = "SW" + str(i)
            color = (
                "#FFAC64"
                if i in (38, 41)
                else "#7FAD94"
                if k["r"] == 3
                else "#DFEBCA"
                if k["r"] == 1
                else "#FFF1CE"
            )
            keys.append(label(axial(k, cap, 5.7), name + " " + k["code"], color))
            switches.append(label(axial(k, housing), name + " housing", "#203C34"))
            diodes.append(label(axial(k, diode), "D" + str(i), "#2E262A"))
            sockets.append(label(axial(k, socket), name + " socket", "#363C43"))
            shims.append(label(axial(k, seat_pad), name + " support film", "#E9A060"))
            for t0 in tabs:
                terminations.append(label(axial(k, t0), name + " terminal", "#CED1C9"))
            for j, dx, dy in [(1, 2.54, 5.08), (2, -3.81, 2.54)]:
                pin = bd.Box(1.04, 0.44, 3.35).moved(bd.Pos(dx, dy, -6.675))
                contacts.append(label(axial(k, pin), name + "." + str(j), "#D8AF57"))
        elements.extend(
            [
                bd.Compound(label=desc, children=data)
                for desc, data in [
                    ("Switches", switches),
                    ("Contacts", contacts),
                    ("Hot swap receptacles", sockets),
                    ("Socket tabs", terminations),
                    ("Insulating fitting pads", shims),
                    ("Diodes", diodes),
                    ("Cups", keys),
                ]
            ]
        )
        half = bd.Compound(label="Deck " + side, children=elements).moved(z)
        pairs.append(bd.Compound(label="Grove42 Snap " + side, children=[support(), half]).moved(xy))
    return bd.Compound(label="Grove42 Snap Rev G", children=pairs)


if __name__ == "__main__":
    grove42_snap()
