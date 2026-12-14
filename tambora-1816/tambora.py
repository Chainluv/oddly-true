"""NO WAY. — The Year Summer Never Came (Mount Tambora 1815 and the "Year Without a Summer", 1816). 46s, vertical.
CLAUDE.md structure (series tags paused): hook on frame 0, a new visual every 2-3s, looping ending, safe-zone
captions, NO WAY. film grade. The eruption "contributed to" the 1816 cold, and the Frankenstein link is hedged
("may have helped"). Writers are generic silhouettes; no likenesses or real book covers. Built on shorts-kit."""
import os
import sys

import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import kit as K  # noqa: E402
from kit import W, H, T, fade, cam, lerp, smoothstep, ease_out, ease_in_out, AMBER, RED, CREAM, PAPER, INKC  # noqa: E402

DURATION = 46.0
NARR = {"n1": 0.1, "n2": 5.3, "n3": 15.0, "n4": 23.45, "n5": 28.65, "n6": 34.9, "n7": 39.5, "n8": 44.5}
TEXT = {"n1": "IN 1816, SUMMER NEVER CAME. AND IT STARTED WITH A VOLCANO, A YEAR EARLIER.",
        "n2": "APRIL, 1815. MOUNT TAMBORA, IN INDONESIA, ERUPTS. THE BLASTS WERE HEARD ABOUT 1,600 MILES AWAY. SOME "
              "REPORTEDLY MISTOOK THEM FOR CANNON FIRE.",
        "n3": "IT WAS THE DEADLIEST ERUPTION IN RECORDED HISTORY. TENS OF THOUSANDS DIED. AND IT THREW A VEIL OF ASH "
              "AND GAS INTO THE SKY THAT SPREAD AROUND THE GLOBE.",
        "n4": "THE NEXT YEAR, SNOW FELL IN NEW ENGLAND IN JUNE. CROPS FAILED. FOOD PRICES SOARED.",
        "n5": "IN SWITZERLAND, IT RAINED SO MUCH THAT A GROUP OF WRITERS STAYED INDOORS AND HELD A GHOST STORY CONTEST.",
        "n6": "ONE OF THEM, 18-YEAR-OLD MARY SHELLEY, STARTED WRITING FRANKENSTEIN.",
        "n7": "SO A VOLCANO MAY HAVE HELPED GIVE US FRANKENSTEIN. IN THE YEAR SUMMER NEVER CAME.",
        "n8": "NO WAY."}
SPOKEN = {"1816,": "eighteen sixteen", "1815.": "eighteen fifteen", "1,600": "sixteen hundred",
          "18-YEAR-OLD": "eighteen-year-old"}
KEYWORDS = {"1816,", "SUMMER", "NEVER", "VOLCANO,", "TAMBORA,", "ERUPTS.", "1,600", "MILES", "CANNON", "FIRE.",
            "DEADLIEST", "THOUSANDS", "VEIL", "GLOBE.", "SNOW", "JUNE.", "FAILED.", "SOARED.", "GHOST", "CONTEST.",
            "MARY", "SHELLEY,", "FRANKENSTEIN.", "WAY."}
K.setup(HERE, NARR, TEXT, SPOKEN, KEYWORDS)
wt = K.word_t
SNOW = (236, 238, 242)
PEAK = (500, 760)


def grey_sky(d, top=(120, 124, 130), bot=(180, 182, 186)):
    for y in range(0, 1240, 10):
        k = y / 1240
        d.rectangle([0, y, W, y + 10], fill=tuple(int(lerp(a, b, k)) for a, b in zip(top, bot)) + (255,))


def snowfall(d, t, n=90, a=230):
    for i in range(n):
        x = (i * 137 + 40 * np.sin(t + i) + t * 30) % W
        y = (i * 211 + t * 160) % 1240
        r = 4 + i % 4
        d.ellipse([x - r, y - r, x + r, y + r], fill=SNOW + (a,))


def summer_field(d, t):
    """A farm field in summer, under snow: dead corn stalks, a fence, a pale sun."""
    grey_sky(d)
    d.ellipse([W - 330, 330, W - 170, 490], fill=(230, 226, 210, 150))
    d.rectangle([0, 1000, W, 1240], fill=SNOW + (255,))
    for i in range(14):
        x = 40 + i * 76
        d.line([(x, 1000), (x + 6, 830)], fill=(110, 100, 70, 255), width=8)
        for j in range(3):
            y = 960 - j * 46
            s = -1 if (i + j) % 2 else 1
            d.line([(x + 3, y), (x + 3 + 40 * s, y + 24)], fill=(130, 120, 80, 255), width=6)
        d.ellipse([x - 12, 820, x + 18, 838], fill=SNOW + (255,))
    for x in range(0, W, 120):
        d.rectangle([x, 960, x + 12, 1040], fill=(80, 64, 50, 255))
    d.rectangle([0, 980, W, 990], fill=(80, 64, 50, 255))
    snowfall(d, t)


