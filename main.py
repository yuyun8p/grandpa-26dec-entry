#!/usr/bin/env python3
"""Grandpa napping straight through his own birthday surprise.

A stdlib-only flat illustration on a 1024x1024 canvas, saved as
PNG to /output/entry.png (fallback ./entry.png).
"""
import math, os, struct, zlib

W = H = 1024
canvas = bytearray(W * H * 3)

def hline(x, y, w, c):
    a, b = max(0, x), min(W, x + w)
    if 0 <= y < H and b > a:
        i = (y * W + a) * 3
        canvas[i:i + (b - a) * 3] = bytes(c) * (b - a)

def rect(x, y, w, h, c):
    for yy in range(max(0, y), min(H, y + h)):
        hline(x, yy, w, c)

def ellipse(cx, cy, rx, ry, c):
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) <= 1:
            d = int(rx * math.sqrt(1 - t * t))
            hline(int(cx - d), yy, 2 * d + 1, c)

def polygon(pts, c):
    for yy in range(int(min(p[1] for p in pts)), int(max(p[1] for p in pts)) + 1):
        xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            hline(int(a), yy, int(b - a) + 1, c)

def thick(x1, y1, x2, y2, w, c):
    n = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
    for i in range(n + 1):
        ellipse(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n, w / 2, w / 2, c)

def arc(cx, cy, r, a0, a1, w, c):
    prev = None
    for i in range(41):
        a = a0 + (a1 - a0) * i / 40
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev:
            thick(prev[0], prev[1], p[0], p[1], w, c)
        prev = p

INK = (48, 36, 34); WALL = (250, 232, 200); WALL2 = (240, 212, 172)
FLOOR = (156, 108, 70); FLOOR2 = (134, 90, 56)
CHAIR = (122, 62, 84); CHAIR2 = (100, 48, 68); CHAIR3 = (146, 82, 104)
SKIN = (244, 196, 158); SKIN2 = (196, 138, 96); SKIN3 = (150, 100, 66)
GREY = (226, 226, 230); WHITE = (255, 252, 246)
RED = (214, 62, 70); TEAL = (44, 140, 148); GOLD = (244, 192, 76)
PINK = (244, 150, 178); BLUE = (96, 150, 220); GREEN = (96, 178, 104)
PURPLE = (150, 110, 200)

# cosy room
for y in range(760):
    t = y / 760
    rect(0, y, W, 1, tuple(int(WALL[i] + (WALL2[i] - WALL[i]) * t) for i in range(3)))
rect(0, 760, W, 264, FLOOR)
for i in range(6):
    rect(0, 768 + i * 44, W, 5, FLOOR2)
ellipse(512, 928, 470, 92, (168, 76, 88))
ellipse(512, 928, 418, 74, (188, 96, 106))

# bunting strung across the top
prev = None
for x in range(0, 1025, 16):
    y = 40 + 66 * math.sin(math.pi * x / 1024) ** 1.4
    if prev:
        thick(prev[0], prev[1], x, y, 5, INK)
    prev = (x, y)
cols = [RED, GOLD, TEAL, PINK, BLUE, GREEN, PURPLE]
for i, x in enumerate(range(56, 1000, 88)):
    y = 40 + 66 * math.sin(math.pi * x / 1024) ** 1.4
    polygon([(x - 34, y), (x + 34, y + 4), (x, y + 78)], cols[i % 7])
# confetti frozen mid-air
import random
random.seed(7)
for _ in range(70):
    x, y = random.randint(20, 1000), random.randint(120, 620)
    if 330 < x < 700 and 300 < y < 700:
        continue
    rect(x, y, random.randint(8, 16), 6, cols[random.randint(0, 6)])

def balloon(x, y, c):
    thick(x, y + 78, x - 14, y + 196, 4, INK)
    ellipse(x, y, 62, 78, c)
    ellipse(x - 20, y - 28, 16, 26, WHITE)
    polygon([(x - 12, y + 74), (x + 12, y + 74), (x, y + 94)], c)

