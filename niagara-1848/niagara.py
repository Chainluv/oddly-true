"""NO WAY. — The Day Niagara Falls Stopped (March 29, 1848). About 47.4s, vertical.
CLAUDE.md structure (series tags paused): hook on frame 0, a new visual every 2-3s, looping ending, safe-zone
captions, NO WAY. film grade (dark textured paper, cream type, muted blue water, mustard). The water cuts out at
the end of the first line, the roar returns when the ice dam breaks, and the ending loops to the roaring falls.
Hedged: the duration is "about 30 hours" (estimates run to 40); the riverbed walk is per historical accounts.

    python3 niagara.py out.mp4          render
    python3 niagara.py prefix f1 f2 ... preview frames
    python3 niagara.py thumb out.png    vertical thumbnail
"""
import os
import sys

import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import kit as K  # noqa: E402
from kit import W, H, T, fade, cam, lerp, smoothstep, ease_out, AMBER, RED, CREAM, PAPER, INKC  # noqa: E402

NARR = {"n1": 0.1, "n2": 5.2, "n3": 11.8, "n4": 15.2, "n5": 21.0, "n6": 25.15, "n7": 30.95, "n8": 36.65,
        "n9": 41.15, "n10": 45.5}
DURATION = 47.4
TEXT = {"n1": "IMAGINE WAKING UP NEXT TO NIAGARA FALLS, AND HEARING ABSOLUTELY NOTHING.",
        "n2": "ON MARCH 29, 1848, ONE OF THE WORLD'S MOST FAMOUS WATERFALLS PRACTICALLY STOPPED FLOWING.",
        "n3": "BUT THE WATERFALL ITSELF DIDN'T FREEZE SOLID.",
        "n4": "STRONG WINDS HAD PUSHED HUGE AMOUNTS OF ICE INTO THE MOUTH OF THE NIAGARA RIVER, AT LAKE ERIE.",
        "n5": "THE BLOCKAGE KEPT MOST OF THE WATER FROM EVER REACHING THE FALLS.",
        "n6": "FOR ABOUT 30 HOURS, BY MANY ACCOUNTS, THE FAMILIAR ROAR WAS REPLACED BY AN EERIE SILENCE.",
        "n7": "HISTORICAL ACCOUNTS EVEN DESCRIBE PEOPLE WALKING ACROSS PARTS OF THE EXPOSED RIVERBED.",
        "n8": "EVENTUALLY, THE ICE DAM BROKE APART, AND THE WATER CAME ROARING BACK.",
        "n9": "ONE OF NATURE'S MOST POWERFUL WATERFALLS, SWITCHED OFF BY ICE.",
        "n10": "NO WAY."}
SPOKEN = {"29,": "twenty-ninth", "1848,": "eighteen forty-eight", "30": "thirty"}
KEYWORDS = {"NIAGARA", "FALLS,", "NOTHING.", "29,", "1848,", "STOPPED", "FLOWING.", "DIDN'T", "FREEZE", "WINDS", "ICE",
            "LAKE", "ERIE.", "BLOCKAGE", "30", "HOURS,", "SILENCE.", "WALKING", "RIVERBED.", "ROARING", "BACK.",
            "SWITCHED", "OFF", "WAY."}
K.setup(HERE, NARR, TEXT, SPOKEN, KEYWORDS)
wt = K.word_t
MUSTARD = (214, 168, 58)
WATER, WATER_L, FOAM = (62, 100, 124), (110, 150, 168), (214, 226, 228)
ROCK, ROCK_D = (104, 92, 80), (70, 62, 54)
T_CUT = 3.75          # the water stops (end of "hearing absolutely nothing")
T_BACK = wt("n8", 0.62)   # the roar returns


# ---------------------------------------------------------------- drawing helpers
def flow_at(t):
    """1 = full falls, 0 = dry. Drops hard at T_CUT, returns at T_BACK."""
    if t < T_CUT:
        return 1.0
    if t < T_BACK:
        return 0.04
    return smoothstep(T_BACK, T_BACK + 1.2, t)


