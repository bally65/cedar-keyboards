"""Monochrome status display. Payloads are actual SSD1306 page data."""

from oled import FONT

OTHER = {
    "V": (17, 17, 17, 17, 17, 10, 4),
    "O": (14, 17, 17, 17, 17, 17, 14),
    "U": (17, 17, 17, 17, 17, 17, 14),
    "M": (17, 27, 21, 17, 17, 17, 17),
    "T": (31, 4, 4, 4, 4, 4, 4),
    "I": (14, 4, 4, 4, 4, 4, 14),
    "G": (14, 17, 16, 23, 17, 17, 14),
    "H": (17, 17, 17, 31, 17, 17, 17),
    "0": (14, 17, 19, 21, 25, 17, 14),
    "3": (30, 1, 1, 14, 1, 1, 30),
    "4": (2, 6, 10, 18, 31, 2, 2),
    "5": (31, 16, 16, 30, 1, 1, 30),
    "6": (14, 16, 16, 30, 17, 17, 14),
    "7": (31, 1, 2, 4, 8, 8, 8),
    "8": (14, 17, 17, 14, 17, 17, 14),
    "9": (14, 17, 17, 15, 1, 1, 14),
    "+": (0, 4, 4, 31, 4, 4, 0),
    "-": (0, 0, 0, 31, 0, 0, 0),
    " ": (0, 0, 0, 0, 0, 0, 0),
    "/": (1, 1, 2, 4, 8, 8, 16),
}


def paint(frame, side, layer, held, hint=None, level=8):
    for i in range(1024):
        frame[i] = 0

    def rect(x, y, w, h, on=True):
        for j in range(y, y + h):
            off = (j >> 3) * 128 + x
            bit = 1 << (j % 8)
            for k in range(off, off + w):
                if on:
                    frame[k] |= bit
                else:
                    frame[k] &= 255 - bit

    def title(text, x, y, size, spacing=2):
        for c in text:
            pattern = FONT.get(c) or OTHER[c]
            for i, row in enumerate(pattern):
                for j in range(5):
                    if row & (16 >> j):
                        rect(x + j * size, y + i * size, size, size)
            x += 5 * size + spacing

    if hint:
        n = 2 if hint == "LIGHT" else 3
        if hint == "LIGHT":
            title("LIGHT", 6, 10, 2, 2)
            title(str(level) + "/16", 122 - (len(str(level)) + 3) * 12, 10, 2)
            for i in range(16):
                h = 16 if i < level else 3
                rect(9 + 7 * i, 52 - h, 5, h)
        else:
            title(hint, (128 - (5 * n + 3) * len(hint) + 3) // 2, 19, n, 3)
            rect(29, 50, 70, 2)
            if hint in ("VOL +", "VOL -"):
                rect(95 if hint == "VOL +" else 26, 47, 8, 8)
        return frame
    title(side, 8, 8, 2)
    rect(27, 7, 1, 16)
    title(("BASE", "FN1", "FN2")[layer], 39, 8, 2, 3)
    for i in range(3):
        h = 11 if i == layer else 4
        rect(101 + 7 * i, 20 - h, 4, h)
    for row in range(4):
        for col in range(3 if row == 3 else 6):
            i = (
                row * 12 + col + (0 if side == "L" else 6)
                if row < 3
                else 36 + col + (0 if side == "L" else 3)
            )
            x = 7 + 20 * (col + (3 if side == "L" and row == 3 else 0))
            y = 31 + 8 * row
            if held & (1 << i):
                rect(x, y - 1, 14, 5)
                rect(x + 1, y - 2, 12, 7)
            else:
                rect(x + 2, y, 10, 2)
    return frame


def pixels(side, layer=0, keys=(), hint=None, level=8):
    return paint(bytearray(1024), side, layer, sum(1 << (i - 1) for i in set(keys)), hint, level)