balloon(96, 252, RED); balloon(196, 196, GOLD); balloon(928, 252, TEAL)
balloon(828, 196, PINK); balloon(624, 158, BLUE)

def party_hat(x, y, c, tilt=0):
    polygon([(x - 42, y), (x + 42, y), (x + tilt, y - 104)], c)
    ellipse(x + tilt, y - 108, 17, 17, WHITE)
    thick(x - 30, y - 30, x + 30, y - 38, 10, WHITE)

def person(x, y, skin, shirt, hat, hair, flip=1, shush=True):
    """Family member frozen mid-surprise: arms up, or finger to lips."""
    polygon([(x - 78, y + 300), (x + 78, y + 300), (x + 56, y + 92), (x - 56, y + 92)], shirt)
    if shush:
        thick(x - 52, y + 130, x - 104 * flip, y + 196, 34, shirt)   # arm down
        ellipse(x - 108 * flip, y + 202, 20, 20, skin)
        thick(x + 52 * flip, y + 130, x + 30 * flip, y + 62, 34, shirt)
        ellipse(x + 26 * flip, y + 56, 19, 19, skin)
        thick(x + 18 * flip, y + 52, x + 8 * flip, y + 6, 13, skin)  # finger to lips
    else:
        thick(x - 52, y + 130, x - 118, y + 30, 34, shirt)           # arms thrown up
        thick(x + 52, y + 130, x + 118, y + 30, 34, shirt)
        ellipse(x - 122, y + 22, 21, 21, skin)
        ellipse(x + 122, y + 22, 21, 21, skin)
    ellipse(x, y, 66, 72, INK)
    ellipse(x, y, 60, 66, skin)
    arc(x, y - 18, 56, 1.08 * math.pi, 1.92 * math.pi, 30, hair)     # hair cap
    for dx in (-24, 24):                                             # wide eyes
        ellipse(x + dx, y + 4, 15, 18, WHITE)
        ellipse(x + dx, y + 8, 7, 9, INK)
    ellipse(x, y + 40, 13, 16, (150, 60, 60))                        # O mouth
    party_hat(x, y - 58, hat, tilt=10 * flip)

# family flanking the chair, caught between shouting and whispering
person(150, 470, SKIN2, TEAL, GOLD, (60, 40, 30), flip=1, shush=True)
person(874, 470, SKIN, RED, TEAL, (90, 56, 34), flip=-1, shush=True)
person(268, 640, SKIN3, GOLD, PINK, (40, 30, 26), flip=1, shush=False)
person(756, 640, SKIN, PURPLE, RED, (70, 44, 30), flip=-1, shush=False)

# ---- grandpa's favourite armchair, centre stage ----
rect(336, 380, 352, 430, CHAIR2)
ellipse(512, 396, 176, 66, CHAIR)
rect(362, 420, 300, 330, CHAIR)
ellipse(512, 560, 138, 150, CHAIR3)
rect(306, 600, 96, 250, CHAIR2); ellipse(354, 606, 54, 42, CHAIR)
rect(622, 600, 96, 250, CHAIR2); ellipse(670, 606, 54, 42, CHAIR)
rect(372, 842, 40, 54, (90, 60, 36)); rect(612, 842, 40, 54, (90, 60, 36))
# blanket over his knees
polygon([(392, 716), (632, 716), (656, 880), (368, 880)], TEAL)
for i in range(4):
    rect(376, 748 + i * 34, 272, 10, (36, 116, 124))
for x in (440, 512, 584):
    thick(x, 724, x - 8, 872, 8, (36, 116, 124))
# slippers poking out below
ellipse(448, 912, 52, 26, RED); ellipse(576, 912, 52, 26, RED)
ellipse(448, 900, 40, 18, (232, 96, 102)); ellipse(576, 900, 40, 18, (232, 96, 102))

# ---- grandpa himself: fast asleep, head tipped, party hat askew ----
polygon([(428, 560), (596, 560), (632, 740), (392, 740)], (96, 118, 160))  # cardigan
polygon([(478, 560), (546, 560), (512, 700)], WHITE)                        # shirt V
for y in (620, 664, 708):
    ellipse(512, y, 9, 9, INK)
