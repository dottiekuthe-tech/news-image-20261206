#!/usr/bin/env python3
"""The Sunday Globe — front page for Sunday, December 6, 2026.

Renders a 1024x1024 newspaper front page with 25 news items, every one
verified against a primary source as having happened or first been reported
on 2026-12-06. Pure Python 3.12/3.13 standard library, no network access.

The image is drawn into a grayscale pixel buffer and encoded to PNG by
hand (zlib for the DEFLATE stream, struct for the chunk framing). The
letterforms come from a small 5x7 bitmap font defined below. Output is
fully deterministic: the same input data always produces the same bytes.

Run:  python3 main.py
Writes: /output/entry.png
"""

import os
import struct
import zlib

# ---------------------------------------------------------------------------
# Page geometry
# ---------------------------------------------------------------------------
PAGE_W = 1024
PAGE_H = 1024
MARGIN = 36
GUTTER = 24
COL_W = (PAGE_W - 2 * MARGIN - GUTTER) // 2

WHITE = 255
BLACK = 0
DARK = 64
MID = 140

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is seven rows of five bits, '#' = ink.
# Only capitals, digits and common punctuation are needed: all copy is
# set in capitals, newspaper style.
# ---------------------------------------------------------------------------
FONT = {
    " ": ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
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
    ".": ("     ", "     ", "     ", "     ", "     ", "01100", "01100"),
    ",": ("     ", "     ", "     ", "     ", "01100", "00100", "01000"),
    ":": ("     ", "01100", "01100", "     ", "01100", "01100", "     "),
    ";": ("     ", "01100", "01100", "     ", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "     ", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "     ", "00100"),
    "'": ("00100", "00100", "01000", "     ", "     ", "     ", "     "),
    '"': ("01010", "01010", "     ", "     ", "     ", "     ", "     "),
    "-": ("     ", "     ", "     ", "01110", "     ", "     ", "     "),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("     ", "00100", "00100", "01110", "00100", "00100", "     "),
    "=": ("     ", "     ", "11111", "     ", "11111", "     ", "     "),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "01010", "11111", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "*": ("     ", "10101", "01110", "11111", "01110", "10101", "     "),
    "_": ("     ", "     ", "     ", "     ", "     ", "     ", "11111"),
}

GLYPH_W = 5
GLYPH_H = 7


def text_width(text, scale):
    """Pixel width of text at the given scale (1px tracking included)."""
    return len(text) * (GLYPH_W + 1) * scale - scale


