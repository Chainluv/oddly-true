"""NO WAY. — Mike Tyson Had Three Pet Tigers. About 44.6s, vertical.
CLAUDE.md structure (series tags paused): hook on frame 0, a new visual every 2-3s, looping ending, safe-zone
captions, NO WAY. film grade (dark grain, cream type, burnt orange). Flat illustrations only: generic gloves, a ring,
luxury-car silhouettes and flat tigers; no likeness and no film art. The 400 LB figure is a typical adult tiger
weight, labelled as such; the backstory is labelled PER TYSON.

    python3 tyson.py out.mp4          render
    python3 tyson.py prefix f1 f2 ... preview frames
    python3 tyson.py thumb out.png    vertical thumbnail
"""
import os
import sys

import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import kit as K  # noqa: E402
from kit import W, H, T, fade, cam, lerp, smoothstep, ease_out, AMBER, RED, CREAM, PAPER, INKC  # noqa: E402

NARR = {"n1": 0.1, "n2": 4.05, "n3": 7.2, "n4": 12.65, "n5": 17.25, "n6": 20.95, "n7": 24.0, "n8": 28.25, "n9": 32.85,
        "n10": 38.4, "n11": 42.7}
DURATION = 44.6
TEXT = {"n1": "MIKE TYSON DIDN'T JUST LIVE LIKE A HEAVYWEIGHT CHAMPION.",
        "n2": "AT ONE POINT, HE HAD THREE PET TIGERS.",
        "n3": "ACCORDING TO TYSON, IT STARTED WITH A PHONE CALL TO HIS CAR DEALER, WHILE HE WAS IN PRISON.",
        "n4": "THE DEALER MENTIONED EXOTIC ANIMALS, AND TYSON SAID HE'D TAKE THREE.",
        "n5": "WHEN HE CAME HOME, THE TIGER CUBS WERE WAITING FOR HIM.",
        "n6": "AND THESE WEREN'T ORDINARY HOUSE CATS.",
        "n7": "AN ADULT TIGER LIKE HIS CAN WEIGH MORE THAN 400 POUNDS.",
        "n8": "HIS PETS BECAME PART OF THE LEGEND OF HIS EXTRAVAGANT LIFESTYLE.",
        "n9": "BUT TIGERS ARE WILD ANIMALS, AND TYSON HIMSELF LATER SAID HE REGRETTED OWNING THEM.",
        "n10": "THE CRAZIEST PART? THE TIGER IN THE HANGOVER WASN'T EVEN HIS.",
        "n11": "NO WAY."}
SPOKEN = {"400": "four hundred"}
KEYWORDS = {"TYSON", "HEAVYWEIGHT", "CHAMPION.", "THREE", "TIGERS.", "PHONE", "CAR", "DEALER,", "PRISON.", "EXOTIC",
            "ANIMALS,", "CUBS", "WAITING", "HOUSE", "CATS.", "400", "POUNDS.", "LEGEND", "EXTRAVAGANT", "WILD",
            "REGRETTED", "HANGOVER", "WASN'T", "HIS.", "WAY."}
K.setup(HERE, NARR, TEXT, SPOKEN, KEYWORDS)
wt = K.word_t
ORANGE, MUSTARD = (204, 104, 44), (214, 168, 58)
TIGER = (214, 120, 48)
SIL = (16, 12, 10)
BG2 = (36, 28, 24)


