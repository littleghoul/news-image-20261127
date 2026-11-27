#!/usr/bin/env python3
"""news-image-20261127: the world's news of Friday 27 November 2026.

Draws a newspaper front page (1024x1024 PNG) with 40 verified stories
from 27 November 2026, across 8 regions, using Pillow and DejaVu fonts.
A footer line records the date and the story count per region.

Deterministic by construction: fixed story list, fixed layout, no
network, no timestamps, no randomness. Running it twice writes
byte-identical PNGs. Output goes to $MAKEFUN_OUTPUT_DIR (or /output).
"""

import os

from PIL import Image, ImageDraw, ImageFont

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

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def load_font(name, size):
    """Load a DejaVu font, falling back to Pillow's built-in bitmap font."""
    path = os.path.join(FONT_DIR, name)
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def wrap_text(draw, text, font, max_width):
    """Greedy word wrap of one string to the given pixel width."""
    lines = []
    current = ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def fit_lines(draw, text, font, max_width, max_lines):
    """Wrap text, trimming trailing words until it fits max_lines.

    Returns (lines, was_trimmed). Trimming is only a safety net: the
    story list is written so nothing needs to be trimmed.
    """
    words = text.split()
    while words:
        lines = wrap_text(draw, " ".join(words), font, max_width)
        if len(lines) <= max_lines:
            return lines, len(words) != len(text.split())
        words = words[:-1]
    return [text[:1]], True


def build_image():
    img = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(img)

    title_font = load_font("DejaVuSerif-Bold.ttf", 56)
    date_font = load_font("DejaVuSans-Bold.ttf", 16)
    kicker_font = load_font("DejaVuSans-Bold.ttf", 11)
    head_font = load_font("DejaVuSans-Bold.ttf", 15)
    deck_font = load_font("DejaVuSans.ttf", 11)

    # Outer frame.
    draw.rectangle([7, 7, WIDTH - 8, HEIGHT - 8], outline=INK, width=2)

    # Masthead: paper name, then the day it sums up.
    title = "THE WORLD TODAY"
    # Boundary guard: step the masthead size down instead of letting
    # an overlong title run off the page.
    title_size = 56
    while (draw.textlength(title, font=title_font) > WIDTH - 32
           and title_size > 20):
        title_size -= 4
        title_font = load_font("DejaVuSerif-Bold.ttf", title_size)
    tw = draw.textlength(title, font=title_font)
    draw.text(((WIDTH - tw) / 2, 14), title, font=title_font, fill=INK)
    dateline = "FRIDAY, 27 NOVEMBER 2026  \u2022  40 STORIES FROM AROUND THE WORLD"
    dw = draw.textlength(dateline, font=date_font)
    draw.text(((WIDTH - dw) / 2, 84), dateline, font=date_font, fill=RED)
    draw.rectangle([16, 108, WIDTH - 16, 110], fill=INK)
    draw.rectangle([16, 113, WIDTH - 16, 113], fill=INK)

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
            draw.rectangle([x, y, x + cell_w - 1, y + cell_h - 1],
                           fill=LEAD_TINT)

        # Region kicker.
        color = REGION_COLORS[region]
        draw.text((x + 8, y + 6), region, font=kicker_font, fill=color)

        # Headline, up to 3 lines.
        head_lines, cut_head = fit_lines(draw, headline, head_font,
                                         text_w, 3)
        if cut_head:
            trimmed.append(("headline", index + 1, headline))
        hy = y + 22
        for line in head_lines:
            draw.text((x + 8, hy), line, font=head_font, fill=INK)
            hy += 17

        # Deck, up to 2 lines.
        deck_lines, cut_deck = fit_lines(draw, deck, deck_font,
                                         text_w, 2)
        if cut_deck:
            trimmed.append(("deck", index + 1, deck))
        dy = hy + 3
        for line in deck_lines:
            draw.text((x + 8, dy), line, font=deck_font, fill=(60, 60, 60))
            dy += 13

    # Faint rules between cells, newspaper style.
    for c in range(1, cols):
        gx = grid_x0 + c * cell_w + (c - 1) * gutter + gutter // 2
        draw.line([(gx, grid_y0), (gx, grid_y0 + rows * cell_h
                  + (rows - 1) * gutter)], fill=FAINT, width=1)
    for r in range(1, rows):
        gy = grid_y0 + r * cell_h + (r - 1) * gutter + gutter // 2
        draw.line([(grid_x0, gy), (grid_x0 + cols * cell_w
                  + (cols - 1) * gutter, gy)], fill=FAINT, width=1)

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
    foot_font = load_font("DejaVuSans.ttf", 11)
    foot_size = 11
    while (draw.textlength(footer, font=foot_font) > WIDTH - 32
           and foot_size > 8):
        foot_size -= 1
        foot_font = load_font("DejaVuSans.ttf", foot_size)
    grid_bottom = grid_y0 + rows * cell_h + (rows - 1) * gutter
    draw.line([(grid_x0, grid_bottom + 6),
               (grid_x0 + cols * cell_w + (cols - 1) * gutter,
                grid_bottom + 6)], fill=FAINT, width=1)
    fw = draw.textlength(footer, font=foot_font)
    draw.text(((WIDTH - fw) / 2, grid_bottom + 12), footer,
              font=foot_font, fill=(60, 60, 60))

    return img, trimmed, footer


def main():
    assert len(STORIES) == 40, "expected 40 stories, got %d" % len(STORIES)
    regions = {story[0] for story in STORIES}
    assert len(regions) >= 7, "expected 7+ regions, got %d" % len(regions)

    img, trimmed, footer = build_image()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG")

    size = os.path.getsize(path)
    print("stories: %d" % len(STORIES))
    print("regions: %d (%s)" % (len(regions), ", ".join(sorted(regions))))
    print("trimmed lines: %s" % (trimmed if trimmed else "none"))
    print("footer: %s" % footer)
    print("wrote %s: %dx%d, %d bytes" % (path, WIDTH, HEIGHT, size))


if __name__ == "__main__":
    main()
