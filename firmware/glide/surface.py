"""Six passive electrodes under the front of each window. No text or touch history.

Sample one high-impedance input between keyboard scans. Gesture distances are in
electrode pitches (5 mm nominal), not calibrated finger travel.
"""

VOL_UP = 0xE9
VOL_DOWN = 0xEA
MUTE = 0xE2
RELEASE = bytes(2)
LEVELS = 16
HOLD = 0.650
TAP = 0.240
GAP = 0.320
STEP = 0.75
MIN_HITS = 3
SAMPLES = 32
# Tuning starts here. Confirm the bare panel noise on every assembled unit.
NOISE = 45
MARGIN = 0.055
JUMP = 2.25


def pin_order(hw):
    if hw.get("model") != "Grove42" or hw.get("side") not in ("L", "R"):
        raise ValueError("wrong hardware")
    key = (len(hw["row_pins"]), len(hw["column_pins"]))
    if key not in ((3, 7), (4, 6)):
        raise ValueError("matrix")
    # Always E1..E6 from left to right as viewed by the typist, never from the back.
    pins = (
        ("D0", "D1", "D2", "D3", "D4", "D5")
        if key == (4, 6) and hw["side"] == "R"
        else ("D0", "D1", "D9", "A0", "A1", "A2")
    )
    if any(p in hw["row_pins"] or p in hw["column_pins"] for p in pins):
        raise ValueError("touch and switch pins overlap")
    return pins


class Sensors:
    """Self-calibration at reset, slow idle drift tracking, contiguous-contact centroid."""

    def __init__(self):
        self.zero = [0.0] * 6
        self.low = [10000] * 6
        self.high = [0] * 6
        self.gate = [0.0] * 6
        self.samples = 0

    def position(self, raw):
        if len(raw) != 6 or any(r <= 0 or r >= 10000 for r in raw):
            raise ValueError("electrode timeout")
        if self.samples < SAMPLES:
            for i in range(6):
                r = raw[i]
                self.zero[i] += r / SAMPLES
                self.high[i] = max(self.high[i], r)
                self.low[i] = min(self.low[i], r)
            self.samples += 1
            if self.samples == SAMPLES:
                for i in range(6):
                    self.gate[i] = max(NOISE, self.zero[i] * MARGIN, 2.5 * (self.high[i] - self.low[i]))
                    if self.gate[i] > 0.65 * self.zero[i]:
                        raise ValueError("unstable baseline")
            return -1
        weight = moment = 0.0
        first = last = -1
        for i in range(6):
            delta = raw[i] - self.zero[i]
            if delta > self.gate[i]:
                if first < 0:
                    first = i
                if last >= 0 and i > last + 1:
                    return -2
                last = i
                w = (delta - 0.6 * self.gate[i]) / self.zero[i]
                weight += w
                moment += w * i
        if last < 0:
            for i in range(6):
                self.zero[i] += (raw[i] - self.zero[i]) * 0.004
            return -1
        if last - first + 1 > 4:
            return -2
        return moment / weight


