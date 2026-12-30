"""Build the small presentation meshes and the placement table used by the offline viewer."""

import base64, json, math
import numpy as np
import trimesh
from arc_profile import factory, records, TARGET, MECH, ROOT, board
from grove import rounds


def mesh_data(path, goal):
    mesh = trimesh.load_mesh(path)
    mesh = mesh.simplify_quadric_decimation(face_count=goal)
    # Quantization is for the viewer only. The STL files keep the verified mesh.
    assert len(mesh.vertices) < 65536
    XYZ = np.rint(mesh.vertices * 100).astype("<i2")
    F = mesh.faces.astype("<u2")
    return [base64.b64encode(q.tobytes()).decode() for q in (XYZ, F)]


def main():
    dest = ROOT / "docs"
    keys = [
        {
            k: pose[k]
            for k in [
                "code",
                "side",
                "sw",
                "col",
                "row",
                "digit",
                "contact",
                "axis",
                "pitch",
                "roll",
                "yaw",
                "radius",
            ]
        }
        for pose in records(factory())
    ]
    desc = {
        "keys": keys,
        "defaults": factory(),
        "body": {},
        "cap": mesh_data(TARGET / "STL/arc_cap120.stl", 5000),
        "lift": mesh_data(TARGET / "STL/arc_lift.stl", 1800),
    }
    for side in "LR":
        c = board(side)
        perimeter = []
        for start, mid, end in rounds(c):
            x = (start[0] + end[0]) / 2 - mid[0]
            y = (start[1] + end[1]) / 2 - mid[1]
            d = math.hypot(x, y)
            ox = mid[0] + x * 6 / d
            oy = mid[1] + y * 6 / d
            a, b = [math.atan2(pt[1] - oy, pt[0] - ox) for pt in (start, end)]
            span = (b - a + math.pi) % (2 * math.pi) - math.pi
            perimeter.extend(
                [
                    [
                        round(ox + 6 * math.cos(a + span * j / 10), 4),
                        round(124 - oy - 6 * math.sin(a + span * j / 10), 4),
                    ]
                    for j in range(11)
                ]
            )
        desc["body"][side] = dict(
            tray=mesh_data(MECH / "STL" / ("grove42" + side.lower() + "_tray.stl"), 7000),
            perimeter=perimeter,
            screws=c["mounts"],
            link=c["link_x"],
        )
    (dest / "arc-data.js").write_text(
        "// Preview only. Rebuild from verified solids with tools/arc_web.py\nconst ARC_DATA="
        + json.dumps(desc, separators=(",", ":"))
        + ";\n"
    )
    print("Preview records", len(keys))


if __name__ == "__main__":
    main()
