"""NO WAY. — The Lake That Killed an Entire Village Overnight (Lake Nyos, Cameroon, August 21, 1986). 43s, vertical.
CLAUDE.md structure (series tags paused): hook on frame 0, a new visual every 2-3s, looping ending, safe-zone
captions, NO WAY. film grade. Serious tone: about 1,700 people died. No victims are depicted; the toll is shown
as labeled estimates. Landscapes, cross-sections and the map are stylized illustrations. Built on shorts-kit."""
import os
import sys

import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import kit as K  # noqa: E402
from kit import W, H, T, fade, cam, lerp, smoothstep, ease_out, ease_in_out, AMBER, RED, CREAM, PAPER, INKC  # noqa: E402

DURATION = 43.0
NARR = {"n1": 0.1, "n2": 5.2, "n3": 12.5, "n4": 18.8, "n5": 26.5, "n6": 30.3, "n7": 37.1, "n8": 41.25}
TEXT = {"n1": "IN 1986, A LAKE IN CAMEROON KILLED AN ENTIRE VILLAGE. OVERNIGHT.",
        "n2": "AUGUST 21ST. LAKE NYOS. DEEP UNDER THE WATER, CARBON DIOXIDE FROM VOLCANIC ROCK HAD BEEN BUILDING UP "
              "FOR YEARS.",
        "n3": "THAT NIGHT, THE LAKE SUDDENLY RELEASED IT. A HUGE CLOUD OF GAS, HEAVIER THAN AIR, POURED DOWN INTO THE "
              "VALLEYS.",
        "n4": "IT WAS INVISIBLE. IT HAD NO SMELL. IT FLOWED INTO VILLAGES MILES AWAY. ABOUT 1,700 PEOPLE DIED, AND "
              "THOUSANDS OF CATTLE.",
        "n5": "AFTERWARD, THE LAKE'S BLUE WATER HAD TURNED A RUSTY RED.",
        "n6": "AND THE GAS IS STILL SEEPING IN. SO TODAY, PIPES VENT IT FROM THE BOTTOM, LIKE A FOUNTAIN, TO STOP IT "
              "BUILDING UP AGAIN.",
        "n7": "BECAUSE NOBODY WANTS A LAKE TO KILL A VILLAGE OVERNIGHT. TWICE.",
        "n8": "NO WAY."}
SPOKEN = {"1986,": "nineteen eighty-six", "21ST.": "twenty-first", "1,700": "seventeen hundred"}
KEYWORDS = {"1986,", "LAKE", "KILLED", "VILLAGE.", "OVERNIGHT.", "NYOS.", "CARBON", "DIOXIDE", "YEARS.", "RELEASED",
            "CLOUD", "HEAVIER", "INVISIBLE.", "SMELL.", "MILES", "1,700", "DIED,", "RED.", "STILL", "SEEPING",
            "PIPES", "FOUNTAIN,", "TWICE.", "WAY."}
K.setup(HERE, NARR, TEXT, SPOKEN, KEYWORDS)
wt = K.word_t
NIGHT_TOP, NIGHT_BOT = (14, 18, 34), (40, 44, 60)
HILL, WATER, ROCK = (34, 44, 36), (40, 80, 120), (70, 60, 52)
RUST = (150, 64, 40)


def night(d, top=NIGHT_TOP, bot=NIGHT_BOT):
    for y in range(0, 1240, 10):
        k = y / 1240
        d.rectangle([0, y, W, y + 10], fill=tuple(int(lerp(a, b, k)) for a, b in zip(top, bot)) + (255,))
    rng = np.random.default_rng(2)
    for _ in range(60):
        x, y = rng.uniform(0, W), rng.uniform(0, 600)
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(220, 220, 240, 200))