# ---------------------------------------------------------------- drawing helpers
def tiger(d, cx, by, s=1.0, a=255, face=1, step=0.0):
    """A flat tiger in profile: orange body, black stripes, cream belly. s=0.4 reads as a cub."""
    a = int(a)
    c, blk, crm = TIGER + (a,), SIL + (a,), (236, 222, 196, a)
    bw, bh = 300 * s, 120 * s
    bx0, by0 = cx - bw / 2, by - 90 * s - bh
    for i, lx in enumerate((bx0 + 30 * s, bx0 + 70 * s, bx0 + bw - 80 * s, bx0 + bw - 40 * s)):
        sw = 14 * s * np.sin(step * 8 + i * 1.6)
        d.rounded_rectangle([lx + sw, by - 100 * s, lx + 30 * s + sw, by], int(10 * s), fill=c)
    d.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], int(55 * s), fill=c)
    d.chord([bx0 + 30 * s, by0 + bh * 0.45, bx0 + bw - 30 * s, by0 + bh * 1.15], 0, 180, fill=crm)
    for k in range(6):  # stripes
        x = bx0 + 50 * s + k * 42 * s
        d.polygon([(x, by0), (x + 18 * s, by0), (x + 4 * s, by0 + bh * 0.55)], fill=blk)
    hx = bx0 + bw + 10 * s if face > 0 else bx0 - 10 * s
    hy = by0 + 10 * s
    d.ellipse([hx - 70 * s, hy - 60 * s, hx + 70 * s, hy + 70 * s], fill=c)
    for ex in (-40, 40):
        d.polygon([(hx + (ex - 20) * s, hy - 40 * s), (hx + ex * s, hy - 85 * s), (hx + (ex + 20) * s, hy - 40 * s)], fill=c)
    d.ellipse([hx + 15 * s * face - 30 * s, hy + 15 * s, hx + 15 * s * face + 30 * s, hy + 58 * s], fill=crm)
    for ex in (-25, 25):
        d.ellipse([hx + ex * s - 8 * s, hy - 12 * s, hx + ex * s + 8 * s, hy + 4 * s], fill=blk)
    d.polygon([(hx - 20 * s, hy - 55 * s), (hx + 20 * s, hy - 55 * s), (hx, hy - 25 * s)], fill=blk)
    tx = bx0 if face > 0 else bx0 + bw
    pts = [(tx - face * 150 * s * u, by0 + 30 * s - 90 * s * np.sin(np.pi * u * 0.8)) for u in np.linspace(0, 1, 10)]
    d.line(pts, fill=c, width=int(18 * s), joint="curve")


def ring(d, t):
    d.rectangle([0, 200, W, 1240], fill=BG2 + (255,))
    for i in range(10):  # arena spotlights
        g = np.deg2rad(70 + i * 4)
        d.polygon([(W / 2, 200), (W / 2 + 1500 * np.cos(g), 200 + 1500 * np.sin(g)),
                   (W / 2 + 1500 * np.cos(g + 0.03), 200 + 1500 * np.sin(g + 0.03))], fill=MUSTARD + (20,))
    d.polygon([(60, 1000), (W - 60, 1000), (W - 160, 860), (160, 860)], fill=(70, 80, 96, 255))       # canvas
    d.rectangle([60, 1000, W - 60, 1100], fill=(40, 40, 52, 255))
    for x in (160, W - 160):
        d.rectangle([x - 10, 600, x + 10, 880], fill=(200, 200, 200, 255))
    for j, y in enumerate((660, 730, 800)):
        d.line([(160, y), (W - 160, y)], fill=(RED if j == 1 else CREAM) + (255,), width=8)


def glove(d, cx, cy, s=1.0, a=255, col=(180, 40, 30)):
    a = int(a)
    d.rounded_rectangle([cx - 70 * s, cy - 90 * s, cx + 70 * s, cy + 60 * s], int(60 * s), fill=col + (a,))
    d.ellipse([cx - 100 * s, cy - 40 * s, cx - 30 * s, cy + 30 * s], fill=col + (a,))
    d.rectangle([cx - 55 * s, cy + 50 * s, cx + 55 * s, cy + 110 * s], fill=CREAM + (a,))
    d.line([(cx, cy + 110 * s), (cx, cy + 180 * s)], fill=CREAM + (a,), width=max(2, int(4 * s)))


def car(d, cx, by, s=1.0, a=255, col=(200, 190, 170)):
    """A low luxury-car silhouette (generic)."""
    a = int(a)
    c = col + (a,)
    d.rounded_rectangle([cx - 300 * s, by - 110 * s, cx + 300 * s, by - 30 * s], int(30 * s), fill=c)
    d.polygon([(cx - 160 * s, by - 110 * s), (cx - 70 * s, by - 190 * s), (cx + 110 * s, by - 190 * s), (cx + 190 * s, by - 110 * s)], fill=c)
    d.polygon([(cx - 130 * s, by - 112 * s), (cx - 60 * s, by - 175 * s), (cx + 20 * s, by - 175 * s), (cx + 20 * s, by - 112 * s)], fill=(50, 60, 70, a))
    d.polygon([(cx + 40 * s, by - 112 * s), (cx + 40 * s, by - 175 * s), (cx + 100 * s, by - 175 * s), (cx + 160 * s, by - 112 * s)], fill=(50, 60, 70, a))
    for wx in (-190, 190):
        d.ellipse([cx + (wx - 55) * s, by - 85 * s, cx + (wx + 55) * s, by + 25 * s], fill=SIL + (a,))
        d.ellipse([cx + (wx - 25) * s, by - 55 * s, cx + (wx + 25) * s, by - 5 * s], fill=(150, 150, 150, a))


