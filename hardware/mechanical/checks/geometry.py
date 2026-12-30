"""Check saved STEP solids, derived meshes, and the actual CUT entities and screw pattern."""

from pathlib import Path
import argparse, json, itertools
import build123d as bd
import trimesh
import ezdxf
from cadgen.drawing_checks import validate_dxf_file

ROOT = Path(__file__).resolve().parents[1]


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def rounded(x):
    return round(float(x), 4)


def stats(fn, repair):
    stl = ROOT / "STL" / (fn.stem + ".stl")
    shape = bd.import_step(fn)
    require(shape.is_valid and len(shape.solids()) == 1 and shape.volume > 0, fn.name + " shape")
    if repair and (fn.stem.endswith("_plate") or fn.stem.startswith(("classic", "flux61", "grove42"))):
        # Triangulate the serialized B-rep with OpenCascade. Avoid open mesh seams
        # at repeated apertures and posts in the default 0.6.6 tessellation.
        stl.parent.mkdir(exist_ok=True)
        contact = fn.stem.startswith("grove") and fn.stem.endswith(("_tray", "_sample"))
        bd.export_stl(
            shape,
            stl,
            tolerance=0.005 if contact else 0.018,
            angular_tolerance=0.076 if contact else 0.13,
        )
    m = trimesh.load_mesh(stl)
    require(m.is_volume and m.is_watertight and m.body_count == 1, fn.name + " mesh")
    require(abs(shape.volume - m.volume) / shape.volume < 0.0005, fn.name + " volume")
    return dict(
        size=[rounded(t) for t in shape.bounding_box().size],
        step_mm3=round(shape.volume, 3),
        stl_mm3=round(m.volume, 3),
        mesh_euler=m.euler_number,
        watertight=True,
    )


def verify_palm(stem, c, stats):
    """Inspect the exported files. Intersect STEP with vertical rays and STL with section planes."""
    import math, sys
    from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
    from OCP.gp import gp_Pnt, gp_Lin, gp_Dir
    import numpy as np

    sys.path.insert(0, str(ROOT / "src"))
    import palm

    sample = c is None
    step = bd.import_step(ROOT / "STEP" / (stem + ".step"))
    mesh = trimesh.load_mesh(ROOT / "STL" / (stem + ".stl"))
    require(step.is_valid and mesh.is_volume, "palm solids")
    if sample:
        require(stats["size"] == [62.0, 40.5, 16.8] and stats["mesh_euler"] == 2, "sample size")
    else:
        require(stats["size"] == [168.8, 178.1869, 16.8], "palm body size")
        # Both the original board and the switch plate are inside this vertical envelope.
        from shapely import Polygon

        silhouette = Polygon(palm.boundary(c))
        require(silhouette.is_valid, "case perimeter")
        require(
            max(abs(a - b) for a, b in zip(silhouette.bounds, [-5.4, -48.7869, 163.4, 129.4])) < 0.002,
            "case size",
        )
    intersector = IntCurvesFace_ShapeIntersector()
    intersector.Load(step.wrapped, 1e-7)
    vertical = gp_Dir(0, 0, -1)

    def read(x, y):
        intersector.Perform(gp_Lin(gp_Pnt(x, y, 30), vertical), 0, 40)
        require(intersector.IsDone() and intersector.NbPnt() >= 1, "missing STEP section")
        return max(intersector.Pnt(i + 1).Z() for i in range(intersector.NbPnt()))

    def pos(u, t):
        return (u, 21 - t, 0) if sample else palm.point(c, u, t, 0)

    def at(u, t):
        x, y, _ = pos(u, t)
        return read(x, y)

    stations = [-20.0, 0.0, 20.0] if sample else [35.0, 55.0, 75.0, 95.0, 115.0, 135.0]
    normal = (
        np.array([1.0, 0.0, 0.0])
        if sample
        else np.array([palm.DX if c["half"] == "L" else -palm.DX, palm.DY, 0])
    )
    along = (
        np.array([0.0, -1.0, 0.0])
        if sample
        else np.array([palm.DY if c["half"] == "L" else -palm.DY, -palm.DX, 0])
    )
    # Include both inflections, all subdivisions and the horizontal valley. The
    # forming surface ends at 36. The leading circular return is checked separately.
    t = np.linspace(4.0, 36.0, 641)
    expected = np.array([palm.profile(a) for a in t])
    te = np.r_[np.linspace(2, 37.5, 72), np.linspace(37.6, 40.9, 34)]
    analytic = np.array([palm.profile(a) for a in te])
    step_res = []
    mesh_res = []
    joins = []
    for u in stations:
        values = np.array([at(u, v) for v in te])
        step_res.append(float(np.max(np.abs(analytic - values))))
        for v in [4, 24, 36]:
            z = at(u, v)
            slopes = [(at(u, v + d) - z) / d for d in (-0.025, 0.025)]
            joins.append(max(map(abs, slopes)))
        origin = np.asarray(pos(u, 0))
        rays = trimesh.intersections.mesh_plane(mesh, normal, origin)
        top = np.full(t.shape, -np.inf)
        for seg in rays:
            if np.max(seg[:, 2]) < 10:
                continue
            a, b = (seg - origin) @ along
            if abs(a - b) < 1e-9:
                continue
            sel = (t >= min(a, b) - 1e-7) & (t <= max(a, b) + 1e-7)
            start, stop = seg[:, 2]
            top[sel] = np.maximum(top[sel], start + (t[sel] - a) * (stop - start) / (b - a))
        require(np.all(np.isfinite(top)), stem + " incomplete STL cross-section")
        mesh_res.append(float(np.max(np.abs(expected - top))))
        require(float(np.min(top)) > 12.77 and float(np.min(top)) < 12.83, "valley depth")
    require(max(step_res) < 0.001, (stem, "STEP", step_res))
    require(max(mesh_res) < 0.03, (stem, "mesh", mesh_res))
    require(max(joins) < 0.0002, (stem, "tangency", max(joins)))
    radii = [
        face.radius for face in step.faces() if face.geom_type == bd.GeomType.CYLINDER and face.radius
    ]
    for r in [3.4, 1.2, 0.95] if sample else [3.4, 1.2, 24]:
        require(any(abs(v - r) < 0.001 for v in radii), stem + " edge radius " + str(r))
    return {
        "sections": len(stations),
        "width_mm": 32,
        "rim_z_mm": 16.8,
        "trough_z_mm": 12.8,
        "lip_z_mm": 14.3,
        "step_points": len(step_res) * len(te),
        "mesh_points": len(mesh_res) * len(t),
        "max_STEP_deviation_mm": round(max(step_res), 8),
        "max_STL_deviation_mm": round(max(mesh_res), 6),
        "max_join_slope_over_0_025mm": round(max(joins), 7),
        "valley_max_grade_deg": round(math.degrees(math.atan(0.375)), 3),
    }