def landscape(d, t, lake_col=WATER, huts=True):
    """A crater lake high on the left, a valley running down to a village on the right."""
    d.polygon([(0, 640), (220, 520), (520, 600), (700, 760), (1080, 900), (1080, 1240), (0, 1240)], fill=HILL + (255,))
    d.ellipse([90, 560, 470, 660], fill=lake_col + (255,))
    d.polygon([(470, 640), (760, 860), (1080, 980), (1080, 1020), (740, 900), (450, 660)], fill=(26, 34, 28, 255))
    if huts:
        for i, (x, y) in enumerate([(780, 960), (870, 1000), (960, 1040), (840, 1080), (950, 1120), (1030, 1080)]):
            d.rectangle([x - 26, y - 30, x + 26, y + 10], fill=(70, 56, 44, 255))
            d.polygon([(x - 36, y - 30), (x, y - 66), (x + 36, y - 30)], fill=(96, 80, 54, 255))
            if (i + int(t * 0.5)) % 3:
                d.rectangle([x - 6, y - 16, x + 6, y - 4], fill=(240, 200, 120, 220))


def section(d, t, gas=0.5, lake_col=WATER, magma=True):
    """A cross-section of the crater lake: deep water with a dissolved-gas layer at the bottom."""
    d.rectangle([0, 300, W, 1240], fill=ROCK + (255,))
    d.polygon([(100, 360), (980, 360), (820, 1000), (260, 1000)], fill=lake_col + (255,))
    rng = np.random.default_rng(6)
    top = lerp(990, 560, gas)
    for i in range(int(260 * gas)):
        y = rng.uniform(top, 990)
        u = (y - 360) / 640
        x = rng.uniform(lerp(100, 260, u) + 20, lerp(980, 820, u) - 20)
        r = 6 + 3 * np.sin(t * 3 + i)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(220, 220, 220, 160))
    if magma:
        for i in range(5):
            x = 300 + i * 120
            r = 60 + 10 * np.sin(t * 2 + i)
            d.ellipse([x - r, 1150 - r * 0.5, x + r, 1150 + r * 0.5], fill=(200, 70, 30, 200))
    d.line([(100, 360), (980, 360)], fill=CREAM + (180,), width=3)


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    night(d)
    landscape(d, t)
    if text:  # on screen from frame 0
        d.rectangle([0, 220, W, 500], fill=(8, 8, 12, 210))
        T(d, "A LAKE KILLED A VILLAGE", 310, 86, CREAM, stroke=6)
        T(d, "OVERNIGHT", 430, 66, AMBER, stroke=4)
        if t > 2.6:
            K.counter_box(d, "CAMEROON, 1986", 600, 60, CREAM, a=255 * fade(t, 2.6))
    return cam(img, t, 1, 0.3, 1.0 + 0.04 * min(t, 5.2) / 5.2, cy=800)


