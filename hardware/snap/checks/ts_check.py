"""Secondary tscircuit model. Run in the full project with the electrical dependencies installed."""

from pathlib import Path
import subprocess, sys, shutil, json

base = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(base / "src"))
from snap_board import design, circuit

e = base.parent / "electrical"
cli = e / "node_modules/.bin/tsci"
for hand in "LR":
    tag = "Grove42Snap" + hand
    target = e / "dist" / tag
    target.mkdir(exist_ok=True, parents=True)
    shutil.copyfile(base / "reference/array.circuit.tsx", target / "index.circuit.tsx")
    (target / "design.json").write_text(json.dumps(circuit(design(hand)), indent=2) + "\n")

    def run(*a):
        return subprocess.run(a, cwd=target, stdout=subprocess.PIPE, text=True, check=True).stdout

    n = run(cli, "check", "netlist", "index.circuit.tsx")
    n = "\n".join(row.rstrip() for row in n.splitlines()).rstrip() + "\n"
    (target / "netlist.txt").write_text(n)
    print(hand, n[:33], flush=True)
    output = e / "dist/dist" / tag / "index/circuit.json"
    path = target / "dist/index/circuit.json"
    for p in (output, path):
        if p.exists():
            p.unlink()
    run(cli, "build", "index.circuit.tsx")
    if output.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(output, path)
    print(tag, json.loads(path.read_text())[0]["type"], flush=True)
    if (base / "checks/ts_validate.py").exists():
        print(run(sys.executable, "-B", base / "checks/ts_validate.py", "netlist.txt"), flush=True)
        proof = base / "reference" / tag
        proof.mkdir(exist_ok=True, parents=True)
        for name in ["geometry-notes.json", "netlist.txt"]:
            shutil.copyfile(target / name, proof / name)
        for fmt, dest in [
            ("pcb-svg", "pcb.svg"),
            ("schematic-svg", "schematic.svg"),
            ("gerbers", "reference-only.zip"),
        ]:
            run(cli, "export", "index.circuit.tsx", "-f", fmt, "-o", dest)
            if not (target / dest).stat().st_size:
                raise ValueError(dest)
