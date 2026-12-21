"""NO WAY. — The Cold War Vampire Operation (Philippines, early 1950s). About 48.6s, vertical.
CLAUDE.md structure (series tags paused): hook on frame 0, a new visual every 2-3s, looping ending, safe-zone
captions, NO WAY. film grade (dark textured paper, cream type, muted orange). Non-graphic: the "staged attack" is
a mark on a trail, never a body. Hedged: the operation's details come mainly from Lansdale's own 1972 memoir.
Everything is a reconstruction: the map is stylized, the people are generic silhouettes, the creature is abstract.

    python3 aswang.py out.mp4          render
    python3 aswang.py prefix f1 f2 ... preview frames
    python3 aswang.py thumb out.png    vertical thumbnail
"""
import os
import sys

import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import kit as K  # noqa: E402
from kit import W, H, T, fade, cam, lerp, smoothstep, ease_out, AMBER, RED, CREAM, PAPER, INKC  # noqa: E402

NARR = {"n1": 0.1, "n2": 7.35, "n3": 14.7, "n4": 19.55, "n5": 24.85, "n6": 33.45, "n7": 38.2, "n8": 40.5,
        "n9": 46.85}
DURATION = 48.6
TEXT = {"n1": "DURING THE COLD WAR, AN AMERICAN INTELLIGENCE OFFICER REPORTEDLY TURNED A VAMPIRE LEGEND INTO "
              "PSYCHOLOGICAL WARFARE.",
        "n2": "IN THE EARLY 1950S, EDWARD LANSDALE WAS ADVISING THE PHILIPPINE GOVERNMENT DURING ITS FIGHT WITH "
              "COMMUNIST INSURGENTS.",
        "n3": "HE BECAME INTERESTED IN A CREATURE FROM FILIPINO FOLKLORE CALLED THE ASWANG.",
        "n4": "DEPENDING ON THE STORY, IT WAS BELIEVED TO HAVE SUPERNATURAL POWERS, AND TO PREY ON HUMANS.",
        "n5": "IN HIS OWN MEMOIR, LANSDALE DESCRIBES SPREADING RUMORS OF AN ASWANG, THEN STAGING AN ATTACK TO MATCH. "
              "A REBEL UNIT REPORTEDLY ABANDONED THE AREA.",
        "n6": "IT BECAME PART OF HIS REPUTATION AS A PSYCHOLOGICAL WARFARE SPECIALIST.",
        "n7": "THERE WERE NO ACTUAL VAMPIRES.",
        "n8": "BUT THE OPERATION SHOWED HOW POWERFUL FEAR, FOLKLORE AND MISINFORMATION COULD BECOME DURING A CONFLICT.",
        "n9": "NO WAY."}
SPOKEN = {"1950S,": "nineteen fifties", "ASWANG.": "ahswahng", "ASWANG,": "ahswahng"}
KEYWORDS = {"COLD", "WAR,", "VAMPIRE", "LEGEND", "PSYCHOLOGICAL", "WARFARE.", "1950S,", "LANSDALE", "PHILIPPINE",
            "COMMUNIST", "FOLKLORE", "ASWANG.", "ASWANG,", "SUPERNATURAL", "PREY", "MEMOIR,", "RUMORS", "STAGING",
            "ATTACK", "ABANDONED", "REPUTATION", "SPECIALIST.", "NO", "VAMPIRES.", "FEAR,", "MISINFORMATION", "WAY."}
K.setup(HERE, NARR, TEXT, SPOKEN, KEYWORDS)
wt = K.word_t
ORANGE = (200, 112, 58)
NIGHT0, NIGHT1 = (14, 18, 26), (40, 50, 62)
SIL = (10, 10, 12)
MOON = (232, 222, 190)


# ---------------------------------------------------------------- drawing helpers
def night(d, y0=200, y1=1240, moon=(760, 720), mr=120):
    for y in range(y0, y1, 8):
        k = (y - y0) / (y1 - y0)
        d.rectangle([0, y, W, y + 8], fill=tuple(int(lerp(a, b, k)) for a, b in zip(NIGHT0, NIGHT1)) + (255,))
    mx, my = moon
    for r, a in ((mr * 2.2, 20), (mr * 1.6, 35)):
        d.ellipse([mx - r, my - r, mx + r, my + r], fill=MOON + (a,))
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=MOON + (255,))


