"""NO WAY. — The Great Michigan Pizza Funeral (Ossineke, 1973). About 49.1s, vertical.
CLAUDE.md structure (series tags paused): hook on frame 0, a new visual every 2-3s, looping ending, safe-zone
captions, NO WAY. film grade (dark vintage texture, mustard pizzas, cream type, burnt orange). Dry, deadpan tone.
Flat illustrations only: generic 1970s boxes, a stylized Michigan map, an overhead burial without detail.

    python3 pizza.py out.mp4          render
    python3 pizza.py prefix f1 f2 ... preview frames
    python3 pizza.py thumb out.png    vertical thumbnail
"""
import os
import sys

import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import kit as K  # noqa: E402
from kit import W, H, T, fade, cam, lerp, smoothstep, ease_out, AMBER, RED, CREAM, PAPER, INKC  # noqa: E402

NARR = {"n1": 0.1, "n2": 3.75, "n3": 5.45, "n4": 8.8, "n5": 14.3, "n6": 21.85, "n7": 26.4, "n8": 30.5, "n9": 34.75,
        "n10": 38.2, "n11": 43.1, "n12": 47.25}
DURATION = 49.1
TEXT = {"n1": "IN 1973, MICHIGAN HELD A FUNERAL.",
        "n2": "NOT FOR A PERSON.",
        "n3": "FOR NEARLY 30,000 FROZEN PIZZAS.",
        "n4": "MARIO FABBRINI OWNED A SUCCESSFUL FROZEN PIZZA BUSINESS IN OSSINEKE, MICHIGAN.",
        "n5": "BUT WHEN MUSHROOMS SUPPLIED TO HIS COMPANY WERE FEARED TO CARRY THE BACTERIA BEHIND BOTULISM, HE "
              "RECALLED THOUSANDS OF PIZZAS.",
        "n6": "INSTEAD OF QUIETLY THROWING THEM AWAY, HE HELD AN ACTUAL PUBLIC BURIAL.",
        "n7": "PEOPLE GATHERED TO WATCH, AND EVEN MICHIGAN'S GOVERNOR ATTENDED.",
        "n8": "A LATER COURT CASE RECORDED THE EXACT NUMBER OF PIZZAS BURIED.",
        "n9": "29,188.",
        "n10": "AND TESTS NEVER SHOWED THAT FABBRINI'S OWN PIZZAS CONTAINED BOTULISM.",
        "n11": "AN ENTIRE FROZEN PIZZA INVENTORY, GIVEN A FUNERAL.",
        "n12": "NO WAY."}
SPOKEN = {"1973,": "nineteen seventy-three", "30,000": "thirty thousand", "FABBRINI": "Fabreeni",
          "OSSINEKE,": "Ossineeky", "29,188.": "twenty-nine thousand one hundred and eighty-eight",
          "FABBRINI'S": "Fabreeni's"}
KEYWORDS = {"1973,", "FUNERAL.", "PERSON.", "30,000", "FROZEN", "PIZZAS.", "FABBRINI", "OSSINEKE,", "MUSHROOMS",
            "BOTULISM,", "RECALLED", "PUBLIC", "BURIAL.", "GOVERNOR", "COURT", "EXACT", "29,188.", "NEVER", "BOTULISM.",
            "INVENTORY,", "WAY."}
K.setup(HERE, NARR, TEXT, SPOKEN, KEYWORDS)
wt = K.word_t
MUSTARD, ORANGE = (214, 168, 58), (196, 92, 40)
GRASS, DIRT = (66, 70, 46), (92, 70, 50)
SIL = (20, 16, 14)
SKY0, SKY1 = (60, 62, 66), (120, 118, 112)


