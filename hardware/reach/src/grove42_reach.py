"""Mounting view with two OLEDs. The detail assemblies show the actual flex and internal cable."""

from cadgen import step, build123d as bd
import reach_case as a, reach_fit as f, reach_motion as motion, reach_board as r
from slide_base import slide_base
from slide_anchor import slide_anchor
from slide_saddle import slide_saddle
from reach_l_tray import reach_l_tray
from reach_l_rim import reach_l_rim
from reach_r_rim import reach_r_rim
from reach_r_tray import reach_r_tray
from reach_l_shoe05 import reach_l_shoe05
from reach_r_shoe05 import reach_r_shoe05
from reach_l_pod import reach_l_pod
from reach_r_pod import reach_r_pod
from reach_l_hub import reach_l_hub
from reach_r_hub import reach_r_hub
from reach_rail import reach_rail
from reach_wing import reach_wing
from reach_plate import reach_plate
from oled_carrier import oled_carrier
from oled_bezel import oled_bezel
from oled_l_mount import oled_l_mount
from oled_l_trim import oled_l_trim
from oled_lens import oled_lens
from snap_frame import label
from arc_cap120 import arc_cap120
from arc_design import mx_envelope, level_box
from grove42_slide import closure
import reach_cable


def quick_assembly(h, settings, source, palm=(10, 0)):
    """Use a consistent copy of every stock part, including printed examples."""
    group = [
        source["tray"](),
        source["rim"]().moved(bd.Pos(0, 0, 23.0)),
        source["hub"]().moved(bd.Pos(0, 0, 5.4)),
        source["pod"]().moved(bd.Pos(0 if h == "R" else 184, 60, 7)),
        source["saddle"]().moved(a.pad_at(h, *palm)),
        source["holder"]().moved(bd.Pos(0 if h == "R" else 184, 60, f.SCREEN_Z)),
        source["trim"]().moved(bd.Pos(0 if h == "R" else 184, 60, f.SCREEN_Z + 12.9)),
        source["lens"]().moved(bd.Pos(0 if h == "R" else 143, 60, f.SCREEN_Z + 14.15)),
    ]
    rail = source["rail"]().moved(bd.Pos(0, 0, -24))
    wing = source["wing"]().moved(bd.Pos(0, 0, -17.85))
    top = source["plate"]().moved(bd.Pos(0, 0, 1.66))
    cap = source["cap"]().moved(bd.Pos(0, 0, f.SEAT + 5.70))
    sw = mx_envelope().moved(bd.Pos(0, 0, f.SEAT))
    for j, v in enumerate(settings):
        plug = r.jc(h, j)
        group.append(
            label(level_box(7.2, 3.4, 7, 13.3, plug[0], 60 - plug[1]), "J" + str(j + 1), "#CDCFBB")
        )
        group.append(reach_cable.sweep(h, j, v))
        local = [
            rail.moved(bd.Pos(0, 0, 0)),
            label(level_box(7.2, 3.4, -6.36, -0.06, r.JX, -r.JY), "Cable receptacle", "#CDCFBB"),
        ]
        for k in range(3):
            at = motion.at_key(v[2 if k == 0 else 3], 1 - k)
            keyno = f.swno(h, j, k)
            paint = "#F0AC73" if keyno in (38, 41) else "#85CCB5" if k == 1 else "#FFEFCB"
            local.extend(
                [
                    top.moved(at),
                    label(cap.moved(at), "SW" + str(keyno) + " dish", paint),
                    label(sw.moved(at), "MX envelope", "#234052"),
                ]
            )
            if k != 1:
                local.append(wing.moved(at))
        group.append(
            bd.Compound(label="J" + str(j + 1) + " " + f.NAMES[j], children=local).moved(
                motion.at_module(h, j, v)
            )
        )
    return bd.Compound(label="Reach " + h, children=group)


def make(settings, source, feet, base, anchor):
    parts = [
        base(),
        *[label(level_box(570, 12, -7, 0, 0, y), "Runner", "#384A56") for y in (-170, -24, 24, 90)],
    ]
    for side, sign in [("L", -1), ("R", 1)]:
        c, turn, angle, depth, shift = settings.get("mount", f.mount_defaults())[side]
        row = a.shoe_plate(side, c, turn, angle)
        parts.append(feet[side]().moved(row))
        parts.append(
            quick_assembly(side, settings[side], source[side], (depth, shift)).moved(
                row * a.on_shoe(side, angle)
            )
        )
        parts.append(anchor().moved(bd.Pos(sign * (c + 24), 0, -5.5)))
        parts.extend(closure(sign * i, 0) for i in (c, c + 48))
    return bd.Compound(label="Grove42 Reach | position reference", children=parts)


@step(out="../CAD/STEP/grove42_reach.step")
def grove42_reach():
    common = dict(
        plate=reach_plate,
        wing=reach_wing,
        rail=reach_rail,
        cap=arc_cap120,
        saddle=slide_saddle,
        lens=oled_lens,
    )
    return make(
        f.defaults(),
        dict(
            L=dict(
                common,
                tray=reach_l_tray,
                rim=reach_l_rim,
                hub=reach_l_hub,
                pod=reach_l_pod,
                holder=oled_l_mount,
                trim=oled_l_trim,
            ),
            R=dict(
                common,
                tray=reach_r_tray,
                rim=reach_r_rim,
                hub=reach_r_hub,
                pod=reach_r_pod,
                holder=oled_carrier,
                trim=oled_bezel,
            ),
        ),
        dict(L=reach_l_shoe05, R=reach_r_shoe05),
        slide_base,
        slide_anchor,
    )


if __name__ == "__main__":
    grove42_reach()
