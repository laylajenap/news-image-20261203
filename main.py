#!/usr/bin/env python3
"""news-image-20261203 — draw the front page of 3 December 2026.

One 1024x1024 PNG, "THE WORLD TODAY": Warren Buffett's death leads,
ten more stories from 3 Dec 2026 in two columns below. Everything is
drawn in code (Python 3 stdlib only): a hand-written PNG encoder, a
5x7 bitmap font, and rect/circle/line primitives. No network, no
downloads, no randomness, no clock — the two runs write identical bytes.

Run: MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (251, 247, 239)   # warm newsprint white
INK = (26, 26, 26)        # near-black ink
RED = (176, 58, 46)       # one calm red accent
GREY = (232, 226, 213)    # portrait panel
SKIN = (216, 210, 196)    # portrait skin tone (grey)
HAIR = (238, 235, 227)    # white hair
SUIT = (52, 52, 58)       # dark suit
SHIRT = (250, 248, 242)   # white shirt
LINE_GREY = (150, 144, 130)

# ---------------------------------------------------------------- font
# 5x7 bitmap font, one row per string, '1' = ink. Written for this
# entry; covers capitals, digits and the punctuation the headlines use.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}

# ---------------------------------------------------------------- canvas
buf = bytearray(PAPER * (W * H))


def fill_rect(x, y, w, h, color):
    """Fill an axis-aligned rectangle (clipped to the canvas)."""
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        off = (yy * W + x0) * 3
        buf[off:off + len(row)] = row


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        off = (y * W + x) * 3
        buf[off:off + 3] = bytes(color)


def hline(x0, x1, y, color, thick=1):
    for t in range(thick):
        fill_rect(x0, y + t, x1 - x0, 1, color)


def vline(x, y0, y1, color, thick=1):
    for t in range(thick):
        fill_rect(x + t, y0, 1, y1 - y0, color)


def line(x0, y0, x1, y1, color):
    """Bresenham line, one pixel wide."""
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        set_px(x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def filled_circle(cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(r * r - dy * dy))
        fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)


def circle_outline(cx, cy, r, color, thick=2):
    for rr in range(r, r + thick):
        for deg in range(360):
            a = math.radians(deg)
            set_px(cx + int(rr * math.cos(a)), cy + int(rr * math.sin(a)), color)


def arc(cx, cy, r, deg0, deg1, color, thick=2):
    """Arc of a circle, angles in degrees, 0 = east, 90 = south (y down)."""
    for rr in range(r, r + thick):
        for deg in range(deg0, deg1 + 1):
            a = math.radians(deg)
            set_px(cx + int(rr * math.cos(a)), cy + int(rr * math.sin(a)), color)


# ---------------------------------------------------------------- text
def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, color, bold=False):
    """Draw left-aligned text; returns the x just past the last glyph."""
    cx = x
    for ch in s:
        glyph = FONT.get(ch)
        if glyph is None:
            raise ValueError("no glyph for %r" % ch)
        for r in range(7):
            row = glyph[r]
            for c in range(5):
                if row[c] == "1":
                    fill_rect(cx + c * scale, y + r * scale, scale, scale, color)
                    if bold:
                        fill_rect(cx + c * scale + 1, y + r * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def center_text(y, s, scale, color, bold=False):
    draw_text((W - text_w(s, scale)) // 2, y, s, scale, color, bold)


def draw_text_at(x, y, s, scale, color, bold=False):
    draw_text(x, y, s, scale, color, bold)


# ---------------------------------------------------------------- layout
def draw_portrait(px, py, pw, ph):
    """Respectful line-art portrait: elderly man in a suit, glasses, tie."""
    fill_rect(px, py, pw, ph, GREY)
    cx = px + pw // 2
    # suit shoulders: widening trapezoid of stacked rows
    top_y = py + ph - 58
    for yy in range(top_y, py + ph):
        frac = (yy - top_y) / 58.0
        hw = int(30 + frac * ((pw // 2 - 8) - 30))
        fill_rect(cx - hw, yy, 2 * hw, 1, SUIT)
    # neck, shirt V, red tie
    fill_rect(cx - 10, py + ph - 84, 20, 28, SKIN)
    for yy in range(top_y, py + ph):
        frac = (yy - top_y) / 58.0
        hw = int(2 + frac * 16)
        fill_rect(cx - hw, yy, 2 * hw, 1, SHIRT)
    fill_rect(cx - 7, top_y, 14, 10, RED)  # tie knot
    for yy in range(top_y + 10, py + ph):
        frac = (yy - top_y) / 58.0
        hw = int(5 + frac * 5)
        fill_rect(cx - hw, yy, 2 * hw, 1, RED)
    # head
    hx, hy, hr = cx, py + 96, 52
    filled_circle(hx, hy, hr, SKIN)
    circle_outline(hx, hy, hr, INK, 2)
    # white hair: band across the top of the head
    for rr in range(hr - 6, hr):
        for deg in range(200, 341):
            a = math.radians(deg)
            set_px(hx + int(rr * math.cos(a)), hy + int(rr * math.sin(a)), HAIR)
    # glasses
    circle_outline(hx - 24, hy + 4, 15, INK, 2)
    circle_outline(hx + 24, hy + 4, 15, INK, 2)
    hline(hx - 9, hx + 9, hy + 4, INK, 2)
    line(hx - 39, hy + 2, hx - 50, hy - 2, INK)
    line(hx + 39, hy + 2, hx + 50, hy - 2, INK)
    # eyes, nose, gentle smile
    fill_rect(hx - 25, hy + 3, 3, 3, INK)
    fill_rect(hx + 23, hy + 3, 3, 3, INK)
    vline(hx, hy + 12, hy + 26, INK, 2)
    arc(hx, hy + 26, 13, 25, 155, INK, 2)
    # frame
    fill_rect(px, py, pw, 2, INK)
    fill_rect(px, py + ph - 2, pw, 2, INK)
    fill_rect(px, py, 2, ph, INK)
    fill_rect(px + pw - 2, py, 2, ph, INK)


def draw():
    # outer double border
    fill_rect(24, 24, W - 48, 2, INK)
    fill_rect(24, H - 26, W - 48, 2, INK)
    fill_rect(24, 24, 2, H - 48, INK)
    fill_rect(W - 26, 24, 2, H - 48, INK)

    # masthead
    center_text(44, "THE WORLD TODAY", 6, INK, bold=True)
    hline(48, W - 48, 100, INK, 2)
    center_text(112, "THURSDAY, 3 DECEMBER 2026", 3, INK, bold=True)
    hline(48, W - 48, 148, INK, 2)
    hline(48, W - 48, 152, RED, 1)

    # ---- lead: Buffett obituary (top third) ----
    draw_portrait(48, 180, 252, 230)
    tx = 330  # lead text column
    draw_text_at(tx, 192, "OBITUARY", 2, RED, bold=True)
    draw_text_at(tx, 222, "WARREN BUFFETT", 5, INK, bold=True)
    draw_text_at(tx, 272, "DIES AT 96", 6, RED, bold=True)
    hline(tx, W - 48, 330, LINE_GREY, 1)
    draw_text_at(tx, 346, "BERKSHIRE HATHAWAY CHIEF", 2, INK, bold=True)
    draw_text_at(tx, 372, "TRIBUTES FROM OBAMA, CLINTON", 2, INK, bold=True)

    # ---- divider + section line ----
    hline(48, W - 48, 440, INK, 2)
    hline(48, W - 48, 444, INK, 1)
    center_text(458, "MORE FROM AROUND THE WORLD", 2, RED, bold=True)

    # ---- two columns, five stories each ----
    left = [
        ("ASIA", "KIM ARRIVES IN BEIJING", "FIRST STATE VISIT IN 15 YEARS"),
        ("QUAKES", "ALASKA SHAKEN BY 7.5 QUAKE", "TSUNAMI WARNING ISSUED"),
        ("MIDDLE EAST", "ISRAEL STRIKE KILLS TWO MSF STAFF", "AT GAZA CLINIC"),
        ("INDIA", "LOK SABHA PASSES DELIMITATION BILL", "850 SEATS, 33% WOMEN'S QUOTA"),
        ("CLIMATE", "NOVEMBER FIRST MONTH OVER 2C", "ABOVE PRE-INDUSTRIAL LEVELS"),
    ]
    right = [
        ("QUAKES", "MEXICO HIT BY 6.8 QUAKE", "FELT IN THE CAPITAL"),
        ("CULTURE", "MICHAEL CAINE DIES AT 93", "TWO-TIME OSCAR WINNER"),
        ("SPACE", "PENTAGON: CHINA TESTED NEW", "SPACE WEAPON IN ORBIT"),
        ("AFRICA", "MIGRANT BOAT SINKS OFF MAURITANIA", "224 DEAD"),
        ("WORDS", "OXFORD WORD OF THE YEAR:", "'SLOPAGANDA'"),
    ]
    vline(512, 490, 950, LINE_GREY, 1)
    for i, (label, head, sub) in enumerate(left):
        y = 492 + i * 92
        draw_text_at(48, y, label, 1, RED, bold=True)
        draw_text_at(48, y + 16, head, 2, INK, bold=True)
        draw_text_at(48, y + 38, sub, 2, INK)
    for i, (label, head, sub) in enumerate(right):
        y = 492 + i * 92
        draw_text_at(527, y, label, 1, RED, bold=True)
        draw_text_at(527, y + 16, head, 2, INK, bold=True)
        draw_text_at(527, y + 38, sub, 2, INK)

    # ---- footer ----
    hline(48, W - 48, 966, INK, 1)
    center_text(976, "PANTONE NAMES 2027 COLOUR 'AQUA SPLASH' - OPENAI COUNTERSUES APPLE", 1, INK)


# ---------------------------------------------------------------- png
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png():
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += buf[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(encode_png())
    print("wrote", path)


if __name__ == "__main__":
    main()