# ---------------------------------------------------------------- drawing helpers
def pizza(d, cx, cy, r, a=255, slices=True):
    """A flat cheese-and-mushroom pizza: mustard cheese, a crust ring, brown mushroom slices."""
    a = int(a)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(176, 112, 52, a))
    d.ellipse([cx - r * 0.86, cy - r * 0.86, cx + r * 0.86, cy + r * 0.86], fill=MUSTARD + (a,))
    rng = np.random.default_rng(int(cx * 7 + cy))
    for _ in range(7):
        g, rr = rng.uniform(0, 2 * np.pi), rng.uniform(0.15, 0.62) * r
        x, y, s = cx + rr * np.cos(g), cy + rr * np.sin(g), r * 0.12
        d.pieslice([x - s, y - s, x + s, y + s], 180, 360, fill=(120, 90, 66, a))
        d.rectangle([x - s * 0.35, y, x + s * 0.35, y + s * 0.8], fill=(120, 90, 66, a))
    if slices:
        for k in range(4):
            g = np.pi * k / 4
            d.line([(cx - r * 0.86 * np.cos(g), cy - r * 0.86 * np.sin(g)), (cx + r * 0.86 * np.cos(g), cy + r * 0.86 * np.sin(g))],
                   fill=(176, 112, 52, int(a * 0.5)), width=3)


def box(d, x, y, w, h, a=255, label=True):
    """A generic 1970s frozen-pizza box: cream with an orange-and-mustard stripe."""
    a = int(a)
    d.rectangle([x, y, x + w, y + h], fill=(230, 214, 180, a), outline=(120, 90, 60, a), width=3)
    d.rectangle([x, y + h * 0.18, x + w, y + h * 0.34], fill=ORANGE + (a,))
    d.rectangle([x, y + h * 0.34, x + w, y + h * 0.42], fill=MUSTARD + (a,))
    if label and w > 120:
        T(d, "FROZEN PIZZA", y + h * 0.7, int(w * 0.11), (90, 60, 40), a, x=x + w / 2, f="oswald")


def headstone(d, cx, by, s=1.0, a=255, lines=None):
    a = int(a)
    w, h = 260 * s, 360 * s
    d.rectangle([cx - w / 2, by - h + w / 2, cx + w / 2, by], fill=(128, 126, 120, a))
    d.pieslice([cx - w / 2, by - h, cx + w / 2, by - h + w], 180, 360, fill=(128, 126, 120, a))
    d.rectangle([cx - w / 2 - 20 * s, by - 10 * s, cx + w / 2 + 20 * s, by + 20 * s], fill=(100, 98, 92, a))
    y = by - h + w / 2 - 20 * s
    for txt, size in lines or []:
        y += size * 0.65 * s
        T(d, txt, y, int(size * s), (50, 48, 44), a, x=cx)
        y += size * 0.75 * s


def wreath(d, cx, cy, r, a=255):
    """A funeral wreath made of tiny pizzas."""
    for i in range(14):
        g = 2 * np.pi * i / 14
        pizza(d, cx + r * np.cos(g), cy + r * np.sin(g), r * 0.26, a, slices=False)


def field(d, t, grey=0.0):
    for y in range(200, 900, 10):
        k = (y - 200) / 700
        d.rectangle([0, y, W, y + 10], fill=tuple(int(lerp(a, b, k)) for a, b in zip(SKY0, SKY1)) + (255,))
    for i in range(6):  # bare trees on the horizon
        x = 80 + i * 190
        d.line([(x, 900), (x, 760 - (i % 3) * 30)], fill=SIL + (255,), width=8)
        for j in range(3):
            d.line([(x, 820 - j * 30), (x + (-1) ** j * 50, 780 - j * 40)], fill=SIL + (255,), width=4)
    d.rectangle([0, 900, W, 1240], fill=GRASS + (255,))
    for i in range(30):  # patchy March snow
        x, y = (i * 173) % W, 930 + (i * 97) % 280
        d.ellipse([x - 60, y - 12, x + 60, y + 12], fill=(220, 218, 210, 120))


def hook_text(d, a=255):
    a = a / 255
    d.rectangle([0, 220, W, 520], fill=(16, 12, 10, int(215 * a)))
    T(d, "MICHIGAN HELD", 310, 100, CREAM, 255 * a, stroke=6)
    T(d, "A FUNERAL", 430, 116, MUSTARD, 255 * a, stroke=6)


def mitten(d, a=255):
    """Stylized Michigan lower peninsula (the mitten) and a sliver of the upper peninsula."""
    a = int(a)
    lp = [(420, 560), (500, 520), (600, 520), (680, 560), (720, 640), (770, 690), (800, 760), (760, 820), (790, 900),
          (800, 1000), (760, 1100), (480, 1110), (430, 1000), (400, 880), (420, 780), (380, 700), (390, 620)]
    d.polygon(lp, fill=(110, 104, 80, a), outline=CREAM + (a,))
    d.polygon([(140, 430), (380, 380), (560, 420), (640, 470), (420, 500), (260, 500), (150, 480)], fill=(110, 104, 80, a), outline=CREAM + (a,))


