"""Independent checks on saved Arc parts, including the whole four mm stroke."""

import math, json, itertools
import numpy as np
from shapely import MultiPoint, Point, box
import build123d as bd
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Lin, gp_Pnt, gp_Dir
from arc_mesh import ARC, MECH, PARTS, STEMS, part
import arc_layout as a
from arc_design import mx_envelope, boost_position, trial_layout


def need(v, note):
    if not v:
        raise ValueError(note)


def common(left, right):
    op = BRepAlgoAPI_Common(left.wrapped, right.wrapped)
    need(op.IsDone(), "CAD intersection failure")
    result = GProp_GProps()
    BRepGProp.VolumeProperties_s(op.Shape(), result)
    return abs(result.Mass())


def read(fn):
    return bd.import_step(ARC / "STEP" / (fn + ".step"))


def rayfn(shape):
    engine = IntCurvesFace_ShapeIntersector()
    engine.Load(shape.wrapped, 1e-7)

    def ray(pt, n, low, high):
        engine.Perform(gp_Lin(gp_Pnt(*pt), gp_Dir(*n)), low, high)
        need(engine.IsDone(), "Ray failure")
        return sorted({round(engine.WParameter(i), 5) for i in range(1, engine.NbPnt() + 1)})

    return ray


def intervals(vertices):
    return MultiPoint([p[:2] for p in vertices]).convex_hull


def swept(k):
    # Superset of the entire 17.6 mm square keycap at all intermediate positions.
    return intervals(
        a.xyz(k, x, y, z) for x, y, z in itertools.product((-8.8, 8.8), (-8.8, 8.8), (1.7, 14.65))
    )


def stance(c):
    return bd.Plane(origin=tuple(c["seat"]), x_dir=tuple(c["u"]), z_dir=tuple(c["axis"])).location


