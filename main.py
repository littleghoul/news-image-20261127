#!/usr/bin/env python3
"""news-image-20261127: the world's news of Friday 27 November 2026.

Draws a newspaper front page (1024x1024 PNG) with 40 verified stories
from 27 November 2026, across 8 regions. Pure Python 3.13 standard
library only: no Pillow, no third-party packages. The image is drawn
into a raw RGB buffer with a small built-in 5x7 bitmap font written
here from scratch, and encoded as PNG with zlib + struct + binascii.

A footer line records the date and the story count per region.

Deterministic by construction: fixed story list, fixed layout, no
network, no timestamps, no randomness. Running it twice writes
byte-identical PNGs. Output goes to $MAKEFUN_OUTPUT_DIR (or /output).
"""

import binascii
import os
import struct
import zlib

WIDTH, HEIGHT = 1024, 1024
PAPER = (253, 252, 247)
INK = (20, 20, 20)
FAINT = (214, 208, 194)
LEAD_TINT = (253, 238, 236)
RED = (185, 28, 28)

REGION_COLORS = {
    "AMERICAS": (29, 78, 216),
    "EUROPE": (15, 118, 110),
    "MIDDLE EAST": (185, 28, 28),
    "AFRICA": (180, 83, 9),
    "ASIA": (124, 58, 237),
    "OCEANIA": (3, 105, 161),
    "S. AMERICA": (21, 128, 61),
    "GLOBAL": (71, 85, 105),
}

# (region, headline, deck) -- every story verified against reporting
# from 27 November 2026 before it was put on the page.
STORIES = [
    ("MIDDLE EAST", "TWO ITALIANS KILLED BY IRANIAN DRONES IN KUWAIT",
     "Technicians hit at air-defence site; Tehran denies role"),
    ("AMERICAS", "TWO GUARDSMEN SHOT NEAR THE WHITE HOUSE",
     "Suspect, 29, in custody; both men critical"),
    ("AFRICA", "GUINEA-BISSAU ARMY SEIZES POWER",
     "President Embalo arrested; general to lead transition"),
    ("MIDDLE EAST", "ISRAELI STRIKES KILL 10 IN GAZA",
     "16 schoolchildren killed in Gaza since start of November"),
    ("EUROPE", "UK NET MIGRATION FALLS TO 77,000",
     "Lowest since 1997 outside the pandemic years"),
    ("AMERICAS", "TRUMP REWRITES NATO STATEMENT ON UKRAINE",
     "Adds 'and Ukraine' after Mar-a-Lago talks with Rutte"),
    ("AMERICAS", "TRUMP CALLS GDP DATA 'FAKE', ORDERS PROBE",
     "Q3 growth revised up to 4.3% from 3.4%"),
    ("AMERICAS", "US PLANS 25% TARIFF ON INDIA, MORE TO COME",
     "Section 301 probe targets 14 economies"),
    ("EUROPE", "EU LEADERS SPLIT OVER 45BN EURO UKRAINE LOAN",
     "1.6tn euro 2028-34 budget also divides the bloc"),
    ("EUROPE", "DE COS TIPPED TO HEAD EUROPEAN CENTRAL BANK",
     "Ex-Spanish central bank chief to succeed Lagarde"),
    ("MIDDLE EAST", "ADNOC RESTRICTS TANKERS AFTER GULF ATTACKS",
     "Vessels barred near Ruwais and Das Island for 90 days"),
    ("AFRICA", "CAIRO TANKER CRASH KILLS 31",
     "Driver detained after deadly collision"),
    ("ASIA", "BANGKOK REFINERY FIRE SHUTS ALL UNITS",
     "Bangchak blast injures nine, four in critical condition"),
    ("AFRICA", "RAMAPHOSA WINS, IMPEACHMENT DROPPED",
     "Court sets aside 2022 panel report"),
    ("ASIA", "KIM VOWS TO EXPAND NUCLEAR ARSENAL",
     "Calls for wider use of tactical nuclear arms"),
    ("AFRICA", "24 KIDNAPPED NIGERIAN GIRLS FREED",
     "Taken on Nov 17 in Kebbi state; released on Tuesday"),
    ("AMERICAS", "MUSK GIVES EVERY US CHILD 2 SPACEX SHARES",
     "Worth about $18bn via Trump Accounts"),
    ("AMERICAS", "US CLEARS SPACEX FOR 1M ORBITAL SATELLITES",
     "Space-based data centres get green light"),
    ("AMERICAS", "KING TIDES BATTER CALIFORNIA COAST",
     "30-ft waves at Ocean Beach; worst tides since 1983"),
    ("ASIA", "MYANMAR REJECTS FULL ICJ COMPLIANCE",
     "Junta chief: will not fully obey genocide orders"),
    ("ASIA", "JAPAN WARNS OFF CHINESE SHIPS NEAR SENKAKU",
     "Two vessels neared fishing boat; fifth time in 2026"),
    ("ASIA", "13 DEAD IN INDONESIA GOLD-MINE FLOOD",
     "13 missing after illegal pit floods in Bogor"),
    ("EUROPE", "GUKESH-SINDAROV: GAME 3 ENDS IN DRAW",
     "60 moves in Geneva; world title match level 1.5-1.5"),
    ("OCEANIA", "SINNER OUT OF AUSTRALIAN OPEN 2027",
     "Knee surgery rules out two-time champion"),
    ("EUROPE", "DEPARDIEU TO STAND TRIAL ON RAPE CHARGE",
     "French actor faces court over alleged assault"),
    ("EUROPE", "OIL TANKER SINKS OFF IBIZA, 1 DEAD",
     "Crew member dies after vessel goes down"),
    ("EUROPE", "GERMANY FOILS SYNAGOGUE BOMB PLOT",
     "Two Iraqis arrested; 17 raids on pro-Iran group"),
    ("ASIA", "HONG KONG MARKS FIRE ANNIVERSARY",
     "168 victims remembered a year after Tai Po blaze"),
    ("GLOBAL", "CLAUDE ARTIFACTS BECOME INSTALLABLE APPS",
     "Anthropic ships 'Install as app' for Mac, Windows"),
    ("OCEANIA", "NZ COALITION ONE SEAT SHORT OF MAJORITY",
     "65 of 130 seats; needs a centrist party's support"),
    ("OCEANIA", "WILDFIRES RAZE HOMES ON AUSTRALIAN ISLAND",
     "Blaze sweeps island community; crews battle on"),
    ("S. AMERICA", "ARGENTINA BARS CENTRAL BANK MONEY-PRINTING",
     "Central bank barred from printing money for spending"),
    ("S. AMERICA", "LULA NAMES PRIVATE BANKER FINANCE MINISTER",
     "Brazil taps market veteran for top economic job"),
    ("AFRICA", "13 SOLDIERS KILLED IN NIGER ATTACK",
     "Troops ambushed near Sanam; toll confirmed"),
    ("AFRICA", "CONGO EBOLA CASES PASS 12,000",
     "Outbreak toll climbs past grim milestone"),
    ("EUROPE", "UK CONTACTS 100,000 VETERANS OVER READINESS",
     "Military readiness drive amid rising tensions"),
    ("EUROPE", "AFP HIT BY CYBERATTACK",
     "News agency's content platform knocked offline"),
    ("GLOBAL", "AMAZON WORKERS TO STRIKE IN 20+ COUNTRIES",
     "Black Friday walkouts planned for Nov 27"),
    ("GLOBAL", "AI COULD PUT 24M JOBS AT RISK, JPMORGAN WARNS",
     "Five-year outlook sees sweeping displacement"),
    ("ASIA", "SOUTH KOREA RAISES KEY INTEREST RATE",
     "Bank of Korea tightens policy"),
]

