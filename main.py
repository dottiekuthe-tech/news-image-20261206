#!/usr/bin/env python3
"""news-image-20261206: draw one front page summing up the world news of
Sunday 6 December 2026 and write it to /output/entry.png.

Python 3.13 standard library only, no network, no fonts on disk: the text
is rendered with a small 5x7 bitmap font defined below, and the PNG is
encoded by hand (zlib + struct + binascii). The output is fully
deterministic: same bytes on every run.

Layout: a newspaper front page, 1024x1024. Masthead, date line, then
22 verified stories in two columns of 11. Each story shows its number,
its time (with time zone) and its source, then a short headline.
Every story was verified against a primary wire (AP / Reuters / BBC /
KMA / CASA / Channel 7 / The Hindu) to have happened or been first
reported on 6 December 2026 in some time zone; see STORIES.md.
"""

import binascii
import os
import struct
import zlib

W = 1024
H = 1024
OUT = "/output/entry.png"

# ---------------------------------------------------------------- font ----
# A 5x7 bitmap font, written out by hand for this program. Each glyph is
# seven rows of five bits, '#' = ink, '.' = empty. Only the characters the
# page uses are defined; anything else renders as a blank.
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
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
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
}

# ------------------------------------------------------------- palette ----
PAPER = (247, 243, 234)
INK = (18, 18, 20)
RED = (176, 32, 32)
BLUE = (28, 56, 92)
GREY = (96, 90, 80)
RULE = (196, 188, 172)
LIGHT = (228, 222, 208)

# ------------------------------------------------------------ stories -----
# (number, time, source, headline) — all uppercase ASCII, headlines short
# enough to wrap onto at most two lines in a column.
STORIES = [
    ("01", "08:00 EET", "REUTERS",
     "NORTHERN CYPRUS VOTES IN PARLIAMENT AND LOCAL ELECTIONS"),
    ("02", "ALL DAY", "REUTERS",
     "ISRAEL: EISENKOT DEADLINE TO FORM A GOVERNMENT EXPIRES"),
    ("03", "MORNING", "REUTERS",
     "CZECH PM BABIS BEGINS OFFICIAL VISIT TO VIETNAM"),
    ("04", "01:25 CST", "REUTERS",
     "CHINA COAST GUARD FIRES WATER CANNON AT PHILIPPINE VESSEL"),
    ("05", "TONIGHT", "REUTERS",
     "GAMBIA AWAITS RESULTS OF PRESIDENTIAL ELECTION"),
    ("06", "03:25 JST", "BBC",
     "TRUMP NAMES MIKE WALTZ AS WHITE HOUSE PRESS SECRETARY"),
    ("07", "00:02 JST", "BBC",
     "US ARMY EXECUTES FORT HOOD ATTACKER BY FIRING SQUAD"),
    ("08", "03:35 ICT", "AP",
     "JENNIFER HUDSON SINGS FOR POPE LEO XIV AT VATICAN CONCERT"),
    ("09", "06:31 ICT", "AP",
     "SENATOR-ELECT EL-SAYED SIGNS BOOK DEAL WITH CROWN"),
    ("10", "DEC 5-6", "KMA",
     "STORMS LASH KOREA AS RAIN AND GUSTS HIT JEJU"),
    ("11", "19:00 AEDT", "CHANNEL 7",
     "BONDI REMEMBERS: 'WE ARE ONE' CONCERT ON THE BEACH"),
    ("12", "15:00 AEDT", "CASA",
     "BONDI AIRSPACE CLOSED TO DRONES AND AIRCRAFT TONIGHT"),
    ("13", "DEC 6", "THE HINDU",
     "MUMBAI OPENS 340-KM WATER TAXI NETWORK"),
    ("14", "06:29 ICT", "AP",
     "GEORGIA LEADS TEXAS 24-10 AT HALF IN SEC TITLE GAME"),
    ("15", "05:07 ICT", "AP",
     "SEAHAWKS RB PRICE OUT FOR SEASON WITH TORN ACL"),
    ("16", "06:13 ICT", "AP",
     "RANGERS SIGN VETERAN TARASENKO TO ONE-YEAR DEAL"),
    ("17", "06:01 ICT", "AP",
     "HUGHES SCORES TWICE AS DEVILS BEAT PENGUINS 7-4"),
    ("18", "04:44 ICT", "AP",
     "NICHUSHKIN'S DOUBLE LIFTS BLUE JACKETS PAST PREDATORS"),
    ("19", "06:38 ICT", "AP",
     "NO. 22 USC BEATS OREGON 81-75 BEHIND ARENAS' 20"),
    ("20", "05:19 ICT", "AP",
     "NO. 25 PITTSBURGH STAYS PERFECT AT 10-0"),
    ("21", "06:03 ICT", "AP",
     "FEARS' TRIPLE-DOUBLE LEADS MICHIGAN STATE PAST DRAKE"),
    ("22", "05:16 ICT", "AP",
     "EAST CAROLINA EDGES RADFORD 85-79 IN OVERTIME"),
]

