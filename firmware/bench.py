"""Optional serial-only first-article check. Run in place of code.py, then restore code.py.
Requires the matching scanner.py and hardware.py. No keymap, USB HID writes or NVM access.
"""

import time
import scanner


def button_checks(frames, count, quit_now):
    """Check contact closure AND release. Ignore the initial 0.25 s and keys already held."""
    held = set()
    seen = set()
    start = time.monotonic()
    ready = False
    for frame in frames:
        if quit_now():
            return False
        if frame is None:
            print("Event overflow. Restart the check.")
            return False
        for ix, down in frame:
            if down:
                held.add(ix)
            elif ix in held:
                held.remove(ix)
                if ready:
                    seen.add(ix)
                    print("Released position", ix + 1, "/", count, "tested", len(seen))
        if not ready and not held and time.monotonic() - start >= 0.25:
            ready = True
            print("Press and release each physical key. Check the numbers against the fit page.")
        if ready and len(seen) == count and not held:
            return True
    return False


def hall_checks(read, count, quit_now):
    """Measure rest noise, settling indicators and per-sensor changes. Never store calibration."""
    raw = [0] * count
    lo = [65535] * count
    hi = [0] * count
    totals = [0] * count
    print("Release all keys. Measuring rest in 3 seconds.")
    time.sleep(3)
    begin = time.monotonic()
    for _ in range(64):
        read(raw)
        for j, v in enumerate(raw):
            totals[j] += v
            lo[j] = min(lo[j], v)
            hi[j] = max(hi[j], v)
    elapsed = time.monotonic() - begin
    print("64 complete idle scans plus checks in seconds", elapsed)
    for i in range(count):
        if hi[i] - lo[i] > 700 or lo[i] < 256 or hi[i] > 65279:
            print("Check idle noise or clipping at SW", i + 1, lo[i], hi[i])
            return False
    rest = [x // 64 for x in totals]
    print("Follow the SW order on the fit page. Q stops the test.")
    for i in range(count):
        print("Press SW", i + 1, "fully, then release.")
        peak = 0
        returned = 0
        while True:
            if quit_now():
                return False
            read(raw)
            if min(raw) < 256 or max(raw) > 65279:
                print("Possible clipped output. Inspect rails and sensors.")
                return False
            delta = raw[i] - rest[i]
            if abs(delta) > abs(peak):
                peak = delta
            other = next((j for j, v in enumerate(raw) if i != j and abs(v - rest[j]) >= 1200), None)
            if other is not None:
                print("Other sensor moved at SW", other + 1, "while expecting", i + 1)
                return False
            if abs(peak) >= 1200 and abs(delta) * 10 <= abs(peak):
                returned += 1
                if returned >= 3:
                    break
            else:
                returned = 0
        print("SW", i + 1, "rest", rest[i], "idle range", hi[i] - lo[i], "signed span", peak)
    return True


def main():
    import sys, supervisor
    from hardware import HW

    scanner.check_controller(HW)

    def command():
        if supervisor.runtime.serial_bytes_available:
            return sys.stdin.read(1).upper()
        return ""

    def quit_now():
        return command() == "Q"

    print("Cedar bench", HW["model"], "serial test. Send Y to begin or Q to stop.")
    while True:
        value = command()
        if value == "Q":
            return
        if value == "Y":
            break
        time.sleep(0.05)
    if HW["analog"]:
        result = hall_checks(scanner.hall_reader(HW), HW["key_count"], quit_now)
    else:
        source = scanner.capacitive(HW) if HW.get("touch_pins") else scanner.mechanical(HW)
        result = button_checks(source, HW["key_count"], quit_now)
    print("Input check complete." if result else "Check stopped or incomplete.")
    print("Restore the normal code.py before using this as a keyboard.")


if __name__ == "__main__":
    main()
