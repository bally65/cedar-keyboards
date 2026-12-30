"""Cedar keyboard for KB2040 or Pico running CircuitPython. Copy files from ONE profile."""

import gc
import json
import time
import usb_hid
from engine import Engine, validate
import scanner
from hardware import HW


def main():
    scanner.check_controller(HW)
    with open("keymap.json") as f:
        cfg = validate(json.load(f), HW["model"], HW["key_count"])
    engine = Engine(cfg["layers"])
    hid = next(d for d in usb_hid.devices if d.usage_page == 1 and d.usage == 6)
    if HW.get("touch_pins"):
        scan = scanner.capacitive(HW)
    elif HW["analog"]:
        scan = scanner.magnetic(HW, cfg["hall"])
    else:
        scan = scanner.mechanical(HW)
    empty = bytes(8)
    last = None
    waiting = True
    quiet = None
    gc.collect()
    try:
        for changes in scan:
            if changes is None:
                engine.clear()
                last = None
                waiting = True
                quiet = None
                continue
            for i, pressed in changes:
                engine.event(i, pressed)
            if waiting:
                if engine.down:
                    quiet = None
                elif quiet is None:
                    quiet = time.monotonic()
                elif time.monotonic() - quiet > 0.05:
                    waiting = False
            if not changes and last is not None:
                continue
            data = empty if waiting else engine.report()
            if data == last:
                continue
            try:
                hid.send_report(data)
                last = data
            except OSError:
                last = None
                time.sleep(0.025)
    finally:
        try:
            hid.send_report(empty)
        except OSError:
            pass


main()