OSS = (735, 690)   # Ossineke: northeast lower peninsula, on Lake Huron


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    field(d, t)
    headstone(d, W / 2, 1110, 1.2)
    wreath(d, W / 2, 900, 110)
    if t > 3.75:
        k = smoothstep(3.75, 3.95, t)
        d.rectangle([160, 600, W - 160, 700], fill=(16, 12, 10, int(220 * k)))
        T(d, "NOT FOR A PERSON.", 650, 60, CREAM, 255 * k)
    if text:
        hook_text(d)
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 1, 0.2, 1.0 + 0.04 * min(t, 5.4) / 5.4, cy=900)


def s_reveal(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    field(d, t)
    headstone(d, W / 2, 1150, 1.9, lines=[("HERE LIE", 40), ("~30,000", 64), ("FROZEN PIZZAS", 34)])
    k = ease_out(smoothstep(5.6, 6.3, t))
    pizza(d, W / 2, lerp(-300, 400, k), 160)
    T(d, "1973", 1205, 34, CREAM, fade(t, 6.2), f="oswald", stroke=2)
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 2, 0.2)


def s_factory(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=(40, 32, 26, 255))
    tb = wt("n4", 0.5)
    if t < tb:  # where: Ossineke, Michigan
        mitten(d)
        for i in range(3):
            r = ((t - 8.8) * 200 + i * 100) % 300
            d.ellipse([OSS[0] - r, OSS[1] - r, OSS[0] + r, OSS[1] + r], outline=MUSTARD + (int(220 * (1 - r / 300)),), width=5)
        d.ellipse([OSS[0] - 14, OSS[1] - 14, OSS[0] + 14, OSS[1] + 14], fill=ORANGE + (255,))
        T(d, "OSSINEKE", OSS[1] - 70, 54, CREAM, fade(t, 9.0), x=870, stroke=3)
        T(d, "MICHIGAN", 300, 70, CREAM, stroke=4)
        K.label(d, "STYLIZED MAP", y=170)
    else:  # a thriving frozen-pizza line
        d.rectangle([0, 900, W, 960], fill=(70, 60, 52, 255))
        for i in range(8):
            x = ((t - tb) * 260 + i * 180) % (W + 200) - 150
            box(d, x, 760, 150, 140)
        n = int(smoothstep(tb, 14.0, t) * 12)
        for i in range(n):  # a growing stack
            box(d, 380 + (i % 2) * 8, 700 - i * 40, 320, 40, label=False)
        T(d, "FABBRINI'S FROZEN PIZZA", 300, 64, MUSTARD, stroke=4)
        T(d, "BUSINESS: BOOMING", 1060, 46, CREAM, fade(t, tb + 0.5), f="oswald")
        K.label(d, "ILLUSTRATION · GENERIC BOXES", y=170)
    return cam(img, t, 3, 0.2)


def s_recall(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=(40, 32, 26, 255))
    tn = wt("n5", 0.72)
    if t < tn:  # a swelling can of mushrooms, and a question mark
        sw = smoothstep(14.4, 17.5, t)
        cx, cy = W / 2, 760
        bul = 30 * sw
        d.ellipse([cx - 180 - bul, cy - 260, cx + 180 + bul, cy - 200], fill=(150, 150, 146, 255))
        d.rectangle([cx - 180, cy - 230, cx + 180, cy + 230], fill=(150, 150, 146, 255))
        d.ellipse([cx - 180 - bul, cy - 230 - bul * 2, cx + 180 + bul, cy - 170 + bul], fill=(170, 170, 166, 255))
        d.rectangle([cx - 180, cy - 120, cx + 180, cy + 120], fill=MUSTARD + (255,))
        T(d, "MUSHROOMS", cy, 60, (80, 50, 30), x=cx)
        for i in range(int(24 * smoothstep(17.0, 19.0, t))):
            g = i * 2.4
            rr = 280 + (i % 5) * 30
            x, y = cx + rr * np.cos(g), cy + rr * np.sin(g) * 0.8
            d.rounded_rectangle([x - 18, y - 7, x + 18, y + 7], 6, fill=(120, 150, 90, 200))
        T(d, "FEARED: BOTULISM BACTERIA", 330, 54, ORANGE, fade(t, wt("n5", 0.35)), stroke=3)
        K.label(d, "ILLUSTRATION", y=170)
    else:  # recall notice
        k = ease_out(smoothstep(tn, tn + 0.4, t))
        y0 = lerp(1300, 300, k)
        d.rectangle([150, y0, 930, y0 + 860], fill=PAPER + (255,))
        T(d, "RECALL NOTICE", y0 + 100, 84, (150, 50, 30))
        T(d, "FROZEN PIZZAS · 1973", y0 + 180, 40, INKC, f="oswald")
        for i in range(6):
            ww = 600 - (i * 61 % 160)
            d.rectangle([220, y0 + 260 + i * 44, 220 + ww, y0 + 274 + i * 44], fill=(150, 136, 112, 255))
        K.stamp(d, "ALL OF THEM", W / 2, y0 + 640, 90, RED, smoothstep(tn + 0.6, tn + 0.85, t))
        K.label(d, "ILLUSTRATION · NOT A REAL NOTICE", y=170)
    return cam(img, t, 4, 0.2)


