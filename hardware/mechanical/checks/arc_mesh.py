"""Tessellate the published keywell parts. Use absolute deflection for the spherical dish."""

from pathlib import Path
import build123d as bd
import sys
import trimesh
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
from OCP.IMeshTools import IMeshTools_Parameters

MECH = Path(__file__).resolve().parents[1]
ARC = MECH / "Arc"
sys.path.insert(0, str(MECH / "src"))
from arc_layout import PARTS, STEMS


def fine(shape, path):
    p = IMeshTools_Parameters()
    p.Relative = False
    p.InParallel = True
    p.Deflection = p.DeflectionInterior = 0.0055
    p.Angle = p.AngleInterior = 0.15
    p.ControlSurfaceDeflection = True
    p.EnableControlSurfaceDeflectionAllSurfaces = True
    mesher = BRepMesh_IncrementalMesh(shape.wrapped, p)
    if not mesher.IsDone():
        raise ValueError("cap tessellation")
    writer = StlAPI_Writer()
    writer.ASCIIMode = False
    if not writer.Write(shape.wrapped, str(path)):
        raise ValueError("STL writing")


def part(name, export=False, folder=ARC):
    shape = bd.import_step(folder / "STEP" / (name + ".step"))
    path = folder / "STL" / (name + ".stl")
    if not shape.is_valid or len(shape.solids()) != 1:
        raise ValueError(name + " invalid solid")
    if export:
        if name in STEMS:
            fine(shape, path)
        else:
            bd.export_stl(shape, path, tolerance=0.017, angular_tolerance=0.17)
    m = trimesh.load_mesh(path)
    if not (m.is_watertight and m.is_volume and m.body_count == 1):
        raise ValueError(name + " open")
    ratio = abs(m.volume / shape.volume - 1)
    if ratio >= 0.0005:
        raise ValueError((name, "volume", ratio))
    required = (
        -52
        if name.startswith("grove42")
        else 2
        if name in STEMS or name == "arc_lift"
        else -10
        if name == "arc_fit"
        else -4
    )
    if m.euler_number != required:
        raise ValueError(name + " openings")
    if abs(m.bounds[0][2]) > 0.001:
        raise ValueError(name + " printing datum")
    return dict(
        size_mm=[round(float(i), 4) for i in shape.bounding_box().size],
        volume_mm3=round(shape.volume, 3),
        mesh_volume_mm3=round(float(m.volume), 3),
        relative_volume_error=round(float(ratio), 7),
        watertight=True,
        solids=1,
    )


if __name__ == "__main__":
    for name in PARTS:
        print(name, part(name, True), flush=True)