# ---------------------------------------------------------------------------
# Canvas: one byte per pixel, 0 = black, 255 = white.
# ---------------------------------------------------------------------------
class Canvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.px = bytearray([WHITE]) * (width * height)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y * self.w + x] = color

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = yy * self.w
            for xx in range(x0, x1):
                self.px[base + xx] = color

    def hline(self, x, y, w, color=BLACK, thick=1):
        self.fill_rect(x, y, w, thick, color)

    def vline(self, x, y, h, color=BLACK, thick=1):
        self.fill_rect(x, y, thick, h, color)

    def draw_text(self, x, y, text, scale=1, color=BLACK):
        """Draw upper-case text; unknown characters become a blank."""
        cx = x
        for ch in text.upper():
            glyph = FONT.get(ch, FONT[" "])
            for row in range(GLYPH_H):
                bits = glyph[row]
                for col in range(GLYPH_W):
                    if bits[col] == "1":
                        self.fill_rect(
                            cx + col * scale, y + row * scale, scale, scale, color
                        )
            cx += (GLYPH_W + 1) * scale
        return cx

    def draw_text_centered(self, cx, y, text, scale=1, color=BLACK):
        w = text_width(text, scale)
        return self.draw_text(cx - w // 2, y, text, scale, color)


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines that fit max_width px."""
    words = text.upper().split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


# ---------------------------------------------------------------------------
# The news. Each item: (kicker, headline, source line).
# All 25 verified Dec 6, 2026 — see work/STORIES.md for the verification.
# ---------------------------------------------------------------------------
LEAD = (
    "LEAD",
    "ISRAEL SAYS HAMAS MILITARY CHIEF KILLED IN GAZA",
    "REUTERS - TEL AVIV - SUNDAY",
)
LEAD_DECK = (
    "IDF SAYS NAFIZ SOBAIH IS THE FIFTH COMMANDER OF THE GROUP'S "
    "MILITARY WING KILLED SINCE OCTOBER 2023"
)

SECOND_ROW = [
    (
        "GAMBIA - POLITICS",
        "BARROW LEADS GAMBIA VOTE COUNT WITH 64% REPORTED",
        "IEC - 10:00 GMT",
    ),
    (
        "UKRAINE - CONFLICT",
        "SUNDAY STRIKES KILL SIX NEAR KYIV; ZELENSKYY SEEKS PATRIOTS",
        "AL JAZEERA - SUNDAY",
    ),
]

GRID = [
    (
        "ISRAEL - POLITICS",
        "EISENKOT FACES MIDNIGHT DEADLINE TO FORM GOVERNMENT",
        "TIMES OF ISRAEL - SUNDAY",
    ),
    (
        "AUSTRALIA - TECHNOLOGY",
        "META SAYS IT REMOVED 1,536,000 UNDER-16 ACCOUNTS",
        "REUTERS - SYDNEY - SUNDAY",
    ),
    (
        "SPORT - FORMULA 2",
        "DUNNE WINS FORMULA 2 TITLE, A FIRST FOR IRELAND",
        "IANS - ABU DHABI - SUNDAY",
    ),
    (
        "INDIA - SOCIETY",
        "ESCAPED TIGER T37 SPOTTED IN CHENNAI RESCUE CENTRE",
        "ANI - SUNDAY MORNING",
    ),
    (
        "USA - MARKETS",
        "WALL STREET GOES 23/5 AS OVERNIGHT TRADING BEGINS",
        "NPR - 21:00 ET - SUNDAY",
    ),
    (
        "AUSTRALIA - SOCIETY",
        "SHARK ATTACK AT NAROOMA BEACH; MAN IN HIS 20S HURT",
        "REUTERS - 11:08 AEDT",
    ),
    (
        "MALAYSIA - SOCIETY",
        "MH370 SEARCH RESUMES AFTER 12 YEARS",
        "REUTERS - KUALA LUMPUR",
    ),
    (
        "AUSTRALIA - WEATHER",
        "SOUTH AUSTRALIA HITS 46 DEGREES IN HEATWAVE",
        "ABC - SUNDAY",
    ),
    (
        "SOUTH CHINA SEA - DIPLOMACY",
        "US CONDEMNS CHINA WATER CANNON IN SOUTH CHINA SEA",
        "PHILIPPINE NEWS AGENCY - SUNDAY",
    ),
    (
        "GAZA - SOCIETY",
        "STORM TOLL: 103,630 TENTS FLOODED SINCE NOVEMBER",
        "GAZA MEDIA OFFICE - SUNDAY",
    ),
    (
        "INDONESIA - DISASTER",
        "MARKET BUILDING COLLAPSES IN EAST JAVA; TWO KILLED",
        "AP - 03:30 WIB - SUNDAY",
    ),
    (
        "AUSTRALIA - SOCIETY",
        "15,000 GATHER AT BONDI FOR ATTACK ANNIVERSARY",
        "AFP - 19:00 AEDT - SUNDAY",
    ),
    (
        "SOUTH KOREA - ECONOMY",
        "EXPORTS FORECAST AT $1.4 TRILLION FOR 2027",
        "KITA - SUNDAY",
    ),
    (
        "SPORT - FOOTBALL",
        "BARCELONA BEAT CELTA VIGO 4-1 IN LA LIGA",
        "LIVESCORE - SUNDAY",
    ),
    (
        "JAPAN - ECONOMY",
        "BANK OF JAPAN SET TO LIFT RATE TO 1.5% THIS MONTH",
        "KYODO - SUNDAY",
    ),
    (
        "VATICAN - RELIGION",
        "POPE APPEALS FOR GAZA AID AND END TO UKRAINE WAR",
        "VATICAN NEWS - 12:00 CET",
    ),
    (
        "LEBANON - POLITICS",
        "AOUN WARNS AGAINST ESCALATION AFTER HEZBOLLAH PROTESTS",
        "AFP - BEIRUT - SUNDAY",
    ),
    (
        "INDONESIA - SCIENCE",
        "DEEP M5.6 QUAKE STRIKES OFF EAST JAVA",
        "USGS - 06:03 UTC - SUNDAY",
    ),
    (
        "NEW ZEALAND - POLITICS",
        "LUXON TO BE ACTING FINANCE MINISTER FROM DECEMBER 9",
        "1 NEWS - SUNDAY",
    ),
    (
        "INDIA - POLITICS",
        "MODI ATTENDS FINAL DAY OF POLICE CHIEFS' MEET",
        "PMO - TIRUPATI - SUNDAY",
    ),
    (
        "INDIA - POLITICS",
        "STATES LINE UP TO RATIFY DELIMITATION BILL",
        "MONEYCONTROL - SUNDAY",
    ),
    (
        "INDIA - CULTURE",
        "LEADERS HONOUR AMBEDKAR ON 71ST DEATH ANNIVERSARY",
        "IANS - NEW DELHI - SUNDAY",
    ),
]


# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------
def draw_masthead(cv, y):
    """Nameplate, date line and rules. Returns the y below the block."""
    cv.draw_text_centered(PAGE_W // 2, y, "THE SUNDAY GLOBE", 7)
    y += 7 * GLYPH_H + 10
    cv.hline(MARGIN, y, PAGE_W - 2 * MARGIN, BLACK, 4)
    y += 10
    cv.draw_text(MARGIN, y, "SUNDAY, DECEMBER 6, 2026", 2)
    right = "25 STORIES - ALL VERIFIED TODAY"
    cv.draw_text(PAGE_W - MARGIN - text_width(right, 2), y, right, 2)
    y += 2 * GLYPH_H + 8
    cv.hline(MARGIN, y, PAGE_W - 2 * MARGIN, BLACK, 1)
    return y + 10


def draw_lead(cv, y):
    """Full-width lead story with a two-line headline and a deck."""
    _, headline, source = LEAD
    lines = wrap_text(headline, PAGE_W - 2 * MARGIN, 3)
    for line in lines:
        cv.draw_text(MARGIN, y, line, 3)
        y += 3 * GLYPH_H + 4
    y += 2
    deck_lines = wrap_text(LEAD_DECK, PAGE_W - 2 * MARGIN, 2)
    for line in deck_lines:
        cv.draw_text(MARGIN, y, line, 2, DARK)
        y += 2 * GLYPH_H + 3
    y += 2
    cv.draw_text(MARGIN, y, source, 1, MID)
    y += GLYPH_H + 10
    cv.hline(MARGIN, y, PAGE_W - 2 * MARGIN, BLACK, 2)
    return y + 10


def draw_second_row(cv, y):
    """Two half-width stories under the lead. Returns the y below."""
    top = y
    bottom = y
    for i, (kicker, headline, source) in enumerate(SECOND_ROW):
        x = MARGIN + i * (COL_W + GUTTER)
        yy = y
        cv.draw_text(x, yy, kicker, 1, DARK)
        yy += GLYPH_H + 4
        for line in wrap_text(headline, COL_W, 2):
            cv.draw_text(x, yy, line, 2)
            yy += 2 * GLYPH_H + 3
        yy += 2
        cv.draw_text(x, yy, source, 1, MID)
        yy += GLYPH_H + 6
        bottom = max(bottom, yy)
    mid_x = MARGIN + COL_W + GUTTER // 2
    cv.vline(mid_x, y, bottom - y - 4, MID, 1)
    cv.hline(MARGIN, bottom, PAGE_W - 2 * MARGIN, BLACK, 1)
    return bottom + 8


def draw_grid_item(cv, x, y, kicker, headline, source):
    """One small story: kicker, wrapped headline, source. Returns new y."""
    cv.draw_text(x, y, kicker, 1, DARK)
    y += GLYPH_H + 4
    for line in wrap_text(headline, COL_W, 2):
        cv.draw_text(x, y, line, 2)
        y += 2 * GLYPH_H + 3
    y += 1
    cv.draw_text(x, y, source, 1, MID)
    y += GLYPH_H + 9
    return y


def draw_grid(cv, y):
    """Two-column grid for the remaining stories, with a centre rule."""
    left = GRID[0::2]
    right = GRID[1::2]
    col_x = [MARGIN, MARGIN + COL_W + GUTTER]
    bottom = y
    for col, items in enumerate((left, right)):
        yy = y
        for kicker, headline, source in items:
            yy = draw_grid_item(cv, col_x[col], yy, kicker, headline, source)
        bottom = max(bottom, yy)
    mid_x = MARGIN + COL_W + GUTTER // 2
    cv.vline(mid_x, y, bottom - y - 4, MID, 1)
    return bottom


def draw_footer(cv, y):
    cv.hline(MARGIN, y, PAGE_W - 2 * MARGIN, BLACK, 4)
    y += 10
    cv.draw_text_centered(
        PAGE_W // 2,
        y,
        "EVERY STORY VERIFIED AGAINST A PRIMARY SOURCE - DECEMBER 6, 2026",
        1,
        DARK,
    )
    y += GLYPH_H + 4
    cv.draw_text_centered(
        PAGE_W // 2,
        y,
        "SOURCES: REUTERS - AP - AFP - AL JAZEERA - KYODO - KITA - USGS - "
        "VATICAN NEWS - IANS - ANI - PNA - 1 NEWS",
        1,
        MID,
    )
    return y + GLYPH_H


def render():
    cv = Canvas(PAGE_W, PAGE_H)
    y = 30
    y = draw_masthead(cv, y)
    y = draw_lead(cv, y)
    y = draw_second_row(cv, y)
    y = draw_grid(cv, y)
    y = draw_footer(cv, y + 4)
    print("layout bottom y =", y, "of", PAGE_H)
    return cv


# ---------------------------------------------------------------------------
# PNG encoding (hand-written: signature, IHDR, IDAT, IEND).
# ---------------------------------------------------------------------------
def png_chunk(kind, data):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))


def encode_png(cv):
    raw = bytearray()
    for row in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[row * cv.w:(row + 1) * cv.w]
    ihdr = struct.pack(
        ">IIBBBBB", cv.w, cv.h, 8, 0, 0, 0, 0  # 8-bit grayscale
    )
    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", ihdr)
        + png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + png_chunk(b"IEND", b"")
    )


def main():
    cv = render()
    data = encode_png(cv)
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as fh:
        fh.write(data)
    print("wrote /output/entry.png:", len(data), "bytes")


if __name__ == "__main__":
    main()
