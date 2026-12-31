"""Assembly preview using the actual formed PI, reinforcements and printed parts.
Purchased parts use check envelopes. Omits solder, traces, cable and screws.
"""

from math import sin, cos, radians
from cadgen import build123d as bd, step
from flex_layout import design, W, H, USB_X
from flex_frame import LO, CARRIER, shim_placement, tube
from flex_form import label
from arc_design import axial, mx_envelope
from grove42l_fpc import grove42l_fpc
from grove42r_fpc import grove42r_fpc
from grove42l_upper import grove42l_upper
from grove42r_upper import grove42r_upper
from grove42l_lower import grove42l_lower
from grove42r_lower import grove42r_lower
from flex_shim import flex_shim
from grove42l_tray import grove42l_tray
from grove42r_tray import grove42r_tray
from grove42l_rise05 import grove42l_rise05
from grove42r_rise05 import grove42r_rise05
from arc_cap120 import arc_cap120


@step(out="../CAD/STEP/grove42_flex.step")
def grove42_flex():
    pairs = []
    housing = mx_envelope()
    cap = arc_cap120()
    diode = bd.Box(3.85, 1.70, 1.35).moved(bd.Pos(0, -3.65, -6.995))
    for side, s, tray, support, plate, base, sub in [
        ("L", 1, grove42l_tray, grove42l_rise05, grove42l_upper, grove42l_lower, grove42l_fpc),
        ("R", -1, grove42r_tray, grove42r_rise05, grove42r_upper, grove42r_lower, grove42r_fpc),
    ]:
        m = design(side)
        xy = bd.Pos(-126 * s, 0, 0) * bd.Rot(Z=-s * 10) * bd.Pos(-W * cos(radians(5)) / 2, -H / 2, 0)
        z = bd.Pos(0, 0, 8 + (0 if s == 1 else W * sin(radians(5)))) * bd.Rot(Y=-s * 5)
        elements = [
            tray(),
            base().moved(bd.Pos(0, 0, LO)),
            sub(),
            flex_shim().moved(shim_placement(m)),
            plate().moved(bd.Pos(0, 0, CARRIER)),
        ]
        if side == "R":
            elements += [
                label(
                    bd.Box(17.78, 33.02, 1.44).moved(bd.Pos(USB_X, H - 17.14, 18.75)),
                    "U1 KB2040 envelope",
                    "#344444",
                ),
                label(bd.Box(9, 7.6, 3.15).moved(bd.Pos(USB_X, H - 3.28, 21.045)), "USB C", "#ACBBC4"),
            ]
        elements.append(
            label(
                bd.Box(3.3, 25.4, 11.8).moved(bd.Pos(m["port"], H - 17.43, 21.5)),
                "J1 ribbon header",
                "#2E3F3F",
            )
        )
        keys = []
        switches = []
        diodes = []
        contacts = []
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
            for j, dx, dy in [(1, 2.54, 5.08), (2, -3.81, 2.54)]:
                pin = tube(dx, dy, 0.46, -8.5, -5.0)
                contacts.append(label(axial(k, pin), name + "." + str(j), "#D8AF57"))
        elements.extend(
            [
                bd.Compound(label=desc, children=data)
                for desc, data in [
                    ("Switches", switches),
                    ("Contacts", contacts),
                    ("Diodes", diodes),
                    ("Cups", keys),
                ]
            ]
        )
        half = bd.Compound(label="Deck " + side, children=elements).moved(z)
        pairs.append(bd.Compound(label="Grove42 Flex " + side, children=[support(), half]).moved(xy))
    return bd.Compound(label="Grove42 Flex Rev F", children=pairs)


if __name__ == "__main__":
    grove42_flex()
