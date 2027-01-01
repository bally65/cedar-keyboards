"""Read back every fixed member and real fastener envelopes. CAD mm."""

from pathlib import Path
import sys, math, json, itertools
from cadgen import build123d as bd, read_step

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import reach_screen as o, reach_motion as x, reach_case as a, reach_cable as cable
import reach_fit as f, reach_board as r
from snap_fit import common, rayfn
from arc_design import level_box
from snap_frame import tube
from slide_design import saddle

BASE = r.HERE


def read(n):
    return read_step(BASE / "CAD/STEP" / ("reach_" + n + ".step"))


def batch(v):
    return bd.Compound(children=v)


def vertical(sh, x0, y0):
    return rayfn(sh)((x0, y0, 0), (0, 0, 1), -5, 49)


def check(side):
    tested = 0
    collisions = []

    def clear(n, p, q):
        nonlocal tested
        v = common(p, q)
        tested += 1
        if v > 0.0001:
            print(side, n, "interference", round(v, 6), flush=True)
            collisions.append((n, v))

    h = side.lower()
    u = lambda v: r.hand_x(side, v)
    tray = read(h + "_tray")
    pcb = read(h + "_hub").moved(bd.Pos(0, 0, 5.40))
    pod = read(h + "_pod").moved(bd.Pos(0 if side == "R" else 184, 60, 7))
    rim = read(h + "_rim").moved(bd.Pos(0, 0, 23.00))
    clear("rim/tray", rim, tray)
    plug = level_box(12, 21, f.SCREEN_Z - 2.55, f.SCREEN_Z + 3.45, u(23.8), 71.02)
    clear("hub/tray", pcb, tray)
    clear("hub/plinth", pcb, pod)
    clear("plinth/tray", pod, tray)
    for name, item in o.screen_components().items():
        s = o.at_deck(item, side, 184, 60, f.SCREEN_Z)
        clear(name + "/rim", s, rim)
        clear(name + "/tray", s, tray)
        clear(name + "/pod", s, pod)
    for name, sh in (("tray", tray), ("hub", pcb), ("pod", pod)):
        clear(name + "/USB", sh, plug)
    all_sh = []
    for j in range(7):
        x0, y0 = r.jc(side, j)
        sh = level_box(7.2, 3.4, 7.00, 13.30, x0, 60 - y0)
        all_sh.append(sh)
        clear("J" + str(j + 1) + "/pod", sh, pod)
    ports = batch(all_sh)
    r0 = read("rail").moved(bd.Pos(0, 0, -24))
    # Free travel limits checked on real solids at both extremes and at home.
    # Also use analytic swept boxes for dense tip and deck clearances.
    pattern = ((-1, -1), (1, -1), (-1, 1), (1, 1), (0, 0))
    for j in (0, 3, 5, 6):
        for a0, b0 in pattern:
            v = [a0 * (5 if j == 6 else 6), b0 * (4 if j == 6 else 5), 6, 18]
            frame = x.at_module(side, j, v)
            seat = r0.moved(frame)
            envelope = level_box(19.2, 79.7, -24, 20).moved(frame)
            clear("full motion box vs cover", envelope, rim)
            loc = f.location(side, j, v)
            c = loc[:2]
            locks = []
            for sign in [-1, 1]:
                xx, yy = c[0], sign * f.CLAMP
                if j == 6:
                    xx, yy = u(63 + sign * f.CLAMP), c[1]
                locks += [
                    tube(xx, yy, 1.5, -0.60, 9.40),
                    tube(xx, yy, 3.45, -0.60, 0),
                    tube(xx, yy, 2.90, -2.45, -0.60),
                ]
                nut = level_box(5.5, 5.5, 7, 8.8, xx, yy)
                clear("nut rail", nut, seat)
            screw = batch(locks)
            for name, obj in [("slot", tray), ("rail", seat), ("pcb", pcb)]:
                clear("M3 " + str((j, v)) + " " + name, screw, obj)
            for name, obj in [("pcb", pcb), ("ports", ports), ("bed", tray), ("pod", pod)]:
                clear(name + str((j, v)), obj, seat)
            if j in (0, 6):
                lead = cable.sweep(side, j, v)
                for name, item in [("beam", seat), ("header", ports), ("pod", pod)]:
                    clear("loom/" + name + str((j, v)), lead, item)
            if j in (0, 5, 6):
                whole = level_box(19.2, 79.7, -0.01, 32, 0, 0).moved(frame)
                for name, item in [
                    ("tray", tray),
                    ("pod", pod),
                    ("screen", o.at_deck(o.carrier(), side, 184, 60, f.SCREEN_Z)),
                ]:
                    clear("keybox/" + name + str((j, v)), whole, item)
        print(side, "J", j + 1, "travel samples", tested, flush=True)
    for reach, offset in itertools.product([0, 10, 20], [-6, 0, 6]):
        pad = saddle().moved(a.pad_at(side, reach, offset))
        clear("pad/tray", pad, tray)
        for xx in [93, 137]:
            y = -91 - reach
            head = tube(u(xx), y, 3.45, 14.0, 16.5)
            shaft = tube(u(xx), y, 1.50, 16.5, 22.8)
            clear("palm screw", head.fuse(shaft), tray)
            assert abs(vertical(pad, u(xx), y)[0] - 29.35) < 1e-4
    for beta in a.TILTS:
        foot = read(h + f"_shoe{beta:02d}")
        carrier = a.on_shoe(side, beta)
        clear("angle shoe " + str(beta), tray.moved(carrier), foot)
        anchors = [
            tube(u(xx), yy, 3.45, -2.45, 0)
            for xx in [49, 77, 99, 121, 143, 171]
            for yy in [-26.5, 26.5]
        ]
        anchors.extend(tube(u(xx), -69, 3.45, -2.45, 0) for xx in [36.5, 89.5])
        anchors.extend(
            tube(p["center"][0], 60 - p["center"][1], 2.3, -3.4, 0)
            for p in r.hub(side)["parts"]
            if p["kind"] == "Mount"
        )
        head = batch(anchors).moved(carrier)
        clear("locks/shoe", head, foot)
        probe = rayfn(foot)
        cx = 92 * math.cos(math.radians(beta))
        for i in range(-4, 21):
            angle = math.radians(i)
            for dx, dy in [
                (0, 0),
                ((-48 if side == "L" else 48) * math.cos(angle), -48 * math.sin(angle)),
            ]:
                for k in range(0, 360, 30):
                    u0 = math.radians(k)
                    assert not probe(
                        (cx + dx + 2.79 * math.cos(u0), dy + 2.79 * math.sin(u0), 0), (0, 0, 1), -1, 4
                    )
                if i in (-4, 0, 20):
                    gauge = tube(cx + dx, dy, 5.0, 3.6, 7.35)
                    clear("M5/tray", gauge, tray.moved(carrier))
                    clear("M5/heads", gauge, head)
    if collisions:
        raise ValueError(collisions)
    return dict(
        pairs=tested,
        overlaps=len(collisions),
        angle_shoes=5,
        yaw_steps=25,
        postures=20,
        insert_positions=9,
    )


if __name__ == "__main__":
    d = {h: check(h) for h in "LR"}
    (BASE / "checks/hands.json").write_text(json.dumps(d, indent=2) + "\n")
    print(d)
