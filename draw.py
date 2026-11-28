#!/usr/bin/env python3
"""draw.py — news-image-20261127, LIGHT theme (cream/paper).

Renders entry.png (1024x1024): one light newspaper page summing up
Friday 27 November 2026. All facts come ONLY from
news-image-20261127-research.md. No network, no photos, all scenes drawn.
Deterministic: same input -> same bytes.

Design: LIGHT cream theme (ed-26 was dark navy) — high contrast,
masthead date 48px bold dark gold as hero, title 22px secondary.
Legibility gate: 300px thumbnail must read (masthead date, lead
headlines, numbers, card headlines); briefs are neat lines.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024
MX = 10
CW = 1004

# ---------------------------------------------------------------- palette
BG      = (246, 241, 229)  # cream paper
PANEL   = (238, 231, 214)  # slightly darker cream panel
PANEL2  = (232, 224, 200)  # region bar
CARD    = (255, 253, 246)  # near-white card
CARDART = (214, 228, 236)  # light blue-grey art sky
INK     = (26, 26, 26)     # near-black text
MUTED   = (90, 90, 90)     # grey secondary text
GOLD    = (143, 107, 0)    # dark gold: masthead date, numbers, labels
AMBER   = (180, 140, 20)
TEAL    = (31, 122, 110)   # CONFIRMED tag
RED     = (180, 35, 24)    # REPORTED tag
ORANGE  = (194, 94, 30)
SEA     = (207, 224, 234)  # map sea (pale blue)
LAND    = (224, 207, 168)  # map land (tan, reads solid)
LANDLN  = (180, 165, 130)
RULE    = (200, 191, 168)  # divider lines
WHITE   = (255, 255, 255)
NAVY    = (31, 42, 68)     # dark navy: banners, chips, map title band
GREEN   = (46, 125, 79)

# ---------------------------------------------------------------- fonts
DJV = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
DJVB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PF = os.path.join(HERE, "fonts", "PlayfairDisplay.ttf")

_font_cache = {}


def _font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def sans(size):
    return _font(DJV, size)


def sans_b(size):
    return _font(DJVB, size)


def playfair(size):
    return _font(PF, size)


def tw(text, font):
    return font.getlength(text)


def wrap(text, font, max_w):
    """Greedy word wrap. Returns list of lines (never empty)."""
    words = text.split()
    if not words:
        return [""]
    lines, cur = [], words[0]
    for w in words[1:]:
        trial = cur + " " + w
        if font.getlength(trial) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def fit_font(text, path, start, minimum, max_w):
    """Largest font size in [minimum, start] whose text fits max_w."""
    size = start
    while size > minimum and _font(path, size).getlength(text) > max_w:
        size -= 1
    return _font(path, size)


def tag_fill(tag):
    if tag == "CONFIRMED":
        return TEAL
    if tag == "OFFICIAL":
        return GOLD
    return RED  # REPORTED


def draw_tag(d, x, y, tag, font):
    """Draw a tag chip; returns its width."""
    w = int(tw(tag, font)) + 12
    h = font.size + 6
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=tag_fill(tag))
    d.text((x + 6, y + 3), tag, font=font, fill=WHITE)
    return w

# ---------------------------------------------------------------- data
# All facts from news-image-20261127-research.md. Nothing added.

MASTHEAD = "THE WORLD TODAY"
MAST_DATE = "FRIDAY 27 NOVEMBER 2026"
MAST_META = "38 STORIES  ·  10 REGIONS"

REGIONS = [  # (label, count) — sums to 38
    ("EUROPE", 7), ("MIDEAST", 5), ("AFRICA", 5), ("E. ASIA", 3),
    ("S. ASIA", 3), ("SE ASIA", 3), ("OCEANIA", 2), ("GLOBAL", 3),
    ("N. AMER.", 4), ("LATIN AM.", 3),
]

UTC_POINTS = ["01:00", "03:00", "06:00", "12:15", "13:27", "17:35", "18:15"]

# (value, label, source) — value auto-fits its cell, min 28px
NUMBERS = [
    ("€45bn", "EU UKRAINE LOAN", "AP / Reuters"),
    ("155", "DRONES OVERNIGHT", "Kyiv Post"),
    ("65/130", "NZ COALITION SEATS", "Electoral Commission"),
    ("$96.60", "BRENT CRUDE", "Reuters"),
    ("16", "HUNGER HOTSPOTS", "FAO / WFP"),
    ("123", "MACKENZIE DEATHS", "Mombasa Court"),
]

# Leads: (num, headline, deck, tag, location, chip, banner, scene)
LEADS = [
    (1, "EU SUMMIT ENDS, NO DEAL",
     "24 of 27 back loan; Dec 17–18.",
     "CONFIRMED", "BRUSSELS · BELGIUM", "24 OF 27",
     "BRUSSELS · NO DEAL", "eusummit"),
    (2, "US DISABLES BLOCKADE SHIP",
     "Pacific Archer hit; crew unharmed.",
     "CONFIRMED", "GULF OF OMAN", "15TH SHIP",
     "GULF OF OMAN · BLOCKADE", "archer"),
    (3, "155 DRONES OVERNIGHT",
     "110 downed; NATO jets scrambled.",
     "CONFIRMED", "KYIV + ESTONIA", "83 JET SHAHEDS",
     "UKRAINE · NATO ALERT", "drones"),
]

# Cards: (num, headline, deck, tag, location, chip, scene)
CARDS = [
    (4, "NZ COALITION LOSES MAJORITY",
     "65 of 130 seats; Opportunity Party decides.",
     "OFFICIAL", "WELLINGTON · NZ", "65 / 130", "nz"),
    (5, "HAMAS CHIEF'S SON SURVIVES",
     "Dawn strike hits Gaza flat; no deaths.",
     "CONFIRMED", "GAZA CITY", "LAST SON", "gaza"),
    (6, "KARACHI COLLAPSE TOLL 8",
     "Man rescued alive; 10 still missing.",
     "CONFIRMED", "KARACHI · PAKISTAN", "8 DEAD", "karachi"),
    (7, "HACKERS BREACH USAF CLOUD",
     "Cloud One hit; extent unconfirmed.",
     "REPORTED", "WASHINGTON · USA", "CLOUD ONE", "cloud"),
    (8, "16 HUNGER HOTSPOTS",
     "UN warns food crisis to worsen by May.",
     "OFFICIAL", "ROME · FAO/WFP", "13 → 16", "hunger"),
    (9, "SPAIN VOTES SUNDAY",
     "Conservatives lead; Sánchez trails.",
     "CONFIRMED", "MADRID · SPAIN", "SUNDAY VOTE", "spain"),
    (10, "KIIR LIFTS EMERGENCY",
     "Four states freed before Feb vote.",
     "OFFICIAL", "JUBA · S. SUDAN", "4 STATES", "kiir"),
    (11, "CULT LEADER GUILTY: 123 DEAD",
     "Mombasa court convicts Mackenzie.",
     "OFFICIAL", "MOMBASA · KENYA", "123 DEAD", "mackenzie"),
    (12, "ARGENTINA BANS MONEY PRINTING",
     "Congress bars central bank funding.",
     "OFFICIAL", "BUENOS AIRES", "NO PRINTING", "argentina"),
    (13, "CPTPP ADDS THREE",
     "UAE, Indonesia, Philippines join talks.",
     "OFFICIAL", "HANOI · VIETNAM", "12 + 3", "cptpp"),
]

# Briefs 14-38: (num, text, tag) — text verbatim from research file
BRIEFS = [
    (14, "China industrial profits jump 20.1% in October on AI demand", "REPORTED"),
    (15, "South Korea repatriates six North Korean fishermen; one stays", "OFFICIAL"),
    (16, "Taiwan parties end local election campaigns ahead of vote", "REPORTED"),
    (17, "Thailand, Myanmar set 12 river monitors over arsenic fears", "OFFICIAL"),
    (18, "Philippines' Duterte rejects calls to resign amid impeachment", "CONFIRMED"),
    (19, "India rescues 164 foreigners in cyberfraud trafficking raid", "OFFICIAL"),
    (20, "India says US trade deal nearing completion, minister claims", "REPORTED"),
    (21, "Russian sabotage in Europe up 16%, IISS study finds", "REPORTED"),
    (22, "Zaporizhzhia plant loses power for 28th time, IAEA says", "CONFIRMED"),
    (23, "Zelenskyy: Trump calling Putin a friend is strange", "CONFIRMED"),
    (24, "EU caps Chinese hybrid cars at 191,780 units", "OFFICIAL"),
    (25, "Saudi coalition says it destroyed 50 Houthi targets", "REPORTED"),
    (26, "Erdogan approves Mecca defence pact with Pakistan, Saudis", "OFFICIAL"),
    (27, "Ukraine apologises to Libya over Benghazi drone deaths", "OFFICIAL"),
    (28, "Uganda to withdraw troops from Lubero in Congo", "REPORTED"),
    (29, "Niger attack kills 13 guards near Mali border", "OFFICIAL"),
    (30, "Guinea-Bissau junta delays return to civilian rule until 2028", "OFFICIAL"),
    (31, "Trump demands probe of GDP revision to 4.3%", "CONFIRMED"),
    (32, "Canada top court to hear Quebec religious symbols case", "OFFICIAL"),
    (33, "Black Friday opens; Amazon workers protest in 20 nations", "CONFIRMED"),
    (34, "Venezuela to lift bans on opposition politicians holding office", "REPORTED"),
    (35, "Brazil's Lula picks Trabuco for key economic role", "REPORTED"),
    (36, "Brent crude at $96.60 as Gulf fears lift oil", "REPORTED"),
    (37, "S&P puts Nvidia AA rating on CreditWatch Negative", "OFFICIAL"),
    (38, "Australia sanctions suspects over Iran-linked attacks on Jews", "OFFICIAL"),
]

# DATE CHECK — discard items only (none of these is on the page).
# Header + prose; items use the research file's differentiated keys.
DATE_CHECK_HEAD = "EXCLUDED — NOT ON THIS PAGE"
DATE_CHECK_INTRO = ("Thrown out — NOT on this page. All from other days:")
DATE_CHECK_ITEMS = [
    "Jazan refinery strike (26 Nov)",
    "Kuwait drone attack (26 Nov)",
    "ECB picks de Cos (26 Nov)",
    "DRC Ebola passes 12,000 (26 Nov)",
    "Costa Rica bars Albanese (26 Nov)",
    "Depardieu trial ordered (26 Nov)",
    "Thanksgiving nor'easter, 973,000 out (26 Nov)",
    "Tankers hit by mines near Khasab (26 Nov)",
    "Macy's parade postponed (25 Nov)",
    "Ras Tanura smoke claim (25 Nov)",
    "Shenzhou-24 launch (25 Nov)",
    "Pongkor mine flood, 13 dead (26 Nov)",
    "Junta rejects ICJ genocide ruling (26 Nov)",
    "Guinea-Bissau elections delayed (26 Nov)",
    "Ebola quarantine base blocked (26 Nov)",
    "Kurds protest Baghdad (26 Nov)",
    "Bangkok oil depot blast (26 Nov)",
    "Gaza: Katz displacement threat (26 Nov)",
    "OPEC+ meeting (30 Nov — not yet)",
    "FedEx MD-11 overruns Miami runway (25 Nov)",
]

LEGEND = ("CONFIRMED — two or more independent sources  ·  "
          "OFFICIAL — announced by an institution  ·  "
          "REPORTED — a single-source claim")
FOOT2 = "All 38 stories are news of Friday 27 November 2026  ·  Entry for make.fun news-image-20261127"

# Map pins 1-13: (num, lat, lon)
PINS = [
    (1, 50.85, 4.35), (2, 24.50, 58.50), (3, 50.45, 30.52),
    (4, -41.29, 174.78), (5, 31.50, 34.47), (6, 24.86, 67.01),
    (7, 38.90, -77.04), (8, 41.90, 12.50), (9, 40.42, -3.70),
    (10, 4.85, 31.58), (11, -4.05, 39.67), (12, -34.60, -58.38),
    (13, 21.03, 105.85),
]

# Continent outlines (lon, lat) — geographic data, simplified.
LANDMASSES = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-75, 58), (-65, 60), (-60, 52), (-65, 45), (-70, 42),
     (-75, 35), (-80, 32), (-81, 26), (-90, 21), (-97, 26), (-105, 22),
     (-110, 24), (-115, 29), (-120, 34), (-125, 40), (-125, 49),
     (-130, 55), (-140, 60), (-155, 58), (-165, 60), (-168, 66)],
    # Greenland
    [(-45, 60), (-40, 64), (-32, 68), (-25, 70), (-20, 74), (-30, 78),
     (-45, 80), (-58, 76), (-60, 70), (-55, 64), (-45, 60)],
    # South America
    [(-80, 9), (-75, 11), (-62, 9), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41),
     (-68, -50), (-70, -54), (-73, -44), (-73, -32), (-72, -20),
     (-80, -12), (-81, -4), (-80, 9)],
    # Africa
    [(-17, 15), (-17, 21), (-10, 31), (0, 36), (10, 37), (20, 32),
     (32, 31), (35, 28), (40, 15), (44, 11), (51, 12), (48, 2),
     (40, -5), (40, -15), (35, -25), (28, -33), (20, -35), (15, -27),
     (12, -18), (9, -1), (-8, 4), (-17, 15)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (12, 56),
     (18, 56), (21, 59), (25, 60), (30, 62), (30, 70), (45, 68), (55, 69),
     (70, 72), (90, 75), (110, 74), (130, 72), (150, 70), (170, 66),
     (178, 65), (170, 60), (160, 60), (155, 52), (140, 45), (135, 43),
     (127, 40), (122, 38), (120, 32), (115, 22), (108, 18), (105, 9),
     (100, 8), (97, 16), (92, 21), (89, 22), (86, 20), (80, 13),
     (77, 8), (73, 16), (68, 22), (62, 25), (57, 26), (52, 27),
     (48, 29), (44, 29), (40, 36), (36, 36), (30, 36), (27, 37),
     (23, 36), (19, 40), (12, 44), (8, 44), (3, 42), (0, 38),
     (-2, 37), (-6, 36), (-10, 36)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (0, 53), (1, 51), (-5, 50)],
    # Japan
    [(130, 31), (132, 33), (135, 34), (138, 35), (140, 38), (141, 42),
     (144, 44), (142, 45), (140, 40), (137, 37), (133, 35), (130, 31)],
    # Australia
    [(114, -22), (114, -30), (115, -35), (124, -33), (130, -32),
     (135, -35), (140, -38), (147, -39), (150, -37), (153, -27),
     (153, -22), (146, -19), (142, -11), (136, -12), (132, -11),
     (126, -14), (122, -17), (114, -22)],
    # New Zealand
    [(167, -45), (170, -42), (174, -39), (177, -38), (175, -37),
     (172, -40), (168, -46), (167, -45)],
    # Borneo
    [(109, 1), (113, 4), (117, 6), (119, 1), (117, -3), (113, -4),
     (109, -3), (109, 1)],
    # New Guinea
    [(131, -1), (136, -2), (141, -3), (147, -6), (150, -10), (143, -8),
     (138, -8), (132, -4), (131, -1)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (48, -22), (45, -25), (43, -20),
     (44, -16)],
]

# ---------------------------------------------------------------- layout
# Vertical budget (1024 total, 10px margins):
MAST_Y = 10            # masthead block y10-88 (date is the hero: 48px)
MAST_H = 78
REGION_Y = 90          # region bar y90-108
REGION_H = 18
UTC_Y = 110            # UTC strip y110-134
UTC_H = 24
NUM_Y = 136            # numbers strip y136-216
NUM_H = 80
LEAD_Y = 218           # leads + map y218-396
LEAD_H = 178
CARD_Y = 398           # cards y398-698 (2 rows x 146 + gap)
CARD_H = 146
CARD_GAP = 8
BRIEF_HEAD_Y = 700     # briefs header y700-716
BRIEF_Y = 716          # briefs y716-898 (13px leading)
BRIEF_H = 196
DC_Y = 900             # DATE CHECK y900-988
DC_H = 88
FOOT_Y = 990           # footer y990-1012
FOOT_H = 22

LEAD_W = 236           # each lead column (24px headlines fit 2 lines)
LEAD_X0 = MX
LEAD_GAP = 10
MAP_X = 750
MAP_W = 264

CARD_W = (CW - 4 * CARD_GAP) // 5   # 194
CARD_ART_H = 62
CARD_LOCBAR_H = 16


def lonlat(lon, lat, x0, y0, w, h):
    """Equirectangular projection: lon -180..180, lat 85..-60."""
    px = x0 + (lon + 180.0) / 360.0 * w
    py = y0 + (85.0 - lat) / 145.0 * h
    return px, py


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=SEA)
    for poly in LANDMASSES:
        pts = [lonlat(lon, lat, x, y, w, h) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LANDLN)
    # equator (thin, light)
    _, ey = lonlat(0, 0, x, y, w, h)
    d.line([(x, ey), (x + w - 1, ey)], fill=(150, 175, 200), width=1)
    # title band
    d.rectangle([x, y, x + w - 1, y + 17], fill=NAVY)
    f = sans_b(12)
    d.text((x + 6, y + 2), "WORLD MAP · PINS 1–13", font=f, fill=GOLD)


def draw_pins(d, x, y, w, h, items):
    """Numbered pins, 20px circles, 12px digits. Displace clashes."""
    f = sans_b(12)
    used = []
    # wide fan so the Europe cluster can spread out
    tries = [(30, -16), (-30, -16), (30, 16), (-30, 16),
             (0, -30), (0, 30), (44, 0), (-44, 0),
             (30, -30), (-30, -30), (30, 30), (-30, 30),
             (58, -10), (-58, -10), (58, 10), (-58, 10)]
    spots = []
    for num, lat, lon in items:
        px, py = lonlat(lon, lat, x, y, w, h)
        # clamp so the whole 20px pin stays inside the map
        px = max(x + 11, min(x + w - 11, px))
        py = max(y + 22, min(y + h - 11, py))
        ox, oy = px, py
        clash = any((px - ux) ** 2 + (py - uy) ** 2 < 22 ** 2
                    for ux, uy in used)
        if clash:
            moved = False
            for dx, dy in tries:
                nx, ny = ox + dx, oy + dy
                if not (x + 11 <= nx <= x + w - 11 and
                        y + 22 <= ny <= y + h - 11):
                    continue
                if not any((nx - ux) ** 2 + (ny - uy) ** 2 < 22 ** 2
                           for ux, uy in used):
                    px, py = nx, ny
                    moved = True
                    break
            if not moved:
                px, py = ox + 30, oy - 16
            d.line([(ox, oy), (px, py)], fill=GOLD, width=2)
            d.ellipse([ox - 3, oy - 3, ox + 3, oy + 3], fill=GOLD)
        used.append((px, py))
        spots.append((num, px, py))
    for num, px, py in spots:
        d.ellipse([px - 10, py - 10, px + 10, py + 10], fill=RED,
                  outline=WHITE, width=2)
        t = str(num)
        d.text((px - tw(t, f) / 2, py - 7), t, font=f, fill=WHITE)


# ---------------------------------------------------------------- top
def draw_masthead(d):
    # Date is the hero (48px bold gold); title is secondary (22px).
    f = playfair(22)
    adv = tw(MASTHEAD, f)
    assert adv <= CW, f"masthead {adv:.0f} > {CW}"
    d.text((MX + (CW - adv) / 2, MAST_Y), MASTHEAD, font=f, fill=INK)
    fm = sans_b(13)
    d.text((MX + CW - tw(MAST_META, fm), MAST_Y + 3),
           MAST_META, font=fm, fill=GOLD)
    fd = sans_b(48)
    dadv = tw(MAST_DATE, fd)
    assert dadv <= CW, f"date {dadv:.0f} > {CW}"
    d.text((MX + (CW - dadv) / 2, MAST_Y + 24), MAST_DATE, font=fd,
           fill=GOLD)
    d.line([(MX, MAST_Y + MAST_H - 2), (MX + CW - 1, MAST_Y + MAST_H - 2)],
           fill=RULE, width=2)


def draw_region_bar(d):
    d.rectangle([MX, REGION_Y, MX + CW - 1, REGION_Y + REGION_H - 1],
                fill=PANEL2)
    f = sans_b(12)
    seg = CW / len(REGIONS)
    for i, (name, n) in enumerate(REGIONS):
        label = f"{name} {n}"
        assert tw(label, f) <= seg - 4, f"region overflow: {label}"
        cx = MX + seg * i + seg / 2
        d.text((cx - tw(label, f) / 2, REGION_Y + 2), label, font=f,
               fill=INK)
    assert sum(n for _, n in REGIONS) == 38, "region total != 38"


def draw_utc(d):
    f = sans_b(14)
    n = len(UTC_POINTS)
    inset = 30
    span = CW - 2 * inset
    pts = [MX + inset + span * i / (n - 1) for i in range(n)]
    rule_y = UTC_Y + 17
    d.line([(MX, rule_y), (MX + CW - 1, rule_y)], fill=RULE, width=2)
    for px, hh in zip(pts, UTC_POINTS):
        d.text((px - tw(hh, f) / 2, UTC_Y + 1), hh, font=f, fill=INK)
        d.ellipse([px - 4, rule_y - 4, px + 4, rule_y + 4], fill=GOLD)


def draw_numbers(d):
    d.rectangle([MX, NUM_Y, MX + CW - 1, NUM_Y + NUM_H - 1], fill=PANEL)
    fh = sans_b(12)
    head = "THE DAY IN NUMBERS"
    d.text((MX + 8, NUM_Y + 3), head, font=fh, fill=GOLD)
    gap = 8
    cell = (CW - (len(NUMBERS) - 1) * gap) / len(NUMBERS)
    fl, fs = sans_b(12), sans(12)
    for i, (val, lab, src) in enumerate(NUMBERS):
        cx = MX + cell * i + gap * i
        fv = fit_font(val, DJVB, 36, 28, cell - 4)
        assert fv.size >= 28, f"number too small: {val}"
        d.text((cx + (cell - tw(val, fv)) / 2, NUM_Y + 16), val,
               font=fv, fill=NAVY)
        assert tw(lab, fl) <= cell, f"number label overflow: {lab}"
        assert tw(src, fs) <= cell, f"number source overflow: {src}"
        d.text((cx + (cell - tw(lab, fl)) / 2, NUM_Y + 53), lab,
               font=fl, fill=GOLD)
        d.text((cx + (cell - tw(src, fs)) / 2, NUM_Y + 67), src,
               font=fs, fill=MUTED)

# ---------------------------------------------------------------- art
# Flat drawn scenes. Every scene carries >=4 labelled elements in leads
# (2 place names + 1 chip + 1 bottom banner) and a location bar + data
# chip in cards. All text >= 12px.

def _banner(d, x, y, w, text):
    """Bottom banner: navy band, white bold caps 12px."""
    d.rectangle([x, y + 16, x + w - 1, y + 33], fill=NAVY)
    f = sans_b(12)
    d.text((x + w / 2 - tw(text, f) / 2, y + 20), text, font=f, fill=WHITE)


def _chip(d, x, y, text, fill=GOLD, fg=WHITE):
    f = sans_b(12)
    w = int(tw(text, f)) + 12
    d.rounded_rectangle([x, y, x + w, y + 17], radius=3, fill=fill)
    d.text((x + 6, y + 2), text, font=f, fill=fg)
    return w


def _label(d, x, y, text, fill=INK):
    d.text((x, y), text, font=sans_b(12), fill=fill)


def _flame(d, cx, cy, s):
    d.polygon([(cx, cy - s), (cx + s * 0.7, cy + s * 0.3),
               (cx + s * 0.3, cy + s * 0.7), (cx, cy + s * 0.4),
               (cx - s * 0.3, cy + s * 0.7), (cx - s * 0.7, cy + s * 0.3)],
              fill=ORANGE)
    d.polygon([(cx, cy - s * 0.5), (cx + s * 0.35, cy + s * 0.3),
               (cx, cy + s * 0.55), (cx - s * 0.35, cy + s * 0.3)],
              fill=AMBER)


def _smoke(d, cx, cy, r):
    for dx, dy, rr in [(-r, 0, r * 0.55), (0, -r * 0.6, r * 0.7),
                       (r, 0, r * 0.55), (0, r * 0.4, r * 0.5)]:
        d.ellipse([cx + dx - rr, cy + dy - rr, cx + dx + rr, cy + dy + rr],
                  fill=(150, 158, 170))


def _star_burst(d, cx, cy, r, fill=AMBER):
    pts = []
    import math
    for i in range(12):
        ang = i * math.pi / 6
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=fill)


def _drone(d, cx, cy, s):
    d.ellipse([cx - s, cy - s * 0.25, cx + s, cy + s * 0.25], fill=(90, 100, 115))
    d.ellipse([cx - s * 0.3, cy - s * 0.5, cx + s * 0.3, cy + s * 0.5],
              fill=(140, 150, 165))
    for dx in (-1, 1):
        d.ellipse([cx + dx * s * 1.1 - s * 0.35, cy - s * 0.7,
                   cx + dx * s * 1.1 + s * 0.35, cy - s * 0.1],
                  outline=(90, 100, 115), width=2)
        d.line([(cx + dx * s * 0.6, cy), (cx + dx * s * 1.1, cy - s * 0.4)],
               fill=(90, 100, 115), width=2)


def _building(d, x, y, w, h, fill=(90, 110, 140)):
    d.rectangle([x, y, x + w, y + h], fill=fill)
    for r in range(3):
        for c in range(max(1, w // 16)):
            wx = x + 5 + c * 16
            wy = y + 6 + r * (h // 3)
            if wx + 8 <= x + w - 3:
                d.rectangle([wx, wy, wx + 8, wy + 7], fill=AMBER)


def _flag_h(d, x, y, w, h, stripes):
    """Horizontal tricolour flag."""
    sh = h / len(stripes)
    for i, c in enumerate(stripes):
        d.rectangle([x, y + i * sh, x + w, y + (i + 1) * sh], fill=c)


def _courthouse(d, x, y, w, h):
    d.rectangle([x, y + h * 0.25, x + w, y + h], fill=(120, 135, 160))
    d.polygon([(x - 3, y + h * 0.25), (x + w / 2, y), (x + w + 3, y + h * 0.25)],
              fill=(150, 165, 190))
    for i in range(4):
        cx = x + w * (0.15 + 0.23 * i)
        d.rectangle([cx - 3, y + h * 0.3, cx + 3, y + h - 4], fill=INK)


def lead_scene(d, x, y, w, h, kind, banner):
    """Draw the lead art scene inside (x, y, w, h)."""
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=CARDART)
    if kind == "eusummit":
        # EU stars circle + big euro + empty chairs (no deal)
        import math
        for i in range(12):
            ang = i * math.pi / 6 - math.pi / 2
            sx = x + 52 + 20 * math.cos(ang)
            sy = y + 28 + 20 * math.sin(ang)
            d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=GOLD)
        d.text((x + 96, y + 14), "€", font=sans_b(34), fill=NAVY)
        # empty chairs: two simple chairs facing a table
        d.rectangle([x + 168, y + 44, x + 228, y + 50], fill=(120, 100, 70))
        for cx0 in (x + 176, x + 206):
            d.rectangle([cx0, y + 50, cx0 + 14, y + 66], fill=(90, 100, 120))
            d.rectangle([cx0, y + 38, cx0 + 14, y + 50], fill=(90, 100, 120))
        _label(d, x + 8, y + 4, "BRUSSELS")
        _label(d, x + 8, y + h - 34, "12 HOURS · NO DEAL")
        _chip(d, x + w - 104, y + 4, "24 OF 27")
    elif kind == "archer":
        # ship + aircraft + Gulf of Oman sea
        d.rectangle([x, y + h - 20, x + w - 1, y + h - 1], fill=(70, 120, 160))
        # ship hull
        d.polygon([(x + 30, y + 48), (x + 190, y + 48), (x + 175, y + 64),
                   (x + 45, y + 64)], fill=(60, 70, 85))
        d.rectangle([x + 90, y + 28, x + 130, y + 48], fill=(90, 100, 115))
        d.rectangle([x + 105, y + 18, x + 115, y + 28], fill=(60, 70, 85))
        # aircraft above
        d.polygon([(x + 150, y + 12), (x + 190, y + 18), (x + 150, y + 24),
                   (x + 160, y + 18)], fill=INK)
        # strike burst at stern
        _star_burst(d, x + 42, y + 44, 9, fill=ORANGE)
        _label(d, x + 8, y + 4, "GULF OF OMAN")
        _label(d, x + 8, y + h - 36, "PACIFIC ARCHER")
        _chip(d, x + w - 108, y + 4, "15TH SHIP")
    elif kind == "drones":
        # drones + explosions + jet
        d.rectangle([x, y + h - 20, x + w - 1, y + h - 1], fill=(50, 55, 70))
        _drone(d, x + 50, y + 22, 12)
        _drone(d, x + 110, y + 34, 10)
        _drone(d, x + 165, y + 18, 9)
        _star_burst(d, x + 85, y + 42, 10, fill=ORANGE)
        _star_burst(d, x + 200, y + 50, 8, fill=AMBER)
        # jet (horizontal)
        d.polygon([(x + 130, y + 38), (x + 175, y + 44), (x + 130, y + 50),
                   (x + 140, y + 44)], fill=(200, 205, 215))
        _label(d, x + 8, y + 4, "KYIV")
        _label(d, x + 8, y + h - 36, "ESTONIA · NATO")
        _chip(d, x + w - 138, y + 4, "83 JET SHAHEDS")
    _banner(d, x, y + h - 34, w, banner)


def draw_lead(d, idx, lx, kind):
    num, headline, deck, tag, loc, chip, banner, scene = LEADS[idx]
    y = LEAD_Y
    # art (88px)
    lead_scene(d, lx, y, LEAD_W, 88, scene, banner)
    # headline 24px bold, 2 lines
    fh = sans_b(24)
    lines = wrap(headline, fh, LEAD_W)
    assert len(lines) <= 2, f"lead headline {num} needs {len(lines)} lines"
    hy = y + 90
    for ln in lines:
        d.text((lx, hy), ln, font=fh, fill=INK)
        hy += 26
    # deck 12px
    fd = sans(12)
    assert tw(deck, fd) <= LEAD_W, f"lead deck {num} overflow"
    d.text((lx, y + 144), deck, font=fd, fill=MUTED)
    # tag (coloured bold text) + location
    ft = sans_b(12)
    d.text((lx, y + 158), tag, font=ft, fill=tag_fill(tag))
    d.text((lx + tw(tag, ft) + 8, y + 158), loc, font=ft, fill=MUTED)

# ---------------------------------------------------------------- cards
# Short 1-line decks (12px min, 194px card -> ~28 chars max). Facts stay
# in the headline + chip; these decks are terse by design.
CARD_DECKS = {
    4: "65 of 130 seats.",
    5: "Dawn strike; no deaths.",
    6: "Man rescued; 10 missing.",
    7: "Extent unconfirmed.",
    8: "Crisis worsens by May.",
    9: "Conservatives lead polls.",
    10: "Four states freed.",
    11: "Mombasa court convicts.",
    12: "Congress bars funding.",
    13: "UAE, Indonesia, Philippines.",
}


def card_scene(d, x, y, w, h, kind):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=CARDART)
    if kind == "nz":
        # hemicycle + ballot box
        import math
        for i in range(9):
            ang = math.pi + i * math.pi / 8
            sx = x + 55 + 30 * math.cos(ang)
            sy = y + 48 + 22 * math.sin(ang)
            d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=NAVY)
        d.rectangle([x + 130, y + 34, x + 170, y + h - 6], fill=(120, 100, 70))
        d.rectangle([x + 138, y + 26, x + 162, y + 34], fill=(90, 100, 120))
        d.rectangle([x + 146, y + 18, x + 154, y + 26], fill=WHITE)
    elif kind == "gaza":
        # apartment block + dawn moon + strike
        for i in range(4):
            bx = x + 10 + i * 34
            bh = 20 + (i % 2) * 10
            d.rectangle([bx, y + h - bh, bx + 26, y + h], fill=(90, 110, 140))
        d.ellipse([x + 150, y + 8, x + 176, y + 34], fill=AMBER)
        _star_burst(d, x + 120, y + 22, 8, fill=ORANGE)
    elif kind == "karachi":
        # rubble + rescue ladder
        d.polygon([(x + 10, y + h), (x + 70, y + 14), (x + 130, y + h)],
                  fill=(110, 105, 95))
        d.polygon([(x + 110, y + h), (x + 160, y + 26), (x + w, y + h)],
                  fill=(90, 85, 75))
        d.line([(x + 60, y + h - 4), (x + 80, y + 10)], fill=RED, width=3)
        d.line([(x + 92, y + h - 4), (x + 80, y + 10)], fill=RED, width=3)
        d.rectangle([x, y + h - 6, x + w - 1, y + h - 1], fill=(70, 90, 110))
    elif kind == "cloud":
        # cloud + cracked lock
        d.ellipse([x + 30, y + 16, x + 80, y + 40], fill=(140, 155, 170))
        d.ellipse([x + 60, y + 8, x + 110, y + 36], fill=(160, 175, 190))
        d.rectangle([x + 115, y + 32, x + 155, y + h - 8], fill=(60, 70, 90))
        d.ellipse([x + 127, y + 20, x + 143, y + 36], fill=(140, 155, 170))
        d.line([(x + 135, y + 28), (x + 135, y + 36)], fill=RED, width=3)
    elif kind == "hunger":
        # empty bowl + wheat + globe
        d.pieslice([x + 30, y + 24, x + 90, y + 54], 0, 180, fill=(120, 100, 70))
        d.line([(x + 60, y + 10), (x + 60, y + 26)], fill=AMBER, width=3)
        d.line([(x + 48, y + 14), (x + 54, y + 26)], fill=AMBER, width=2)
        d.line([(x + 72, y + 14), (x + 66, y + 26)], fill=AMBER, width=2)
        d.ellipse([x + 130, y + 12, x + 178, y + 56], fill=(90, 140, 180))
        d.rectangle([x + 130, y + 30, x + 178, y + 36], fill=(120, 170, 120))
    elif kind == "spain":
        # ballot box + Spanish flag
        _flag_h(d, x + 14, y + 12, 56, 26,
                [(200, 40, 40), (240, 200, 60), (200, 40, 40)])
        d.line([(x + 14, y + 12), (x + 14, y + h - 8)], fill=MUTED, width=2)
        d.rectangle([x + 110, y + 32, x + 170, y + h - 6], fill=(120, 100, 70))
        d.rectangle([x + 118, y + 24, x + 162, y + 32], fill=(90, 100, 120))
        d.rectangle([x + 134, y + 16, x + 146, y + 24], fill=WHITE)
    elif kind == "kiir":
        # flag + ballot box + sun
        _flag_h(d, x + 14, y + 12, 56, 26,
                [(20, 20, 20), (200, 40, 40), (0, 122, 61)])
        d.line([(x + 14, y + 12), (x + 14, y + h - 8)], fill=MUTED, width=2)
        d.ellipse([x + 140, y + 24, x + 166, y + 50], fill=AMBER)
        d.rectangle([x + 110, y + 30, x + 160, y + h - 6], fill=(120, 100, 70))
    elif kind == "mackenzie":
        _courthouse(d, x + 12, y + 10, 70, h - 16)
        # scales
        d.line([(x + 130, y + 14), (x + 130, y + h - 10)], fill=INK, width=2)
        d.line([(x + 108, y + 20), (x + 152, y + 20)], fill=INK, width=2)
        d.pieslice([x + 100, y + 20, x + 116, y + 34], 0, 180, fill=AMBER)
        d.pieslice([x + 144, y + 20, x + 160, y + 34], 0, 180, fill=AMBER)
    elif kind == "argentina":
        # bank + crossed banknote
        _courthouse(d, x + 10, y + 12, 66, h - 18)
        d.rectangle([x + 110, y + 22, x + 176, y + 48], fill=(80, 140, 90))
        d.ellipse([x + 134, y + 28, x + 152, y + 42], fill=WHITE)
        d.line([(x + 108, y + 20), (x + 178, y + 50)], fill=RED, width=4)
    elif kind == "cptpp":
        # three flags + globe
        _flag_h(d, x + 8, y + 10, 40, 18,
                [(200, 40, 40), (255, 255, 255), (0, 122, 61)])
        _flag_h(d, x + 52, y + 10, 40, 18,
                [(200, 40, 40), (255, 255, 255), (200, 40, 40)])
        _flag_h(d, x + 96, y + 10, 40, 18,
                [(0, 80, 160), (255, 255, 255), (200, 40, 40)])
        d.ellipse([x + 158, y + 26, x + 188, y + 56], fill=(90, 140, 180))
        d.rectangle([x + 158, y + 38, x + 188, y + 44], fill=(120, 170, 120))


def draw_card(d, idx, cx, cy):
    num, headline, deck, tag, loc, chip, scene = CARDS[idx]
    deck = CARD_DECKS[num]
    # art (62px) + data chip top-right
    card_scene(d, cx, cy, CARD_W, 62, scene)
    _chip(d, cx + CARD_W - 4 - (int(tw(chip, sans_b(12))) + 12),
          cy + 4, chip, fill=NAVY, fg=GOLD)
    # location bar (16px)
    d.rectangle([cx, cy + 62, cx + CARD_W - 1, cy + 78], fill=NAVY)
    fl = sans_b(12)
    assert tw(loc, fl) <= CARD_W - 8, f"card loc overflow: {loc}"
    d.text((cx + 4, cy + 64), loc, font=fl, fill=WHITE)
    # headline 15px bold, 2 lines
    fh = sans_b(15)
    lines = wrap(headline, fh, CARD_W - 4)
    assert len(lines) <= 2, f"card headline {num} needs {len(lines)} lines"
    hy = cy + 80
    for ln in lines:
        d.text((cx, hy), ln, font=fh, fill=INK)
        hy += 17
    # deck 12px, 1 line
    fd = sans(12)
    assert tw(deck, fd) <= CARD_W - 4, f"card deck {num} overflow: {deck}"
    d.text((cx, cy + 116), deck, font=fd, fill=MUTED)
    # tag (coloured bold text)
    d.text((cx, cy + 130), tag, font=sans_b(12), fill=tag_fill(tag))


# ---------------------------------------------------------------- briefs
def draw_briefs(d):
    fh = sans_b(14)
    head = "ALSO ON 27 NOVEMBER — STORIES 14–38"
    d.text((MX, BRIEF_HEAD_Y), head, font=fh, fill=GOLD)
    d.line([(MX, BRIEF_HEAD_Y + 16), (MX + CW - 1, BRIEF_HEAD_Y + 16)],
           fill=RULE, width=1)
    fnum, ftx, ftag = sans_b(12), sans(12), sans_b(12)
    gap = 20
    col_w = (CW - gap) // 2
    left = BRIEFS[:13]
    right = BRIEFS[13:]
    # measure both columns; each brief is 1 line except long ones wrap to 2
    def col_height(items):
        total = 0
        for num, text, tag in items:
            avail = col_w - int(tw(f"{num} ", fnum)) - int(tw(tag, ftag)) - 8
            lines = wrap(text, ftx, avail)
            assert len(lines) <= 2, f"brief {num} needs {len(lines)} lines"
            total += 13 * len(lines)
        return total
    hl, hr = col_height(left), col_height(right)
    assert max(hl, hr) <= BRIEF_H, f"briefs need {max(hl, hr)} > {BRIEF_H}"
    for col, items in ((0, left), (1, right)):
        x0 = MX + col * (col_w + gap)
        y = BRIEF_Y
        for num, text, tag in items:
            avail = col_w - int(tw(f"{num} ", fnum)) - int(tw(tag, ftag)) - 8
            lines = wrap(text, ftx, avail)
            d.text((x0, y), f"{num} ", font=fnum, fill=GOLD)
            tx = x0 + tw(f"{num} ", fnum)
            for i, ln in enumerate(lines):
                d.text((tx, y + 13 * i), ln, font=ftx, fill=INK)
            d.text((x0 + col_w - tw(tag, ftag), y), tag, font=ftag,
                   fill=tag_fill(tag))
            y += 13 * len(lines)


# ---------------------------------------------------------------- DATE CHECK
def draw_datecheck(d):
    # thick gold separator above the box
    d.line([(MX, DC_Y - 2), (MX + CW - 1, DC_Y - 2)], fill=GOLD, width=3)
    d.rectangle([MX, DC_Y, MX + CW - 1, DC_Y + DC_H - 1], fill=(250, 240, 220))
    fh = sans_b(14)
    d.text((MX + 8, DC_Y + 5), DATE_CHECK_HEAD, font=fh, fill=RED)
    # prose: intro + items joined by " · "
    f = sans(12)
    body = DATE_CHECK_INTRO + " " + " · ".join(DATE_CHECK_ITEMS)
    lines = wrap(body, f, CW - 16)
    assert len(lines) <= 5, f"DATE CHECK needs {len(lines)} lines"
    y = DC_Y + 22
    for ln in lines:
        d.text((MX + 8, y), ln, font=f, fill=INK)
        y += 12


# ---------------------------------------------------------------- footer
def draw_footer(d):
    f = sans(12)
    assert tw(LEGEND, f) <= CW, "legend overflow"
    assert tw(FOOT2, f) <= CW, "footer line 2 overflow"
    d.text((MX + (CW - tw(LEGEND, f)) / 2, FOOT_Y), LEGEND, font=f,
           fill=MUTED)
    d.text((MX + (CW - tw(FOOT2, f)) / 2, FOOT_Y + 11), FOOT2, font=f,
           fill=MUTED)


# ---------------------------------------------------------------- main
def render():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_region_bar(d)
    draw_utc(d)
    draw_numbers(d)
    # leads
    for i in range(3):
        lx = LEAD_X0 + i * (LEAD_W + LEAD_GAP)
        draw_lead(d, i, lx, LEADS[i][7])
    # map
    draw_map(d, MAP_X, LEAD_Y, MAP_W, LEAD_H)
    draw_pins(d, MAP_X, LEAD_Y, MAP_W, LEAD_H, PINS)
    # cards (5+5)
    for idx in range(10):
        r, c = divmod(idx, 5)
        cx = MX + c * (CARD_W + CARD_GAP)
        cy = CARD_Y + r * (CARD_H + CARD_GAP)
        draw_card(d, idx, cx, cy)
    draw_briefs(d)
    draw_datecheck(d)
    draw_footer(d)
    return img


if __name__ == "__main__":
    out = os.path.join(HERE, "entry.png")
    render().save(out, "PNG")
    print("wrote", out)
