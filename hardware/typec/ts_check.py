"""Duo controller, keys, traces and drills. For Plus boards only the U1 interface is checked here."""

import subprocess, sys, shutil, json
from build import HERE, DUO, PICO, plus, strip_link

base = HERE.parent / "electrical"
cli = base / "node_modules/.bin/tsci"
if not cli.is_file():
    raise SystemExit("From hardware/electrical, install the pinned dependencies and Bun first.")
for model in (DUO, *PICO):
    tag = model if model == DUO else model + "C"
    target = base / "dist" / tag
    target.mkdir(exist_ok=True, parents=True)
    if tag == DUO:
        source = (base / "index.circuit.tsx").read_text().replace("Cedar 48 · Rev A", "Duo24C · Rev G")
        source = (
            ("import { Fragment } from 'react'\n" + source)
            .replace("<trace name=", '<Fragment key={part.ref+"-"+p.pin}><trace name=')
            .replace('to={"net."+p.net} />', 'to={"net."+p.net} /></Fragment>')
        )
        (target / "index.circuit.tsx").write_text(source)
        proof = strip_link()
    else:
        shutil.copyfile(HERE / "reference.circuit.tsx", target / "index.circuit.tsx")
        b = plus(model)
        proof = dict(
            config=b["config"],
            parts=[next(u for u in b["parts"] if u["ref"] == "U1")],
            traces=[],
            vias=[],
        )

    (target / "design.json").write_text(json.dumps(proof, indent=2) + "\n")

    def run(*args):
        return subprocess.run(args, cwd=target, check=True, stdout=subprocess.PIPE, text=True).stdout

    net = run(cli, "check", "netlist", "index.circuit.tsx")
    net = "\n".join(row.rstrip() for row in net.splitlines()).rstrip() + "\n"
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
    (HERE / "projects" / tag / "checks" / "ts-pins.txt").write_text(net)
    for fmt, dest in [
        ("pcb-svg", "pcb.svg"),
        ("schematic-svg", "schematic.svg"),
        ("gerbers", "ts-check-only.zip"),
    ]:
        run(cli, "export", "index.circuit.tsx", "-f", fmt, "-o", dest)
        if not (target / dest).stat().st_size:
            raise ValueError(dest)