def s_build(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tc = 7.7
    if t < tc:  # the date
        d.rectangle([340, 360, 740, 760], fill=(236, 226, 205, 255))
        d.rectangle([340, 360, 740, 460], fill=RED + (255,))
        T(d, "AUGUST", 410, 56, CREAM)
        T(d, "21", 610, 200, (30, 24, 20))
        T(d, "1986", 880, 100, AMBER, stroke=5)
        T(d, "LAKE NYOS, CAMEROON", 1010, 64, CREAM, fade(t, wt("n2", 0.2)), stroke=4)
    else:  # gas building at the bottom of the lake
        section(d, t, gas=smoothstep(tc, 12.4, t) * 0.8)
        T(d, "CO2 BUILDING UP", 230, 80, CREAM, fade(t, tc), stroke=5)
        T(d, "VOLCANIC ROCK", 1100, 44, AMBER, fade(t, tc + 0.5), f="oswald")
        K.label(d, "CROSS-SECTION · ILLUSTRATION", y=150)
    return cam(img, t, 2, 0.3)


def s_release(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tp = wt("n3", 0.4)
    if t < tp:  # the lake erupts
        k = smoothstep(12.6, tp, t)
        section(d, t, gas=0.8 * (1 - k * 0.6))
        for i in range(int(120 * k)):  # a column of gas and water bursting up
            ph = (t * 1.4 + i / 120) % 1
            x = W / 2 + 120 * np.sin(i * 1.7) * ph
            y = 980 - ph * 900
            r = 10 + 30 * ph
            d.ellipse([x - r, y - r, x + r, y + r], fill=(220, 225, 230, int(200 * (1 - ph))))
        T(d, "RELEASED", 230, 96, CREAM, fade(t, 12.6), stroke=6)
        K.label(d, "CROSS-SECTION · ILLUSTRATION", y=150)
    else:  # a cloud pouring downhill
        night(d)
        landscape(d, t)
        k = smoothstep(tp, 18.8, t)
        for i in range(70):
            u = (i / 70) * k
            x = lerp(280, 1000, u) + 40 * np.sin(i * 2.3)
            y = lerp(600, 1040, u) - 50 + 30 * np.cos(i * 1.3)
            r = 70 + 50 * u
            d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(190, 196, 200, 90))
        T(d, "HEAVIER THAN AIR", 330, 84, CREAM, fade(t, tp), stroke=5)
        d.polygon([(W / 2 - 40, 410), (W / 2 + 40, 410), (W / 2, 470)], fill=AMBER + (int(255 * fade(t, tp + 0.3)),))
        K.label(d, "ILLUSTRATION")
    return cam(img, t, 3, 0.4)


def s_spread(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tm, td = wt("n4", 0.33), wt("n4", 0.55)
    if t < tm:  # invisible, odourless: shown only as a dashed outline
        night(d)
        landscape(d, t)
        for i in range(0, 360, 12):
            a0 = np.deg2rad(i)
            a1 = np.deg2rad(i + 6)
            cx, cy, rx, ry = 820, 980, 300, 150
            d.line([(cx + rx * np.cos(a0), cy + ry * np.sin(a0)), (cx + rx * np.cos(a1), cy + ry * np.sin(a1))], fill=CREAM + (220,), width=5)
        T(d, "INVISIBLE", 300, 100, CREAM, fade(t, 18.9), stroke=6)
        T(d, "NO SMELL", 420, 80, AMBER, fade(t, wt("n4", 0.12)), stroke=5)
        K.label(d, "ILLUSTRATION")
    elif t < td:  # the map: down the valleys to villages miles away
        d.rectangle([60, 260, 1020, 1180], fill=(54, 70, 50, 255))
        d.ellipse([200, 360, 380, 480], fill=WATER + (255,))
        T(d, "LAKE NYOS", 330, 36, CREAM, x=290, f="oswald")
        k = smoothstep(tm, td - 0.2, t)
        for path in ([(290, 470), (420, 640), (560, 820), (720, 1000)], [(330, 450), (560, 520), (780, 600), (940, 720)],
                     [(260, 480), (220, 700), (260, 900), (200, 1100)]):
            n = max(2, int(len(path) * k) + 1)
            d.line(path[:n], fill=(220, 220, 220, 200), width=26, joint="curve")
            x, y = path[-1]
            d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=CREAM + (255,))
        T(d, "VILLAGES MILES AWAY", 1100, 56, CREAM, fade(t, tm), stroke=4)
        K.label(d, "STYLIZED MAP")
    else:  # the toll, as estimates
        night(d)
        d.rectangle([60, 360, W - 60, 940], fill=(10, 8, 8, 225))
        v1 = 1700 * np.clip((t - td) / 1.2, 0, 1)
        T(d, f"~{v1:,.0f}", 480, 140, CREAM)
        T(d, "PEOPLE DIED", 590, 50, CREAM, f="oswald")
        tc = wt("n4", 0.85)
        T(d, "THOUSANDS OF CATTLE", 760, 64, (190, 180, 170), fade(t, tc), stroke=3)
        T(d, "ESTIMATES (OFTEN GIVEN AS 1,746)", 880, 34, CREAM, fade(t, td + 0.6), f="oswald")
    return cam(img, t, 4, 0.3)


def s_red(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    k = smoothstep(26.6, 27.3, t)  # a before/after split
    xs = int(W / 2)
    for side, col, lab in ((0, WATER, "BEFORE"), (1, RUST, "AFTER")):
        x0 = 0 if side == 0 else xs
        d.rectangle([x0, 340, x0 + xs, 1180], fill=(34, 44, 36, 255))
        d.ellipse([x0 + 40, 600, x0 + xs - 40, 900], fill=col + (255,))
        T(d, lab, 440, 64, CREAM, fade(t, 26.6 + side * 0.9), x=x0 + xs / 2, stroke=4)
    d.rectangle([xs - 4, 340, xs + 4, 1180], fill=CREAM + (255,))
    if t < 26.6 + 0.9:  # the right side starts blue, then rusts
        d.ellipse([xs + 40, 600, W - 40, 900], fill=WATER + (int(255 * (1 - smoothstep(27.0, 28.6, t))),))
    T(d, "RUSTY RED", 1060, 84, RUST, fade(t, wt("n5", 0.6)), x=xs + xs / 2 - 30, stroke=4)
    K.label(d, "ILLUSTRATION")
    return cam(img, t, 5, 0.3)


def s_pipe(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tp = wt("n6", 0.32)
    if t < tp:  # still seeping in from below
        section(d, t, gas=0.25 + 0.15 * smoothstep(30.3, tp, t))
        for i in range(10):
            ph = (t * 0.6 + i / 10) % 1
            x = 340 + i * 44
            y = 1240 - ph * 260
            d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=(230, 230, 230, 220))
        T(d, "STILL SEEPING IN", 230, 90, CREAM, fade(t, 30.4), stroke=5)
        K.label(d, "CROSS-SECTION · ILLUSTRATION", y=150)
    else:  # a degassing pipe, venting like a fountain
        section(d, t, gas=0.25 * (1 - smoothstep(tp, 36.5, t) * 0.7))
        d.rectangle([W / 2 - 14, 360, W / 2 + 14, 980], fill=(200, 200, 200, 255))
        for i in range(60):
            ph = (t * 1.5 + i / 60) % 1
            x = W / 2 + (i % 2 * 2 - 1) * 160 * ph * np.sin(ph * 3)
            y = 360 - 300 * ph + 200 * ph * ph
            d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(220, 230, 240, int(230 * (1 - ph))))
        if t > wt("n6", 0.62):
            d.rectangle([60, 1010, W - 60, 1200], fill=(10, 8, 8, 210))
            K.timeline(d, 160, 900, 1100, (2001, 2011), [(2001, "1ST PIPE", AMBER), (2011, "+2 MORE", CREAM)],
                       k=smoothstep(wt("n6", 0.62), wt("n6", 0.62) + 1.0, t))
        T(d, "DEGASSING PIPES", 230, 84, AMBER, fade(t, tp), stroke=5)
        K.label(d, "CROSS-SECTION · ILLUSTRATION", y=150)
    return cam(img, t, 6, 0.3)


def s_loop(t):
    img = K.to_img(s_hook(t - 37.1, text=False)).convert("RGB")  # back to the quiet lake at night: the loop
    d = ImageDraw.Draw(img, "RGBA")
    if t < 41.25:
        T(d, "TWICE?", 330, 120, CREAM, fade(t, wt("n7", 0.85)), stroke=6)
    K.wordmark(d, t, 41.25)
    return K.from_img(img)


SCENES = [(0.0, 5.2, s_hook), (5.2, 12.5, s_build), (12.5, 18.8, s_release), (18.8, 26.5, s_spread),
          (26.5, 30.3, s_red), (30.3, 37.1, s_pipe), (37.1, DURATION + 0.01, s_loop)]

if __name__ == "__main__":
    K.main(SCENES, DURATION, s_hook)