def falls(d, t, flow=1.0, people=0.0):
    """Front view of a curved falls: sky, a river above the brink, the curtain, the plunge pool, mist."""
    for y in range(200, 640, 10):
        k = (y - 200) / 440
        d.rectangle([0, y, W, y + 10], fill=(int(lerp(48, 120, k)), int(lerp(56, 126, k)), int(lerp(66, 128, k)), 255))
    d.rectangle([0, 560, W, 640], fill=(40, 52, 40, 255))                                  # far bank trees
    for i in range(14):
        x = i * 82
        d.ellipse([x - 50, 520, x + 50, 600], fill=(40, 52, 40, 255))
    brink = [(x, 700 + 40 * np.sin(np.pi * x / W)) for x in range(0, W + 20, 20)]
    # the river above the brink (or exposed rock when dry)
    d.polygon([(0, 640), (W, 640)] + brink[::-1], fill=(WATER if flow > 0.3 else ROCK) + (255,))
    if flow <= 0.3:
        for i in range(16):  # exposed riverbed boulders
            x, y = (i * 137) % W, 650 + (i * 53) % 50
            d.ellipse([x - 40, y - 14, x + 40, y + 14], fill=ROCK_D + (255,))
    else:
        for i in range(10):  # surface flow lines
            y = 650 + (i * 7) % 50
            x0 = ((t * 300 + i * 117) % (W + 200)) - 100
            d.line([(x0, y), (x0 + 120, y + 6)], fill=FOAM + (int(160 * flow),), width=3)
    # the cliff face
    d.polygon(brink + [(W, 1180), (0, 1180)], fill=ROCK + (255,))
    for i in range(12):
        x = 40 + i * 90
        d.line([(x, 720 + 40 * np.sin(np.pi * x / W)), (x + 20, 1160)], fill=ROCK_D + (255,), width=6)
    # the curtain of water
    if flow > 0.02:
        a = int(255 * min(1, flow * 1.1))
        for x in range(0, W, 12):
            ytop = 700 + 40 * np.sin(np.pi * x / W)
            if flow < 0.3 and (x // 12) % 9:
                continue   # a trickle
            ph = (t * 900 + x * 3.7) % 80
            d.rectangle([x, ytop, x + 10, 1160], fill=WATER_L + (a,))
            for yy in np.arange(ytop + ph, 1160, 80):
                d.rectangle([x, yy, x + 10, yy + 24], fill=FOAM + (int(a * 0.7),))
    # plunge pool and mist
    d.rectangle([0, 1150, W, 1240], fill=(WATER if flow > 0.2 else ROCK_D) + (255,))
    if flow > 0.2:
        for i in range(18):
            x = (i * 71 + t * 40) % W
            r = 70 + (i % 4) * 20
            d.ellipse([x - r, 1120 - r * 0.6, x + r, 1120 + r * 0.6], fill=(220, 228, 230, int(70 * flow)))
    for i in range(int(people * 6)):
        K.person(d, 200 + i * 130, 690, 0.45, (40, 34, 30))


def hook_text(d, a=255):
    a = a / 255
    d.rectangle([0, 220, W, 520], fill=(14, 12, 12, int(215 * a)))
    T(d, "NIAGARA FALLS", 310, 100, CREAM, 255 * a, stroke=6)
    T(d, "WENT SILENT", 430, 116, MUSTARD, 255 * a, stroke=6)


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    falls(d, t, flow_at(t) if text else 1.0)
    if text:
        hook_text(d)
        if t > T_CUT:
            k = smoothstep(T_CUT, T_CUT + 0.15, t)
            d.rectangle([260, 560, W - 260, 640], fill=(14, 12, 12, int(220 * k)))
            T(d, "...SILENCE", 600, 50, CREAM, 255 * k, f="oswald")
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 1, 0.35 if t < T_CUT else 0.05, 1.0 + 0.03 * min(t, 5.0) / 5.0, cy=800)


