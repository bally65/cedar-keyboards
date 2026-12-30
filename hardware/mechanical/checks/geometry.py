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
    if repair and (fn.stem.endswith("_plate") or fn.stem.startswith(("classic", "flux61"))):
        # Triangulate the serialized B-rep with OpenCascade. Avoid open mesh seams
        # at repeated apertures and posts in the default 0.6.6 tessellation.
        stl.parent.mkdir(exist_ok=True)
        bd.export_stl(shape, stl, tolerance=0.018, angular_tolerance=0.13)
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


def run(repair=False):
    report = {"parts": {}, "split": {}, "dxfs": {}}
    for file in sorted((ROOT / "STEP").glob("*.step")):
        obj = stats(file, repair)
        report["parts"][file.stem] = obj
        stem, typ = file.stem.split("_")
        tag = stem[0].upper() + stem[1:]
        if tag.startswith("Duo"):
            tag = tag[:-1] + tag[-1].upper()
        p = json.loads((ROOT.parent / "electrical" / "projects" / tag / "profile.json").read_text())
        w, h = p["width_mm"], p["height_mm"]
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
    require(len(report["dxfs"]) >= 9 and len(report["parts"]) >= 20, "missing outputs")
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