def check_grove(report, tag, stem, typ, obj, p):
    """Test articulated assembly placement using only serialized profiles and saved STEP files."""
    import math

    w, h = p["width_mm"], p["height_mm"]
    require(p["half"] in ("L", "R") and len(p["ergokeys"]) == 21, "Grove42 profile")

    def part(kind):
        return bd.import_step(ROOT / "STEP" / (stem + "_" + kind + ".step"))

    def intersection(a, b):
        # Compare placed TopoDS shapes, not the unmoved children of a STEP compound.
        from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
        from OCP.BRepGProp import BRepGProp
        from OCP.GProp import GProp_GProps

        op = BRepAlgoAPI_Common(a.wrapped, b.wrapped)
        require(op.IsDone(), "Boolean intersection failed")
        props = GProp_GProps()
        BRepGProp.VolumeProperties_s(op.Shape(), props)
        return abs(props.Mass())

    if typ == "tray":
        require(
            obj["size"] == [168.8, 178.1869, 16.8] and obj["mesh_euler"] == 2 - 2 * len(p["mounts"]),
            "tray geometry",
        )
        case = part(typ)
        report.setdefault("palm", {})[stem] = verify_palm(stem + "_tray", p, obj)
        # Check the actual saved plate and a conservative replacement for the
        # entire 1.6 mm carrier including switch cutouts.
        plate = part("plate")
        require(intersection(case, plate.moved(bd.Pos(0, 0, 14.1))) < 1e-5, "plate edge conflict")
        with bd.BuildSketch() as profile:
            bd.Polygon(*[(x, h - y) for x, y in p["outline"]], align=None)
            bd.fillet(profile.vertices(), p["corner_mm"])
        board = bd.extrude(profile.sketch, amount=p["pcb_mm"])
        require(intersection(case, board.moved(bd.Pos(0, 0, 9))) < 1e-5, "PCB conflict")
        for dx, dy in ((0.4, 0), (-0.4, 0), (0, 0.4), (0, -0.4)):
            require(
                intersection(case, plate.moved(bd.Pos(dx, dy, 14.1))) < 1e-5, "plate edge tolerance"
            )
        # Sweep a full 18.4 mm square cap through the existing 4 mm travel assumption.
        blank = bd.Box(18.4, 18.4, 10.4)
        caps = []
        for k in p["ergokeys"]:
            pos = bd.Pos(k["x"], h - k["y"], 21.5) * bd.Rot(Z=-k["angle"])
            caps.append(blank.moved(pos))
        require(intersection(case, bd.Compound(children=caps)) < 1e-5, "key travel envelope")
        for x, y in p["mounts"]:
            bore = bd.Cylinder(1.69, 12).moved(bd.Location((x, h - y, 5)))
            require(intersection(case, bore) < 1e-6, "tray bolt bore")
        if p["half"] == "R":
            window = bd.Box(19.9, 9, 14).moved(bd.Location((28, h + 3, 14.1)))
            require(intersection(case, window) < 1e-6, "USB notch")
        return
    if typ.startswith("rise"):
        angle = int(typ[-2:])
        sgn = 1 if p["half"] == "L" else -1
        alpha = math.radians(angle)
        z0 = 8 + (w * math.sin(alpha) if sgn == -1 else 0)
        tray = part("tray")
        base = part(typ)
        require(
            sum(
                1
                for f in base.faces()
                if f.geom_type == bd.GeomType.CYLINDER and f.radius and abs(f.radius - 1.05) < 0.001
            )
            >= 8,
            "cradle edge rounds",
        )

        def place(s):
            return s.rotate(bd.Axis.Y, -sgn * angle).moved(bd.Location((0, 0, z0)))

        shell = place(tray)
        require(
            obj["mesh_euler"] == 0 and max(obj["size"]) < 186 and abs(base.bounding_box().min.Z) < 1e-5,
            "base shape",
        )
        foot = sum(
            face.area
            for face in base.faces()
            if max(abs(face.bounding_box().min.Z), abs(face.bounding_box().max.Z)) < 1e-5
        )
        require(foot > 2000, "desk contact area")
        # Use a section 0.05 mm below the seat to verify actual support, not just tangency.
        actual = intersection(base, shell)
        require(actual < 1e-4, "cradle intersects case")
        low = place(tray.moved(bd.Location((0, 0, -0.05))))
        contact = intersection(base, low) / 0.05
        require(contact > 1200, "tray bearing area")
        for dx, dy in [(0.5, 0), (-0.5, 0), (0, 0.5), (0, -0.5)]:
            shifted = place(tray.moved(bd.Location((dx, dy, 0))))
            require(intersection(base, shifted) < 1e-4, "nest clearance")
        minimum = 100
        for x, y in p["mounts"]:
            # 7 mm diameter by 5 mm deep reserved space for each nut and projecting screw.
            nut = place(bd.Cylinder(3.5, 5).moved(bd.Location((x, h - y, -2.5))))
            require(intersection(base, nut) < 1e-5, "bolt space")
            minimum = min(minimum, nut.bounding_box().min.Z)
        require(minimum > 2, "clearance below nuts")
        report.setdefault("tent", {})[stem + "_" + typ] = dict(
            inner_rise_deg=angle,
            axis="front-back",
            tray_overlap_mm3=rounded(actual),
            desk_footprint_mm2=rounded(foot),
            bearing_mm2=rounded(contact),
            nut_to_desk_min_mm=rounded(minimum),
        )
        return
    require(
        typ == "plate" and obj["size"] == [w, h, p["plate_mm"]] and obj["mesh_euler"] == 2 - 2 * 27,
        "plate",
    )
    fn = ROOT / "DXF" / (stem + "_cut.dxf")
    require(not list(validate_dxf_file(str(fn))), "DXF audit")
    doc = ezdxf.readfile(fn)
    entities = doc.modelspace()
    require(doc.units == 4, "units")
    holes = sorted(
        (rounded(e.dxf.center.x), rounded(h - e.dxf.center.y), rounded(2 * e.dxf.radius))
        for e in entities.query('CIRCLE[layer=="CUT"]')
    )
    require(holes == sorted((x, y, p["hole_mm"]) for x, y in p["mounts"]), "fixed hole locations")
    lines = [
        ((e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y))
        for e in entities.query('LINE[layer=="CUT"]')
    ]
    require(len(lines) == 92 and len(entities.query('ARC[layer=="CUT"]')) == 5, "perimeter edges")
    for k in p["ergokeys"]:
        a = math.radians(-k["angle"])
        cs, sn = math.cos(a), math.sin(a)
        coords = [
            (k["x"] + u * cs - v * sn, h - k["y"] + u * sn + v * cs)
            for u, v in [(-7, -7), (7, -7), (7, 7), (-7, 7)]
        ]
        for a, b in zip(coords, coords[1:] + coords[:1]):
            require(
                any(
                    max(math.dist(a, d), math.dist(b, e)) < 0.001
                    for x, y in lines
                    for d, e in ((x, y), (y, x))
                ),
                "rotated aperture",
            )
    plate = part("plate")
    cable = bd.Box(5, 28, 5).moved(bd.Location((p["link_x"], h - 17.43, 1)))
    require(intersection(cable, plate) < 1e-5, "link window")
    if p["half"] == "R":
        controller = bd.Box(17.78, 33.02, 5).moved(bd.Location((28, h - 17.14, 1)))
        require(intersection(controller, plate) < 1e-5, "controller fit")
    report["dxfs"][tag] = dict(
        apertures=21, screw_holes=6, width_mm=14, thumb_angles=[k["angle"] for k in p["ergokeys"][-3:]]
    )