def check_half(side, rs=a.RADIUS, folder=ARC, thumb=a.THUMB_TILT):
    c = json.loads(
        (MECH.parent / "electrical/projects" / ("Grove42" + side) / "profile.json").read_text()
    )
    stem = "grove42" + side.lower()
    positions = a.locations(c, rs, thumb)
    plate = bd.import_step(folder / "STEP" / (stem + "_arc.step")).moved(bd.Pos(0, 0, a.BOTTOM))
    tray = bd.import_step(MECH / "STEP" / (stem + "_tray.step"))
    lift = read("arc_lift").moved(boost_position(c))
    check = rayfn(plate)
    need(len(positions) == 21, "key count")
    passed = 0
    shells = []
    pins = []
    tails = []
    screws = c["mounts"]
    for x, y in screws:
        for angle in range(0, 360, 45):
            t = math.radians(angle)
            q = (x + 1.65 * math.cos(t), 124 - y + 1.65 * math.sin(t), 0)
            need(not check(q, (0, 0, 1), 10, 42), "M3 bore")
        need(not check((x, 124 - y, 0), (0, 0, 1), 10, 42), "M3 axis")
    for k in positions:
        index = k["sw"]
        norm = k["axis"]
        M = np.array([k["u"], k["v"], norm])
        need(np.allclose(M @ M.T, np.eye(3)) and np.isclose(np.linalg.det(M), 1), "frame")
        need(norm[2] > 0.90, "unreasonable tilt")
        if k["row"] < 3:
            row = k["row"]
            need((1 - row) * norm[1] < 0 if row != 1 else abs(norm[1]) < 0.00001, "wrong cup direction")
            h = next(p for p in positions if p["col"] == k["col"] and p["row"] == 1)
            center = np.array(h["contact"]) + np.array([0.0, 0.0, k["radius"]])
            need(
                np.max(abs(np.array(k["contact"]) + k["radius"] * np.array(norm) - center)) < 0.0001,
                "arc center",
            )
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            # Just inside each edge, then just outside and through the retaining lip.
            need(not check(a.xyz(k, 6.98 * dx, 6.98 * dy), norm, -1.54, 0.02), ("opening", index))
            hits = check(a.xyz(k, 7.18 * dx, 7.18 * dy), norm, -1.54, 0.03)
            need(hits == [-1.5, 0.0], ("clip shelf", index, hits))
            passed += 1
        need(not check(k["seat"], norm, -8.6, 4), ("post clearance", index))
        for dx, dy in [(2.54, 5.08), (-3.81, 2.54), (0, 0)]:
            pt = a.xyz(k, dx, dy, -8.6)
            tails.append(pt[2] - 10.6)
            need(not check(pt, (0, 0, -1), 0, pt[2] - 10.6), ("tail exit", index))
            if dx:
                pins.append(
                    bd.Cylinder(0.5, pt[2] - 10.6).moved(bd.Pos(pt[0], pt[1], (10.6 + pt[2]) / 2))
                )
        shells.append(bd.Box(13.7, 13.7, 4.95).moved(stance(k) * bd.Pos(0, 0, -2.5)))
    print(side, "seat probes", passed, flush=True)
    need(min(tails) > 3.0, "board pin gap")
    caps = {k["sw"]: swept(k) for k in positions}
    towers = {k["sw"]: intervals(a.ledge(k, a.BEZEL)) for k in positions}
    d, i, j = min((caps[i].distance(caps[j]), i, j) for i, j in itertools.combinations(caps, 2))
    need(d > 0.8, ("swept caps", i, j, d))
    d2 = min(caps[i].distance(towers[j]) for i, j in itertools.permutations(caps, 2))
    need(d2 > 0.5, ("neighbor deck", d2))
    d3 = min(towers[i].distance(towers[j]) for i, j in itertools.combinations(towers, 2))
    need(d3 > 0.5, "seat separation")
    mount = min(
        o.distance(Point(x, 124 - y)) - 3.25
        for x, y in screws
        for o in list(caps.values()) + list(towers.values())
    )
    need(mount > 0.45, "bolt head clearance")
    equip = [box(c["link_x"] - 2.55, 124 - 31, c["link_x"] + 2.55, 124 - 4)]
    if side == "R":
        equip.append(box(19.11, 124 - 33.65, 36.89, 124 - 0.63))
    hardware = min(t.distance(o) for t in equip for o in list(towers.values()) + list(caps.values()))
    need(hardware > 1.0, "controller keep-out")
    # Check both halves with the actual saved shell, the raised spacer and near-palm cap envelopes.
    for note, p, q in [
        ("tray", plate, tray),
        ("housing inserts", plate, bd.Compound(children=shells)),
        ("insulated lead exits", plate, bd.Compound(children=pins)),
        ("lift to tray", lift, tray),
        ("lift to plate", lift, plate),
    ]:
        v = common(p, q)
        need(v < 0.0001, (note, v))
    need(0.32 < lift.distance_to(tray) < 0.48, "palm transfer gap")
    passtest = []
    for k in positions:
        if k["row"] in (2, 3):
            motion = bd.Box(17.6, 17.6, 12.95).moved(stance(k) * bd.Pos(0, 0, 8.175))
            passtest.append(motion)
    need(common(lift, bd.Compound(children=passtest)) < 0.0001, "palm lift to key")
    print(side, "checked solids", flush=True)
    return dict(
        seats=len(positions),
        lip_probes=passed,
        travel_mm=4,
        closest_cap_pair=[i, j],
        swept_cap_gap_mm=round(d, 4),
        cap_to_neighboring_seat_mm=round(d2, 4),
        tower_gap_mm=round(d3, 4),
        bolt_head_gap_mm=round(mount, 4),
        tail_to_backplane_mm=round(min(tails), 4),
        electronics_keepout_mm=round(hardware, 4),
        palm_lift_gap_mm=round(lift.distance_to(tray), 4),
        projected_pairs=210,
    )


def cap_check():
    check = {}
    for name, slot in STEMS.items():
        shape = read(name)
        probe = rayfn(shape)
        z = lambda x, y: max(probe((x, y, 0), (0, 0, 1), -1, 12))
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            need(abs(z(0, 0) - 7.1) < 1e-4, "cap center")
            rise = z(dx * 7, dy * 7) - z(0, 0)
            need(abs(rise - (36 - math.sqrt(36**2 - 49))) < 1e-4, "dish height")
            for width, missing in [(slot / 2 - 0.01, True), (slot / 2 + 0.01, False)]:
                (x, y) = (dx * 1.7 + dy * width, dy * 1.7 + dx * width)
                need((not probe((x, y, 0), (0, 0, 1), 0.35, 1.20)) == missing, "socket")
        hits = probe((0, 0, 0), (0, 0, 1), 0, 12)
        need(abs(min(hits) - 4.5) < 0.001, "socket depth")
        check[name] = dict(cross_arm_mm=slot, rise_at_7_mm=round(rise, 5), socket_depth_mm=3.75)
    seat = mx_envelope()
    cap = read("arc_cap120")
    gaps = [cap.moved(bd.Pos(0, 0, 5.7 - t / 4)).distance_to(seat) for t in range(17)]
    need(min(gaps) > 0.15, "housing to moving cap")
    check["housing_assumption"] = dict(
        sweep_samples=17, step_mm=0.25, min_clearance_mm=round(min(gaps), 5)
    )
    return check