def volcano(d, t, k=1.0, y0=1240):
    d.polygon([(0, y0), (380, PEAK[1]), (620, PEAK[1]), (W, y0)], fill=(70, 58, 50, 255))
    d.rectangle([380, PEAK[1] - 6, 620, PEAK[1] + 10], fill=(220, 90, 40, int(255 * k)))
    for i in range(int(40 * k)):  # the plume
        ph = (t * 0.35 + i / 40) % 1
        x = PEAK[0] + 220 * np.sin(i * 2.1) * ph
        y = PEAK[1] - ph * 700
        r = 50 + 140 * ph
        c = int(lerp(56, 110, ph))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(c, c - 6, c - 10, 230))
    for i in range(int(12 * k)):  # lava bombs
        ph = (t * 1.2 + i / 12) % 1
        x = PEAK[0] + (i - 6) * 40 * ph * 3
        y = PEAK[1] - 500 * ph + 600 * ph * ph
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=(250, 140, 40, 255))


def islands(d, a=255):
    """Stylized Indonesia: a chain of islands across the map, Sumbawa marked."""
    d.rectangle([60, 260, 1020, 1180], fill=(40, 70, 100, int(a)))
    for (x0, y0, x1, y1) in ((80, 380, 420, 560), (300, 660, 700, 760), (720, 760, 820, 800), (840, 770, 960, 810),
                             (430, 380, 700, 560), (760, 360, 1000, 560)):
        d.ellipse([x0, y0, x1, y1], fill=(96, 110, 70, int(a)))
    T(d, "INDONESIA", 1080, 44, CREAM, a, f="oswald")
    K.label(d, "STYLIZED MAP")


VOLC = (880, 790)


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    summer_field(d, t)
    if text:  # on screen from frame 0
        d.rectangle([0, 220, W, 500], fill=(10, 8, 8, 210))
        T(d, "THE YEAR SUMMER", 300, 96, CREAM, stroke=6)
        T(d, "NEVER CAME: 1816", 420, 70, AMBER, stroke=4)
        if t > 2.6:  # a June calendar page, snowed on
            k = ease_out(np.clip((t - 2.6) / 0.4, 0, 1))
            d.rectangle([380, 560, 380 + 320 * k, 860], fill=(236, 226, 205, 255))
            d.rectangle([380, 560, 380 + 320 * k, 640], fill=RED + (255,))
            T(d, "JUNE", 600, 50, CREAM, 255 * k, x=540)
            T(d, "*", 760, 120, (120, 160, 210), 255 * k, x=540)
    return cam(img, t, 1, 0.3, 1.0 + 0.04 * min(t, 5.3) / 5.3, cy=800)