def palm(d, x, by, s=1.0, sway=0.0):
    pts = [(x + 26 * s * np.sin(u * 1.4) + sway * u * 16, by - u * 360 * s) for u in np.linspace(0, 1, 10)]
    d.line(pts, fill=SIL + (255,), width=int(18 * s), joint="curve")
    tx, ty = pts[-1]
    for k in range(7):
        g = np.deg2rad(-165 + k * 25 + sway * 6)
        ex, ey = tx + 150 * s * np.cos(g), ty + 150 * s * np.sin(g) + 50 * s
        d.line([(tx, ty), ((tx + ex) / 2, ty + 10 * s * np.sin(g) - 34 * s), (ex, ey)], fill=SIL + (255,),
               width=int(16 * s), joint="curve")


def hut(d, x, by, s=1.0, lit=0.0):
    """A stilt house in silhouette, with a faint lit window."""
    w, h = 170 * s, 110 * s
    for sx in (-0.4, 0.0, 0.4):
        d.rectangle([x + sx * w - 5 * s, by - 60 * s, x + sx * w + 5 * s, by], fill=SIL + (255,))
    d.rectangle([x - w / 2, by - 60 * s - h, x + w / 2, by - 60 * s], fill=SIL + (255,))
    d.polygon([(x - w / 2 - 30 * s, by - 60 * s - h), (x, by - 60 * s - h - 110 * s), (x + w / 2 + 30 * s, by - 60 * s - h)],
              fill=SIL + (255,))
    if lit > 0:
        d.rectangle([x - 22 * s, by - 60 * s - h * 0.7, x + 22 * s, by - 60 * s - h * 0.35], fill=(230, 160, 80, int(200 * lit)))


def village(d, t, ground=1080):
    night(d)
    d.rectangle([0, ground, W, 1240], fill=SIL + (255,))
    palm(d, 110, ground + 10, 1.0, np.sin(t * 0.9))
    hut(d, 330, ground, 1.0, 0.6 + 0.4 * np.sin(t * 3.1) ** 2)
    hut(d, 640, ground + 10, 0.8, 0.5)
    palm(d, 900, ground + 10, 0.85, np.sin(t * 0.8 + 1))
    hut(d, 1000, ground + 5, 0.7, 0.0)


def creature(d, cx, cy, s=1.0, k=1.0, a=255):
    """An abstract folklore figure: a tall shadow with wing-like shapes and two ember eyes. Non-graphic."""
    a = int(a)
    span = 420 * s * k
    for side in (-1, 1):
        pts = [(cx, cy - 120 * s), (cx + side * span, cy - 260 * s), (cx + side * span * 0.85, cy - 60 * s),
               (cx + side * span * 0.6, cy - 120 * s), (cx + side * span * 0.45, cy + 10 * s),
               (cx + side * span * 0.25, cy - 40 * s), (cx, cy + 40 * s)]
        d.polygon(pts, fill=(18, 14, 16, a))
    d.ellipse([cx - 70 * s, cy - 250 * s, cx + 70 * s, cy - 110 * s], fill=(18, 14, 16, a))
    d.polygon([(cx - 90 * s, cy - 120 * s), (cx + 90 * s, cy - 120 * s), (cx + 60 * s, cy + 260 * s), (cx - 60 * s, cy + 260 * s)],
              fill=(18, 14, 16, a))
    for ex in (-28, 28):
        d.ellipse([cx + ex * s - 12 * s, cy - 190 * s - 7 * s, cx + ex * s + 12 * s, cy - 190 * s + 7 * s], fill=ORANGE + (a,))


LUZON = [(430, 330), (520, 316), (560, 420), (556, 560), (600, 650), (700, 720), (770, 790), (700, 808), (620, 770),
         (540, 730), (470, 650), (440, 540), (418, 430)]