def desk_bounds():
    """Project both printed rims onto the desk at the editor's 75 poses.

    X is measured relative to the center of each PCB in the resting plane.
    Convert CAD +Y away from the user to the screen convention before yaw.
    """
    import math

    result = {}
    for tilt in (0, 5, 10):
        pair = []
        for side, sign in [("l", 1), ("r", -1)]:
            cfg = json.loads(
                (
                    ROOT.parent
                    / "electrical"
                    / "projects"
                    / ("Grove42" + side.upper())
                    / "profile.json"
                ).read_text()
            )
            w, h = cfg["width_mm"], cfg["height_mm"]
            part = "tray" if not tilt else f"rise{tilt:02d}"
            mesh = trimesh.load_mesh(ROOT / "STL" / f"grove42{side}_{part}.stl")
            x = (mesh.vertices[:, 0] - w * math.cos(math.radians(tilt)) / 2) * sign
            y = h / 2 - mesh.vertices[:, 1]
            bounds = []
            for yaw in range(25):
                a = math.radians(yaw)
                d = x * math.cos(a) - y * math.sin(a)
                bounds.append([float(min(d)), float(max(d))])
            pair.append(bounds)
        for one, two in zip(*pair):
            require(max(abs(a - b) for a, b in zip(one, two)) < 0.02, "asymmetric footprint")
        result[str(tilt)] = [
            [round(min(a[0], b[0]), 2), round(max(a[1], b[1]), 2)] for a, b in zip(*pair)
        ]
    return result


