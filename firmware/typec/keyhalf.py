"""Resolve both Fn layers locally. A separate optional relay shares only the two Fn bits."""

from engine import Engine, FN

TAP_SECONDS = 0.22
LEASE_SECONDS = 0.18
REFRESH_SECONDS = 0.035


class Local(Engine):
    def __init__(self, layers, indices):
        super().__init__(layers)
        if not any(layers[0][i] in FN for i in indices if i >= 0):
            raise ValueError("Keep a local Fn key on each half")
        self.clear()

    def clear(self):
        super().clear()
        self.tap = None
        self.arm = None
        self.peer = 0

    def change(self, i, pressed, now):
        """A short unused Fn tap followed by a second hold selects the other layer."""
        if pressed:
            if i in self.down:
                return
            key = self.layers[0][i]
            opposite = (
                self.tap is not None and self.tap[0] == i and 0 <= now - self.tap[1] <= TAP_SECONDS
            )
            self.tap = None
            self.arm = None
            super().event(i, True)
            if key in FN:
                if opposite:
                    self.fn[-1] = (i, 3 - self.fn[-1][1])
                else:
                    self.arm = (i, now)
        elif i in self.down:
            if self.arm and self.arm[0] == i:
                if 0 <= now - self.arm[1] <= TAP_SECONDS:
                    self.tap = (i, now)
                self.arm = None
            super().event(i, False)

    def local_mask(self):
        result = 0
        for index, layer in self.fn:
            if index >= 0:
                result |= 1 << (layer - 1)
        return result

    def remote(self, mask):
        if mask not in (0, 1, 2, 3):
            raise ValueError("Invalid Fn mask")
        if mask == self.peer:
            return
        # Local layers have precedence. Never create a key event from a peer frame.
        self.peer = mask
        self.fn = [(-n, n) for n in (1, 2) if mask & (1 << (n - 1))] + [p for p in self.fn if p[0] >= 0]


def packets(count, side):
    if side not in ("L", "R") or count not in (42, 48):
        raise ValueError("Unsupported pair")
    return tuple(("CK" + str(count) + side + str(i) + "\n").encode("ascii") for i in range(4))


class Link:
    """Nonblocking, bounded serial messages. Only matching opposite-hand Fn frames count."""

    def __init__(self, port, count, side):
        self.port = port
        self.push = packets(count, side)
        self.pull = packets(count, "R" if side == "L" else "L")
        if port is not None:
            port.timeout = 0
            port.write_timeout = 0
        self.reset()

    def reset(self):
        self.buffer = b""
        self.last = None
        self.tx = -1
        self.rx = -1
        self.bits = 0

    def tick(self, now, mask):
        p = self.port
        if p is None:
            return 0
        try:
            if not p.connected:
                if self.last is not None or self.rx >= 0 or self.buffer:
                    self.reset()
                return 0
            # Discard backlogs after a host stall instead of replaying old modifiers.
            if p.in_waiting > 96:
                p.reset_input_buffer()
                self.reset()
                return 0
            if p.in_waiting:
                self.buffer += p.read(96) or b""
                while b"\n" in self.buffer:
                    line, self.buffer = self.buffer.split(b"\n", 1)
                    packet = line + b"\n"
                    if packet in self.pull:
                        self.bits = self.pull.index(packet)
                        self.rx = now
                if len(self.buffer) > 6:
                    self.buffer = b""
            if mask != self.last or not 0 <= now - self.tx < REFRESH_SECONDS:
                data = self.push[mask]
                if p.write(data) == len(data):
                    self.last = mask
                else:
                    self.last = None
                self.tx = now
            if not 0 <= now - self.rx < LEASE_SECONDS:
                self.bits = 0
            return self.bits
        except (OSError, ValueError, RuntimeError):
            self.reset()
            return 0
