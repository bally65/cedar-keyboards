"""Cross-check Grove42 in an isolated tscircuit staging directory. KiCad is authoritative."""

from pathlib import Path
import subprocess, sys, shutil, json
from board import generate

base = Path(__file__).resolve().parent
cli = base / "node_modules/.bin/tsci"
if not cli.is_file():
    raise SystemExit("From hardware/electrical, install the pinned dependencies and Bun first.")
for tag in ["Grove42L", "Grove42R"]:
    target = base / "dist" / tag
    target.mkdir(exist_ok=True, parents=True)
    shutil.copyfile(base / "grove.circuit.tsx", target / "index.circuit.tsx")
    (target / "design.json").write_text(json.dumps(generate(tag), indent=2) + "\n")

    def run(*args):
        return subprocess.run(args, cwd=target, check=True, stdout=subprocess.PIPE, text=True).stdout

    net = run(cli, "check", "netlist", "index.circuit.tsx")
    (target / "netlist.txt").write_text(net)
    for generated in [
        base / "dist" / "dist" / tag / "index/circuit.json",
        target / "dist/index/circuit.json",
    ]:
        if generated.is_file():
            generated.unlink()
    run(cli, "build", "index.circuit.tsx")
    # tsci may resolve the build root from the enclosing package.json.
    output = base / "dist" / "dist" / tag / "index/circuit.json"
    expected = target / "dist/index/circuit.json"
    if output.is_file():
        expected.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(output, expected)
    print(tag, run(sys.executable, "-B", base / "validate_ts.py", "netlist.txt"), flush=True)
    for fmt, dest in [
        ("pcb-svg", "pcb.svg"),
        ("schematic-svg", "schematic.svg"),
        ("gerbers", "ts-check-only.zip"),
    ]:
        run(cli, "export", "index.circuit.tsx", "-f", fmt, "-o", dest)
        if not (target / dest).stat().st_size:
            raise ValueError(dest)