MINDANAO = [(600, 1000), (760, 975), (870, 1020), (890, 1110), (800, 1170), (690, 1160), (620, 1100)]
VISAYAS = [(560, 880, 640, 930), (660, 860, 720, 960), (740, 880, 800, 950), (610, 950, 680, 990)]
PALAWAN = [(250, 980), (270, 990), (420, 820), (400, 806)]
LUZ_C = (500, 560)   # Central Luzon, the insurgents' heartland


def philippines(d, a=255, hi=False):
    a = int(a)
    col = (110, 104, 86, a)
    for poly in (LUZON, MINDANAO, PALAWAN):
        d.polygon(poly, fill=col, outline=CREAM + (a,))
    d.polygon([(450, 790), (500, 780), (510, 850), (460, 860)], fill=col, outline=CREAM + (a,))
    for e in VISAYAS:
        d.ellipse(e, fill=col, outline=CREAM + (a,))
    if hi:
        d.ellipse([LUZ_C[0] - 70, LUZ_C[1] - 90, LUZ_C[0] + 70, LUZ_C[1] + 90], fill=ORANGE + (int(a * 0.55),))


def dossier(d, x0, y0, w, h, a=255):
    a = int(a)
    d.rounded_rectangle([x0, y0 - 46, x0 + 300, y0 + 10], 12, fill=(176, 150, 102, a))
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(190, 162, 110, a))
    d.rectangle([x0 + 30, y0 + 30, x0 + w - 30, y0 + h - 30], fill=PAPER + (a,))


def silhouette_bust(d, cx, cy, s=1.0, a=255):
    """Generic head-and-shoulders silhouette: no likeness."""
    a = int(a)
    d.ellipse([cx - 60 * s, cy - 150 * s, cx + 60 * s, cy - 10 * s], fill=(60, 52, 44, a))
    d.pieslice([cx - 140 * s, cy, cx + 140 * s, cy + 260 * s], 180, 360, fill=(60, 52, 44, a))
    d.rectangle([cx - 150 * s, cy - 160 * s, cx + 150 * s, cy - 150 * s + 4], fill=(0, 0, 0, 0))


def title(d, t, t0=-1.0):
    d.rectangle([0, 220, W, 520], fill=(10, 9, 8, 220))
    T(d, "HE WEAPONIZED", 310, 100, CREAM, fade(t, t0), stroke=6)
    T(d, "A VAMPIRE", 430, 116, ORANGE, fade(t, t0), stroke=6)


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    village(d, t)
    if t > 2.6:  # a shadow crosses the moon
        k = smoothstep(2.6, 4.6, t)
        creature(d, lerp(1180, 380, k), 800, 0.5, 1.0, 255)
    if text:
        title(d, t)
        if t > 4.6:
            k = smoothstep(4.6, 5.0, t)
            d.rectangle([W / 2 - 330 * k, 552, W / 2 + 330 * k, 612], fill=ORANGE + (255,))
            T(d, "COLD WAR PSYCHOLOGICAL WARFARE", 582, 34, (20, 14, 10), 255 * k, f="oswald")
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 1, 0.25, 1.0 + 0.04 * min(t, 7.0) / 7.0, cy=700)