def s_date(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tb = wt("n2", 0.5)
    if t < tb:  # a calendar page
        d.rectangle([0, 200, W, 1240], fill=(34, 32, 32, 255))
        k = ease_out(smoothstep(5.25, 5.7, t))
        x0, y0 = 240, lerp(-700, 360, k)
        d.rectangle([x0, y0, x0 + 600, y0 + 700], fill=PAPER + (255,))
        d.rectangle([x0, y0, x0 + 600, y0 + 150], fill=(120, 60, 46, 255))
        T(d, "MARCH", y0 + 75, 80, CREAM, x=x0 + 300)
        T(d, "29", y0 + 360, 280, INKC, x=x0 + 300)
        T(d, "1848", y0 + 590, 80, (120, 60, 46), x=x0 + 300)
        K.label(d, "ILLUSTRATION", y=170)
    else:  # the dry falls, with a flow gauge
        falls(d, t, 0.04)
        d.rectangle([100, 260, 980, 420], fill=(14, 12, 12, 210))
        T(d, "FLOW OVER THE FALLS", 300, 44, CREAM, f="oswald")
        k = smoothstep(tb, tb + 1.5, t)
        d.rectangle([160, 350, 920, 390], outline=CREAM + (255,), width=3)
        d.rectangle([164, 354, 164 + 752 * (1 - 0.96 * k), 386], fill=WATER_L + (255,))
        T(d, "A TRICKLE", 470, 70, MUSTARD, 255 * smoothstep(tb + 1.0, tb + 1.4, t), stroke=4)
        K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 2, 0.1)


def s_myth(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=(34, 32, 32, 255))
    cx, cy = W / 2, 700  # a big ice block, crossed out
    d.rounded_rectangle([cx - 240, cy - 240, cx + 240, cy + 240], 40, fill=(180, 210, 222, 230))
    d.line([(cx - 160, cy - 120), (cx - 40, cy - 190)], fill=(240, 248, 250, 255), width=14)
    T(d, "FROZE SOLID?", 330, 90, CREAM, fade(t, 11.85), stroke=5)
    k = smoothstep(wt("n3", 0.55), wt("n3", 0.75), t)
    if k > 0:
        d.line([(cx - 300, cy - 300), (cx - 300 + 600 * k, cy - 300 + 600 * k)], fill=RED + (255,), width=22)
        d.line([(cx + 300, cy - 300), (cx + 300 - 600 * k, cy - 300 + 600 * k)], fill=RED + (255,), width=22)
        T(d, "NO", 1060, 120, RED, 255 * k, stroke=5)
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 3, 0.15)


# the stylized diagram: Lake Erie at the bottom, the river runs north (up) to the falls and Lake Ontario
RIVER = [(560, 1020), (590, 900), (560, 800), (600, 700), (570, 600), (600, 500), (580, 400), (570, 330)]
FALLS_Y = 520


def diagram(d, t, ice=0.0, dry=0.0, brk=0.0):
    d.rectangle([40, 240, W - 40, 1200], fill=(46, 54, 44, 255))
    d.rounded_rectangle([120, 1000, 1000, 1180], 60, fill=WATER + (255,))                   # Lake Erie
    d.rounded_rectangle([200, 250, 980, 340], 40, fill=WATER + (255,))                     # Lake Ontario
    wat = tuple(int(lerp(a, b, dry)) for a, b in zip(WATER, ROCK)) + (255,)
    d.line(RIVER, fill=wat, width=54, joint="curve")
    d.line([(520, FALLS_Y), (660, FALLS_Y)], fill=CREAM + (255,), width=8)                 # the falls
    T(d, "LAKE ERIE", 1110, 46, CREAM, x=380, f="oswald")
    T(d, "LAKE ONTARIO", 295, 40, CREAM, x=420, f="oswald")
    T(d, "BUFFALO", 960, 32, CREAM, x=780, f="oswald")
    T(d, "THE FALLS", FALLS_Y, 36, MUSTARD, x=800, f="oswald", stroke=2)
    T(d, "NIAGARA RIVER", 760, 32, CREAM, x=330, f="oswald")
    rng = np.random.default_rng(3)
    for i in range(int(40 * ice)):  # ice floes jamming the river mouth
        x = 560 + rng.normal(0, 70) * (1 - brk) + rng.normal(0, 220) * brk
        y = 1010 + rng.normal(0, 30) - 60 * (1 - brk) * (i % 3) / 3 + 120 * brk
        d.polygon([(x - 22, y - 10), (x + 8, y - 18), (x + 24, y + 6), (x - 6, y + 16)], fill=(226, 236, 240, 255))


