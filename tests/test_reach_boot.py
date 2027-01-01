"""Boot both archived keyboard variants against simulated CircuitPython device interfaces."""

import json, os, sys, tempfile, time, runpy, unittest, zipfile
from types import SimpleNamespace
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def replay(working, n, hand, display):
    tag = 42
    h = runpy.run_path(str(working / "hardware.py"))["HW"]
    keys = h["scan_map"]
    locals_ = sorted([j for j, x in enumerate(keys) if x >= 0])
    assert len(locals_) == tag // 2
    now = [0.0]
    emitted = []
    names = []
    active = [False, False]

    def clock():
        now[0] += 0.002
        return now[0]

    def pause(x):
        now[0] += x

    class Done(Exception):
        pass

    labels = json.loads((working / "keymap.json").read_text())["layers"][0]

    class Events:
        overflowed = False

        def __init__(self):
            self.events = [None] * 35

            ordinary = next(i for i in locals_ if labels[keys[i]] in ("Q", "Y"))
            fn = next(i for i in locals_ if labels[keys[i]].startswith("FN"))
            for key in locals_:
                self.events.extend([(key, True), None, (key, False), None])
            self.events.extend([None] * 145)
            self.events.extend(
                [(fn, True), None, (ordinary, True), None, (fn, False), None, (ordinary, False), None]
            )

        def get_into(self, change):
            if not self.events:
                raise Done()
            value = self.events.pop(0)
            if value is None:
                return False
            change.key_number, change.pressed = value
            return True

    def MK(**kw):
        assert (
            list(kw["row_pins"]) == h["row_pins"]
            and list(kw["column_pins"]) == h["column_pins"]
            and kw["columns_to_anodes"]
            and kw["debounce_threshold"] == 2
        )
        return SimpleNamespace(events=Events())

    class Bus:
        def __init__(self):
            self.closed = False
            self.frames = []

        def try_lock(self):
            return True

        def scan(self):
            return [] if display == "off" else [0x3C]

        def writeto(self, address, raw):
            assert address == 0x3C
            if display == "fault" and len(self.frames) > 7:
                raise OSError("display removed")
            self.frames.append(bytes(raw))

        def deinit(self):
            self.closed = True

    bus = Bus()
    modules = {
        "busio": SimpleNamespace(I2C=lambda *a, **kw: bus),
        "keypad": SimpleNamespace(KeyMatrix=MK, Event=SimpleNamespace),
        "board": SimpleNamespace(
            board_id="adafruit_kb2040",
            SCL=13,
            SDA=12,
            **{n: n for n in h["column_pins"] + h["row_pins"]},
        ),
        "usb_hid": SimpleNamespace(
            devices=[
                SimpleNamespace(
                    usage_page=1, usage=6, send_report=lambda report: emitted.append(bytes(report))
                )
            ]
        ),
        "usb_cdc": SimpleNamespace(
            data=None, enable=lambda **k: active.__setitem__(0, k["data"] and k["console"])
        ),
        "usb_midi": SimpleNamespace(disable=lambda: active.__setitem__(1, True)),
        "supervisor": SimpleNamespace(set_usb_identification=lambda product: names.append(product)),
    }

    with (
        patch.dict(sys.modules, modules),
        patch.object(time, "monotonic", clock),
        patch.object(time, "sleep", pause),
    ):
        for module in ("hardware", "engine", "scanner", "keyhalf", "oled"):
            sys.modules.pop(module, None)
        runpy.run_path("boot.py")
        try:
            runpy.run_path("code.py")
        except Done:
            pass
        from engine import decode

        want = [decode(labels[keys[i]]) for i in locals_ if not labels[keys[i]].startswith("FN")]
        nonempty = [(m[0], m[2]) for m in emitted if any(m)]
        assert nonempty[:-1] == want, (nonempty, want)
        assert nonempty[-1] == (0, 30 if hand == "L" else 64), (n, hand, nonempty[-1])
        assert emitted[-1] == bytes(8) and all(active) and hand in names[0]
        assert bus.closed and (len(bus.frames) > 100 if display == "ok" else len(bus.frames) <= 8), (
            n,
            hand,
            display,
            len(bus.frames),
        )
        return dict(
            display_transactions=len(bus.frames),
            scanned=len(locals_),
            fn=True,
            final_idle=True,
            usb_product=names[0],
            physical=False,
        )


def exercise():
    results = {}
    for name in ("Grove42-Reach-kit", "Grove42-Snap-OLED"):
        z = ROOT / "docs/downloads" / (name + ".zip")
        with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(z) as archive:
            for hand in "LR":
                prefix = f"firmware/{hand}/CIRCUITPY/"
                folder = Path(tmp) / hand
                folder.mkdir()
                for n in archive.namelist():
                    if not n.startswith(prefix):
                        continue
                    entry = n[len(prefix) :]
                    assert entry == Path(entry).name
                    (folder / entry).write_bytes(archive.read(n))
                assert len(list(folder.iterdir())) == 8
                before = Path.cwd()
                try:
                    os.chdir(folder)
                    with patch.object(sys, "path", [str(folder), *sys.path]):
                        for state in ("off", "ok", "fault"):
                            results[name + "/" + hand + "/" + state] = replay(folder, name, hand, state)
                finally:
                    os.chdir(before)
    return results


class BootChecks(unittest.TestCase):
    def test_archived_firmware_enters_and_leaves_idle(self):
        facts = exercise()
        self.assertEqual(len(facts), 12)
        for code, v in facts.items():
            self.assertTrue(v["fn"] and v["final_idle"] and v["scanned"] == 21, code)


if __name__ == "__main__":
    print(json.dumps(exercise(), indent=2))