def s_burial(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tc = 26.4
    if t < tc:  # overhead: a long pit filling with boxes
        d.rectangle([0, 200, W, 1240], fill=GRASS + (255,))
        for i in range(30):
            x, y = (i * 173) % W, 230 + (i * 97) % 990
            d.ellipse([x - 50, y - 10, x + 50, y + 10], fill=(220, 218, 210, 90))
        px0, py0, px1, py1 = 260, 330, 820, 1150
        d.rectangle([px0, py0, px1, py1], fill=DIRT + (255,), outline=(60, 46, 34, 255), width=10)
        n = int(smoothstep(22.0, 25.6, t) * 48)
        for i in range(n):
            r, c = divmod(i, 4)
            box(d, px0 + 20 + c * 132, py0 + 20 + r * 66, 120, 58, label=False)
        T(d, "THE BURIAL", 260, 60, CREAM, fade(t, 21.9), stroke=4)
        T(d, "OVERHEAD VIEW", 1190, 30, CREAM, f="oswald", stroke=2)
        K.label(d, "ILLUSTRATION", y=170)
    else:  # mourners, and the governor at a podium
        field(d, t)
        d.rectangle([200, 980, 880, 1060], fill=DIRT + (255,))
        for i in range(16):
            k = smoothstep(26.5 + i * 0.08, 26.9 + i * 0.08, t)
            x = 90 + (i % 8) * 130 + (i // 8) * 60
            by = 1150 + (i // 8) * 40
            K.person(d, x, by, 0.9, (40, 34, 30), 255 * k)
        kg = smoothstep(wt("n7", 0.6), wt("n7", 0.6) + 0.4, t)
        if kg > 0:
            d.rectangle([480, 820, 600, 960], fill=(90, 64, 44, int(255 * kg)))
            K.person(d, 540, 820, 1.0, (30, 26, 22), 255 * kg)
            T(d, "THE GOVERNOR", 600, 56, MUSTARD, 255 * kg, stroke=4)
            T(d, "GAVE A SHORT HOMILY", 670, 36, CREAM, 255 * kg, f="oswald")
        T(d, "PEOPLE CAME TO WATCH", 300, 60, CREAM, fade(t, 26.45), stroke=4)
        K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 5, 0.2)


def s_court(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=(40, 32, 26, 255))
    if t < 34.75:  # the court record
        d.rectangle([170, 320, 910, 1160], fill=PAPER + (255,))
        T(d, "COURT RECORD", 420, 76, INKC)
        T(d, "FABBRINI v. HIS SUPPLIERS", 500, 38, (150, 60, 30), f="oswald")
        for i in range(7):
            ww = 560 - (i * 61 % 160)
            d.rectangle([240, 580 + i * 44, 240 + ww, 594 + i * 44], fill=(150, 136, 112, 255))
        k = smoothstep(wt("n8", 0.55), wt("n8", 0.7), t)
        d.rectangle([240, 920, 840, 1010], outline=ORANGE + (int(255 * k),), width=6)
        T(d, "PIZZAS BURIED: ______", 965, 44, INKC, 255 * k, f="oswald")
        g = smoothstep(30.6, 31.0, t)  # a gavel
        d.rectangle([760, 210 + 80 * g, 900, 270 + 80 * g], fill=(110, 76, 50, 255))
        d.rectangle([820, 270 + 80 * g, 840, 360 + 80 * g], fill=(110, 76, 50, 255))
        K.label(d, "ILLUSTRATION · NOT THE REAL FILING", y=170)
    else:  # the number fills the screen
        v = 29188 * (1 - (1 - smoothstep(34.8, 37.0, t)) ** 3)
        s = lerp(1.0, 1.12, smoothstep(37.0, 38.2, t))
        T(d, f"{v:,.0f}", 700, int(230 * s), MUSTARD, stroke=8)
        T(d, "PIZZAS. EXACTLY.", 880, 70, CREAM, fade(t, 35.8), stroke=4)
        for i in range(10):
            pizza(d, 100 + i * 98, 1120, 40, 255 * smoothstep(35 + i * 0.2, 35.3 + i * 0.2, t), slices=False)
        T(d, "PER THE LATER COURT CASE", 390, 36, CREAM, f="oswald")
        K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 6, 0.2)


def s_tests(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=(40, 32, 26, 255))
    for i, x in enumerate((340, 540, 740)):  # test tubes
        k = smoothstep(38.3 + i * 0.25, 38.7 + i * 0.25, t)
        d.rounded_rectangle([x - 40, 520, x + 40, 900], 40, outline=CREAM + (int(255 * k),), width=6)
        d.rounded_rectangle([x - 34, 720, x + 34, 894], 34, fill=MUSTARD + (int(200 * k),))
    T(d, "LAB TESTS", 340, 80, CREAM, stroke=4)
    kk = smoothstep(wt("n10", 0.55), wt("n10", 0.8), t)
    if kk > 0:
        d.rectangle([110, 970, W - 110, 1130], fill=(16, 12, 10, int(220 * kk)))
        T(d, "BOTULISM IN HIS PIZZAS:", 1020, 46, CREAM, 255 * kk, f="oswald")
        T(d, "NEVER ESTABLISHED", 1085, 60, ORANGE, 255 * kk)
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 7, 0.2)


