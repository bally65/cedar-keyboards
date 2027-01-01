"""Grove42 Snap factory-only service script. Temporarily use as code.py.
Runs on the populated KB2040 with the stock Grove42 scanner and hardware profile.
Never sends HID keystrokes or records customer input. Restore the shipping code.py.
"""

import time

CHORDS = {"L": ((17, 18), (14, 15, 26)), "R": ((19, 20), (20, 21, 32))}


def sequence(side):
    indices = {"L": (1, 13, 25, 37), "R": (7, 19, 31, 40)}[side]
    return (
        tuple((first + j,) for first, n in zip(indices, (6, 6, 6, 3)) for j in range(n)) + CHORDS[side]
    )


def exercise(frames, cancel, side, clock=time.monotonic, send=print):
    frames = iter(frames)
    tests = sequence(side)
    current = 0
    pressed = set()
    idle_since = clock()
    ready = False
    made = False
    for frame in frames:
        if cancel():
            send("STOP operator")
            return False
        if frame is None:
            send("FAIL queue overflow")
            return False
        now = clock()
        if not ready:
            for idx, on in frame:
                if on:
                    pressed.add(idx + 1)
                else:
                    pressed.discard(idx + 1)
            if pressed or frame:
                idle_since = now
                continue
            if now - idle_since < 0.30:
                continue
            ready = True
            send("Press together then release", tests[current])
        for j, (idx, on) in enumerate(frame):
            key = idx + 1
            wanted = tests[current]
            if (
                key not in wanted
                or (on and (key in pressed or made))
                or (not on and key not in pressed)
            ):
                send("FAIL unexpected SW", key, "expected", wanted)
                return False
            if on:
                pressed.add(key)
                if len(pressed) == len(wanted):
                    made = True
            elif not made:
                send("FAIL release before full chord", wanted)
                return False
            else:
                pressed.remove(key)
                if not pressed:
                    send("OK", current + 1, wanted)
                    made = False
                    current += 1
                    if current < len(tests):
                        send("Press together then release", tests[current])
                    else:
                        if j + 1 != len(frame):
                            send("FAIL trailing event")
                            return False
                        idle_since = now
                        break
        if current == len(tests):
            for tail in frames:
                if cancel() or tail is None or tail:
                    send("FAIL final idle")
                    return False
                if clock() - idle_since >= 0.30:
                    send("PASS", side, "21 switches 2 chords")
                    return True
            break
    send("FAIL incomplete run")
    return False


def main():
    import scanner, supervisor, sys
    from hardware import HW

    if HW["model"] != "Grove42" or HW["key_count"] != 42:
        raise ValueError("Expected Grove42")
    side = HW["side"]
    if sorted(i + 1 for i in HW["scan_map"] if i >= 0) != [row[0] for row in sequence(side)[:-2]]:
        raise ValueError("Check the local scan map")
    scanner.check_controller(HW)

    def command():
        return sys.stdin.read(1).upper() if supervisor.runtime.serial_bytes_available else ""

    print(side, "SNAP QC | Release all switches. Y starts. Q stops.")
    while True:
        c = command()
        if c == "Q":
            return
        if c == "Y":
            break
        time.sleep(0.02)
    exercise(scanner.mechanical(HW), lambda: command() == "Q", side)
    print("Restore the original Grove42 code.py and verify HID before release.")


if __name__ == "__main__":
    main()
