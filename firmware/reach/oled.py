"""Grove42 display option. Original 128 x 64 SSD1306 framebuffer. No text input is logged.
The scan and HID paths run before each optional display slice. Use the dedicated QT bus.
"""

FONT = {
    "A": (14, 17, 17, 31, 17, 17, 17),
    "B": (30, 17, 17, 30, 17, 17, 30),
    "S": (15, 16, 16, 14, 1, 1, 30),
    "E": (31, 16, 16, 30, 16, 16, 31),
    "F": (31, 16, 16, 30, 16, 16, 16),
    "N": (17, 25, 25, 21, 19, 19, 17),
    "1": (4, 12, 4, 4, 4, 4, 14),
    "2": (14, 17, 1, 2, 4, 8, 31),
    "L": (16, 16, 16, 16, 16, 16, 31),
    "R": (30, 17, 17, 30, 20, 18, 17),
}
WIDTH = 128
HEIGHT = 64
PRESENT = (0x3C, 0x3D)
DIM_AFTER = 12
OFF_AFTER = 75
FRAGMENT = 24


def write_pixels(frame, hand, layer, pressed):
    """The index of a lit tile is its physical slot in the 42-key global keymap."""

    def fill(x, y, w, h, on=True):
        for yy in range(y, y + h):
            mask = 1 << (yy & 7)
            start = (yy >> 3) * 128 + x
            for i in range(start, start + w):
                if on:
                    frame[i] |= mask
                else:
                    frame[i] &= 255 - mask

    def label(s, x, y, scale=1, lit=True):
        for letter in s:
            for row, pattern in enumerate(FONT[letter]):
                for col in range(5):
                    if pattern & (16 >> col):
                        fill(x + col * scale, y + row * scale, scale, scale, lit)
            x += 6 * scale

    if hand not in ("L", "R") or layer not in (0, 1, 2):
        raise ValueError("display state")
    for i in range(1024):
        frame[i] = 0
    fill(2, 3, 22, 18)
    fill(4, 1, 18, 22)
    label(hand, 8, 5, 2, False)
    label(("BASE", "FN1", "FN2")[layer], 34, 2, 3)
    # Three layer ticks. Only the current layer is tall.
    for j in range(3):
        fill(111 + 6 * j, 9 if j != layer else 5, 4, 7 if j != layer else 15)
    fill(2, 26, 124, 1)
    for r in range(4):
        for c in range(3 if r == 3 else 6):
            n = (
                (r * 12 + c + (0 if hand == "L" else 6))
                if r < 3
                else 36 + c + (0 if hand == "L" else 3)
            )
            x = 2 + 21 * (c + (3 if r == 3 and hand == "L" else 0))
            y = 30 + 9 * r
            fill(x, y, 19, 6)
            if not (pressed & (1 << n)):
                fill(x + 1, y + 1, 17, 4, False)
    return frame


def image(hand, layer, pressed=()):
    return write_pixels(bytearray(1024), hand, layer, sum(1 << (i - 1) for i in set(pressed)))


class Screen:
    """Each service call submits at most one short data run, with fail-open display handling."""

    def __init__(self, bus, hand, address, now):
        self.bus = bus
        self.hand = hand
        self.address = address
        self.ok = True
        self.last = now
        self.due = now
        self.mode = 0
        self.state = None
        self.fb = bytearray(1024)
        self.sent = bytearray(1024)
        self.packet = bytearray(FRAGMENT + 1)
        self.packet[0] = 64
        self.cursor = 0
        self.active = False
        self.initial = True
        # Display off until the first eight pages have replaced power-on RAM.
        self.send(
            bytes(
                (
                    0,
                    0xAE,
                    0xD5,
                    0x80,
                    0xA8,
                    63,
                    0xD3,
                    0,
                    0x40,
                    0x8D,
                    0x14,
                    0x20,
                    2,
                    0xA1,
                    0xC8,
                    0xDA,
                    0x12,
                    0x81,
                    0x7F,
                    0xD9,
                    0xF1,
                    0xDB,
                    0x40,
                    0xA4,
                    0xA6,
                    0x2E,
                )
            )
        )

    def send(self, data):
        self.bus.writeto(self.address, data)

    def close(self):
        self.ok = False
        try:
            self.bus.deinit()
        except Exception:
            pass

    def tick(self, engine, change, now):
        if not self.ok:
            return
        try:
            self.service(engine, change, now)
        except Exception:
            self.close()

    def service(self, engine, change, now):
        if change or now < self.last:
            self.last = now
        age = now - self.last
        mode = 2 if age >= OFF_AFTER else 1 if age >= DIM_AFTER else 0
        if mode != self.mode and not self.initial:
            self.send(bytes((0, 0xAE)) if mode == 2 else bytes((0, 0x81, 0x14 if mode else 0x7F, 0xAF)))
            self.mode = mode
        if mode == 2:
            return
        layer = engine.fn[-1][1] if engine.fn else 0
        held = 0
        for i in engine.down:
            if i >= 0:
                held |= 1 << i
        state = (layer, held)
        # Finish a frame before coalescing later scan changes. No busy waits.
        if not self.active and self.state != state and now >= self.due:
            write_pixels(self.fb, self.hand, layer, held)
            self.state = state
            self.cursor = 0
            self.active = True
            self.due = now + 0.045
        if not self.active:
            return
        i = self.cursor
        if not self.initial:
            while i < 1024 and self.fb[i] == self.sent[i]:
                i += 1
        if i < 1024:
            page, col = divmod(i, 128)
            count = min(FRAGMENT, 128 - col)
            self.send(bytes((0, 0xB0 | page, col & 15, 0x10 | (col >> 4))))
            self.packet[1 : count + 1] = self.fb[i : i + count]
            self.send(memoryview(self.packet)[: count + 1])
            self.sent[i : i + count] = self.fb[i : i + count]
            self.cursor = i + count
        if i >= 1024 or self.cursor >= 1024:
            self.active = False
            if self.initial:
                self.send(bytes((0, 0xAF)))
                self.initial = False


def open_screen(hand, now):
    bus = None
    try:
        import board, busio

        bus = busio.I2C(board.SCL, board.SDA, frequency=400000)
        if not bus.try_lock():
            raise RuntimeError("dedicated QT port is busy")
        seen = bus.scan()
        devices = [a for a in PRESENT if a in seen]
        if len(devices) == 1:
            return Screen(bus, hand, devices[0], now)
    except Exception:
        pass
    if bus is not None:
        try:
            bus.deinit()
        except Exception:
            pass
    return None