def hook_text(d, a=255):
    a = a / 255
    d.rectangle([0, 220, W, 520], fill=(14, 10, 8, int(215 * a)))
    T(d, "TYSON HAD", 310, 104, CREAM, 255 * a, stroke=6)
    T(d, "3 PET TIGERS", 430, 116, ORANGE, 255 * a, stroke=6)


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    ring(d, t)
    glove(d, 260, 640, 0.8)
    glove(d, 820, 640, 0.8)
    if t > 1.8:  # a champion's belt drops onto the canvas
        k = ease_out(smoothstep(1.8, 2.4, t))
        y = lerp(560, 930, k)
        d.rounded_rectangle([340, y - 30, 740, y + 30], 20, fill=(140, 100, 40, 255))
        d.ellipse([480, y - 70, 600, y + 70], fill=MUSTARD + (255,))
    if text:
        hook_text(d)
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 1, 0.3, 1.0 + 0.04 * min(t, 4.0) / 4.0, cy=800)


def s_three(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    ring(d, t)
    for i in range(3):
        k = ease_out(smoothstep(4.2 + i * 0.5, 4.9 + i * 0.5, t))
        if k > 0:
            tiger(d, lerp(-300, 240 + i * 300, k), 960, 0.7, step=t if k < 1 else 0)
            T(d, str(i + 1), 520, 120, ORANGE, 255 * k, x=240 + i * 300 + 60, stroke=5)
    T(d, "THREE TIGERS", 330, 90, CREAM, fade(t, 4.3), stroke=5)
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 2, 0.3)


def s_phone(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=BG2 + (255,))
    for x in range(80, W, 110):  # bars on the left half
        d.rectangle([x, 220, x + 16, 1220], fill=(70, 70, 76, 120 if x < W / 2 else 40))
    d.rounded_rectangle([170, 540, 370, 860], 20, fill=(60, 60, 64, 255))  # wall phone
    d.rounded_rectangle([150, 480, 390, 560], 40, fill=(30, 30, 34, 255))
    for r_ in range(3):
        for c_ in range(3):
            d.ellipse([205 + c_ * 50, 620 + r_ * 60, 235 + c_ * 50, 650 + r_ * 60], fill=CREAM + (200,))
    cord = [(270, 860)] + [(270 + 20 * np.sin(u * 12), 860 + u * 200) for u in np.linspace(0, 1, 20)]
    d.line(cord, fill=(30, 30, 34, 255), width=6)
    k = smoothstep(8.2, 10.2, t)
    if k > 0:  # signal to the dealership
        for i in range(int(k * 6)):
            x = 420 + i * 70
            d.arc([x - 40, 640 - 40 - i * 10, x + 40, 640 + 40 - i * 10], -60, 60, fill=MUSTARD + (255,), width=6)
        car(d, 820, 980, 0.75, 255 * smoothstep(9.6, 10.2, t))
        T(d, "HIS CAR DEALER", 700, 44, CREAM, 255 * smoothstep(9.8, 10.3, t), x=820, f="oswald", stroke=2)
    T(d, "A CALL FROM PRISON", 320, 80, CREAM, fade(t, 7.3), stroke=5)
    K.label(d, "PER TYSON'S OWN ACCOUNT · ILLUSTRATION", y=170)
    return cam(img, t, 3, 0.25)


def bubble(d, x, y, txt, size=50, a=255):
    a = int(a)
    w = d.textlength(txt, font=K.font("anton", size)) / 2 + 40
    d.rounded_rectangle([x - w, y - size, x + w, y + size], 30, fill=(250, 246, 236, a), outline=INKC + (a,), width=4)
    d.polygon([(x - 20, y + size - 2), (x + 20, y + size - 2), (x, y + size + 50)], fill=(250, 246, 236, a))
    T(d, txt, y, size, INKC, a, x=x)