def validate_view(assembly):
    # Match each spherical surface in the saved assembly to the predicted sphere center.
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from math import radians, sin, cos

    residual = []
    for half, side, sign in zip(assembly.children, ["L", "R"], [1, -1]):
        c = json.loads(
            (MECH.parent / "electrical/projects" / ("Grove42" + side) / "profile.json").read_text()
        )
        bodies = next(x for x in half.children if x.label.startswith("Keywell")).children
        alpha = radians(5)
        gamma = radians(-10 * sign)

        def desk(v):
            x, y, z = v
            vx = (x - 79) * cos(alpha) - sign * z * sin(alpha)
            vy = y - 62
            vz = 8 + z * cos(alpha) + (x if sign == 1 else 158 - x) * sin(alpha)
            return (
                -sign * 126 + vx * cos(gamma) - vy * sin(gamma),
                vx * sin(gamma) + vy * cos(gamma),
                vz,
            )

        for key in a.locations(c):
            body = next(p for p in bodies if p.label == "SW" + str(key["sw"]) + "_" + key["code"])
            face = next(f for f in body.faces() if f.geom_type == bd.GeomType.SPHERE)
            sphere = BRepAdaptor_Surface(face.wrapped).Sphere()
            center = sphere.Location().Coord()
            need(abs(sphere.Radius() - 36) < 0.00001, "view dish")
            residual.append(math.dist(center, desk(a.xyz(key, 0, 0, 48.8))))
    need(
        len(residual) == 42 and max(residual) < 0.0001,
        ("keywell transforms", len(residual), max(residual)),
    )
    return {"sphere_centers": 42, "max_projection_error_mm": round(max(residual), 6)}


def check_strip(c, tag, col, folder=ARC, rs=a.RADIUS, thumb=a.THUMB_TILT):
    shape = bd.import_step(folder / "STEP" / (tag + ".step"))
    probes = rayfn(shape)
    line, x, y, width, depth = trial_layout(c, col, rs, thumb)
    need(
        len(line) == 3
        and abs(shape.bounding_box().size.X - width) < 0.01
        and abs(shape.bounding_box().size.Y - depth) < 0.01,
        "trial dimensions",
    )
    offset = np.array([x, y, a.BOTTOM])
    tail_gap = 100
    for k in line:
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            hits = probes(np.asarray(a.xyz(k, 7.18 * dx, 7.18 * dy)) - offset, k["axis"], -1.55, 0.05)
            need(hits == [-1.5, 0.0], (tag, k["sw"], hits))
            need(
                not probes(np.asarray(a.xyz(k, 6.98 * dx, 6.98 * dy)) - offset, k["axis"], -1.55, 0.05),
                "clear bore",
            )
        for u, v in [(2.54, 5.08), (-3.81, 2.54), (0, 0)]:
            tail = np.asarray(a.xyz(k, u, v, -8.6)) - offset
            tail_gap = min(tail_gap, float(tail[2]))
            need(tail[2] > 1.2, "tail strikes desk")
            need(not probes(tail, (0, 0, -1), 0, tail[2]), "obstructed tail")
    return dict(
        tilt_deg=round(abs(line[0]["pitch"] if col is not None else line[0]["roll"]), 4),
        end_rise_mm=round(line[0]["contact"][2] - line[1]["contact"][2], 4),
        tail_to_desk_mm=round(tail_gap, 4),
    )


def strips():
    c = {
        side: json.loads(
            (MECH.parent / "electrical/projects" / ("Grove42" + side) / "profile.json").read_text()
        )
        for side in "LR"
    }
    results = {tag: check_strip(c["L"], tag, col) for tag, col in a.STRIPS.items()}
    results.update({tag: check_strip(c[hand], tag, None) for tag, hand in a.THUMB_TRIALS.items()})
    return results


def main():
    results = dict(type="Digital design verification only", physical_sample=False)
    results["meshes"] = {tag: part(tag) for tag in PARTS}
    print(len(results["meshes"]), "validated meshes", flush=True)
    results["caps"] = cap_check()
    results["sides"] = {side: check_half(side) for side in "LR"}
    assembly = bd.import_step(ARC / "Review" / "grove42_arc_view.step")
    need(assembly.is_valid and len(assembly.solids()) == 96, "assembly")
    need(abs(assembly.bounding_box().min.Z) < 0.0001, "floor")
    results["strips"] = strips()
    results["review"] = dict(
        **validate_view(assembly),
        solids=96,
        size_mm=[round(float(v), 3) for v in assembly.bounding_box().size],
    )
    (ARC / "verified.json").write_text(json.dumps(results, indent=2) + "\n")
    print(results["sides"], flush=True)


if __name__ == "__main__":
    main()