# ------------------------------------------------------------ drawing ----
class Canvas:
    """A plain RGB pixel buffer with rectangle and bitmap-text drawing."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = r
                self.px[i + 1] = g
                self.px[i + 2] = b

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def text(self, x, y, s, scale, color):
        """Draw upper-case ASCII text; returns the width in pixels."""
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx - x

    def text_width(self, s, scale):
        return len(s) * 6 * scale

    def text_centered(self, y, s, scale, color):
        w = self.text_width(s, scale)
        self.text((self.w - w) // 2, y, s, scale, color)


def wrap(text, max_chars):
    """Word-wrap to lines of at most max_chars characters."""
    lines = []
    for word in text.split(" "):
        if not lines:
            lines.append(word)
            continue
        if len(lines[-1]) + 1 + len(word) <= max_chars:
            lines[-1] += " " + word
        else:
            lines.append(word)
    return lines


def draw_page():
    c = Canvas(W, H, PAPER)

    # --- masthead ------------------------------------------------------
    c.hline(0, 0, W, RED, 10)
    c.text_centered(30, "THE WORLD IN ONE DAY", 5, INK)
    c.text_centered(96, "SUNDAY  -  6 DECEMBER 2026  -  WORLD NEWS", 3, RED)
    c.hline(30, 140, W - 60, INK, 3)
    c.hline(30, 146, W - 60, RED, 1)
    c.text_centered(154, "22 STORIES, EACH VERIFIED TO SUNDAY 6 DECEMBER 2026",
                    2, BLUE)

    # --- story columns --------------------------------------------------
    margin = 30
    gutter = 28
    col_w = (W - 2 * margin - gutter) // 2
    chars = col_w // (6 * 2)  # headline scale 2
    top = 190
    rows = 11
    row_h = (1000 - top) // rows
    for idx, (num, when, source, headline) in enumerate(STORIES):
        col = idx // rows
        row = idx % rows
        x = margin + col * (col_w + gutter)
        y = top + row * row_h
        # meta line: number, time, source
        c.text(x, y, num, 1, RED)
        c.text(x + 20, y, when + "  |  " + source, 1, GREY)
        # headline, up to two lines
        lines = wrap(headline, chars)[:2]
        for li, line in enumerate(lines):
            c.text(x, y + 12 + li * 15, line, 2, INK)
        # separator under the row (not after the last row of a column)
        if row < rows - 1:
            c.hline(x, y + row_h - 12, col_w, LIGHT, 1)

    # --- footer ---------------------------------------------------------
    c.hline(30, 994, W - 60, INK, 2)
    c.text_centered(1004,
                    "SOURCES: AP - REUTERS - BBC - KMA - CASA - CHANNEL 7 - THE HINDU",
                    1, GREY)
    return c


# ------------------------------------------------------------ png --------
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(canvas, path):
    raw = bytearray()
    for yy in range(canvas.h):
        raw.append(0)  # filter: none
        start = yy * canvas.w * 3
        raw += canvas.px[start:start + canvas.w * 3]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    canvas = draw_page()
    size = write_png(canvas, OUT)
    print("wrote %s (%d bytes, %dx%d)" % (OUT, size, W, H))


if __name__ == "__main__":
    main()
