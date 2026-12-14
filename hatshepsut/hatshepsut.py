"""NO WAY. — The Woman Who Became a Pharaoh and Was Erased From History (Hatshepsut, c. 1479–1458 BC). 48s, vertical.
CLAUDE.md structure (series tags paused): hook on frame 0, a new visual every 2-3s, looping ending, safe-zone
captions, NO WAY. film grade. Reliefs, statues, cartouches and the temple are generic Egyptian-style
illustrations: no real artefacts are reproduced and the glyph shapes are decorative, not real hieroglyphs.
The culprit is "likely", motives "debated", and the 2007 mummy ID is "disputed". Built on shorts-kit."""
import os
import sys

import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import kit as K  # noqa: E402
from kit import W, H, T, fade, cam, lerp, smoothstep, ease_out, ease_in_out, AMBER, RED, CREAM, PAPER, INKC  # noqa: E402

DURATION = 48.0
NARR = {"n1": 0.1, "n2": 5.05, "n3": 12.1, "n4": 20.4, "n5": 28.3, "n6": 34.35, "n7": 42.35, "n8": 46.2}
TEXT = {"n1": "A WOMAN BECAME PHARAOH OF EGYPT. THEN SOMEONE TRIED TO ERASE HER FROM HISTORY.",
        "n2": "HER NAME WAS HATSHEPSUT. AROUND 1479 BC, SHE TOOK POWER, AND RULED EGYPT FOR ABOUT 20 YEARS.",
        "n3": "HER STATUES OFTEN SHOWED HER AS A KING, WITH A MALE BODY, AND EVEN THE CEREMONIAL FALSE BEARD. SHE BUILT "
              "ONE OF EGYPT'S GRANDEST TEMPLES.",
        "n4": "BUT ABOUT 20 YEARS AFTER HER DEATH, MANY OF HER STATUES WERE SMASHED. HER NAME WAS CHISELED OFF WALLS. AND "
              "SHE WAS LEFT OFF LATER LISTS OF KINGS.",
        "n5": "THE LIKELY CULPRIT? HER OWN STEPSON AND SUCCESSOR, THUTMOSE III. WHY HE DID IT IS STILL DEBATED.",
        "n6": "THEN, IN 2007, EGYPT'S ANTIQUITIES CHIEF ANNOUNCED THAT A SINGLE TOOTH HAD IDENTIFIED HER MUMMY. SOME "
              "EXPERTS STILL AREN'T CONVINCED.",
        "n7": "NOT BAD, FOR A PHARAOH SOMEONE TRIED TO ERASE FROM HISTORY.",
        "n8": "NO WAY."}
SPOKEN = {"1479": "fourteen seventy-nine", "BC,": "b c", "20": "twenty", "III.": "the third", "2007,": "two thousand seven"}
KEYWORDS = {"PHARAOH", "ERASE", "HISTORY.", "HATSHEPSUT.", "1479", "20", "YEARS.", "KING,", "FALSE", "BEARD.",
            "TEMPLES.", "SMASHED.", "CHISELED", "LEFT", "OFF", "CULPRIT?", "STEPSON", "THUTMOSE", "DEBATED.", "2007,",
            "TOOTH", "MUMMY.", "CONVINCED.", "WAY."}
K.setup(HERE, NARR, TEXT, SPOKEN, KEYWORDS)
wt = K.word_t
SAND, SAND2, STONE = (196, 168, 120), (170, 142, 100), (182, 156, 116)
LAPIS, OCHRE, TEAL = (40, 70, 140), (180, 90, 40), (60, 130, 120)