def s_map(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tb = wt("n2", 0.35)
    if t < tb:  # the Philippines, Central Luzon pulsing
        d.rectangle([40, 250, W - 40, 1210], fill=(26, 34, 44, 255))
        philippines(d, hi=True)
        for i in range(3):
            r = ((t - 7.35) * 200 + i * 110) % 330
            d.ellipse([LUZ_C[0] - r, LUZ_C[1] - r, LUZ_C[0] + r, LUZ_C[1] + r], outline=ORANGE + (int(220 * (1 - r / 330)),), width=5)
        T(d, "THE PHILIPPINES", 300, 64, CREAM, fade(t, 7.4), stroke=4)
        T(d, "CENTRAL LUZON", 560, 40, CREAM, fade(t, 7.8), x=780, f="oswald", stroke=3)
        T(d, "INSURGENT HEARTLAND", 610, 28, ORANGE, fade(t, 8.1), x=780, f="oswald")
        K.label(d, "STYLIZED MAP", y=170)
    else:  # the dossier
        k = ease_out(smoothstep(tb, tb + 0.5, t))
        y0 = lerp(1300, 300, k)
        dossier(d, 90, y0, 900, 860)
        T(d, "FILE: E. G. LANSDALE", y0 + 90, 54, INKC)
        silhouette_bust(d, 260, y0 + 300, 0.9)
        rows = (("ROLE", "U.S. AIR FORCE OFFICER"), ("", "WORKING WITH THE CIA"), ("POSTING", "PHILIPPINES, 1950–53"),
                ("ADVISING", "THE GOVERNMENT'S"), ("", "ANTI-INSURGENT CAMPAIGN"))
        for i, (key, val) in enumerate(rows):
            a = 255 * fade(t, tb + 0.4 + i * 0.35)
            yy = y0 + 200 + i * 84
            d.text((440, yy), key, font=K.font("oswald", 26), fill=(130, 110, 90, int(a)), anchor="lm")
            d.text((440, yy + 26), val, font=K.font("oswald", 34), fill=INKC + (int(a),), anchor="lm")
        K.timeline(d, 170, 910, y0 + 690, (1946, 1954), [(1950, "MISSION\nBEGINS", None), (1954, "REBELLION\nFADES", ORANGE)],
                   smoothstep(wt("n2", 0.6), wt("n2", 0.95), t))
        K.label(d, "RECONSTRUCTION · NO LIKENESS", y=170)
    return cam(img, t, 2, 0.25)


def s_folk(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    if t < 19.55:  # the creature rises over the village
        village(d, t)
        k = ease_out(smoothstep(14.8, 16.6, t))
        creature(d, W / 2, lerp(1300, 760, k), 1.0, smoothstep(15.6, 17.4, t) * 0.9 + 0.1)
        d.rectangle([0, 240, W, 400], fill=(10, 9, 8, 200))
        T(d, "THE ASWANG", 300, 104, ORANGE, fade(t, wt("n3", 0.75)), stroke=6)
        T(d, "FROM FILIPINO FOLKLORE", 370, 40, CREAM, fade(t, wt("n3", 0.5)), f="oswald")
        K.label(d, "ABSTRACT ILLUSTRATION", y=170)
    else:  # what the stories say: three folklore cards
        d.rectangle([0, 200, W, 1240], fill=(20, 18, 18, 255))
        creature(d, W / 2, 900, 0.75, 1.0, 120)
        d.rounded_rectangle([140, 250, W - 140, 340], 10, outline=ORANGE + (255,), width=4)
        T(d, "FOLKLORE · DEPENDING ON THE STORY", 296, 38, ORANGE, f="oswald")
        cards = ("SHAPESHIFTS", "SUPERNATURAL POWERS", "PREYS ON HUMANS")
        for i, c in enumerate(cards):
            k = ease_out(smoothstep(19.7 + i * 1.3, 20.1 + i * 1.3, t))
            if k <= 0:
                continue
            y = 440 + i * 170
            x = lerp(-500, W / 2, k)
            d.rectangle([x - 380, y - 60, x + 380, y + 60], fill=(34, 28, 26, 235), outline=CREAM + (200,), width=3)
            T(d, c, y, 60, CREAM, x=x)
        K.label(d, "ABSTRACT ILLUSTRATION", y=170)
    return cam(img, t, 3, 0.25)


VILLS = [(300, 520), (520, 470), (720, 560), (420, 700), (640, 760), (860, 690), (300, 900), (560, 960), (800, 940)]


def s_op(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([40, 230, W - 40, 1210], fill=(24, 30, 26, 255))
    for i in range(40):  # jungle canopy blobs
        x, y = (i * 211) % (W - 160) + 80, 260 + (i * 137) % 920
        d.ellipse([x - 70, y - 50, x + 70, y + 50], fill=(32, 42, 34, 255))
    t_rum, t_att, t_flee = 24.9, wt("n5", 0.42), wt("n5", 0.7)
    for i, (x, y) in enumerate(VILLS):  # rumor spreading village to village
        kk = smoothstep(t_rum + i * 0.35, t_rum + i * 0.35 + 0.4, t)
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=CREAM + (255,))
        if kk > 0:
            r = 20 + 60 * ((t * 1.4 + i * 0.3) % 1)
            d.ellipse([x - r, y - r, x + r, y + r], outline=ORANGE + (int(200 * kk * (1 - (r - 20) / 60)),), width=4)
    trail = [(140, 1100), (300, 1020), (480, 1060), (640, 990), (820, 1040), (960, 980)]
    d.line(trail, fill=(150, 130, 100, 200), width=6, joint="curve")
    if t > t_att:  # the staged "attack": a mark on the trail, nothing more
        k = ease_out(smoothstep(t_att, t_att + 0.3, t))
        cx, cy = 560, 1025
        d.line([(cx - 40 * k, cy - 40 * k), (cx + 40 * k, cy + 40 * k)], fill=RED + (255,), width=12)
        d.line([(cx - 40 * k, cy + 40 * k), (cx + 40 * k, cy - 40 * k)], fill=RED + (255,), width=12)
        T(d, "A STAGED \u201cATTACK\u201d", 1140, 40, CREAM, fade(t, t_att), x=560, f="oswald", stroke=3)
    kf = smoothstep(t_flee, t_flee + 2.0, t)  # the rebel unit leaves
    for j in range(14):
        bx, by = 600 + (j % 5) * 34, 820 + (j // 5) * 34
        x, y = lerp(bx, bx + 700, kf ** 1.5), lerp(by, by - 520, kf ** 1.5)
        d.rectangle([x - 9, y - 9, x + 9, y + 9], fill=(150, 160, 120, int(255 * (1 - kf * 0.4))))
    if kf > 0.2:
        T(d, "UNIT ABANDONS AREA", 400, 48, CREAM, fade(t, t_flee + 0.4), x=600, stroke=4)
    d.rectangle([40, 230, W - 40, 330], fill=(10, 9, 8, 220))
    T(d, "RUMOR: AN ASWANG IS NEAR" if t < t_att else "REPORTEDLY", 280, 48, ORANGE if t < t_att else CREAM, stroke=3)
    T(d, "PER LANSDALE'S OWN MEMOIR (1972) · STYLIZED MAP", 1180 if t < t_att else 1195, 24, CREAM, 0 if t > t_att else 200, f="oswald")
    K.label(d, "PER LANSDALE'S MEMOIR, 1972 · STYLIZED", y=170)
    return cam(img, t, 4, 0.25)


def s_rep(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([60, 230, W - 60, 1220], fill=PAPER + (255,))
    T(d, "THE COLD WAR GAZETTE", 290, 54, INKC)
    d.line([(100, 330), (W - 100, 330)], fill=INKC + (255,), width=4)
    d.line([(100, 340), (W - 100, 340)], fill=INKC + (255,), width=2)
    k = smoothstep(33.5, 34.0, t)
    T(d, "THE PSYWAR", 460, 130, INKC, 255 * k)
    T(d, "SPECIALIST", 600, 130, (150, 60, 30), 255 * smoothstep(33.9, 34.4, t))
    for c in range(3):  # body columns
        for r in range(10):
            ww = 260 - (r * 37 % 70)
            d.rectangle([110 + c * 300, 720 + r * 40, 110 + c * 300 + ww, 734 + r * 40], fill=(120, 108, 90, int(255 * fade(t, 34.6 + c * 0.25))))
    silhouette_bust(d, 860, 1080, 0.55, 255 * fade(t, 35.4))
    K.stamp(d, "REPUTATION", 360, 1120, 64, RED, smoothstep(wt("n6", 0.55), wt("n6", 0.55) + 0.25, t))
    K.label(d, "ILLUSTRATION · NOT A REAL PAPER", y=170)
    return cam(img, t, 5, 0.25, 1.0 + 0.05 * smoothstep(33.45, 38.2, t))


def s_split(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    xs = W // 2
    d.rectangle([0, 200, xs, 1240], fill=(22, 20, 22, 255))
    d.rectangle([xs, 200, W, 1240], fill=(40, 34, 28, 255))
    d.rectangle([xs - 3, 200, xs + 3, 1240], fill=CREAM + (255,))
    T(d, "FOLKLORE", 300, 64, ORANGE, x=xs / 2, stroke=3)
    T(d, "THE RECORD", 300, 64, CREAM, x=xs + xs / 2, stroke=3)
    creature(d, xs / 2, 760, 0.5, 1.0, 255)
    k = smoothstep(wt("n7", 0.55), wt("n7", 0.8), t)
    if k > 0:
        d.line([(80, 520), (80 + (xs - 160) * k, 520 + 500 * k)], fill=RED + (255,), width=12)
        T(d, "VAMPIRES: 0", 1120, 56, CREAM, 255 * k, x=xs / 2, stroke=3)
    for i, row in enumerate(("RUMORS", "A STAGED SCENE", "A UNIT THAT LEFT")):
        T(d, row, 560 + i * 130, 48, CREAM, fade(t, 38.4 + i * 0.4), x=xs + xs / 2, f="oswald")
    K.label(d, "PER LANSDALE'S MEMOIR · ILLUSTRATION", y=170)
    return cam(img, t, 6, 0.2)


def s_loop(t):
    t_back = 46.3
    if t < t_back:  # fear, folklore, misinformation
        img = K.base()
        d = ImageDraw.Draw(img, "RGBA")
        village(d, t)
        d.rectangle([0, 200, W, 1240], fill=(8, 8, 10, 110))
        for i, (w_, t0) in enumerate((("FEAR", wt("n8", 0.42)), ("FOLKLORE", wt("n8", 0.5)), ("MISINFORMATION", wt("n8", 0.6)))):
            T(d, w_, 420 + i * 170, 110 if i < 2 else 92, ORANGE if i == 2 else CREAM, fade(t, t0, 0.25), stroke=6)
        K.label(d, "ILLUSTRATION", y=170)
        return cam(img, t, 7, 0.25)
    img = K.to_img(s_hook(t - t_back + 2.0, text=False)).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    if t < NARR["n9"]:
        d.rectangle([0, 220, W, 520], fill=(10, 9, 8, int(220 * fade(t, t_back))))
        T(d, "HE WEAPONIZED", 310, 100, CREAM, fade(t, t_back), stroke=6)
        T(d, "A VAMPIRE", 430, 116, ORANGE, fade(t, t_back + 0.2), stroke=6)
    K.wordmark(d, t, NARR["n9"])
    return K.from_img(img)


SCENES = [(0.0, 7.35, s_hook), (7.35, 14.7, s_map), (14.7, 24.85, s_folk), (24.85, 33.45, s_op),
          (33.45, 38.2, s_rep), (38.2, 40.5, s_split), (40.5, DURATION + 0.01, s_loop)]


def thumbnail(out):
    from common import grade, to_img
    K._init()
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    night(d, 200, 1920, (760, 900), 200)
    creature(d, W / 2, 1150, 1.25, 1.0)
    d.rectangle([0, 1520, W, 1920], fill=SIL + (255,))
    hut(d, 240, 1540, 1.3, 0.8)
    palm(d, 900, 1540, 1.2)
    d.rectangle([0, 200, W, 700], fill=(10, 9, 8, 225))
    T(d, "THE CIA USED", 340, 140, CREAM, stroke=8)
    T(d, "VAMPIRES?", 540, 190, ORANGE, stroke=8)
    d.rectangle([150, 1380, W - 150, 1470], fill=(10, 9, 8, 220))
    T(d, "PHILIPPINES · 1950s", 1425, 56, CREAM, stroke=3)
    K.label(d, "ILLUSTRATION", y=150)
    g = grade(K.from_img(img), 0, 0.0, keep_color=0.6, grain=0.05, flicker=0.0, dust=True)
    to_img(g).convert("RGB").save(out)


if __name__ == "__main__":
    if sys.argv[1] == "thumb":
        thumbnail(sys.argv[2])
    else:
        K.main(SCENES, DURATION, s_hook)