thick(440, 600, 396, 700, 48, (96, 118, 160))      # arms resting on chair arms
thick(584, 600, 628, 700, 48, (96, 118, 160))
ellipse(392, 712, 30, 24, SKIN); ellipse(632, 712, 30, 24, SKIN)
# head, tipped to his left
ellipse(492, 452, 104, 110, INK)
ellipse(492, 446, 96, 102, SKIN)
ellipse(400, 470, 26, 36, SKIN)                    # ear
ellipse(404, 472, 12, 20, (226, 168, 130))
# white side hair, bald on top
arc(492, 452, 92, 0.95 * math.pi, 1.45 * math.pi, 34, GREY)
arc(492, 452, 92, 1.62 * math.pi, 2.02 * math.pi, 30, GREY)
ellipse(492, 362, 56, 30, (250, 210, 176))         # shiny bald dome
# bushy eyebrows, closed contented eyes
thick(424, 438, 472, 428, 15, GREY)
thick(516, 428, 564, 438, 15, GREY)
arc(448, 452, 24, 0.12 * math.pi, 0.88 * math.pi, 8, INK)   # closed eye curves
arc(540, 452, 24, 0.12 * math.pi, 0.88 * math.pi, 8, INK)
# glasses slipped down his nose, askew
arc(448, 466, 34, 0, 2 * math.pi, 7, INK)
arc(544, 458, 34, 0, 2 * math.pi, 7, INK)
thick(482, 460, 510, 454, 7, INK)
thick(414, 458, 398, 448, 7, INK)
# nose, moustache, open snoring mouth
ellipse(496, 492, 22, 28, (238, 178, 138))
ellipse(462, 524, 42, 18, GREY); ellipse(530, 524, 42, 18, GREY)
ellipse(496, 548, 24, 18, (140, 66, 62))
ellipse(496, 554, 15, 9, (196, 110, 110))
# rosy cheek
ellipse(424, 500, 18, 12, (246, 178, 158))
# party hat sliding off the bald dome
party_hat(560, 372, RED, tilt=34)
# sleep bubbles drifting up (no letters, just bubbles)
for x, y, r in [(612, 420, 14), (648, 366, 20), (692, 300, 27), (744, 222, 36)]:
    arc(x, y, r, 0, 2 * math.pi, 6, (150, 190, 220))
    ellipse(x - r // 3, y - r // 3, max(3, r // 4), max(3, r // 4), WHITE)

# birthday cake on a stand, front right, candles lit and waiting
rect(806, 856, 22, 76, GOLD); ellipse(817, 940, 84, 18, GOLD)
ellipse(817, 856, 128, 26, WHITE)
rect(712, 772, 210, 84, PINK)
rect(712, 772, 210, 26, WHITE)
for x in range(728, 920, 32):
    ellipse(x, 800, 13, 13, WHITE)
rect(742, 706, 150, 68, (250, 222, 170))
rect(742, 706, 150, 22, RED)
for i, x in enumerate((772, 817, 862)):
    rect(x - 7, 646, 14, 62, [TEAL, GOLD, BLUE][i])
    ellipse(x, 628, 13, 22, (252, 176, 64))
    ellipse(x, 634, 7, 12, (255, 226, 150))
# gift boxes front left
rect(96, 852, 132, 96, TEAL); rect(152, 852, 20, 96, GOLD); rect(96, 890, 132, 18, GOLD)
ellipse(162, 842, 26, 15, GOLD); ellipse(196, 842, 26, 15, GOLD)
rect(206, 884, 96, 70, RED); rect(246, 884, 18, 70, WHITE)

def save_png(path):
    raw = b"".join(b"\x00" + bytes(canvas[y * W * 3:(y + 1) * W * 3]) for y in range(H))
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    blob = (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(blob)

if __name__ == "__main__":
    try:
        save_png("/output/entry.png")
    except OSError:
        save_png("entry.png")