def run(repair=False):
    report = {"parts": {}, "split": {}, "dxfs": {}}
    for file in sorted((ROOT / "STEP").glob("*.step")):
        obj = stats(file, repair)
        report["parts"][file.stem] = obj
        stem, typ = file.stem.split("_")
        if file.stem == "grove42_sample":
            report.setdefault("palm", {})["sample"] = verify_palm(file.stem, None, obj)
            continue
        tag = stem[0].upper() + stem[1:]
        if tag.startswith(("Duo", "Grove")):
            tag = tag[:-1] + tag[-1].upper()
        p = json.loads((ROOT.parent / "electrical" / "projects" / tag / "profile.json").read_text())
        w, h = p["width_mm"], p["height_mm"]
        if tag.startswith("Grove"):
            check_grove(report, tag, stem, typ, obj, p)
            print(file.stem, obj["size"], "OK", flush=True)
            continue
        if typ == "tray":
            require(obj["size"] == [rounded(w + 6), rounded(h + 6), 12.0], file.stem + " size")
            require(obj["mesh_euler"] == 2 - 2 * len(p["mounts"]), file.stem + " screw count")
            if w > 220:
                halves = [
                    trimesh.load_mesh(ROOT / "STL" / (stem + "_" + side + ".stl"))
                    for side in (("left", "middle", "right") if p.get("keys") else ("left", "right"))
                ]
                require(
                    all(m.is_volume and m.body_count == 1 and max(m.extents) < 220 for m in halves),
                    "split mesh",
                )
                vol = sum(m.volume for m in halves)
                require(abs(vol - obj["step_mm3"]) / vol < 0.0005, "split volume")
                for first, second in zip(halves, halves[1:]):
                    require(abs(first.bounds[1, 0] - second.bounds[0, 0]) < 0.001, "split seam")
                if p.get("supports"):
                    mesh = trimesh.load_mesh(ROOT / "STL" / (stem + "_tray.stl"))
                    # Verify every internal support reaches the PCB underside at z=9.
                    for x, y in p["supports"]:
                        radii = (
                            (mesh.vertices[:, 0] - x) ** 2 + (mesh.vertices[:, 1] - (h - y)) ** 2
                        ) ** 0.5
                        require(
                            sum((abs(radii - 2.5) < 0.001) & (abs(mesh.vertices[:, 2] - 9) < 0.001))
                            >= 8,
                            "missing support",
                        )
                report["split"][tag] = [list(map(rounded, m.extents)) for m in halves]
        else:
            n = p.get("key_count", p["columns"] * p["rows"])
            stabs = 10 if tag == "Flux61" else 0
            require(obj["size"] == [w, h, p["plate_mm"]], file.stem + " size")
            require(
                obj["mesh_euler"] == 2 - 2 * (len(p["mounts"]) + n + stabs), file.stem + " cutout count"
            )
            name = ROOT / "DXF" / (stem + "_cut.dxf")
            findings = list(validate_dxf_file(str(name)))
            require(not findings, str(findings[:3]))
            doc = ezdxf.readfile(name)
            entities = doc.modelspace()
            require(doc.units == 4, "DXF needs millimeters")
            circles = sorted(
                (rounded(z.dxf.center.x), rounded(h - z.dxf.center.y), rounded(z.dxf.radius * 2))
                for z in entities.query("CIRCLE")
            )
            require(circles == sorted((x, y, p["hole_mm"]) for x, y in p["mounts"]), "mounts")
            edges = {
                tuple(
                    sorted(
                        (
                            tuple(map(rounded, list(e.dxf.start)[:2])),
                            tuple(map(rounded, list(e.dxf.end)[:2])),
                        )
                    )
                )
                for e in entities.query("LINE")
            }
            apertures = []
            if tag == "Flux61":
                for k in p["keys"]:
                    apertures.append((k["x"], h - k["y"], 7, 7))
                    if k["u"] >= 2:
                        span = 50 if k["u"] == 6.25 else 11.9
                        apertures.extend(
                            (k["x"] + d, h - k["y"] - 0.4, 3.5, 8.25) for d in (-span, span)
                        )
            else:
                for r, c in itertools.product(range(p["rows"]), range(p["columns"])):
                    x = p["first_center"][0] + p["unit_mm"] * c
                    y = h - p["first_center"][1] - p["unit_mm"] * r
                    off = p["mx_cutout_mm"] / 2
                    apertures.append((x, y, off, off))
            require(len(apertures) == n + stabs, "window count")
            for x, y, offx, offy in apertures:
                cc = [
                    (rounded(x + i * offx), rounded(y + j * offy))
                    for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
                ]
                for a, b in zip(cc, cc[1:] + cc[:1]):
                    require(tuple(sorted((a, b))) in edges, f"{tag} aperture {x},{y}")
            if p.get("half") == "L":
                require(p["plate_notch"][0] < 128 - 2.5, "link clearance")
            else:
                require(p["controller_center_x"] - 8.89 - p["plate_notch"][0] > 2, "controller slot")
            if tag == "Flux61":
                require(
                    p["plate_notch"][1] - 51.53 > 3
                    and p["controller_center_x"] - 10.5 - p["plate_notch"][0] > 5,
                    "Pico clearance",
                )
            else:
                require(
                    p["plate_notch"][1] - (p["header_start_y"] - 1.27 + 33.02) > 4, "controller base"
                )
            report["dxfs"][tag] = {
                "apertures": n,
                "screw_holes": len(circles),
                "width_mm": p["mx_cutout_mm"],
            }
            if stabs:
                report["dxfs"][tag]["stabilizer_windows"] = stabs
        print(file.stem, obj["size"], "OK", flush=True)
    require(len(report["dxfs"]) >= 11 and len(report["parts"]) >= 28, "missing outputs")
    assembly = bd.import_step(ROOT / "Review/grove42_assembly.step")
    require(assembly.is_valid and len(assembly.solids()) == 96, "Grove42 assembly")
    require(sorted(len(a.solids()) for a in assembly.children) == [47, 49], "Grove42 halves")
    require(abs(assembly.bounding_box().min.Z) < 0.0001, "level ground")
    require(len(report["palm"]) == 3, "missing palm parts")
    report["desk_bounds"] = desk_bounds()
    report["review"] = {
        "grove42_assembly": {
            "solids": 96,
            "size": [rounded(v) for v in assembly.bounding_box().size],
            "prototype_only": True,
        }
    }
    (ROOT / "checks" / "results.json").write_text(json.dumps(report, indent=2, default=int) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--export-plate-stl",
        "--tessellate",
        action="store_true",
        help="Export slotted plates and Classic trays from saved STEP solids",
    )
    run(parser.parse_args().export_plate_stl)
