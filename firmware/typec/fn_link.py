"""Optional local Fn-only relay. Give the two DATA serial ports explicitly.
No discovery, key events, clipboard, persistent log, network, or automatic startup.
Run on a computer with Python 3 and pyserial. Leave both consoles alone.
"""

import argparse, time


def messages(size, side):
    if size not in (42, 48) or side not in ("L", "R"):
        raise ValueError("Model or hand")
    return tuple(f"CK{size}{side}{i}\n".encode("ascii") for i in range(4))


class Channel:
    def __init__(self, source, dest, size, side):
        self.src = source
        self.dst = dest
        self.valid = messages(size, side)
        self.buf = b""
        self.seen = None

    def read(self, now):
        if self.src.in_waiting > 96:
            self.src.reset_input_buffer()
            self.buf = b""
            self.seen = None
            return None
        self.buf += self.src.read(96)
        last = None
        while b"\n" in self.buf:
            data, self.buf = self.buf.split(b"\n", 1)
            if data + b"\n" in self.valid:
                last = data + b"\n"
                self.seen = now
        if len(self.buf) > 6:
            self.buf = b""
        return last

    def clear(self):
        if self.seen is not None:
            self.dst.write(self.valid[0])


def forward(links, now):
    values = [c.read(now) for c in links]
    if all(c.seen is not None and 0 <= now - c.seen < 0.15 for c in links):
        for c, data in zip(links, values):
            if data is not None and c.dst.write(data) != len(data):
                raise OSError("Fn channel did not accept a complete message")


def main():
    import serial

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("size", type=int, choices=(42, 48))
    ap.add_argument("left")
    ap.add_argument("right")
    a = ap.parse_args()
    if a.left == a.right:
        ap.error("Two different data ports required")

    def port(name):
        return serial.Serial(name, 115200, timeout=0, write_timeout=0.05)

    with port(a.left) as left, port(a.right) as right:
        links = (Channel(left, right, a.size, "L"), Channel(right, left, a.size, "R"))
        for c in links:
            c.src.reset_input_buffer()
        start = time.monotonic()
        connected = False
        try:
            while True:
                now = time.monotonic()
                forward(links, now)
                both = all(c.seen is not None and now - c.seen < 0.3 for c in links)
                if both and not connected:
                    print("Two matching hands. Only Fn states are shared. Ctrl+C stops.")
                    connected = True
                elif not both and now - start > 3:
                    raise SystemExit("Check USB data ports, side and model. Fn link stopped.")
                time.sleep(0.001)
        except KeyboardInterrupt:
            pass
        finally:
            if connected:
                for c in links:
                    try:
                        c.clear()
                    except OSError:
                        pass


if __name__ == "__main__":
    main()