def s_dealer(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=BG2 + (255,))
    d.rectangle([0, 1000, W, 1240], fill=(56, 46, 40, 255))
    car(d, 540, 1060, 1.3, col=(210, 196, 170))
    if t > 12.9:
        bubble(d, 360, 420, "EXOTIC ANIMALS?", 54, 255 * fade(t, 12.9, 0.2))
    if t > wt("n4", 0.72):
        bubble(d, 720, 620, "I'LL TAKE THREE.", 58, 255 * fade(t, wt("n4", 0.72), 0.2))
    K.label(d, "PER TYSON'S OWN ACCOUNT · ILLUSTRATION", y=170)
    return cam(img, t, 4, 0.25)


def house(d, a=255):
    """A mansion cutaway: three rooms, roof, stairs."""
    a = int(a)
    d.polygon([(100, 470), (540, 260), (980, 470)], fill=(90, 66, 50, a))
    d.rectangle([120, 470, 960, 1140], fill=(70, 56, 46, a))
    for (x0, y0, x1, y1) in ((150, 500, 520, 790), (560, 500, 930, 790), (150, 830, 930, 1110)):
        d.rectangle([x0, y0, x1, y1], fill=(150, 120, 90, a))
    d.line([(560, 1110), (930, 830)], fill=(100, 80, 60, a), width=12)
    d.rectangle([220, 560, 300, 680], fill=(200, 180, 120, int(a * 0.7)))              # a window
    d.rectangle([600, 700, 880, 790], fill=(120, 60, 50, a))                            # a sofa


def s_home(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=BG2 + (255,))
    house(d)
    for i in range(3):
        k = smoothstep(17.6 + i * 0.4, 18.0 + i * 0.4, t)
        if k > 0:
            tiger(d, 280 + i * 240, 1110, 0.4, 255 * k, step=t)
    T(d, "WAITING AT HOME", 1180, 48, CREAM, fade(t, 18.4), stroke=3)
    K.label(d, "ILLUSTRATION · CUTAWAY", y=170)
    return cam(img, t, 5, 0.25)


def s_grow(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=BG2 + (255,))
    t4 = 24.0
    if t < t4:  # cubs grow into adults
        k = smoothstep(21.1, 23.4, t)
        for i in range(3):
            tiger(d, 220 + i * 320, 1100, lerp(0.35, 0.75, k), face=1)
        T(d, "NOT ORDINARY", 340, 90, CREAM, fade(t, 21.0), stroke=5)
        T(d, "HOUSE CATS", 450, 100, ORANGE, fade(t, 21.4), stroke=5)
        d.ellipse([60, 1030, 140, 1100], fill=(140, 130, 120, 255))                         # an actual house cat, for scale
        d.polygon([(70, 1040), (82, 1010), (94, 1040)], fill=(140, 130, 120, 255))
        d.polygon([(106, 1040), (118, 1010), (130, 1040)], fill=(140, 130, 120, 255))
        T(d, "HOUSE CAT", 1140, 26, CREAM, x=100, f="oswald")
        K.label(d, "ILLUSTRATION · NOT TO SCALE", y=170)
    else:  # the scale readout
        tiger(d, W / 2, 980, 1.0)
        d.rectangle([180, 990, 900, 1040], fill=(120, 120, 126, 255))
        v = 400 * (1 - (1 - smoothstep(24.2, 26.2, t)) ** 3)
        K.counter_box(d, f"{v:.0f}+ LB", 420, 150, ORANGE)
        T(d, "A TYPICAL ADULT MALE BENGAL TIGER", 580, 36, CREAM, fade(t, 25.0), f="oswald", stroke=2)
        K.label(d, "TYPICAL ADULT WEIGHT · ILLUSTRATION", y=170)
    return cam(img, t, 6, 0.25)


def s_legend(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=BG2 + (255,))
    for i in range(12):  # flashbulbs
        x, y = (i * 211) % W, 240 + (i * 137) % 400
        a = 255 * max(0, np.sin(t * 6 + i * 2.1)) ** 8
        d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=(250, 240, 210, int(a)))
    k = ease_out(smoothstep(28.3, 29.1, t))
    car(d, lerp(-400, 540, k), 1080, 1.4, col=(230, 220, 200))
    tiger(d, lerp(-400, 540, k) - 20, 900, 0.32)                                           # riding along
    for j in range(5):
        kk = smoothstep(29.4 + j * 0.25, 29.7 + j * 0.25, t)
        d.ellipse([140 + j * 190, 700, 200 + j * 190, 760], fill=MUSTARD + (int(255 * kk),))   # gold
    T(d, "THE LEGEND", 340, 110, CREAM, fade(t, 28.3), stroke=6)
    T(d, "EXTRAVAGANT EVERYTHING", 460, 48, MUSTARD, fade(t, 28.8), f="oswald", stroke=2)
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 7, 0.3)


