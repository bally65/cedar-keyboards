"""Seeded host simulation, not touch-response, ESD, moisture or usability measurements."""

from pathlib import Path
import sys, math, random, json, hashlib, runpy, base64, itertools

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parents[1]
sys.path[:0] = [str(ROOT / "firmware/glide"), str(ROOT / "firmware/reach")]
from surface import Gesture, Control, Sensors, pin_order, SAMPLES, VOL_UP, VOL_DOWN, MUTE
from glyphs import pixels


def training(seed, touch):
    rng = random.Random(seed)
    pads = Sensors()
    base = [rng.randint(390, 770) for i in range(6)]

    def sample(x, noise):
        strength = [rng.randint(-noise, noise) + i for i in base]
        if x is not None:
            for i in range(6):
                strength[i] += round(touch * base[i] * math.exp(-(((x - i) / 0.84) ** 2)))
        return pads.position(strength)

    for i in range(SAMPLES):
        assert sample(None, 7) == -1
    return sample


def exercise():
    total = 0
    counts = []
    samples = 0
    for i, (touch, n, rev) in enumerate(
        itertools.product([0.34, 0.50, 0.64], [15, 24, 36, 68], [False, True])
    ):
        for seed in range(8):
            model = training(seed + 13 * i, touch)
            g = Gesture()
            seq = [None] * 15 + [0.02 + 4.96 * k / (n - 1) for k in range(n)] + [None] * 4
            if rev:
                seq = list(reversed(seq))
            results = []
            for t, x in enumerate(seq):
                p = model(x, 8)
                evt = g.feed(p, t * 0.010)
                if evt:
                    results.append(evt)
                samples += 1
            moves = [e[1] for e in results if e[0] == "VOL"]
            assert moves and not any(e[0] in ("LIGHT", "MUTE") for e in results)
            assert all(j < 0 if rev else j > 0 for j in moves)
            counts.append(abs(sum(moves)))
            total += 1
    idle = training(671, 0.45)
    for k in range(10000):
        assert idle(None, 15) == -1
    return dict(
        physical_sample=False,
        swipes=total,
        sample_frames=samples,
        idle_frames=10000,
        min_steps=min(counts),
        max_steps=max(counts),
        noise_counts=8,
        idle_noise_counts=15,
        description="Assumed bell-shaped contact profile. Tests direction and gesture logic under modeled conditions only.",
    )


def screen_refs():
    result = {}
    for side in "LR":
        for i in range(3):
            for state in [None, "VOL +", "VOL -", "MUTE", "NO USB", *range(1, 17)]:
                b = pixels(
                    side,
                    i,
                    (),
                    "LIGHT" if type(state) == int else state,
                    state if type(state) == int else 8,
                )
                assert len(b) == 1024 and any(b)
                result[f"{side}/{i}/{state if state is not None else 'BASE'}"] = hashlib.sha256(
                    b
                ).hexdigest()
    return result


if __name__ == "__main__":
    q = exercise()
    q["frame_hashes"] = screen_refs()
    (BASE / "checks/gestures.json").write_text(json.dumps(q, indent=2) + "\n")
    print(q["swipes"], "modeled swipes and", len(q["frame_hashes"]), "native frames")