class Gesture:
    """Values -1, -2 and 0..5 are release, invalid contact and touch respectively."""

    def __init__(self, level=8):
        self.level = max(1, min(LEVELS, level))
        self.reset()

    def reset(self):
        self.start = None
        self.mode = None
        self.tap = None
        self.hits = 0
        self.off = 0
        self.rearm = False
        self.free = 0
        self.anchor = 0
        self.motion = 0
        self.prev = 0
        self.origin = 0
        self.last = None

    def cancel(self):
        self.reset()
        self.rearm = True

    def feed(self, x, now):
        if self.last is not None and (now < self.last or now - self.last > 0.15):
            self.cancel()
        self.last = now
        if x == -2 or x > 5 or (x < 0 and x != -1):
            self.cancel()
            return None
        if self.rearm:
            self.free = self.free + 1 if x == -1 else 0
            if self.free >= 3:
                self.rearm = False
            return None
        if x == -1:
            if self.start is None:
                return None
            self.off += 1
            if self.off < 2:
                return None
            duration = now - self.start
            result = None
            if (
                self.mode is None
                and self.hits >= MIN_HITS
                and 0.025 <= duration <= TAP
                and self.motion < 0.45
            ):
                if (
                    self.tap
                    and 0.040 <= self.start - self.tap[0] <= GAP
                    and abs(self.origin - self.tap[1]) <= 1.1
                ):
                    self.tap = None
                    result = ("MUTE", 0)
                else:
                    self.tap = (now, self.origin)
                    result = ("WAKE", 0)
            else:
                self.tap = None
            self.start = None
            self.mode = None
            self.hits = 0
            self.off = 0
            return result
        self.off = 0
        if self.start is None:
            self.origin = self.prev = self.anchor = x
            self.start = now
            self.motion = 0
            self.hits = 1
            return None
        if abs(x - self.prev) > JUMP or now - self.start >= 6.0:
            self.cancel()
            return None
        self.prev = x
        self.hits += 1
        self.motion = max(self.motion, abs(x - self.origin))
        if self.hits < MIN_HITS:
            return None
        if self.mode is None:
            if self.motion >= STEP:
                self.mode = "VOL"
            elif now - self.start >= HOLD and self.motion < 0.45:
                self.mode = "LIGHT"
                self.anchor = x
                self.tap = None
                return ("LIGHT", self.level)
            elif self.hits == MIN_HITS:
                return ("WAKE", 0)
            else:
                return None
            self.tap = None
        move = int((x - self.anchor) / STEP)
        if not move:
            return None
        self.anchor += move * STEP
        if self.mode == "LIGHT":
            self.level = max(1, min(LEVELS, self.level + move))
            return ("LIGHT", self.level)
        return ("VOL", move)


class Control:
    def __init__(self, device):
        self.device = device
        self.events = Gesture()
        self.pending_release = False
        self.last_send = -1
        self.level = self.events.level
        self.reset()

    def reset(self):
        self.want_mute = False
        self.pending = 0
        self.expiry = 0
        self.hint = None
        self.until = 0
        self.events.cancel()

    def expire(self, now):
        if now >= self.until:
            self.hint = None
        if now > self.expiry:
            self.pending = 0
            self.want_mute = False

    def report(self, text, now):
        self.hint = text
        self.until = now + 0.9

    def change(self, pos, now):
        result = self.events.feed(pos, now)
        if self.events.rearm:
            self.pending = 0
            self.want_mute = False
        if not result:
            if self.events.mode == "LIGHT" and self.events.start is not None:
                self.until = now + 0.9
            return False
        action, n = result
        if action == "WAKE":
            return True
        if action == "LIGHT":
            self.level = n
            self.report("LIGHT", now)
            return True
        if self.device is None:
            self.report("NO USB", now)
            return True
        self.expiry = now + 0.32
        if action == "MUTE":
            self.pending = 0
            self.want_mute = True
            self.report("MUTE", now)
        else:
            self.pending = max(-8, min(8, self.pending + n))
            self.report("VOL +" if n > 0 else "VOL -", now)
        return True

    def flush(self, now):
        if self.device is None:
            self.pending = 0
            self.want_mute = False
            return
        if self.pending_release:
            if now - self.last_send < 0.005:
                return
            try:
                self.device.send_report(RELEASE)
                self.pending_release = False
            except (RuntimeError, OSError, ValueError):
                self.last_send = now
            return
        if now - self.last_send < 0.022 or now > self.expiry:
            return
        if self.want_mute:
            key = MUTE
            self.want_mute = False
        elif self.pending:
            key = VOL_UP if self.pending > 0 else VOL_DOWN
            self.pending += -1 if self.pending > 0 else 1
        else:
            return
        try:
            self.pending_release = True
            self.last_send = now
            self.device.send_report(bytes((key, 0)))
        except (RuntimeError, OSError, ValueError):
            self.pending = 0
            self.report("NO USB", now)

    def release(self):
        if self.pending_release:
            try:
                self.device.send_report(RELEASE)
                self.pending_release = False
            except (OSError, RuntimeError, ValueError):
                pass
