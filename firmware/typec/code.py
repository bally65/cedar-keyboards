"""One native USB keyboard per half. Does not need a host application to type."""

import time, gc, json, usb_cdc, usb_hid
from engine import validate
from hardware import HW
import scanner
from keyhalf import Local, Link


def main():
    scanner.check_controller(HW)
    with open("keymap.json") as file:
        config = validate(json.load(file), HW["model"], HW["key_count"])
    engine = Local(config["layers"], HW["scan_map"])
    link = Link(usb_cdc.data, HW["key_count"], HW["side"])
    hid = next(dev for dev in usb_hid.devices if dev.usage_page == 1 and dev.usage == 6)
    empty = bytes(8)
    last = None
    waiting = True
    idle = None
    gc.collect()
    try:
        for frame in scanner.mechanical(HW):
            if frame is None:
                engine.clear()
                link.reset()
                waiting = True
                last = idle = None
                continue
            now = time.monotonic()
            engine.remote(link.tick(now, 0 if waiting else engine.local_mask()))
            for i, down in frame:
                engine.change(i, down, now)
            if waiting:
                if engine.down:
                    idle = None
                elif idle is None:
                    idle = now
                elif now - idle > 0.05:
                    waiting = False
                    engine.clear()
            if frame and not waiting:
                engine.remote(link.tick(now, engine.local_mask()))
            if not frame and last is not None:
                continue
            report = empty if waiting else engine.report()
            if report != last:
                try:
                    hid.send_report(report)
                    last = report
                except OSError:
                    last = None
                    time.sleep(0.025)
    finally:
        try:
            hid.send_report(empty)
        except OSError:
            pass


main()