TITLE = "THE WORLD TODAY"
DATELINE = "FRIDAY, 27 NOVEMBER 2026  \u2022  40 STORIES FROM AROUND THE WORLD"

# Built-in 5x7 bitmap font, written from scratch for this page.
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is blank.
# Covers A-Z, a-z, 0-9 and the punctuation the page uses.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".###."),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".###.", "#....", "#....", "#....", ".###."),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    "j": ("..#..", ".....", "...#.", "...#.", "...#.", "...#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".###."),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", "#...#", "#...#", "#...#", ".####", "....#", ".###."),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ";": (".....", ".....", ".##..", ".##..", ".....", ".##..", ".#..."),
    ":": (".....", ".....", ".##..", ".##..", ".....", ".##..", ".##.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "\u2022": (".....", ".....", ".###.", ".###.", ".###.", ".....", "....."),
    "(": ("...#.", "..#..", "..#..", "..#..", "..#..", "..#..", "...#."),
    ")": (".#...", "..#..", "..#..", "..#..", "..#..", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "&": (".###.", "#...#", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
}

# Every glyph must be exactly 7 rows of 5 cells; check once at import.
for _ch, _glyph in FONT.items():
    assert len(_glyph) == 7, "font glyph %r has %d rows" % (_ch, len(_glyph))
    for _row in _glyph:
        assert len(_row) == 5, "font glyph %r row %r" % (_ch, _row)
        assert set(_row) <= set("#."), "font glyph %r row %r" % (_ch, _row)


# ---------------------------------------------------------------- canvas
# The page is a flat RGB bytearray, WIDTH*HEIGHT*3 bytes.

def new_canvas():
    row = bytes(PAPER) * WIDTH
    return bytearray(row * HEIGHT)


def set_px(buf, x, y, color):
    if 0 <= x < WIDTH and 0 <= y < HEIGHT:
        i = (y * WIDTH + x) * 3
        buf[i] = color[0]
        buf[i + 1] = color[1]
        buf[i + 2] = color[2]


def fill_rect(buf, x0, y0, x1, y1, color):
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(WIDTH - 1, x1)
    y1 = min(HEIGHT - 1, y1)
    for y in range(y0, y1 + 1):
        base = (y * WIDTH + x0) * 3
        span = (x1 - x0 + 1) * 3
        buf[base:base + span] = bytes(color) * (x1 - x0 + 1)


def frame_rect(buf, x0, y0, x1, y1, color, width):
    for w in range(width):
        fill_rect(buf, x0 + w, y0 + w, x1 - w, y0 + w, color)
        fill_rect(buf, x0 + w, y1 - w, x1 - w, y1 - w, color)
        fill_rect(buf, x0 + w, y0 + w, x0 + w, y1 - w, color)
        fill_rect(buf, x1 - w, y0 + w, x1 - w, y1 - w, color)


# ---------------------------------------------------------------- text
# One glyph cell is 5x7. Advances are proportional: a character advances
# by its ink width (rightmost set column + 1) plus a 1-pixel gap, so
# narrow glyphs (i, l, ., ,, ;) take less room than wide ones. Bold
# draws every set pixel twice, shifted right by one scaled pixel, so
# its advance is the ink width plus 2. Space has a fixed ink width of 3.

_GLYPH_W = {}
for _ch, _glyph in FONT.items():
    _w = 0
    for _row in _glyph:
        if "#" in _row:
            _w = max(_w, _row.rindex("#") + 1)
    _GLYPH_W[_ch] = _w
_GLYPH_W[" "] = 3


def char_advance(ch, scale, bold):
    return (_GLYPH_W.get(ch, 6) + (1 if bold else 0) + 1) * scale


def text_width(text, scale, bold):
    if not text:
        return 0
    total = sum(char_advance(ch, scale, bold) for ch in text)
    return total - scale  # no trailing gap on the last char


def draw_text(buf, x, y, text, scale, bold, color):
    cx = x
    for ch in text:
        glyph = FONT.get(ch)
        if glyph is not None:
            for r in range(7):
                row = glyph[r]
                for c in range(5):
                    if row[c] != "#":
                        continue
                    px = cx + c * scale
                    py = y + r * scale
                    fill_rect(buf, px, py, px + scale - 1, py + scale - 1,
                              color)
                    if bold:
                        fill_rect(buf, px + scale, py,
                                  px + 2 * scale - 1, py + scale - 1, color)
        cx += char_advance(ch, scale, bold)
    return cx


def draw_text_centered(buf, y, text, scale, bold, color):
    w = text_width(text, scale, bold)
    draw_text(buf, (WIDTH - w) // 2, y, text, scale, bold, color)


def wrap_text(text, max_width, scale, bold):
    """Greedy word wrap of one string to the given pixel width."""
    lines = []
    current = ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if text_width(trial, scale, bold) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def fit_lines(text, max_width, max_lines, scale, bold):
    """Wrap text, trimming trailing words until it fits max_lines.

    Returns (lines, was_trimmed). Trimming is only a safety net: the
    story list is written so nothing needs to be trimmed.
    """
    words = text.split()
    while words:
        lines = wrap_text(" ".join(words), max_width, scale, bold)
        if len(lines) <= max_lines:
            return lines, len(words) != len(text.split())
        words = words[:-1]
    return [text[:1]], True


# ---------------------------------------------------------------- PNG
# Minimal PNG writer: 8-bit RGB, filter 0 on every scanline.

def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(width, height, rgb):
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)  # filter: none
        raw += rgb[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR",
                  struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    for i in range(0, len(comp), 65536):
        png += _chunk(b"IDAT", comp[i:i + 65536])
    png += _chunk(b"IEND", b"")
    return png


# ---------------------------------------------------------------- page

def build_image():
    buf = new_canvas()

    # Outer frame.
    frame_rect(buf, 7, 7, WIDTH - 8, HEIGHT - 8, INK, 2)

    # Masthead: paper name, then the day it sums up.
    title_scale = 6
    while (text_width(TITLE, title_scale, True) > WIDTH - 32
           and title_scale > 3):
        title_scale -= 1
    draw_text_centered(buf, 14, TITLE, title_scale, True, INK)
    draw_text_centered(buf, 84, DATELINE, 2, True, RED)
    fill_rect(buf, 16, 108, WIDTH - 16, 110, INK)
    fill_rect(buf, 16, 113, WIDTH - 16, 113, INK)

    # Story grid: 5 columns x 8 rows = 40 stories.
    cols, rows = 5, 8
    grid_x0, grid_y0 = 16, 122
    # cell_h 100 (not 104) leaves room for the footer line below.
    cell_w, cell_h, gutter = 192, 100, 8
    text_w = cell_w - 16
    trimmed = []

    for index, (region, headline, deck) in enumerate(STORIES):
        col, row = index % cols, index // cols
        x = grid_x0 + col * (cell_w + gutter)
        y = grid_y0 + row * (cell_h + gutter)

        # Lead story gets a tinted cell.
        if index == 0:
            fill_rect(buf, x, y, x + cell_w - 1, y + cell_h - 1, LEAD_TINT)

        # Region kicker.
        color = REGION_COLORS[region]
        draw_text(buf, x + 8, y + 6, region, 1, True, color)

        # Headline, up to 3 lines.
        head_lines, cut_head = fit_lines(headline, text_w, 3, 1, True)
        if cut_head:
            trimmed.append(("headline", index + 1, headline))
        hy = y + 22
        for line in head_lines:
            draw_text(buf, x + 8, hy, line, 1, True, INK)
            hy += 17

        # Deck, up to 2 lines.
        deck_lines, cut_deck = fit_lines(deck, text_w, 2, 1, False)
        if cut_deck:
            trimmed.append(("deck", index + 1, deck))
        dy = hy + 3
        for line in deck_lines:
            draw_text(buf, x + 8, dy, line, 1, False, (60, 60, 60))
            dy += 13

    # Faint rules between cells, newspaper style.
    for c in range(1, cols):
        gx = grid_x0 + c * cell_w + (c - 1) * gutter + gutter // 2
        fill_rect(buf, gx, grid_y0, gx,
                  grid_y0 + rows * cell_h + (rows - 1) * gutter, FAINT)
    for r in range(1, rows):
        gy = grid_y0 + r * cell_h + (r - 1) * gutter + gutter // 2
        fill_rect(buf, grid_x0, gy,
                  grid_x0 + cols * cell_w + (cols - 1) * gutter, gy, FAINT)

    # Footer: date, totals, and the story count per region, counted
    # from the story list so it can never drift from the page.
    counts = {}
    for region, _, _ in STORIES:
        counts[region] = counts.get(region, 0) + 1
    order = ["AMERICAS", "EUROPE", "MIDDLE EAST", "AFRICA", "ASIA",
             "OCEANIA", "S. AMERICA", "GLOBAL"]
    parts = ["%s %d" % (region, counts[region]) for region in order
             if region in counts]
    footer = ("27 NOV 2026 \u2022 40 STORIES \u2022 8 REGIONS \u2022 "
              + " \u2022 ".join(parts))
    foot_scale = 1
    while (text_width(footer, foot_scale, False) > WIDTH - 32
           and foot_scale > 1):
        foot_scale -= 1
    grid_bottom = grid_y0 + rows * cell_h + (rows - 1) * gutter
    fill_rect(buf, grid_x0, grid_bottom + 6,
              grid_x0 + cols * cell_w + (cols - 1) * gutter,
              grid_bottom + 6, FAINT)
    draw_text_centered(buf, grid_bottom + 12, footer, foot_scale, False,
                       (60, 60, 60))

    return encode_png(WIDTH, HEIGHT, buf), trimmed, footer


def main():
    assert len(STORIES) == 40, "expected 40 stories, got %d" % len(STORIES)
    regions = {story[0] for story in STORIES}
    assert len(regions) >= 7, "expected 7+ regions, got %d" % len(regions)
    # Every character on the page must have a glyph in the built-in font.
    page_text = [TITLE, DATELINE]
    for region, headline, deck in STORIES:
        page_text += [region, headline, deck]
    for text in page_text:
        for ch in text:
            assert ch in FONT, "no glyph for %r in %r" % (ch, text)

    png, trimmed, footer = build_image()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(png)

    size = os.path.getsize(path)
    print("stories: %d" % len(STORIES))
    print("regions: %d (%s)" % (len(regions), ", ".join(sorted(regions))))
    print("trimmed lines: %s" % (trimmed if trimmed else "none"))
    print("footer: %s" % footer)
    print("wrote %s: %dx%d, %d bytes" % (path, WIDTH, HEIGHT, size))


if __name__ == "__main__":
    main()
