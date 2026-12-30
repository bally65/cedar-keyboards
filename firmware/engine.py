"""Portable, dependency-free USB HID keyboard state machine. Indexes always follow the PCB."""

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
SIMPLE = {ch: 4 + i for i, ch in enumerate(LETTERS)}
SIMPLE.update({ch: 30 + i for i, ch in enumerate("1234567890")})
SIMPLE.update(
    {
        "ENTER": 40,
        "ESC": 41,
        "BSP": 42,
        "TAB": 43,
        "SPACE": 44,
        "MINUS": 45,
        "EQUAL": 46,
        "LB": 47,
        "RB": 48,
        "BSL": 49,
        "SEMI": 51,
        "QUOTE": 52,
        "GRAVE": 53,
        "COMMA": 54,
        "DOT": 55,
        "SLASH": 56,
        "CAPS": 57,
        "PRT": 70,
        "SCROLL": 71,
        "PAUSE": 72,
        "INS": 73,
        "HOME": 74,
        "PGUP": 75,
        "DEL": 76,
        "END": 77,
        "PGDN": 78,
        "RIGHT": 79,
        "LEFT": 80,
        "DOWN": 81,
        "UP": 82,
        "NUM": 83,
        "NDIV": 84,
        "NMUL": 85,
        "NSUB": 86,
        "NADD": 87,
        "NENTER": 88,
        "N0": 98,
        "NDOT": 99,
        "APP": 101,
    }
)
for i in range(1, 13):
    SIMPLE["F" + str(i)] = 57 + i
for i in range(1, 10):
    SIMPLE["N" + str(i)] = 88 + i
MODS = {"CTRL": 1, "SHIFT": 2, "ALT": 4, "GUI": 8, "RCTRL": 16, "RSHIFT": 32, "RALT": 64, "RGUI": 128}
# US HID usage IDs, interpreted by the host's active language/IME.
SHIFTED = {
    "EXCL": "1",
    "AT": "2",
    "HASH": "3",
    "DOLLAR": "4",
    "PERCENT": "5",
    "CARET": "6",
    "AMP": "7",
    "STAR": "8",
    "LP": "9",
    "RP": "0",
    "UNDER": "MINUS",
    "PLUS": "EQUAL",
    "LC": "LB",
    "RC": "RB",
    "PIPE": "BSL",
    "COLON": "SEMI",
    "DQUOTE": "QUOTE",
    "TILDE": "GRAVE",
    "LT": "COMMA",
    "GT": "DOT",
    "QMARK": "SLASH",
}
FN = ("FN1", "FN2")


def decode(s):
    if not isinstance(s, str) or not s or len(s) > 50:
        raise ValueError("key syntax")
    if s in ("NONE", "TRNS", "FN1", "FN2"):
        return 0, 0
    if s in SHIFTED:
        return 2, SIMPLE[SHIFTED[s]]
    m = 0
    k = 0
    for t in s.split("+"):
        if t in MODS and not k and not m & MODS[t]:
            m |= MODS[t]
        elif t in SIMPLE and not k:
            k = SIMPLE[t]
        else:
            raise ValueError("Unsupported key: " + s)
    return m, k


def validate_thresholds(opt):
    if not isinstance(opt, dict):
        raise ValueError("missing Hall settings")
    for key, lo, hi in (("press", 15, 95), ("release", 2, 90), ("delta", 4, 45)):
        v = opt.get(key)
        if type(v) is not int or not lo <= v <= hi:
            raise ValueError("invalid " + key)
    if opt["release"] >= opt["press"] or type(opt.get("rapid")) is not bool:
        raise ValueError("release must be below press and rapid must be boolean")