def s_cause(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    ice = smoothstep(16.0, 19.5, t)
    dry = smoothstep(21.2, 23.8, t)
    diagram(d, t, ice=ice, dry=dry)
    if t < 21.0:  # wind arrows pushing the ice
        for i in range(4):
            y = 1060 + (i % 2) * 60
            x = ((t * 260 + i * 260) % 700) + 80
            d.line([(x, y), (x + 120, y - 20)], fill=MUSTARD + (255,), width=8)
            d.polygon([(x + 120, y - 34), (x + 150, y - 24), (x + 124, y - 6)], fill=MUSTARD + (255,))
        d.rectangle([100, 360, 980, 450], fill=(14, 12, 12, 210))
        T(d, "STRONG WINDS PUSH THE ICE IN", 405, 44, CREAM, fade(t, 15.3), f="oswald")
    else:
        d.rectangle([100, 360, 980, 450], fill=(14, 12, 12, 210))
        T(d, "ICE DAM: THE RIVER RUNS DRY", 405, 44, MUSTARD, fade(t, 21.05), f="oswald")
        K.stamp(d, "BLOCKED", 800, 870, 60, RED, smoothstep(21.2, 21.45, t))
    K.label(d, "STYLIZED DIAGRAM · NOT TO SCALE", y=170)
    return cam(img, t, 4, 0.12)


def s_hours(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    falls(d, t, 0.04)
    d.rectangle([0, 200, W, 1240], fill=(14, 12, 12, 150))
    v = 30 * smoothstep(25.3, 28.0, t)
    T(d, f"~{v:.0f}", 620, 300, CREAM, stroke=8)
    T(d, "HOURS", 830, 130, MUSTARD, fade(t, 25.4), stroke=6)
    cx, cy, r = W / 2, 1040, 80  # a ticking clock
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=CREAM + (255,), width=6)
    g = t * 4.0
    d.line([(cx, cy), (cx + 60 * np.sin(g), cy - 60 * np.cos(g))], fill=MUSTARD + (255,), width=6)
    d.line([(cx, cy), (cx + 40 * np.sin(g / 12), cy - 40 * np.cos(g / 12))], fill=CREAM + (255,), width=8)
    T(d, "OF SILENCE · ESTIMATES RUN TO 40", 1180, 32, CREAM, fade(t, 26.5), f="oswald", stroke=2)
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 5, 0.05)


def s_walk(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=ROCK + (255,))       # close on the exposed riverbed
    rng = np.random.default_rng(9)
    for i in range(46):
        x, y, r = rng.uniform(0, W), rng.uniform(260, 1220), rng.uniform(30, 90)
        d.ellipse([x - r, y - r * 0.5, x + r, y + r * 0.5], fill=ROCK_D + (255,))
        d.ellipse([x - r * 0.7, y - r * 0.45, x + r * 0.4, y - r * 0.05], fill=(130, 118, 104, 255))
    for i in range(9):  # shallow pools
        x, y = (i * 233) % W, 300 + (i * 151) % 880
        d.ellipse([x - 90, y - 20, x + 90, y + 20], fill=WATER + (200,))
    for i in range(5):  # people walking across, left to right
        x = ((t - 31.0) * 110 + i * 210) % (W + 200) - 100
        y = 760 + (i % 3) * 120
        K.person(d, x, y, 0.9, (36, 30, 26))
    d.rectangle([60, 240, W - 60, 340], fill=(14, 12, 12, 210))
    T(d, "WALKING THE RIVERBED", 290, 60, CREAM, stroke=3)
    T(d, "PER HISTORICAL ACCOUNTS", 1180, 34, MUSTARD, fade(t, 31.3), f="oswald", stroke=2)
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 6, 0.15)