def wall(d):
    d.rectangle([0, 200, W, 1240], fill=STONE + (255,))
    for y in range(240, 1240, 120):
        off = 0 if (y // 120) % 2 else 90
        for x in range(-90 + off, W, 180):
            d.rectangle([x, y, x + 176, y + 116], outline=(160, 134, 96, 255), width=3)


def glyphs(d, x0, y0, n, s=1.0, a=255, seed=1):
    """Decorative glyph-like marks (not real hieroglyphs)."""
    rng = np.random.default_rng(seed)
    for i in range(n):
        x, y = x0, y0 + i * 56 * s
        kind = rng.integers(0, 5)
        c = (60, 44, 30, int(a))
        if kind == 0:
            d.ellipse([x - 16 * s, y - 16 * s, x + 16 * s, y + 16 * s], outline=c, width=int(5 * s))
        elif kind == 1:
            d.line([(x - 18 * s, y), (x + 18 * s, y)], fill=c, width=int(6 * s))
            d.line([(x, y - 18 * s), (x, y + 18 * s)], fill=c, width=int(6 * s))
        elif kind == 2:
            d.polygon([(x - 18 * s, y + 14 * s), (x, y - 18 * s), (x + 18 * s, y + 14 * s)], outline=c, width=int(5 * s))
        elif kind == 3:
            d.arc([x - 18 * s, y - 18 * s, x + 18 * s, y + 18 * s], 180, 360, fill=c, width=int(6 * s))
        else:
            d.rectangle([x - 14 * s, y - 14 * s, x + 14 * s, y + 14 * s], outline=c, width=int(5 * s))


def cartouche(d, x, y, s=1.0, a=255, seed=3):
    d.rounded_rectangle([x - 60 * s, y - 200 * s, x + 60 * s, y + 200 * s], int(60 * s), outline=(60, 44, 30, int(a)), width=int(8 * s))
    d.line([(x - 60 * s, y + 220 * s), (x + 60 * s, y + 220 * s)], fill=(60, 44, 30, int(a)), width=int(8 * s))
    glyphs(d, x, y - 140 * s, 6, s, a, seed)


def pharaoh(d, x, by, s=1.0, beard=1.0, crown=1.0, col=(150, 96, 60)):
    """A generic Egyptian-style profile figure: kilt, broad collar, nemes headdress and false beard."""
    c = col + (255,)
    d.ellipse([x - 34 * s, by - 560 * s, x + 30 * s, by - 480 * s], fill=c)                      # head
    d.polygon([(x - 50 * s, by - 470 * s), (x + 50 * s, by - 470 * s), (x + 40 * s, by - 260 * s), (x - 40 * s, by - 260 * s)], fill=c)
    d.ellipse([x - 60 * s, by - 480 * s, x + 60 * s, by - 420 * s], fill=TEAL + (255,))           # collar
    d.polygon([(x - 50 * s, by - 260 * s), (x + 60 * s, by - 260 * s), (x + 80 * s, by - 160 * s), (x - 40 * s, by - 160 * s)], fill=(240, 232, 210, 255))  # kilt
    d.rectangle([x - 30 * s, by - 160 * s, x - 8 * s, by], fill=c)
    d.rectangle([x + 12 * s, by - 160 * s, x + 34 * s, by], fill=c)
    d.line([(x + 40 * s, by - 440 * s), (x + 120 * s, by - 330 * s)], fill=c, width=int(20 * s))  # arm with crook
    d.arc([x + 100 * s, by - 380 * s, x + 150 * s, by - 330 * s], 180, 360, fill=OCHRE + (255,), width=int(8 * s))
    if crown > 0:  # nemes headdress
        a = int(255 * crown)
        d.polygon([(x - 50 * s, by - 520 * s), (x - 10 * s, by - 590 * s), (x + 34 * s, by - 560 * s), (x + 20 * s, by - 520 * s),
                   (x - 30 * s, by - 420 * s), (x - 60 * s, by - 430 * s)], fill=(220, 180, 60, a))
        for k in range(4):
            yy = by - (560 - k * 30) * s
            d.line([(x - 50 * s, yy), (x + 20 * s, yy - 10 * s)], fill=LAPIS + (a,), width=int(6 * s))
    if beard > 0:  # the ceremonial false beard
        d.rounded_rectangle([x + 12 * s, by - 488 * s, x + 30 * s, by - 430 * s], int(6 * s), fill=LAPIS + (int(255 * beard),))


def chisel_marks(d, x0, y0, x1, y1, k, seed=4):
    rng = np.random.default_rng(seed)
    for i in range(int(160 * k)):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        r = rng.uniform(10, 26)
        d.polygon([(x - r, y), (x - r * 0.3, y - r * 0.8), (x + r, y - r * 0.2), (x + r * 0.4, y + r * 0.7)],
                  fill=(150 + int(rng.integers(0, 30)), 124 + int(rng.integers(0, 20)), 90, 255))


def relief(d, t, erased=0.6):
    wall(d)
    pharaoh(d, 440, 1150, 1.5)
    cartouche(d, 840, 760, 1.0, seed=7)
    glyphs(d, 120, 560, 9, 1.0, seed=2)
    chisel_marks(d, 300, 340, 1000, 1150, erased)


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    relief(d, t, 0.6)
    if text:  # on screen from frame 0
        d.rectangle([0, 220, W, 500], fill=(10, 8, 8, 215))
        T(d, "SHE BECAME PHARAOH", 300, 92, CREAM, stroke=6)
        T(d, "THEN SHE WAS ERASED", 420, 66, AMBER, stroke=4)
        if t > 2.6:  # chisel strikes
            k = smoothstep(2.6, 4.9, t)
            chisel_marks(d, 600, 560, 1000, 1000, k * 0.5, seed=9)
            d.line([(760, 900), (900, 760)], fill=(90, 80, 70, 255), width=14)
            d.rectangle([890, 740, 920, 770], fill=(110, 80, 50, 255))
    K.label(d, "ILLUSTRATION")
    return cam(img, t, 1, 0.3, 1.0 + 0.04 * min(t, 5.05) / 5.05, cy=800)


def s_rise(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tl = 8.2
    if t < tl:  # her name in a cartouche
        d.rectangle([0, 200, W, 1240], fill=SAND + (255,))
        k = smoothstep(5.1, 6.0, t)
        cartouche(d, W / 2, 720, 1.4, 255 * k, seed=3)
        T(d, "HATSHEPSUT", 340, 100, (60, 30, 20), fade(t, 5.4))
        T(d, "(DECORATIVE GLYPHS)", 1110, 30, (90, 70, 50), fade(t, 5.6), f="oswald")
    else:  # ~20 years of rule
        d.rectangle([60, 520, W - 60, 880], fill=(10, 8, 8, 210))
        k = smoothstep(tl, 11.4, t)
        d.line([(160, 700), (920, 700)], fill=(90, 84, 74, 255), width=6)
        d.line([(160, 700), (lerp(160, 920, k), 700)], fill=AMBER + (255,), width=12)
        T(d, "C. 1479 BC", 640, 44, AMBER, x=200, stroke=2)
        T(d, "C. 1458 BC", 640, 44, CREAM, 255 * (k >= 1), x=860, stroke=2)
        K.counter_box(d, f"~{int(20 * k)} YEARS", 400, 100, AMBER)
        T(d, "AS PHARAOH (DATES APPROXIMATE)", 800, 34, CREAM, f="oswald")
    return cam(img, t, 2, 0.3)


def s_king(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tt = wt("n3", 0.66)
    if t < tt:  # shown as a king: regalia appear piece by piece
        d.rectangle([0, 200, W, 1240], fill=SAND2 + (255,))
        cb, cn = wt("n3", 0.3), wt("n3", 0.52)
        pharaoh(d, 480, 1200, 1.4, beard=smoothstep(cn - 0.2, cn + 0.3, t), crown=smoothstep(12.2, 12.8, t))
        T(d, "SHOWN AS A KING", 300, 86, (40, 24, 16), fade(t, 12.2))
        if t > cb:
            d.line([(700, 760), (560, 600)], fill=(40, 24, 16, 255), width=4)
            T(d, "MALE BODY", 790, 44, (40, 24, 16), fade(t, cb), x=820, f="oswald")
        if t > cn:
            d.line([(700, 440), (535, 545)], fill=RED + (255,), width=4)
            T(d, "FALSE BEARD", 420, 50, RED, fade(t, cn), x=840, f="oswald")
        K.label(d, "ILLUSTRATION")
    else:  # a terraced temple rising
        d.rectangle([0, 200, W, 1240], fill=(214, 188, 140, 255))
        d.polygon([(0, 700), (300, 520), (700, 480), (1080, 560), (1080, 760), (0, 760)], fill=(186, 140, 90, 255))  # cliffs
        k = smoothstep(tt, tt + 1.8, t)
        for lv in range(3):
            kk = np.clip(k * 3 - lv, 0, 1)
            if kk <= 0:
                continue
            y0 = 1100 - lv * 150
            x0, x1 = 120 + lv * 110, W - 120 - lv * 110
            d.rectangle([x0, y0 - 130 * kk, x1, y0], fill=(236, 220, 186, 255))
            for x in range(int(x0) + 20, int(x1) - 10, 44):
                d.rectangle([x, min(y0 - 120 * kk, y0 - 8), x + 18, y0 - 8], fill=(200, 180, 140, 255))
        d.polygon([(470, 1100), (610, 1100), (580, 1240), (500, 1240)], fill=(226, 206, 166, 255))  # ramp
        T(d, "ONE OF EGYPT'S", 300, 66, (40, 24, 16), fade(t, tt))
        T(d, "GRANDEST TEMPLES", 390, 76, (40, 24, 16), fade(t, tt + 0.2))
        K.label(d, "ILLUSTRATION")
    return cam(img, t, 3, 0.3)


def s_erase(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    ts, tc, tk = wt("n4", 0.27), wt("n4", 0.55), wt("n4", 0.78)
    if t < ts:  # ~20 years after her death
        d.rectangle([60, 520, W - 60, 880], fill=(10, 8, 8, 210))
        k = smoothstep(20.5, ts - 0.2, t)
        K.counter_box(d, f"+{int(20 * k)} YEARS", 400, 100, AMBER, sub="AFTER HER DEATH (APPROX.)")
        d.line([(160, 760), (920, 760)], fill=(90, 84, 74, 255), width=6)
        d.line([(160, 760), (lerp(160, 920, k), 760)], fill=RED + (255,), width=12)
    elif t < tc:  # statues smashed
        d.rectangle([0, 200, W, 1240], fill=SAND2 + (255,))
        k = smoothstep(ts + 0.3, ts + 1.2, t)
        rng = np.random.default_rng(12)
        for i in range(26):  # fragments flying apart
            ox, oy = rng.uniform(-80, 80), rng.uniform(-300, 200)
            vx, vy = rng.uniform(-500, 500), rng.uniform(-400, 100)
            x, y = W / 2 + ox + vx * k, 820 + oy + vy * k + 900 * k * k
            r = rng.uniform(20, 50)
            d.polygon([(x - r, y), (x, y - r), (x + r * 0.8, y + r * 0.3), (x - r * 0.2, y + r)], fill=(150, 96, 60, 255))
        if k < 0.05:
            pharaoh(d, W / 2, 1150, 1.4)
        K.stamp(d, "SMASHED", W / 2, 360, 110, RED, smoothstep(ts + 0.3, ts + 0.6, t))
        K.label(d, "ILLUSTRATION")
    elif t < tk:  # her name chiseled off
        wall(d)
        cartouche(d, W / 2, 760, 1.5, seed=3)
        k = smoothstep(tc, tc + 1.4, t)
        chisel_marks(d, W / 2 - 90, 460, W / 2 + 90, 1060, k * 1.6, seed=5)
        T(d, "NAME CHISELED OFF", 300, 80, (40, 24, 16), fade(t, tc))
        K.label(d, "ILLUSTRATION")
    else:  # left off the king lists
        d.rectangle([0, 200, W, 1240], fill=SAND + (255,))
        for i in range(5):
            x = 150 + i * 195
            if i == 2:
                d.rounded_rectangle([x - 60, 520, x + 60, 960], 60, outline=RED + (255,), width=4)
                T(d, "?", 740, 90, RED, x=x)
            else:
                cartouche(d, x, 740, 1.05, seed=20 + i)
        T(d, "LEFT OFF THE KING LISTS", 330, 70, (40, 24, 16), fade(t, tk))
        K.label(d, "ILLUSTRATION")
    return cam(img, t, 4, 0.3 + (3 * np.exp(-(t - ts - 0.3) * 4) if ts + 0.3 < t < tc else 0))


def s_who(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tw = wt("n5", 0.75)
    if t < tw:
        d.rectangle([0, 200, W, 1240], fill=(40, 32, 26, 255))
        k = smoothstep(wt("n5", 0.25), wt("n5", 0.35), t)
        pharaoh(d, W / 2, 1180, 1.1, col=(78, 62, 52) if k < 1 else (120, 80, 56))
        T(d, "THE LIKELY CULPRIT?", 300, 80, CREAM, fade(t, 28.4), stroke=4)
        T(d, "THUTMOSE III", 400, 76, AMBER, 255 * k, stroke=4)
        T(d, "HER STEPSON & SUCCESSOR", 470, 40, CREAM, 255 * k, f="oswald")
        K.label(d, "ILLUSTRATION")
    else:  # why? still debated
        T(d, "WHY?", 330, 140, CREAM, stroke=6)
        for i, m in enumerate(("REVENGE?", "SECURING HIS SON'S CLAIM?", "POLITICS?")):
            a = 255 * fade(t, tw + 0.25 * i)
            d.rounded_rectangle([140, 520 + i * 150, W - 220, 630 + i * 150], 18, fill=(30, 24, 20, int(a)), outline=CREAM + (int(a * 0.7),), width=3)
            T(d, m, 575 + i * 150, 46, CREAM, a, x=(140 + W - 220) / 2)
        T(d, "STILL DEBATED", 1050, 60, AMBER, fade(t, tw + 0.8), stroke=3)
    return cam(img, t, 5, 0.3)


def s_tooth(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tt, td = wt("n6", 0.45), wt("n6", 0.78)
    if t < tt:  # 2007: a wooden box with her name
        d.rectangle([0, 200, W, 1240], fill=(30, 26, 24, 255))
        K.counter_box(d, "2007", 360, 110, AMBER)
        k = ease_out(smoothstep(34.5, 35.2, t))
        d.rectangle([300, 640, 780, 1000 - 40 * (1 - k)], fill=(120, 80, 46, 255), outline=(60, 40, 22, 255), width=6)
        d.rectangle([280, 600, 800, 650], fill=(140, 96, 56, 255))
        cartouche(d, W / 2, 820, 0.4, seed=3)
        T(d, "A BOX WITH HER NAME", 1100, 48, CREAM, fade(t, 35.0), f="oswald")
        K.label(d, "ILLUSTRATION")
    elif t < td:  # a single tooth slots into a jaw
        d.rectangle([0, 200, W, 1240], fill=(24, 22, 26, 255))
        d.arc([200, 500, 880, 1100], 200, 340, fill=(210, 200, 180, 255), width=60)  # jaw
        for i in range(7):
            g = np.deg2rad(205 + i * 20)
            x, y = 540 + 340 * np.cos(g), 800 + 300 * np.sin(g)
            if i != 3:
                d.rounded_rectangle([x - 26, y - 46, x + 26, y + 10], 12, fill=(236, 230, 214, 255))
        k = ease_in_out(smoothstep(tt + 0.2, tt + 1.4, t))
        x, y = 510, lerp(1060, 501, k)
        d.rounded_rectangle([x - 26, y - 46, x + 26, y + 10], 12, fill=(250, 240, 200, 255), outline=AMBER + (255,), width=4)
        T(d, "A SINGLE TOOTH", 300, 90, CREAM, fade(t, tt), stroke=5)
        if k >= 1:
            T(d, "\"A MATCH\"", 1120, 56, AMBER, stroke=3)
        K.label(d, "ILLUSTRATION")
    else:  # disputed
        d.rectangle([0, 200, W, 1240], fill=(24, 22, 26, 255))
        K.stamp(d, "DISPUTED", W / 2, 640, 130, RED, smoothstep(td, td + 0.3, t))
        T(d, "SOME EXPERTS AREN'T CONVINCED", 860, 48, CREAM, fade(t, td + 0.2), f="oswald")
        T(d, "NO DNA CONFIRMATION YET", 940, 40, AMBER, fade(t, td + 0.5), f="oswald")
    return cam(img, t, 6, 0.3)


def s_loop(t):
    img = K.to_img(s_hook(t - 42.35 + 2.0, text=False)).convert("RGB")  # back to the chiseled relief: the loop
    d = ImageDraw.Draw(img, "RGBA")
    if t < 46.2:
        d.rectangle([0, 220, W, 500], fill=(10, 8, 8, int(215 * fade(t, 42.5))))
        T(d, "SHE BECAME PHARAOH", 300, 92, CREAM, fade(t, 42.5), stroke=6)
        T(d, "THEN SHE WAS ERASED", 420, 66, AMBER, fade(t, 42.7), stroke=4)
    K.wordmark(d, t, 46.2)
    return K.from_img(img)


SCENES = [(0.0, 5.05, s_hook), (5.05, 12.1, s_rise), (12.1, 20.4, s_king), (20.4, 28.3, s_erase),
          (28.3, 34.35, s_who), (34.35, 42.35, s_tooth), (42.35, DURATION + 0.01, s_loop)]

if __name__ == "__main__":
    K.main(SCENES, DURATION, s_hook)
