"""RP2040 scanning and calibration. CircuitPython modules are imported only at the hardware boundary."""

import time
import struct


def check_controller(hw):
    import board

    if board.board_id != hw.get("board_id"):
        raise RuntimeError(
            "Wrong controller. Check model, hardware.py and the CircuitPython board build."
        )


def sample_matrix(enable, adc, out, remap=None):
    # Every disabled TMAG5253 output goes high impedance. Never leave an enable
    # asserted, including when ADC reading, an exception or a reload interrupts a frame.
    n = len(enable)
    for col, pin in enumerate(enable):
        time.sleep(0.000010)
        try:
            pin.value = True
            time.sleep(0.000080)
            for row, channel in enumerate(adc):
                index = row * n + col
                if remap is not None:
                    index = remap[index]
                    if index < 0:
                        continue
                _ = channel.value  # discard the first conversion after mux switching
                out[index] = channel.value
        finally:
            pin.value = False


def encode_cal(tag, rest, full):
    if not 0 < len(rest) == len(full) <= 128:
        raise ValueError("calibration size")
    out = bytearray(b"CDRH1" + bytes((len(rest),)))
    out.extend(tag.encode("ascii"))
    out.extend(b"\0")
    for a, b in zip(rest, full):
        if abs(a - b) < 1200:
            raise ValueError("weak span")
        out.extend(struct.pack("<HH", a, b))
    check = sum((i + 1) * v for i, v in enumerate(out)) & 65535
    out.extend(struct.pack("<H", check))
    return out


def decode_cal(tag, n, data):
    head = b"CDRH1" + bytes((n,)) + tag.encode("ascii") + b"\0"
    size = len(head) + n * 4 + 2
    if len(data) < size or data[: len(head)] != head:
        return None
    check = sum((i + 1) * v for i, v in enumerate(data[: size - 2])) & 65535
    if struct.unpack("<H", data[size - 2 : size])[0] != check:
        return None
    pairs = [struct.unpack("<HH", data[i : i + 4]) for i in range(len(head), size - 2, 4)]
    if any(abs(a - b) < 1200 for a, b in pairs):
        return None
    return [p[0] for p in pairs], [p[1] for p in pairs]


def calibrate(read, tag, n):
    import microcontroller, sys, supervisor

    size = 6 + len(tag) + 1 + 4 * n + 2
    if microcontroller.nvm is None or len(microcontroller.nvm) < size:
        raise RuntimeError("Need NVM for Hall calibration")
    prev = microcontroller.nvm[:size]
    prefix = b"CDRH1" + bytes((n,)) + tag.encode("ascii") + b"\0"
    pair = decode_cal(tag, n, prev)
    if pair:
        print("Cedar: send C within 2 s to recalibrate. Release all keys.")
        deadline = time.monotonic() + 2
        while time.monotonic() < deadline:
            if supervisor.runtime.serial_bytes_available and sys.stdin.read(1).upper() == "C":
                break
            time.sleep(0.02)
        else:
            return pair
    elif not (all(x in (0, 255) for x in prev) or prev[: len(prefix)] == prefix):
        raise RuntimeError("NVM in use by another model or program. Back up before clearing.")
    print("CALIBRATION: serial terminal required. Release all keys, then send Y to start.")
    while True:
        if supervisor.runtime.serial_bytes_available and sys.stdin.read(1).upper() == "Y":
            break
        time.sleep(0.05)
    print("Release all keys for 3 seconds")
    time.sleep(3)
    raw = [0] * n
    total = [0] * n
    low = [65535] * n
    high = [0] * n
    for i in range(48):
        read(raw)
        for j, v in enumerate(raw):
            total[j] += v
            low[j] = min(low[j], v)
            high[j] = max(high[j], v)
    if max(b - a for a, b in zip(low, high)) > 700:
        raise RuntimeError("Unstable ADC baseline; check sensors and repeat")
    rest = [x // 48 for x in total]
    full = rest[:]
    print("Press each key fully, then release. Send S to save, Q to cancel.")
    next_status = 0
    while True:
        read(raw)
        for j, v in enumerate(raw):
            if abs(v - rest[j]) > abs(full[j] - rest[j]):
                full[j] = v
        if time.monotonic() >= next_status:
            missing = [i + 1 for i in range(n) if abs(full[i] - rest[i]) < 1200]
            print("Missing key numbers (1-based):", missing)
            next_status = time.monotonic() + 3
        if supervisor.runtime.serial_bytes_available:
            cmd = sys.stdin.read(1).upper()
            if cmd == "Q":
                raise RuntimeError("Calibration cancelled. Old record untouched.")
            if cmd == "S":
                if any(abs(a - b) < 1200 for a, b in zip(rest, full)):
                    print("Not all sensors have a useful span")
                    continue
                if any(abs(a - b) > abs(c - b) * 0.10 for a, b, c in zip(raw, rest, full)):
                    print("Release all keys first")
                    continue
                buf = encode_cal(tag, rest, full)
                microcontroller.nvm[: len(buf)] = buf
                saved = decode_cal(tag, n, microcontroller.nvm[: len(buf)])
                if saved != (rest, full):
                    raise RuntimeError("Calibration storage verification failed")
                print("Calibration saved and verified.")
                return saved


def hall_reader(hw):
    import board, analogio, digitalio

    en = []
    for name in hw["column_pins"]:
        p = digitalio.DigitalInOut(getattr(board, name))
        p.switch_to_output(value=False)
        en.append(p)
    adc = [analogio.AnalogIn(getattr(board, p)) for p in hw["row_pins"]]
    remap = hw.get("scan_map")

    def read(buf):
        sample_matrix(en, adc, buf, remap)

    return read


def magnetic(hw, opts):
    from engine import Travel
    import gc

    n = hw["key_count"]
    read = hall_reader(hw)
    rest, full = calibrate(read, hw["model"], n)
    sensor = Travel(rest, full, opts)
    raw = [0] * n
    gc.collect()
    while True:
        read(raw)
        events = []
        for i, v in enumerate(raw):
            change = sensor.update(i, v)
            if change is not None:
                events.append((i, change))
        yield events


def mechanical(hw):
    import board, keypad

    pins = lambda names: tuple(getattr(board, k) for k in names)
    keys = keypad.KeyMatrix(
        row_pins=pins(hw["row_pins"]),
        column_pins=pins(hw["column_pins"]),
        columns_to_anodes=True,
        interval=0.003,
        max_events=128,
        debounce_threshold=2,
    )
    remap = hw.get("scan_map")
    change = keypad.Event()
    while True:
        if keys.events.overflowed:
            keys.events.clear()
            keys.reset()
            yield None
            continue
        events = []
        while keys.events.get_into(change):
            key = change.key_number
            if remap is not None:
                key = remap[key]
                if key == -1:
                    continue
            events.append((key, change.pressed))
        yield events
        if not events:
            time.sleep(0.0007)


def capacitive(hw):
    """Passive 13.5 mm electrodes with individual 1 MOhm pulldowns. Keep clear at boot."""
    import board, touchio

    inputs = [touchio.TouchIn(getattr(board, k)) for k in hw["touch_pins"]]
    pressed = [False] * len(inputs)
    counts = [0] * len(inputs)
    while True:
        events = []
        for i, key in enumerate(inputs):
            now = key.value
            counts[i] = counts[i] + 1 if now != pressed[i] else 0
            if counts[i] >= 3:
                pressed[i] = now
                counts[i] = 0
                events.append((i, now))
        yield events
        time.sleep(0.003)