def s_back(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    if t < wt("n8", 0.45):  # the ice dam breaks on the diagram
        diagram(d, t, ice=1.0, dry=1.0 - smoothstep(37.4, 38.4, t), brk=smoothstep(36.8, 38.2, t))
        K.label(d, "STYLIZED DIAGRAM · NOT TO SCALE", y=170)
        d.rectangle([100, 360, 980, 450], fill=(14, 12, 12, 210))
        T(d, "THE ICE DAM BREAKS", 405, 50, MUSTARD, f="oswald")
        return cam(img, t, 7, 0.2)
    falls(d, t, flow_at(t))
    if t > T_BACK:
        k = smoothstep(T_BACK, T_BACK + 0.3, t)
        d.rectangle([140, 260, W - 140, 380], fill=(14, 12, 12, int(210 * k)))
        T(d, "THE ROAR RETURNS", 320, 64, CREAM, 255 * k, stroke=3)
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 7, 0.3 if t > T_BACK else 0.05)


def s_loop(t):
    img = K.to_img(s_hook(1.0 + (t - 41.15) * 0.3, text=False)).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    if t < NARR["n10"]:
        hook_text(d, 255 * fade(t, 41.2))
        k = smoothstep(wt("n9", 0.55), wt("n9", 0.7), t)
        d.rectangle([200, 560, W - 200, 640], fill=(14, 12, 12, int(220 * k)))
        T(d, "SWITCHED OFF BY ICE", 600, 46, CREAM, 255 * k, f="oswald")
    K.wordmark(d, t, NARR["n10"])
    return K.from_img(img)


SCENES = [(0.0, 5.2, s_hook), (5.2, 11.8, s_date), (11.8, 15.2, s_myth), (15.2, 25.15, s_cause),
          (25.15, 30.95, s_hours), (30.95, 36.65, s_walk), (36.65, 41.15, s_back), (41.15, DURATION + 0.01, s_loop)]


def thumbnail(out):
    from common import grade, to_img
    K._init()
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 0, W, H], fill=(34, 32, 32, 255))
    for side, fl in ((0, 1.0), (1, 0.04)):
        sub = K.to_img(K.from_img(img)).copy()
        sd = ImageDraw.Draw(sub, "RGBA")
        falls(sd, 0.3, fl)
        img.paste(sub.crop((side * W // 2, 200, side * W // 2 + W // 2, 1240)), (side * W // 2, 760))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([W // 2 - 4, 760, W // 2 + 4, 1800], fill=CREAM + (255,))
    for side, lab in ((0, "NORMAL"), (1, "MARCH 1848")):
        d.rectangle([side * W // 2 + 40, 1650, side * W // 2 + W // 2 - 40, 1740], fill=(14, 12, 12, 220))
        T(d, lab, 1695, 50, CREAM if side == 0 else MUSTARD, x=side * W // 2 + W // 4)
    d.rectangle([0, 200, W, 700], fill=(14, 12, 12, 230))
    T(d, "NIAGARA FALLS", 340, 140, CREAM, stroke=8)
    T(d, "STOPPED?!", 560, 190, MUSTARD, stroke=8)
    d.rectangle([150, 1820, W - 150, 1900], fill=(14, 12, 12, 220))
    T(d, "MARCH 29, 1848 · ~30 HOURS", 1860, 44, CREAM, f="oswald")
    K.label(d, "ILLUSTRATION", y=150)
    g = grade(K.from_img(img), 0, 0.0, keep_color=0.6, grain=0.05, flicker=0.0, dust=True)
    to_img(g).convert("RGB").save(out)


if __name__ == "__main__":
    if sys.argv[1] == "thumb":
        thumbnail(sys.argv[2])
    else:
        K.main(SCENES, DURATION, s_hook)
