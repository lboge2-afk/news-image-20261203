"""GLOBAL WIRE - 1024x1024 news board renderer.

Stdlib only, deterministic (no randomness, no clock). Renders a dark
control-room news board for Thursday 3 December 2026 and encodes it as
a PNG using zlib.
"""
import math
import os
import zlib

W = H = 1024
BG = (13, 17, 23)          # near-black #0d1117
PANEL = (22, 27, 34)       # panel fill
DARK = (7, 10, 14)         # darker inset (map ocean)
FG = (230, 237, 243)       # main text
MUT = (110, 122, 138)      # muted text
RED = (248, 81, 73)
AMBER = (255, 176, 66)
CYAN = (63, 211, 248)
GREEN = (63, 245, 156)
GRID = (33, 40, 48)        # grid line

px = bytearray(W * H * 3)


def fill(x, y, w, h, c):
    """Filled rectangle; raises if it would leave the canvas."""
    if x < 0 or y < 0 or x + w > W or y + h > H or w <= 0 or h <= 0:
        raise ValueError("shape outside canvas: %r" % ((x, y, w, h),))
    r, g, b = c
    for yy in range(h):
        base = ((y + yy) * W + x) * 3
        for i in range(0, w * 3, 3):
            px[base + i] = r
            px[base + i + 1] = g
            px[base + i + 2] = b


def hline(x, y, n, c):
    fill(x, y, n, 1, c)


def vline(x, y, n, c):
    fill(x, y, 1, n, c)


# ---------------- 5x7 font: 5 column bitmasks, bit 0 = top row ----------------
# Classic 5x7 dot-matrix font (glcdfont.c style): each glyph = 5 column bytes, bit j = pixel at row j (row 0 = top). Rows 0-6 used (row 7 blank).
FONT = {
    " ": [0x00,0x00,0x00,0x00,0x00], "!": [0x00,0x00,0x5F,0x00,0x00],
    '"': [0x00,0x07,0x00,0x07,0x00], "#": [0x14,0x7F,0x14,0x7F,0x14],
    "$": [0x24,0x2A,0x7F,0x2A,0x12], "%": [0x23,0x13,0x08,0x64,0x62],
    "&": [0x36,0x49,0x55,0x22,0x50], "'": [0x00,0x05,0x03,0x00,0x00],
    "(": [0x00,0x1C,0x22,0x41,0x00], ")": [0x00,0x41,0x22,0x1C,0x00],
    "*": [0x08,0x2A,0x1C,0x2A,0x08], "+": [0x08,0x08,0x3E,0x08,0x08],
    ",": [0x00,0x50,0x30,0x00,0x00], "-": [0x08,0x08,0x08,0x08,0x08],
    ".": [0x00,0x60,0x60,0x00,0x00], "/": [0x20,0x10,0x08,0x04,0x02],
    "0": [0x3E,0x51,0x49,0x45,0x3E], "1": [0x00,0x42,0x7F,0x40,0x00],
    "2": [0x42,0x61,0x51,0x49,0x46], "3": [0x21,0x41,0x45,0x4B,0x31],
    "4": [0x18,0x14,0x12,0x7F,0x10], "5": [0x27,0x45,0x45,0x45,0x39],
    "6": [0x3C,0x4A,0x49,0x49,0x30], "7": [0x01,0x71,0x09,0x05,0x03],
    "8": [0x36,0x49,0x49,0x49,0x36], "9": [0x06,0x49,0x49,0x29,0x1E],
    ":": [0x00,0x36,0x36,0x00,0x00], ";": [0x00,0x56,0x36,0x00,0x00],
    "<": [0x08,0x14,0x22,0x41,0x00], "=": [0x14,0x14,0x14,0x14,0x14],
    ">": [0x00,0x41,0x22,0x14,0x08], "?": [0x02,0x01,0x51,0x09,0x06],
    "@": [0x32,0x49,0x79,0x41,0x3E], "A": [0x7E,0x11,0x11,0x11,0x7E],
    "B": [0x7F,0x49,0x49,0x49,0x36], "C": [0x3E,0x41,0x41,0x41,0x22],
    "D": [0x7F,0x41,0x41,0x22,0x1C], "E": [0x7F,0x49,0x49,0x49,0x41],
    "F": [0x7F,0x09,0x09,0x09,0x01], "G": [0x3E,0x41,0x49,0x49,0x7A],
    "H": [0x7F,0x08,0x08,0x08,0x7F], "I": [0x00,0x41,0x7F,0x41,0x00],
    "J": [0x20,0x40,0x41,0x3F,0x01], "K": [0x7F,0x08,0x14,0x22,0x41],
    "L": [0x7F,0x40,0x40,0x40,0x40], "M": [0x7F,0x02,0x0C,0x02,0x7F],
    "N": [0x7F,0x04,0x08,0x10,0x7F], "O": [0x3E,0x41,0x41,0x41,0x3E],
    "P": [0x7F,0x09,0x09,0x09,0x06], "Q": [0x3E,0x41,0x51,0x21,0x5E],
    "R": [0x7F,0x09,0x19,0x29,0x46], "S": [0x46,0x49,0x49,0x49,0x31],
    "T": [0x01,0x01,0x7F,0x01,0x01], "U": [0x3F,0x40,0x40,0x40,0x3F],
    "V": [0x1F,0x20,0x40,0x20,0x1F], "W": [0x3F,0x40,0x38,0x40,0x3F],
    "X": [0x63,0x14,0x08,0x14,0x63], "Y": [0x07,0x08,0x70,0x08,0x07],
    "Z": [0x61,0x51,0x49,0x45,0x43], "[": [0x00,0x7F,0x41,0x41,0x00],
    "\\": [0x02,0x04,0x08,0x10,0x20], "]": [0x00,0x41,0x41,0x7F,0x00],
    "^": [0x04,0x02,0x01,0x02,0x04], "_": [0x40,0x40,0x40,0x40,0x40],
    "`": [0x00,0x01,0x02,0x04,0x00], "a": [0x20,0x54,0x54,0x54,0x78],
    "b": [0x7F,0x48,0x44,0x44,0x38], "c": [0x38,0x44,0x44,0x44,0x20],
    "d": [0x38,0x44,0x44,0x48,0x7F], "e": [0x38,0x54,0x54,0x54,0x18],
    "f": [0x08,0x7E,0x09,0x01,0x02], "g": [0x0C,0x52,0x52,0x52,0x3E],
    "h": [0x7F,0x08,0x04,0x04,0x78], "i": [0x00,0x44,0x7D,0x40,0x00],
    "j": [0x20,0x40,0x44,0x3D,0x00], "k": [0x7F,0x10,0x28,0x44,0x00],
    "l": [0x00,0x41,0x7F,0x40,0x00], "m": [0x7C,0x04,0x18,0x04,0x78],
    "n": [0x7C,0x08,0x04,0x04,0x78], "o": [0x38,0x44,0x44,0x44,0x38],
    "p": [0x7C,0x14,0x14,0x14,0x08], "q": [0x08,0x14,0x14,0x18,0x7C],
    "r": [0x7C,0x08,0x04,0x04,0x08], "s": [0x48,0x54,0x54,0x54,0x20],
    "t": [0x04,0x3F,0x44,0x40,0x20], "u": [0x3C,0x40,0x40,0x20,0x7C],
    "v": [0x1C,0x20,0x40,0x20,0x1C], "w": [0x3C,0x40,0x30,0x40,0x3C],
    "x": [0x44,0x28,0x10,0x28,0x44], "y": [0x0C,0x50,0x50,0x50,0x3C],
    "z": [0x44,0x64,0x54,0x4C,0x44], "{": [0x00,0x08,0x36,0x41,0x00],
    "|": [0x00,0x00,0x7F,0x00,0x00], "}": [0x00,0x41,0x36,0x08,0x00],
}