def s_erupt(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tv, ts = 8.1, wt("n2", 0.42)
    if t < tv:  # where: Sumbawa, Indonesia
        islands(d)
        k = ease_out(np.clip((t - 5.5) / 0.5, 0, 1))
        d.polygon([(VOLC[0] - 30 * k, VOLC[1]), (VOLC[0], VOLC[1] - 60 * k), (VOLC[0] + 30 * k, VOLC[1])], fill=RED + (255,))
        T(d, "MOUNT TAMBORA", VOLC[1] + 70, 40, CREAM, fade(t, 5.6), x=VOLC[0] - 120, stroke=3)
        T(d, "APRIL 1815", 340, 90, CREAM, fade(t, 5.4), stroke=5)
    elif t < ts:  # the eruption
        grey_sky(d, (60, 50, 50), (140, 100, 80))
        volcano(d, t, smoothstep(tv, tv + 0.6, t))
        T(d, "ERUPTS", 300, 120, CREAM, fade(t, tv), stroke=6)
    else:  # heard 1,600 miles away
        islands(d, 200)
        r0 = (t - ts) * 380
        for i in range(4):
            r = r0 - i * 140
            if r > 0:
                d.ellipse([VOLC[0] - r, VOLC[1] - r, VOLC[0] + r, VOLC[1] + r], outline=AMBER + (int(230 * max(0, 1 - r / 1400)),), width=8)
        v = 1600 * np.clip((t - ts) / 1.6, 0, 1)
        K.counter_box(d, f"~{v:,.0f} MILES", 380, 80, AMBER, sub="AWAY, THE BLASTS WERE HEARD")
        if t > wt("n2", 0.75):
            d.rectangle([60, 930, W - 60, 1060], fill=(10, 8, 8, 210))
            T(d, "\"CANNON FIRE?\"", 980, 64, CREAM, fade(t, wt("n2", 0.75)))
            T(d, "REPORTEDLY", 1035, 30, AMBER, fade(t, wt("n2", 0.75)), f="oswald")
    amp = 0.4 + (8 * np.exp(-(t - tv) * 2) if t > tv else 0)
    return cam(img, t, 2, amp)


def s_veil(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tg = wt("n3", 0.37)
    if t < tg:  # the deadliest eruption on record
        grey_sky(d, (40, 36, 36), (90, 80, 76))
        volcano(d, t, 0.6)
        d.rectangle([60, 300, W - 60, 640], fill=(10, 8, 8, 220))
        T(d, "DEADLIEST ERUPTION", 380, 76, CREAM)
        T(d, "IN RECORDED HISTORY", 460, 50, CREAM, f="oswald")
        T(d, "TENS OF THOUSANDS DIED", 560, 56, AMBER, fade(t, wt("n3", 0.2)))
        T(d, "ESTIMATES VARY WIDELY", 700, 34, CREAM, fade(t, wt("n3", 0.25)), f="oswald")
    else:  # a veil spreading around the globe
        cx, cy, r = W / 2, 760, 360
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(40, 80, 120, 255))
        rot = (t * 60) % 720
        for (lx, ly, lw, lh) in ((-200, -160, 220, 180), (60, -60, 200, 260), (-120, 120, 160, 120)):  # continents
            x = cx + ((lx + rot + 360) % 720 - 360)
            if abs(x - cx) < r - 40:
                d.ellipse([x, cy + ly, x + lw * (1 - abs(x - cx) / r), cy + ly + lh], fill=(80, 110, 70, 255))
        k = smoothstep(tg, 23.3, t)
        band = 40 + 200 * k
        ys = np.linspace(-band, band, 40)  # the veil: a band clipped to the globe's outline
        xs = np.sqrt(np.maximum(r * r - ys * ys, 0))
        poly = [(cx - x, cy + y) for x, y in zip(xs, ys)] + [(cx + x, cy + y) for x, y in zip(xs[::-1], ys[::-1])]
        d.polygon(poly, fill=(150, 140, 120, int(170 * min(1, k * 2))))
        d.ellipse([cx - r - 20, cy - r - 20, cx + r + 20, cy + r + 20], outline=(170, 160, 140, int(160 * k)), width=int(6 + 16 * k))
        T(d, "A VEIL OF ASH AND GAS", 280, 70, CREAM, fade(t, tg), stroke=4)
        K.label(d, "ILLUSTRATION")
    return cam(img, t, 3, 0.3)


def s_cold(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tc, tp = wt("n4", 0.58), wt("n4", 0.78)
    if t < tc:  # snow in New England in June
        summer_field(d, t)
        d.rectangle([60, 260, W - 60, 420], fill=(10, 8, 8, 210))
        T(d, "SNOW IN JUNE", 320, 80, CREAM)
        T(d, "NEW ENGLAND, 1816", 395, 36, AMBER, f="oswald")
    elif t < tp:  # crops failed
        grey_sky(d)
        d.rectangle([0, 1000, W, 1240], fill=(90, 76, 56, 255))
        for i in range(14):
            x = 40 + i * 76
            d.line([(x, 1000), (x + 30, 880), (x + 60, 860)], fill=(110, 90, 50, 255), width=8)
        K.stamp(d, "CROPS FAILED", W / 2, 600, 100, RED, smoothstep(tc, tc + 0.25, t))
    else:  # food prices soared
        d.line([(120, 1000), (960, 1000)], fill=CREAM + (160,), width=3)
        k = smoothstep(tp, 28.6, t)
        pts = [(120 + u * 840, 960 - 600 * u ** 2.2) for u in np.linspace(0, k, 40)]
        if len(pts) > 1:
            d.line(pts, fill=RED + (255,), width=12, joint="curve")
        T(d, "FOOD PRICES", 280, 100, CREAM, stroke=5)
        K.label(d, "ILLUSTRATION · NOT TO SCALE")
    return cam(img, t, 4, 0.3)


def s_contest(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    ti = wt("n5", 0.55)
    if t < ti:  # a lakeside villa in the rain
        grey_sky(d, (30, 34, 44), (60, 64, 76))
        d.rectangle([0, 960, W, 1240], fill=(40, 56, 70, 255))
        d.polygon([(0, 700), (300, 520), (600, 660), (1080, 500), (1080, 960), (0, 960)], fill=(44, 50, 48, 255))
        d.rectangle([360, 640, 760, 940], fill=(200, 190, 170, 255))
        d.polygon([(330, 640), (560, 540), (790, 640)], fill=(90, 70, 60, 255))
        for i in range(3):
            for j in range(2):
                d.rectangle([400 + i * 120, 690 + j * 120, 460 + i * 120, 760 + j * 120], fill=(250, 200, 110, 255))
        for i in range(110):
            x = (i * 97 + t * 300) % W
            y = (i * 173 + t * 1500) % 1240
            d.line([(x, y), (x - 10, y + 40)], fill=(180, 190, 210, 150), width=2)
        T(d, "SWITZERLAND, 1816", 300, 76, CREAM, fade(t, 28.7), stroke=5)
        T(d, "RAIN. ALL SUMMER.", 400, 50, AMBER, fade(t, wt("n5", 0.2)), stroke=3)
        K.label(d, "ILLUSTRATION")
    else:  # a candlelit ghost-story contest
        for i in range(4):
            x = 230 + i * 210
            K.person(d, x, 1080, 1.4, (30, 26, 24))
        d.rectangle([140, 1000, 940, 1060], fill=(70, 50, 36, 255))
        fl = 1 + 0.1 * np.sin(t * 13)
        d.ellipse([W / 2 - 300 * fl, 640 - 300 * fl, W / 2 + 300 * fl, 640 + 300 * fl], fill=(250, 200, 110, 40))
        d.rectangle([W / 2 - 12, 920, W / 2 + 12, 1000], fill=(236, 226, 205, 255))
        d.ellipse([W / 2 - 12 * fl, 880 - 20 * fl, W / 2 + 12 * fl, 920], fill=(255, 200, 90, 255))
        T(d, "GHOST STORY", 320, 100, CREAM, fade(t, ti), stroke=6)
        T(d, "CONTEST", 430, 90, AMBER, fade(t, ti + 0.2), stroke=5)
        K.label(d, "ILLUSTRATION")
    return cam(img, t, 5, 0.3)


def s_frank(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tf = wt("n6", 0.72)
    d.rectangle([150, 360, 930, 1180], fill=PAPER + (255,))
    k = smoothstep(35.0, tf, t)
    rng = np.random.default_rng(9)
    for li in range(int(14 * k)):  # handwriting scrawl
        y = 420 + li * 50
        pts = [(190 + u * 680, y + 6 * np.sin(u * 40 + li) + rng.uniform(-2, 2)) for u in np.linspace(0, 1, 40)]
        d.line(pts, fill=(40, 34, 60, 255), width=3)
    T(d, "MARY SHELLEY, AGE 18", 280, 64, CREAM, fade(t, 35.1), stroke=4)
    if t > tf:
        d.rectangle([150, 620, 930, 860], fill=(16, 12, 10, int(230 * smoothstep(tf, tf + 0.3, t))))
        K.stamp(d, "FRANKENSTEIN", W / 2, 740, 100, (120, 200, 120), smoothstep(tf, tf + 0.25, t))
    K.label(d, "ILLUSTRATION")
    return cam(img, t, 6, 0.3)


def s_loop(t):
    if t < 42.7:  # the chain of events, as a timeline
        img = K.base()
        d = ImageDraw.Draw(img, "RGBA")
        T(d, "MAY HAVE HELPED", 360, 80, CREAM, stroke=5)
        d.rectangle([60, 520, W - 60, 820], fill=(10, 8, 8, 200))
        K.timeline(d, 160, 900, 680, (1815, 1818), [(1815, "TAMBORA", RED), (1816, "NO SUMMER", CREAM),
                                                   (1818, "FRANKENSTEIN\nPUBLISHED", AMBER)],
                   k=smoothstep(39.6, 41.6, t))
        return cam(img, t, 7, 0.3)
    img = K.to_img(s_hook(t - 42.7 + 2.0, text=False)).convert("RGB")  # back to the snowy summer field: the loop
    d = ImageDraw.Draw(img, "RGBA")
    if t < 44.5:
        d.rectangle([0, 220, W, 500], fill=(10, 8, 8, int(210 * fade(t, 42.7))))
        T(d, "THE YEAR SUMMER", 300, 96, CREAM, fade(t, 42.7), stroke=6)
        T(d, "NEVER CAME: 1816", 420, 70, AMBER, fade(t, 42.9), stroke=4)
    K.wordmark(d, t, 44.5)
    return K.from_img(img)


SCENES = [(0.0, 5.3, s_hook), (5.3, 15.0, s_erupt), (15.0, 23.45, s_veil), (23.45, 28.65, s_cold),
          (28.65, 34.9, s_contest), (34.9, 39.5, s_frank), (39.5, DURATION + 0.01, s_loop)]

if __name__ == "__main__":
    K.main(SCENES, DURATION, s_hook)