def validate(cfg, model, count):
    if (
        not isinstance(cfg, dict)
        or type(cfg.get("schema")) is not int
        or cfg.get("schema") != 1
        or cfg.get("model") != model
    ):
        raise ValueError("keymap model or schema")
    ls = cfg.get("layers")
    if not isinstance(ls, list) or len(ls) != 3:
        raise ValueError("three layers required")
    for i, layer in enumerate(ls):
        if not isinstance(layer, list) or len(layer) != count:
            raise ValueError("wrong key count")
        for s in layer:
            decode(s)
            if not i and s == "TRNS":
                raise ValueError("base cannot be transparent")
            if i and s in FN:
                raise ValueError("Fn keys belong to base")
    for name in FN:
        if name not in ls[0]:
            raise ValueError("keep a key for " + name)
    opt = cfg.get("hall")
    validate_thresholds(opt)
    overrides = opt.get("keys", {})
    if not isinstance(overrides, dict) or (overrides and not model.startswith("Flux")):
        raise ValueError("Hall overrides require a Flux board")
    for name, thresholds in overrides.items():
        if (
            not isinstance(name, str)
            or not 1 <= len(name) <= 3
            or any(c not in "0123456789" for c in name)
            or str(int(name)) != name
            or not 1 <= int(name) <= count
        ):
            raise ValueError("invalid physical key number")
        validate_thresholds(thresholds)
        if len(thresholds) != 4:
            raise ValueError("unexpected per-key parameter")
    return cfg


class Engine:
    """Resolve a key only when pressed. Release the original key even if Fn is released first."""

    def __init__(self, layers):
        self.layers = layers
        self.down = {}
        self.fn = []

    def resolve(self, i):
        if self.layers[0][i] in FN:
            return self.layers[0][i]
        for pos, layer in reversed(self.fn):
            s = self.layers[layer][i]
            if s != "TRNS":
                return s
        return self.layers[0][i]

    def event(self, i, pressed):
        if not 0 <= i < len(self.layers[0]):
            raise ValueError("bad switch id")
        if pressed:
            if i in self.down:
                return
            s = self.resolve(i)
            if s in FN:
                self.fn.append((i, int(s[-1])))
            self.down[i] = decode(s)
        elif i in self.down:
            del self.down[i]
            self.fn = [pair for pair in self.fn if pair[0] != i]

    def report(self):
        # Suppress the entire overflow chord, including its modifiers.
        out = bytearray(8)
        n = 2
        for mod, k in self.down.values():
            if k and k not in out[2:]:
                if n >= 8:
                    continue
                out[n] = k
                n += 1
            out[0] |= mod
        return out

    def clear(self):
        self.down.clear()
        self.fn.clear()


class Travel:
    """Thresholds are % of the measured ADC span, NOT mm of physical travel."""

    def __init__(self, rest, full, config):
        if len(rest) != len(full) or not rest:
            raise ValueError("calibration length")
        self.span = [b - a for a, b in zip(rest, full)]
        if any(abs(v) < 1200 for v in self.span):
            raise ValueError("insufficient ADC range")
        self.rest = rest
        n = len(rest)
        # Physical switch numbers are one-based in the editor, PCB and JSON.
        by_key = config.get("keys", {})
        self.opt = [by_key.get(str(i + 1), config) for i in range(n)]
        self.low = [0] * n
        self.high = [0] * n
        self.active = [False] * n
        self.armed = [False] * n
        self.pending = [0] * n

    def percent(self, i, raw):
        return min(100, max(0, (raw - self.rest[i]) * 100 // self.span[i]))

    def update(self, i, raw):
        v = self.percent(i, raw)
        opt = self.opt[i]
        if self.active[i]:
            self.high[i] = max(self.high[i], v)
            fire = v <= 2 or (self.high[i] - v >= opt["delta"] if opt["rapid"] else v <= opt["release"])
        else:
            self.low[i] = min(self.low[i], v)
            if v <= 2:
                self.armed[i] = False
            fire = (
                v >= opt["press"]
                if not (opt["rapid"] and self.armed[i])
                else (v >= self.low[i] + opt["delta"])
            )
        self.pending[i] = self.pending[i] + 1 if fire else 0
        if self.pending[i] < 2:
            return None
        self.pending[i] = 0
        self.active[i] = not self.active[i]
        self.armed[i] = v > 2
        self.high[i] = self.low[i] = v
        return self.active[i]