def text(x, y, s, c, s_=1):
    """Draw string, scale s_ (1 body, 2-3 headings). Returns end x."""
    for ch in s:
        if ch not in FONT:
            raise KeyError("font missing %r" % ch)
        cols = FONT[ch]
        for cx in range(5):
            m = cols[cx]
            for ry in range(7):
                if m >> ry & 1:
                    fill(x + cx * s_, y + ry * s_, s_, s_, c)
        x += 6 * s_
    return x


def tw(s, s_=1):
    return 6 * s_ * len(s) - s_


def center(x, w, s, s_, c, y):
    text(x + (w - tw(s, s_)) // 2, y, s, c, s_)


# ---------------- data ----------------
REGCOL = {"EUROPE": CYAN, "ASIA": AMBER, "AMERICAS": GREEN, "AFRICA": AMBER,
          "MIDEAST": RED, "OCEANIA": CYAN, "SPACE": CYAN, "CLIMATE": GREEN}

STORIES = [
    ("00:35", "RUSSIAN STRIKES KYIV, 24 DEAD", "EUROPE",
     "REUTERS", "MALL HIT IN OBOLON, OPERA HOUSE DAMAGED", "24"),
    ("03:40", "RUSSIA DOWNED 918 DRONES OVERNIGHT", "EUROPE",
     "REUTERS", "KYIV TARGETS OIL REFINERIES AND PLANTS", "918"),
    ("05:10", "KIM JONG UN HEADS HOME BY TRAIN", "ASIA",
     "AP", "BOARDING AT TIANJIN AFTER STATE VISIT", ""),
    ("07:40", "MIGRANT BOAT: 224 FEARED DEAD", "AFRICA",
     "BBC", "U.N. MIGRATION AGENCY DATA", "224"),
    ("09:15", "NOVEMBER FIRST MONTH ABOVE +2C", "CLIMATE",
     "WMO", "1.5C PARIS CEILING OVERRUN SUSTAINED", "+2.0C"),
    ("10:05", "KIM KEON HEE JAILED 5 YEARS", "ASIA",
     "REUTERS", "SEOUL CENTRAL DISTRICT COURT VERDICT", "5YR"),
    ("11:30", "HOUTHI DEBRIS LANDS IN RIYADH", "MIDEAST",
     "AP", "NO CASUALTIES REPORTED IN CAPITAL", ""),
    ("13:00", "NEPAL FLOOD TOLL NOW 3,915", "ASIA",
     "BBC", "MONSOON SEASON RECORD SINCE 1971", "3,915"),
    ("17:45", "SRI LANKA FLOODS: ABOUT 350 DEAD", "ASIA",
     "AP", "WORST MONSOON DISASTER IN 30 YRS", "350"),
    ("20:14", "EUROPA CLIPPER FLIES PAST EARTH", "SPACE",
     "NASA", "SLINGSHOT WEST OF AFRICA, ARRIVAL 2030", "20:14"),
]

# (angle deg, radius, label, label angle) for ring ticks; deg 0 = 3 o'clock
PINS = [
    (12, 121, "1", 60), (77, 121, "2", 90), (116, 121, "3", 128),
    (137, 121, "4", 152), (151, 121, "5", 167), (169, 121, "6", 189),
    (195, 121, "7", 217), (210, 121, "8", 233), (215, 121, "9", 240),
    (232, 121, "10", 258), (267, 121, "11", 288), (304, 121, "12", 322),
]

NOTDAY = [
    ("US SETS FOOD DEFINITION", "2 DECEMBER 2026"),
    ("CHINA TESTED SPACE WEAPON", "OCTOBER 2026"),
    ("MAKRAFT COIN LAUNCH", "13 NOVEMBER 2026"),
]

TALLY = [
    ("UKRAINE DEAD", "24", RED),
    ("TEMP ANOMALY", "+2.0C", AMBER),
    ("BRENT CRUDE", "$95.53", CYAN),
    ("US JOBLESS", "181K", CYAN),
    ("NEPAL FLOOD", "3,915", AMBER),
    ("BOAT FEARED", "224", RED),
    ("SRI LANKA", "350", AMBER),
    ("KIM SENTENCE", "5YR", CYAN),
]

# rough continent polygons in a 64x36 lat/long-like grid (y grows south)
NA = [(8, 5), (22, 4), (26, 8), (22, 10), (15, 8), (13, 10), (10, 8), (8, 5)]
SA = [(24, 12), (27, 11), (28, 15), (26, 21), (24, 17), (23, 14), (24, 12)]
EU = [(33, 9), (38, 6), (42, 8), (38, 10), (35, 9), (33, 9)]
AF = [(31, 14), (36, 13), (38, 17), (36, 21), (33, 22), (31, 17), (31, 14)]
AS = [(40, 9), (50, 6), (52, 10), (49, 11), (56, 13), (45, 12), (40, 9)]
OC = [(50, 23), (56, 22), (58, 26), (53, 27), (50, 23)]
MAP_POLYS = [NA, SA, EU, AF, AS, OC]

# (pin number, map x, map y) in 0..1 map coords; from story list order
MAP_PINS = [
    (1, 0.48, 0.30), (2, 0.51, 0.26), (3, 0.80, 0.30), (4, 0.12, 0.52),
    (5, 0.33, 0.66), (6, 0.82, 0.30), (7, 0.57, 0.42), (8, 0.70, 0.40),
    (9, 0.68, 0.48), (10, 0.20, 0.62),
]


# ---------------- drawing helpers ----------------
def ring(cx, cy, r0, r1, c):
    """Filled annulus (no trig: direct per-pixel test)."""
    r2 = r1 * r1
    for dy in range(-r1, r1 + 1):
        for dx in range(-r1, r1 + 1):
            d = dx * dx + dy * dy
            if r0 * r0 <= d <= r2:
                fill(cx + dx, cy + dy, 1, 1, c)


def polygon(pts, c):
    """Filled polygon via scanline (integer, flat shapes only)."""
    n = len(pts)
    y_lo = max(p[1] for p in pts)
    y_hi = min(p[1] for p in pts)
    for y in range(y_lo, y_hi + 1):
        xs = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if y1 == y2:
                continue
            if y1 > y2:
                x1, y1, x2, y2 = x2, y2, x1, y1
            if y1 <= y < y2:
                xs.append(x1 + (x2 - x1) * (y - y1) // (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            hline(xs[i], y, xs[i + 1] - xs[i] + 1, c)


def dot(x, y, r, c):
    """Filled circle via math (small, few calls: fine)."""
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                fill(x + dx, y + dy, 1, 1, c)


def draw_pin(x, y, n, c):
    dot(x, y, 7, c)
    s = str(n)
    center(x - 5, 10, s, 1, BG, y - 4)
    vline(x, y + 7, 6, c)


def world_map(x0, y0, w, h):
    fill(x0, y0, w, h, DARK)
    for poly in MAP_POLYS:
        polygon([(x0 + int(gx * w / 64), y0 + int(gy * h / 36))
                 for gx, gy in poly], GRID)


def draw_scene_1(x, y, rh):
    """Tiny skyline-under-attack vignette in box (x, y, 110, rh); 21 calls."""
    gy = y + rh - 1                       # ground row
    fill(x, y, 110, rh, DARK)             # night sky
    fill(x + 2, gy - 18, 14, 18, GRID)    # buildings, tall to short
    fill(x + 18, gy - 26, 12, 26, GRID)
    fill(x + 32, gy - 14, 16, 14, GRID)
    fill(x + 50, gy - 30, 14, 30, GRID)
    fill(x + 66, gy - 20, 12, 20, GRID)
    fill(x + 80, gy - 24, 14, 24, GRID)
    fill(x + 96, gy - 12, 12, 12, GRID)
    hline(x, gy, 110, GRID)               # street level
    dot(x + 24, gy - 27, 2, RED)          # rooftop fires
    dot(x + 57, gy - 31, 2, RED)
    dot(x + 86, gy - 25, 2, RED)
    hline(x + 21, gy - 28, 7, RED)        # glow bands around fires
    hline(x + 53, gy - 32, 9, RED)
    dot(x + 104, y + 5, 1, RED)           # incoming flash, upper right
    vline(x + 21, gy - 36, 8, MUT)        # thin smoke columns
    vline(x + 57, gy - 42, 10, MUT)
    vline(x + 59, gy - 40, 3, MUT)
    vline(x + 90, gy - 33, 9, MUT)
    hline(x + 25, gy - 40, 5, MUT)        # drifting wisps
    hline(x + 61, gy - 44, 5, MUT)


def draw_scene_2(x, y, rh):
    """Hit embassy with German flag in box (x, y, 110, rh); 18 calls."""
    gy = y + rh - 1                       # ground row
    fill(x, y, 110, rh, DARK)             # night sky
    fill(x + 8, gy - 20, 12, 20, GRID)    # side wings
    fill(x + 90, gy - 20, 12, 20, GRID)
    fill(x + 20, gy - 30, 70, 30, GRID)   # main block
    hline(x + 18, gy - 31, 74, MUT)       # cornice
    hline(x, gy, 110, GRID)               # forecourt
    fill(x + 49, gy - 12, 12, 12, BG)     # doorway
    fill(x + 26, gy - 24, 4, 5, AMBER)    # lit windows
    fill(x + 36, gy - 24, 4, 5, AMBER)
    fill(x + 64, gy - 24, 4, 5, AMBER)
    fill(x + 76, gy - 24, 4, 5, AMBER)
    vline(x + 25, gy - 44, 14, FG)        # flag pole on roof
    fill(x + 26, gy - 44, 14, 2, BG)      # German flag: black
    fill(x + 26, gy - 42, 14, 2, RED)     # red
    fill(x + 26, gy - 40, 14, 2, AMBER)   # gold
    dot(x + 84, gy - 26, 2, RED)          # strike damage, right wing
    hline(x + 81, gy - 27, 7, RED)        # glow band
    vline(x + 84, gy - 34, 5, MUT)        # smoke


def draw_scene_3(x, y, rh):
    """Kremlin vs NATO shields facing off in box (x, y, 110, rh); 21 calls."""
    gy = y + rh - 1                       # ground row
    fill(x, y, 110, rh, DARK)             # backdrop
    hline(x, gy, 110, GRID)               # ground line
    sx = x + 16                           # left shield, tapering to a point
    sy = gy - 27
    fill(sx, sy, 22, 14, RED)
    fill(sx + 2, sy + 14, 18, 4, RED)
    fill(sx + 4, sy + 18, 14, 3, RED)
    hline(sx + 7, sy + 21, 8, RED)
    hline(sx + 9, sy + 22, 4, RED)
    hline(sx + 10, sy + 23, 2, RED)
    vline(sx + 10, sy + 3, 8, BG)         # dark cross emblem
    hline(sx + 7, sy + 6, 8, BG)
    sx = x + 72                           # right shield
    fill(sx, sy, 22, 14, CYAN)
    fill(sx + 2, sy + 14, 18, 4, CYAN)
    fill(sx + 4, sy + 18, 14, 3, CYAN)
    hline(sx + 7, sy + 21, 8, CYAN)
    hline(sx + 9, sy + 22, 4, CYAN)
    hline(sx + 10, sy + 23, 2, CYAN)
    vline(sx + 10, sy + 3, 8, BG)
    hline(sx + 7, sy + 6, 8, BG)
    vline(x + 55, gy - 32, 4, AMBER)      # tension bolt between them
    hline(x + 52, gy - 28, 7, AMBER)
    vline(x + 55, gy - 27, 4, AMBER)


def draw_scene_4(x, y, rh):
    """Drone swarm with thin trail lines, one downed under a red X; 25 calls."""
    fill(x, y, 110, rh, DARK)             # night sky
    fill(x + 12, y + 8, 7, 2, MUT)        # drone A: stacked-fill delta
    fill(x + 14, y + 6, 3, 2, MUT)
    fill(x + 15, y + 4, 1, 2, MUT)
    hline(x + 4, y + 9, 7, GRID)          # thin trail behind A
    fill(x + 40, y + 16, 7, 2, MUT)       # drone B
    fill(x + 42, y + 14, 3, 2, MUT)
    fill(x + 43, y + 12, 1, 2, MUT)
    hline(x + 30, y + 17, 9, GRID)        # trail behind B
    fill(x + 26, y + 28, 7, 2, MUT)       # drone C
    fill(x + 28, y + 26, 3, 2, MUT)
    fill(x + 29, y + 24, 1, 2, MUT)
    hline(x + 16, y + 29, 9, GRID)        # trail behind C
    fill(x + 66, y + 20, 7, 2, MUT)       # drone D: hit, tumbling
    fill(x + 68, y + 18, 3, 2, MUT)
    fill(x + 69, y + 16, 1, 2, MUT)
    dot(x + 63, y + 25, 1, RED)           # burst where it was hit
    dot(x + 66, y + 16, 0, RED)           # red X over the downed drone
    dot(x + 72, y + 22, 0, RED)
    dot(x + 69, y + 19, 0, RED)
    dot(x + 72, y + 16, 0, RED)
    dot(x + 66, y + 22, 0, RED)
    dot(x + 80, y + 28, 1, MUT)           # debris falling away
    dot(x + 84, y + 34, 1, MUT)
    dot(x + 100, y + 6, 1, FG)            # star


def draw_scene_5(x, y, rh):
    """Armored train silhouette on a rail line, smoke puffs; 21 calls."""
    gy = y + rh - 1
    fill(x, y, 110, rh, DARK)             # night backdrop
    hline(x, gy, 110, GRID)               # track bed
    hline(x, gy - 3, 110, MUT)            # rail line
    fill(x + 10, gy - 13, 34, 9, GRID)    # engine hull, front left
    fill(x + 16, gy - 20, 16, 7, GRID)    # gun turret
    hline(x + 31, gy - 17, 14, GRID)      # barrel over the bow
    fill(x + 8, gy - 16, 3, 3, GRID)      # sloped nose plate
    fill(x + 46, gy - 11, 22, 6, GRID)    # armored wagon one
    fill(x + 70, gy - 11, 22, 6, GRID)    # armored wagon two
    dot(x + 52, gy - 9, 1, MUT)           # wagon hatches
    dot(x + 78, gy - 9, 1, MUT)
    dot(x + 16, gy - 4, 2, GRID)          # engine wheels
    dot(x + 28, gy - 4, 2, GRID)
    dot(x + 52, gy - 4, 2, GRID)
    dot(x + 76, gy - 4, 2, GRID)
    hline(x + 18, gy - 4, 8, GRID)        # coupling rod
    dot(x + 26, gy - 26, 2, MUT)          # smoke puffs rising
    dot(x + 33, gy - 31, 2, MUT)
    dot(x + 40, gy - 36, 2, MUT)
    dot(x + 4, gy - 24, 1, MUT)           # distant signal light
    dot(x + 98, y + 8, 1, FG)             # star


def draw_scene_6(x, y, rh):
    """Migrant boat on dark sea between two wave lines; 17 calls."""
    gy = y + rh - 1                       # waterline row
    fill(x, y, 110, rh, DARK)             # night sea
    fill(x + 26, gy - 12, 48, 3, MUT)     # hull: wide to narrow bands
    fill(x + 30, gy - 9, 40, 4, MUT)
    fill(x + 36, gy - 5, 28, 2, MUT)
    fill(x + 46, gy - 17, 14, 5, MUT)     # deckhouse
    vline(x + 40, gy - 24, 7, MUT)        # mast
    fill(x + 41, gy - 24, 5, 3, RED)      # distress flag
    dot(x + 34, gy - 13, 1, FG)           # heads on deck
    dot(x + 64, gy - 13, 1, FG)
    dot(x + 70, gy - 13, 1, FG)
    hline(x + 2, gy - 17, 38, CYAN)       # rear wave line, broken by boat
    hline(x + 60, gy - 17, 44, CYAN)
    hline(x + 2, gy - 3, 22, CYAN)        # front wave line, staggered
    hline(x + 28, gy - 2, 24, CYAN)
    hline(x + 56, gy - 3, 24, CYAN)
    hline(x + 84, gy - 2, 22, CYAN)
    dot(x + 94, gy - 22, 1, MUT)          # gull


def draw_scene_7(x, y, rh):
    """Rising temperature curve over a thermometer bar; 18 calls."""
    gy = y + rh - 1
    fill(x, y, 110, rh, DARK)             # backdrop
    fill(x + 12, y + 9, 5, 27, GRID)      # thermometer tube
    fill(x + 12, y + 20, 5, 16, AMBER)    # mercury, reading high
    dot(x + 14, y + 39, 4, AMBER)         # bulb
    hline(x + 26, gy, 78, GRID)           # year axis
    hline(x + 30, gy - 6, 10, GREEN)      # rising anomaly curve
    hline(x + 40, gy - 12, 10, GREEN)
    hline(x + 50, gy - 13, 10, GREEN)
    hline(x + 60, gy - 20, 10, GREEN)
    hline(x + 70, gy - 33, 12, GREEN)
    vline(x + 40, gy - 12, 6, GREEN)      # risers between steps
    vline(x + 50, gy - 13, 2, GREEN)
    vline(x + 60, gy - 20, 7, GREEN)
    vline(x + 70, gy - 33, 13, GREEN)
    hline(x + 26, gy - 31, 24, RED)       # dashed 1.5C ceiling line
    hline(x + 54, gy - 31, 24, RED)
    hline(x + 82, gy - 31, 22, RED)
    dot(x + 83, gy - 34, 1, RED)          # record point above ceiling


def draw_scene_8(x, y, rh):
    """Judge's gavel over sounding block, verdict; 16 calls."""
    gy = y + rh - 1
    fill(x, y, 110, rh, DARK)             # backdrop
    fill(x + 56, y + 9, 24, 10, AMBER)    # gavel head, barrel core
    fill(x + 53, y + 11, 30, 6, AMBER)    # wider middle band
    vline(x + 62, y + 9, 10, BG)          # dark barrel rings
    vline(x + 74, y + 9, 10, BG)
    fill(x + 50, y + 19, 6, 6, AMBER)     # handle: stepped diagonal
    fill(x + 44, y + 24, 6, 6, AMBER)
    fill(x + 38, y + 29, 6, 6, AMBER)
    fill(x + 32, y + 34, 6, 6, AMBER)
    fill(x + 29, y + 38, 5, 5, MUT)       # grip butt
    fill(x + 66, gy - 3, 24, 3, GRID)     # sounding block
    hline(x + 62, gy, 32, GRID)           # block base
    dot(x + 70, y + 30, 1, AMBER)         # impact sparks on strike path
    dot(x + 79, y + 36, 1, AMBER)
    vline(x + 86, y + 4, 6, MUT)          # swing motion lines
    hline(x + 90, y + 7, 5, MUT)


def draw_scene_9(x, y, rh):
    """Missile arc striking a city block, falling debris; 20 calls."""
    gy = y + rh - 1
    fill(x, y, 110, rh, DARK)             # night sky
    hline(x, gy, 110, GRID)               # ground line
    fill(x + 76, gy - 12, 16, 12, GRID)   # city block under attack
    fill(x + 90, gy - 20, 8, 8, GRID)     # tower on the block
    dot(x + 4, y + 4, 1, RED)             # launch flash, upper left
    dot(x + 8, y + 6, 1, MUT)             # dashed arc path, steepening
    dot(x + 17, y + 7, 1, MUT)
    dot(x + 26, y + 10, 1, MUT)
    dot(x + 35, y + 14, 1, MUT)
    dot(x + 44, y + 19, 1, MUT)
    dot(x + 53, y + 25, 1, MUT)
    dot(x + 61, y + 32, 1, MUT)
    dot(x + 70, y + 40, 2, RED)           # projectile head on the path
    dot(x + 75, y + 43, 1, AMBER)         # leading spark
    dot(x + 78, y + 44, 2, RED)           # impact burst at the block base
    dot(x + 81, y + 43, 1, AMBER)
    dot(x + 82, y + 40, 1, AMBER)
    vline(x + 79, y + 34, 6, MUT)         # smoke rising off the burst
    dot(x + 96, y + 10, 1, MUT)           # debris fragments falling in
    dot(x + 99, y + 19, 1, MUT)


def draw_scene_10(x, y, rh):
    """Mountain slopes above flood water lines; 20 calls."""
    fill(x, y, 110, rh, DARK)             # stormy backdrop
    fill(x + 16, y + 12, 12, 10, MUT)     # left peak, stepped bands
    fill(x + 8, y + 22, 28, 12, MUT)
    fill(x + 62, y + 4, 14, 10, MUT)      # right peak, taller
    fill(x + 52, y + 14, 34, 10, MUT)
    fill(x + 42, y + 24, 54, 10, MUT)
    fill(x + 64, y + 4, 10, 2, FG)        # snow caps
    fill(x + 18, y + 12, 8, 2, FG)
    vline(x + 6, y + 6, 9, MUT)           # rain in the sky gaps
    vline(x + 34, y + 8, 7, MUT)
    vline(x + 96, y + 4, 9, MUT)
    hline(x, y + 34, 110, CYAN)           # flood waterline at the base
    hline(x + 2, y + 38, 26, CYAN)        # wave lines, staggered
    hline(x + 34, y + 38, 26, CYAN)
    hline(x + 66, y + 38, 26, CYAN)
    hline(x + 14, y + 43, 30, CYAN)
    hline(x + 52, y + 43, 30, CYAN)
    dot(x + 88, y + 40, 1, AMBER)         # debris floating in the water
    dot(x + 24, y + 40, 1, FG)
    dot(x + 46, y + 44, 1, MUT)


def draw_scene_11(x, y, rh):
    """Spiral of concentric short arcs, warming to a red core; 20 calls."""
    cx = x + 55
    cy = y + 24
    fill(x, y, 110, rh, DARK)             # backdrop
    hline(cx - 11, cy - 22, 23, CYAN)     # r22 arc, top of the spiral
    dot(cx - 12, cy - 21, 1, CYAN)
    dot(cx + 12, cy - 21, 1, CYAN)
    vline(cx - 12, cy - 19, 3, CYAN)
    vline(cx + 12, cy - 19, 3, CYAN)
    vline(cx + 16, cy - 8, 17, MUT)       # r16 arc, right side
    dot(cx + 15, cy - 9, 1, MUT)
    dot(cx + 15, cy + 9, 1, MUT)
    hline(cx + 12, cy - 9, 3, MUT)
    hline(cx + 12, cy + 9, 3, MUT)
    hline(cx - 5, cy + 10, 11, AMBER)     # r10 arc, bottom
    dot(cx - 6, cy + 9, 1, AMBER)
    dot(cx + 6, cy + 9, 1, AMBER)
    vline(cx - 6, cy + 6, 3, AMBER)
    vline(cx + 6, cy + 6, 3, AMBER)
    vline(cx - 4, cy - 2, 5, RED)         # r4 arc, left side
    dot(cx - 5, cy - 3, 1, RED)
    dot(cx - 5, cy + 3, 1, RED)
    dot(cx, cy, 1, RED)                   # hot core
    hline(x + 2, y + 40, 30, CYAN)        # ocean waves beneath
    hline(x + 36, y + 40, 30, CYAN)
    hline(x + 70, y + 40, 30, CYAN)
    hline(x + 14, y + 44, 30, CYAN)
    hline(x + 52, y + 44, 30, CYAN)


def draw_scene_12(x, y, rh):
    """Palm island between rear and front wave lines, storm rain; 22 calls."""
    fill(x, y, 110, rh, DARK)             # storm backdrop
    hline(x + 2, y + 18, 26, CYAN)        # rear wave line, broken by island
    hline(x + 78, y + 18, 30, CYAN)
    fill(x + 44, y + 14, 20, 6, MUT)      # island, stepped wide bands
    fill(x + 36, y + 20, 36, 8, MUT)
    fill(x + 28, y + 28, 52, 10, MUT)
    vline(x + 56, y + 6, 8, MUT)          # palm trunk on the peak
    hline(x + 50, y + 5, 6, GREEN)        # fronds
    hline(x + 58, y + 5, 6, GREEN)
    dot(x + 56, y + 2, 1, GREEN)
    fill(x + 66, y + 30, 10, 8, GRID)     # hut on the right slope
    hline(x + 64, y + 29, 14, RED)        # red roof
    hline(x, y + 38, 110, CYAN)           # waterline at the island base
    hline(x + 2, y + 42, 26, CYAN)        # front wave lines, staggered
    hline(x + 34, y + 42, 26, CYAN)
    hline(x + 66, y + 42, 26, CYAN)
    hline(x + 14, y + 46, 30, CYAN)
    hline(x + 56, y + 46, 30, CYAN)
    dot(x + 10, y + 41, 1, AMBER)         # debris floating in the water
    dot(x + 98, y + 44, 1, MUT)
    vline(x + 12, y + 2, 6, MUT)          # rain streaks in the sky gaps
    vline(x + 94, y + 4, 6, MUT)


def draw_scene_13(x, y, rh):
    """Oil barrel over a rising price tick line; 18 calls."""
    gy = y + rh - 1
    fill(x, y, 110, rh, DARK)             # backdrop
    hline(x, gy, 110, GRID)               # ground line
    hline(x + 2, y + 36, 12, CYAN)        # rising price line, left leg
    vline(x + 14, y + 32, 4, CYAN)
    hline(x + 14, y + 32, 12, CYAN)
    vline(x + 26, y + 28, 4, CYAN)
    hline(x + 26, y + 28, 12, CYAN)       # runs behind the barrel
    hline(x + 76, y + 18, 14, CYAN)       # emerges higher on the right
    vline(x + 90, y + 14, 4, CYAN)
    hline(x + 90, y + 14, 12, CYAN)
    dot(x + 104, y + 12, 1, RED)          # $95.53 peak marker
    fill(x + 38, y + 8, 36, 38, AMBER)    # barrel body on the ground
    fill(x + 34, y + 8, 44, 3, MUT)       # top rim
    hline(x + 38, y + 20, 36, GRID)       # rolled ribs
    hline(x + 38, y + 30, 36, GRID)
    dot(x + 46, y + 13, 1, GRID)          # bung plugs
    dot(x + 66, y + 13, 1, GRID)
    fill(x + 34, y + 43, 44, 3, MUT)      # bottom rim


def draw_scene_14(x, y, rh):
    """Spacecraft arcing past a planet circle, slingshot flyby; 20 calls."""
    fill(x, y, 110, rh, DARK)             # deep space backdrop
    dot(x + 72, y + 22, 16, MUT)          # planet, glow ring then core
    dot(x + 72, y + 22, 14, CYAN)
    hline(x + 62, y + 18, 22, FG)         # cloud bands across the disc
    hline(x + 64, y + 26, 18, MUT)
    dot(x + 6, y + 42, 1, MUT)            # dotted approach arc
    dot(x + 16, y + 36, 1, MUT)
    dot(x + 26, y + 29, 1, MUT)
    dot(x + 34, y + 22, 1, MUT)
    dot(x + 40, y + 16, 1, MUT)
    fill(x + 37, y + 15, 8, 4, FG)        # spacecraft bus at closest approach
    hline(x + 29, y + 16, 7, CYAN)        # solar panel wings
    hline(x + 46, y + 16, 7, CYAN)
    dot(x + 46, y + 18, 1, AMBER)         # thruster burn on the way out
    dot(x + 48, y + 11, 1, MUT)           # dotted exit arc, over the pole
    dot(x + 56, y + 7, 1, MUT)
    dot(x + 64, y + 4, 1, MUT)
    dot(x + 96, y + 6, 1, FG)             # stars
    dot(x + 10, y + 8, 1, FG)
    dot(x + 90, y + 40, 1, FG)


# ---------------- render ----------------
def main():
    fill(0, 0, W, H, BG)
    for gy in range(32, H, 32):
        hline(0, gy, W, GRID)
    for gx in range(32, W, 32):
        vline(gx, 0, H, GRID)

    # --- 1. header ---
    text(20, 12, "GLOBAL WIRE", FG, 3)          # 36px tall, ends x=212
    text(216, 24, "LIVE WORLD BOARD", RED, 1)
    text(20, 50, "THURSDAY 3 DECEMBER 2026 - 26 EVENTS, 6 REGIONS, ALL SOURCED", MUT, 1)
    # right side of header: quick stats
    text(688, 12, "EVENTS 26", CYAN, 1)
    text(780, 12, "REGIONS 6", CYAN, 1)
    text(872, 12, "UTC 3 DEC 2026", CYAN, 1)
    text(688, 24, "FIRST REPORTED", MUT, 1)
    text(780, 24, "ACTIVE ZONES", MUT, 1)
    text(872, 24, "FILING DATE", MUT, 1)
    hline(20, 64, 984, GRID)

    # --- 2. story cards: single full-width column, big type ---
    y0, rh = 70, 66
    SCENES = [draw_scene_1, draw_scene_4, draw_scene_5, draw_scene_6,
              draw_scene_7, draw_scene_8, draw_scene_9, draw_scene_10,
              draw_scene_12, draw_scene_14]
    for i, (tm, head, reg, src, det, stat) in enumerate(STORIES):
        x0, cw = 20, 640
        yy = y0 + i * rh
        fill(x0, yy, cw, rh, PANEL)
        col = REGCOL[reg]
        fill(x0, yy, 6, rh, col)
        fill(x0 + 10, yy + 4, 52, 30, BG)
        text(x0 + 16, yy + 8, "%02d" % (i + 1), col, 3)
        hx = x0 + 72
        hw = 352  # text area before scene box at x0+430
        adv = 18  # glyph advance at scale 3
        n_max = hw // adv
        words = head.split(" ")
        lines, cur = [], ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if len(trial) <= n_max or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        lines = lines[:2]
        for li, ln in enumerate(lines):
            text(hx, yy + 4 + li * 21, ln, FG, 3)
        ty = yy + 4 + len(lines) * 21 + 2
        text(hx, ty, det, MUT, 1)
        fill(hx + 226, ty, 12, 7, col)
        text(hx + 244, ty, reg, col, 1)
        text(hx + 310, ty, tm, FG, 1)
        text(hx + 380, ty, src, CYAN, 1)
        SCENES[i](x0 + 430, yy, rh)
        if stat:
            text(x0 + 548, yy + 4, stat, col, 2)
            text(x0 + 548, yy + 22, "KEY FIGURE", MUT, 1)

    # --- 3. top-right: 24h clock dial ring ---
    fill(668, 70, 336, 360, PANEL)
    text(680, 76, "24-HOUR UTC DIAL", FG, 2)
    text(680, 92, "STORY TICK AT FIRST-REPORT TIME", MUT, 1)
    cx, cy = 836, 250
    ring(cx, cy, 100, 118, GRID)                 # dial track
    for h_ in range(24):                         # hour ticks
        a = 90 - h_ * 15
        rad = math.radians(a)
        for r_ in (104, 110, 116):
            x = cx + int(round(math.cos(rad) * r_))
            y = cy - int(round(math.sin(rad) * r_))
            fill(x, y, 2, 2, FG)
    text(cx - 9, cy - 6, "0", FG, 2)             # midnight at top
    text(cx + 104, cy - 4, "6", FG, 1)
    text(cx - 4, cy + 104, "12", FG, 1)
    text(cx - 112, cy - 4, "18", FG, 1)
    for i, (tm, head, reg, src, det, stat) in enumerate(STORIES):
        hh, mm = int(tm[:2]), int(tm[3:5])
        a = 90 - (hh + mm / 60) * 15
        rad = math.radians(a)
        col = REGCOL[reg]
        for r_ in range(86, 100):                # colored tick block
            x = cx + int(round(math.cos(rad) * r_))
            y = cy - int(round(math.sin(rad) * r_))
            fill(x, y, 2, 2, col)
        x = cx + int(round(math.cos(rad) * 124))
        y = cy - int(round(math.sin(rad) * 124))
        fill(x - 6, y - 4, 12, 8, BG)            # number chip
        center(x - 6, 12, "%02d" % (i + 1), 1, col, y - 3)

    # --- 5. world map strip ---
    fill(668, 436, 336, 158, PANEL)
    text(680, 442, "WORLD MAP - NUMBERED PINS", FG, 2)
    world_map(680, 462, 312, 124)
    for n, mx, my in MAP_PINS:
        draw_pin(680 + int(mx * 312), 462 + int(my * 124), n, REGCOL[STORIES[n - 1][2]])

    # --- 6. DATE CHECK band ---
    fill(668, 600, 336, 128, PANEL)
    text(680, 606, "DATE CHECK", GREEN, 2)
    text(680, 622, "EVERY EVENT ABOVE: 3 DEC 2026 UTC", MUT, 1)
    yy = 640
    for head, date in NOTDAY:
        text(680, yy, date, FG, 1)
        wdt = tw(head, 1)
        if 680 + wdt > 988:                      # wrap long line
            cut = 50
            while tw(head[:cut + 1], 1) + 680 > 988:
                cut -= 1
            text(680, yy + 9, head[:cut], MUT, 1)
            text(680, yy + 18, head[cut:], MUT, 1)
            hline(680, yy + 12, 308, RED)
        else:
            text(680, yy + 9, head, MUT, 1)
            hline(680, yy + 12, wdt, RED)
        yy += 30

    # --- 4. bottom: RUNNING TALLY band ---
    fill(20, 738, 984, 250, PANEL)
    text(32, 744, "RUNNING TALLY", FG, 2)
    text(200, 746, "8 KEY FIGURES OF THE DAY", CYAN, 1)
    text(32, 760, "FIGURES AS REPORTED 3 DEC 2026 (UTC)", MUT, 1)
    bw = (984 - 16) // 8
    for i, (lab, val, col) in enumerate(TALLY):
        bx = 28 + i * bw
        fill(bx, 778, bw - 12, 74, DARK)
        fill(bx, 778, bw - 12, 3, col)
        text(bx + 10, 792, lab, MUT, 1)
        text(bx + 10, 806, val, col, 2)
        text(bx + 10, 826, "AS OF 23:59 UTC", MUT, 1)

    # --- 8. ALSO ON THURSDAY: 18 more items, 3 columns in the empty band ---
    ALSO = [
        ("00:12 KYIV MALL STRIKE KILLS 4", "REUTERS"),
        ("00:48 OPERA HOUSE SHUT AFTER DRONE", "RTE"),
        ("01:05 ZAPORIZHZHIA TOLL RISES TO 5", "REUTERS"),
        ("01:40 BORDERS: 33 DEAD IN 3 DAYS", "BBC"),
        ("03:10 MERZ VOWS WINTER SUPPORT", "DPA"),
        ("04:25 UK AMBASSADOR RESIDENCE HIT", "BBC"),
        ("06:20 INDIA PARLIAMENT EXPANSION", "NPR"),
        ("07:55 ZAKHAROVA: DIPLOMATS LEAVE", "TASS"),
        ("10:40 EU WARY OF US-OWNED PLATFORMS", "WSJ"),
        ("12:10 NATO SPLIT ON HYBRID ATTACKS", "WSJ"),
        ("13:35 DRONES HIT TWO REFINERIES", "REUTERS"),
        ("14:50 66 DRONES DOWNED NEAR MOSCOW", "TASS"),
        ("16:05 ROSTOV TRAINS DISRUPTED", "REUTERS"),
        ("19:00 POPE CONDEMNS WEST BANK", "AP"),
        ("20:05 CLAIMS FOR JOBLESS FALL", "AP"),
        ("23:41 PORT STRIKE WAVE DAY 9", "AFP"),
    ]
    text(32, 862, "ALSO ON THURSDAY - MORE FROM THE WIRE", FG, 2)
    col_w = 500
    for i, (line, src) in enumerate(ALSO):
        col_i = i // 8
        row_i = i % 8
        ax = 32 + col_i * col_w
        ay = 880 + row_i * 15
        text(ax, ay, line, FG, 2)
        text(ax + tw(line, 2) + 8, ay + 4, src, CYAN, 1)

    # --- 7. footer ---
    hline(20, 1000, 984, GRID)
    text(20, 1008, "SCENES RENDERED, NOT PHOTOGRAPHED - ALL EVENTS FIRST REPORTED 3 DECEMBER 2026 (UTC)", MUT, 1)
    right_x = 1004 - tw("GLOBAL WIRE BOARD 1024X1024", 1)
    text(right_x, 1008, "GLOBAL WIRE BOARD 1024X1024", MUT, 1)

    # --- PNG encode ---
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        return (len(data).to_bytes(4, "big") + tag + data +
                (zlib.crc32(tag + data) & 0xFFFFFFFF).to_bytes(4, "big"))

    ihdr = W.to_bytes(4, "big") + H.to_bytes(4, "big") + bytes([8, 2, 0, 0, 0])
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", comp) +
           chunk(b"IEND", b""))
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "./out")
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "entry.png"), "wb") as f:
        f.write(png)
    print("wrote %s/entry.png (%d bytes)" % (outdir, len(png)))


if __name__ == "__main__":
    main()