def s_warn(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=BG2 + (255,))
    k = ease_out(smoothstep(32.9, 33.4, t))
    cx, cy, r = W / 2, 640, 300 * k
    d.polygon([(cx, cy - r), (cx + r * 1.1, cy + r * 0.8), (cx - r * 1.1, cy + r * 0.8)], fill=MUSTARD + (255,))
    d.polygon([(cx, cy - r * 0.8), (cx + r * 0.88, cy + r * 0.66), (cx - r * 0.88, cy + r * 0.66)], fill=SIL + (255,))
    T(d, "WILD", cy + r * 0.15, int(90 * k) + 1, MUSTARD)
    T(d, "ANIMALS", cy + r * 0.45, int(56 * k) + 1, MUSTARD)
    kk = smoothstep(wt("n9", 0.55), wt("n9", 0.55) + 0.4, t)
    if kk > 0:
        d.rectangle([80, 1010, W - 80, 1170], fill=(14, 10, 8, int(220 * kk)))
        T(d, "TYSON LATER SAID", 1055, 44, CREAM, 255 * kk, f="oswald")
        T(d, "OWNING THEM WAS WRONG", 1120, 54, ORANGE, 255 * kk)
    T(d, "DANGEROUS AS PETS", 320, 76, CREAM, fade(t, 33.0), stroke=4)
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 8, 0.25)


def s_loop(t):
    t_back = 41.7
    if t < t_back:  # the movie tiger
        img = K.base()
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([0, 200, W, 1240], fill=BG2 + (255,))
        cx, cy = 540, 560
        d.rectangle([cx - 300, cy - 120, cx + 300, cy + 220], fill=SIL + (255,))
        d.polygon([(cx - 300, cy - 220), (cx + 300, cy - 290), (cx + 300, cy - 200), (cx - 300, cy - 120)], fill=CREAM + (255,))
        T(d, "THE HANGOVER", cy - 10, 64, CREAM, x=cx)
        T(d, "(2009)", cy + 70, 44, MUSTARD, x=cx, f="oswald")
        tiger(d, 540, 1120, 0.7, 255 * smoothstep(38.6, 39.2, t))
        K.stamp(d, "NOT HIS", 760, 900, 80, RED, smoothstep(wt("n10", 0.45), wt("n10", 0.45) + 0.25, t))
        T(d, "THE FILM USED TRAINED TIGERS AND A PUPPET", 1185, 30, CREAM, fade(t, 39.0), f="oswald", stroke=2)
        K.label(d, "ILLUSTRATION · NO FILM ART", y=170)
        return cam(img, t, 9, 0.25)
    img = K.to_img(s_hook(1.0, text=False)).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    if t < NARR["n11"]:
        hook_text(d, 255 * fade(t, t_back))
    K.wordmark(d, t, NARR["n11"])
    return K.from_img(img)


SCENES = [(0.0, 4.05, s_hook), (4.05, 7.2, s_three), (7.2, 12.65, s_phone), (12.65, 17.25, s_dealer),
          (17.25, 20.95, s_home), (20.95, 28.25, s_grow), (28.25, 32.85, s_legend), (32.85, 38.4, s_warn),
          (38.4, DURATION + 0.01, s_loop)]


def thumbnail(out):
    from common import grade, to_img
    K._init()
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 0, W, H], fill=BG2 + (255,))
    glove(d, 170, 900, 1.0)
    glove(d, 910, 900, 1.0)
    for i in range(3):
        tiger(d, 220 + i * 320, 1500 - (i % 2) * 120, 0.8)
    d.rectangle([0, 200, W, 700], fill=(14, 10, 8, 230))
    T(d, "TYSON HAD", 340, 150, CREAM, stroke=8)
    T(d, "3 TIGERS", 560, 190, ORANGE, stroke=8)
    K.label(d, "ILLUSTRATION · NO LIKENESS", y=150)
    g = grade(K.from_img(img), 0, 0.0, keep_color=0.6, grain=0.05, flicker=0.0, dust=True)
    to_img(g).convert("RGB").save(out)


if __name__ == "__main__":
    if sys.argv[1] == "thumb":
        thumbnail(sys.argv[2])
    else:
        K.main(SCENES, DURATION, s_hook)