def s_loop(t):
    t_back = 45.6
    if t < t_back:  # the headstone: R.I.P.
        img = K.base()
        d = ImageDraw.Draw(img, "RGBA")
        field(d, t)
        headstone(d, W / 2, 1150, 1.9, lines=[("R.I.P.", 70), ("29,188", 64), ("FROZEN PIZZAS", 34), ("1973", 40)])
        wreath(d, 860, 1080, 80)
        K.label(d, "ILLUSTRATION", y=170)
        return cam(img, t, 8, 0.2)
    img = K.to_img(s_hook(1.0, text=False)).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    if t < NARR["n12"]:
        hook_text(d, 255 * fade(t, t_back))
    K.wordmark(d, t, NARR["n12"])
    return K.from_img(img)


SCENES = [(0.0, 5.45, s_hook), (5.45, 8.8, s_reveal), (8.8, 14.3, s_factory), (14.3, 21.85, s_recall),
          (21.85, 30.5, s_burial), (30.5, 38.2, s_court), (38.2, 43.1, s_tests), (43.1, DURATION + 0.01, s_loop)]


def thumbnail(out):
    from common import grade, to_img
    K._init()
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 0, W, H], fill=GRASS + (255,))
    d.rectangle([200, 820, 880, 1760], fill=DIRT + (255,), outline=(60, 46, 34, 255), width=12)
    for i in range(40):
        r, c = divmod(i, 4)
        box(d, 222 + c * 164, 842 + r * 90, 150, 80, label=False)
    pizza(d, 540, 1280, 220)
    d.rectangle([0, 200, W, 700], fill=(16, 12, 10, 230))
    T(d, "29,188 PIZZAS.", 340, 140, CREAM, stroke=8)
    T(d, "BURIED.", 550, 180, MUSTARD, stroke=8)
    K.label(d, "ILLUSTRATION", y=150)
    g = grade(K.from_img(img), 0, 0.0, keep_color=0.6, grain=0.05, flicker=0.0, dust=True)
    to_img(g).convert("RGB").save(out)


if __name__ == "__main__":
    if sys.argv[1] == "thumb":
        thumbnail(sys.argv[2])
    else:
        K.main(SCENES, DURATION, s_hook)
