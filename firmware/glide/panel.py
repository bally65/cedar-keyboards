"""Optional interface controller. A failed touch scan or OLED must leave typing available."""

from oled import Screen, PRESENT, FRAGMENT, DIM_AFTER, OFF_AFTER
from surface import Control, Sensors, pin_order
from glyphs import paint


class Display(Screen):
    def service(self, engine, change, now):
        if change or now < self.last:
            self.last = now
        elapsed = now - self.last
        target = 2 if elapsed >= OFF_AFTER else (1 if elapsed >= DIM_AFTER else 0)
        level = self.control.level
        contrast = level * 16 - 1
        if target == 1:
            contrast = max(1, min(20, contrast // 4))
        if not self.initial and (self.mode != target or self.sent_level != level):
            if target == 2:
                self.send(bytes((0, 0xAE)))
            else:
                self.send(bytes((0, 0x81, contrast, 0xAF)))
            self.mode = target
            self.sent_level = level
        if target == 2:
            return
        layer = engine.fn[-1][1] if engine.fn else 0
        pressed = 0
        for i in engine.down:
            if i >= 0:
                pressed |= 1 << i
        hint = self.control.hint
        key = (layer, pressed, hint, level)
        if not self.active and key != self.state and now >= self.due:
            paint(self.fb, self.hand, layer, pressed, hint, level)
            self.state = key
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
            n = min(FRAGMENT, 128 - col)
            self.send(bytes((0, 0xB0 | page, col & 15, 0x10 | (col >> 4))))
            self.packet[1 : n + 1] = self.fb[i : i + n]
            self.send(memoryview(self.packet)[: n + 1])
            self.sent[i : i + n] = self.fb[i : i + n]
            self.cursor = i + n
        if i >= 1024 or self.cursor >= 1024:
            self.active = False
            if self.initial:
                self.initial = False
                self.send(bytes((0, 0x81, contrast, 0xAF)))
                self.sent_level = level


class Panel:
    def __init__(self, hw, devices, now):
        self.control = Control(next((d for d in devices if d.usage_page == 12 and d.usage == 1), None))
        self.electrodes = []
        self.sensors = Sensors()
        self.raw = [0] * 6
        self.index = 0
        self.next = 0
        self.screen = None
        self.message = None
        try:
            import board, touchio

            for n in pin_order(hw):
                self.electrodes.append(touchio.TouchIn(getattr(board, n)))
        except Exception:
            self.no_touch()
        bus = None
        try:
            import board, busio

            bus = busio.I2C(board.SCL, board.SDA, frequency=400000)
            if not bus.try_lock():
                raise RuntimeError("busy")
            seen = bus.scan()
            oleds = [a for a in PRESENT if a in seen]
            if len(oleds) != 1:
                raise ValueError("check QT connection")
            screen = Display(bus, hw["side"], oleds[0], now)
            screen.control = self.control
            screen.sent_level = 0
            self.screen = screen
        except Exception:
            if bus is not None:
                try:
                    bus.deinit()
                except Exception:
                    pass

    def clear(self):
        self.control.release()
        self.control.reset()
        self.index = 0

    def no_touch(self):
        self.clear()
        for q in self.electrodes:
            try:
                q.deinit()
            except Exception:
                pass
        self.electrodes = []

    def tick(self, engine, change, now):
        c = self.control
        c.expire(now)
        if self.electrodes:
            try:
                if engine.down:
                    if self.index or not c.events.rearm:
                        self.clear()
                    c.events.free = 0
                elif now >= self.next:
                    # Interleave scans and always finish one full frame before a gesture.
                    self.next = now + 0.00075
                    self.raw[self.index] = self.electrodes[self.index].raw_value
                    self.index += 1
                    if self.index == 6:
                        self.index = 0
                        x = self.sensors.position(self.raw)
                        if c.change(x, now):
                            change = True
            except Exception:
                self.no_touch()
        c.flush(now)
        if self.screen:
            self.screen.tick(engine, change, now)

    def close(self):
        self.no_touch()
        if self.screen:
            self.screen.close()
