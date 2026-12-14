"""NO WAY. — The Night Almost 1.5 Million Balloons Fell From the Sky (Cleveland's Balloonfest '86). 44s, vertical.
CLAUDE.md structure (series tags paused): hook on frame 0, a new visual every 2-3s, looping ending, safe-zone
captions, NO WAY. film grade. Skyline, square, map, horse and boats are generic illustrations; no logos.
Two men died: the search scene is kept sober. Built on shorts-kit."""
import os
import sys

import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import kit as K  # noqa: E402
from kit import W, H, T, fade, cam, lerp, smoothstep, ease_out, ease_in_out, AMBER, RED, CREAM, PAPER, INKC  # noqa: E402

DURATION = 44.0
NARR = {"n1": 0.1, "n2": 5.35, "n3": 11.95, "n4": 18.55, "n5": 24.5, "n6": 31.45, "n7": 36.8, "n8": 42.3}
TEXT = {"n1": "IN 1986, CLEVELAND RELEASED ALMOST 1.5 MILLION BALLOONS. AT ONCE.",
        "n2": "IT WAS A CHARITY WORLD RECORD ATTEMPT. VOLUNTEERS FILLED THEM UNDER A GIANT NET OVER THE CITY'S MAIN SQUARE.",
        "n3": "AT 1:50 PM, THE NET OPENED. THEN A STORM FRONT ROLLED IN, AND THE RAIN PUSHED THE BALLOONS BACK DOWN.",
        "n4": "THEY COVERED LAKE ERIE. THEY SHUT DOWN AN AIRPORT RUNWAY. A FARMER SAID THEY SPOOKED HER PRIZE HORSES.",
        "n5": "AND TWO FISHERMEN WERE MISSING ON THE LAKE. THE COAST GUARD SAID THE BALLOONS MADE THE SEARCH HARDER. "
              "BOTH MEN WERE LATER FOUND DEAD.",
        "n6": "THE LAWSUITS RAN INTO THE MILLIONS. ONE WIDOW SUED FOR $3.2 MILLION.",
        "n7": "AND THE FUNDRAISER ITSELF? IT LOST MONEY. ALL FROM ALMOST 1.5 MILLION BALLOONS.",
        "n8": "NO WAY."}
SPOKEN = {"1986,": "nineteen eighty-six", "1.5": "one and a half", "1:50": "one fifty", "PM,": "p m",
          "$3.2": "three point two"}
KEYWORDS = {"1986,", "1.5", "MILLION", "BALLOONS.", "ONCE.", "WORLD", "RECORD", "NET", "OPENED.", "STORM", "DOWN.",
            "LAKE", "ERIE.", "RUNWAY.", "HORSES.", "TWO", "FISHERMEN", "DEAD.", "LAWSUITS", "$3.2", "LOST", "MONEY.",
            "WAY."}
K.setup(HERE, NARR, TEXT, SPOKEN, KEYWORDS)
wt = K.word_t
PALETTE = [(220, 60, 50), (240, 180, 40), (60, 130, 210), (70, 170, 90), (230, 110, 170), (245, 240, 230), (150, 90, 200)]
RNG = np.random.default_rng(11)
BX, BY, BC, BS = RNG.uniform(-60, W + 60, 420), RNG.uniform(0, 1, 420), RNG.integers(0, 7, 420), RNG.uniform(0.7, 1.3, 420)


def balloon(d, x, y, s=1.0, c=(220, 60, 50), a=255, string=True):
    r = 16 * s
    d.ellipse([x - r, y - r * 1.2, x + r, y + r * 1.2], fill=c + (int(a),))
    d.ellipse([x - r * 0.45, y - r * 0.9, x - r * 0.1, y - r * 0.4], fill=(255, 255, 255, int(a * 0.5)))
    if string:
        d.line([(x, y + r * 1.2), (x + 4 * s, y + r * 2.6)], fill=(230, 230, 230, int(a * 0.6)), width=2)


def swarm(d, t, rise=1.0, top=0, bottom=1200, n=420, speed=120, a=255, sink=False):
    """A sky full of balloons: rising (or sinking) with a little sway."""
    span = bottom - top
    for i in range(n):
        ph = (BY[i] + (-1 if sink else 1) * t * speed / span * BS[i]) % 1
        y = bottom - ph * span if not sink else top + ph * span
        x = BX[i] + 18 * np.sin(t * 1.5 + i)
        balloon(d, x, y, BS[i] * rise, PALETTE[BC[i]], a)


def skyline(d, y=1200, col=(30, 26, 30)):
    xs = [0, 90, 160, 250, 330, 380, 470, 560, 620, 700, 790, 860, 950, 1010, W]
    hs = [180, 260, 210, 380, 300, 520, 340, 430, 260, 300, 210, 350, 240, 180]
    for i, h in enumerate(hs):
        d.rectangle([xs[i], y - h, xs[i + 1] - 8, y], fill=col + (255,))
        for wy in range(int(y - h + 24), int(y - 20), 40):
            for wx in range(xs[i] + 14, xs[i + 1] - 20, 28):
                d.rectangle([wx, wy, wx + 10, wy + 16], fill=(70, 64, 60, 255))
    d.rectangle([0, y, W, H], fill=(40, 36, 36, 255))


def sky(d, top=(110, 150, 190), bot=(200, 200, 190), dark=0.0):
    for y in range(0, 1220, 10):
        k = y / 1220
        c = tuple(int(lerp(lerp(a, b, k), 40, dark)) for a, b in zip(top, bot))
        d.rectangle([0, y, W, y + 10], fill=c + (255,))


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    sky(d)
    swarm(d, t + 6.0)
    skyline(d)
    if text:  # on screen from frame 0
        d.rectangle([0, 220, W, 500], fill=(10, 8, 8, 210))
        T(d, "1.5 MILLION BALLOONS", 310, 92, CREAM, stroke=6)
        T(d, "(ALMOST) RELEASED AT ONCE", 430, 60, AMBER, stroke=4)
        if t > 2.7:
            K.counter_box(d, "CLEVELAND, 1986", 640, 64, CREAM, a=255 * fade(t, 2.7))
    return cam(img, t, 1, 0.3, 1.0 + 0.04 * min(t, 5.35) / 5.35, cy=700)


def s_net(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tn = 8.0
    if t < tn:  # a record attempt for charity
        sky(d, dark=0.5)
        k = ease_out(np.clip((t - 5.4) / 0.6, 0, 1))
        d.ellipse([W / 2 - 230 * k, 640 - 230 * k, W / 2 + 230 * k, 640 + 230 * k], fill=AMBER + (255,), outline=CREAM + (255,), width=8)
        T(d, "WORLD", 600, int(80 * k) + 1, (40, 28, 16))
        T(d, "RECORD?", 690, int(80 * k) + 1, (40, 28, 16))
        T(d, "A CHARITY FUNDRAISER", 1000, 60, CREAM, fade(t, 6.0), stroke=4)
    else:  # the giant net over the square, filling up
        sky(d)
        skyline(d, 1200, (60, 54, 56))
        d.rectangle([60, 1060, W - 60, 1200], fill=(90, 86, 80, 255))
        k = smoothstep(tn, 11.9, t)
        top = lerp(1040, 560, k)
        for i in range(int(380 * k) + 20):
            x = 80 + (i * 53) % (W - 160)
            y = 1040 - ((i * 97) % 1000) / 1000 * (1040 - top)
            balloon(d, x, y, 0.9, PALETTE[i % 7], string=False)
        d.rectangle([60, top - 30, W - 60, 1060], outline=CREAM + (220,), width=4)
        for x in range(60, W - 40, 40):
            d.line([(x, top - 30), (x, 1060)], fill=CREAM + (90,), width=2)
        for y in np.arange(top - 30, 1060, 40):
            d.line([(60, y), (W - 60, y)], fill=CREAM + (90,), width=2)
        for i in range(9):
            K.person(d, 120 + i * 105, 1190, 0.55, (30, 26, 26))
        T(d, "UNDER A GIANT NET", 300, 76, CREAM, fade(t, tn), stroke=5)
        K.label(d, "ILLUSTRATION")
    return cam(img, t, 2, 0.3)


def s_release(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    ts = wt("n3", 0.38)
    if t < ts:  # 1:50 PM, the net opens and they rise
        sky(d)
        swarm(d, (t - 11.95) * 2.2, speed=260)
        skyline(d)
        T(d, "1:50 PM", 330, 120, CREAM, stroke=6)
    else:  # the storm front pushes them back down
        k = smoothstep(ts, ts + 1.5, t)
        sky(d, dark=0.65 * k)
        for i in range(8):  # storm clouds rolling in
            x = lerp(-300, 60, k) + i * 150
            d.ellipse([x - 160, 120 + (i % 3) * 40, x + 160, 340 + (i % 3) * 40], fill=(60, 60, 66, 255))
        swarm(d, t, sink=True, top=300, speed=160)
        for i in range(70):  # rain
            x = (i * 151 + t * 900) % W
            y = (i * 263 + t * 1400) % 1100 + 300
            d.line([(x, y), (x - 14, y + 44)], fill=(200, 210, 230, int(160 * k)), width=3)
        skyline(d)
        T(d, "STORM FRONT", 470, 96, CREAM, fade(t, ts), stroke=6)
        for x in (220, 860):
            d.polygon([(x - 40, 600), (x + 40, 600), (x, 680)], fill=RED + (int(255 * k),))
            d.rectangle([x - 14, 540, x + 14, 600], fill=RED + (int(255 * k),))
    return cam(img, t, 3, 0.5)


def horse(d, x, by, s, col):
    c = col + (255,)
    d.ellipse([x - 120 * s, by - 230 * s, x + 120 * s, by - 130 * s], fill=c)  # body
    for dx in (-90, -50, 60, 100):
        d.rectangle([x + dx * s - 10 * s, by - 150 * s, x + dx * s + 10 * s, by], fill=c)
    d.polygon([(x + 90 * s, by - 210 * s), (x + 150 * s, by - 330 * s), (x + 190 * s, by - 310 * s), (x + 130 * s, by - 180 * s)], fill=c)
    d.ellipse([x + 140 * s, by - 350 * s, x + 230 * s, by - 290 * s], fill=c)  # head, rearing up
    d.line([(x - 120 * s, by - 200 * s), (x - 180 * s, by - 120 * s)], fill=c, width=int(18 * s))


def s_chaos(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tr, th = wt("n4", 0.25), wt("n4", 0.56)
    if t < tr:  # the lakefront map, the lake filling with balloons
        d.rectangle([60, 260, 1020, 1180], fill=(40, 70, 100, 255))
        d.polygon([(60, 900), (300, 860), (520, 880), (760, 840), (1020, 870), (1020, 1180), (60, 1180)], fill=(90, 84, 70, 255))
        T(d, "LAKE ERIE", 360, 60, CREAM, stroke=3)
        T(d, "CLEVELAND", 1060, 44, CREAM, f="oswald")
        k = smoothstep(18.6, tr, t)
        for i in range(int(300 * k)):
            ang, rr = i * 2.4, 40 + (i * 7.3) % 520 * k
            x, y = 540 + rr * np.cos(ang), 860 - abs(rr * np.sin(ang)) * 1.05
            if y > 280:
                d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=PALETTE[i % 7] + (255,))
        r = (t * 300) % 500
        d.ellipse([540 - r, 860 - r, 540 + r, 860 + r], outline=AMBER + (int(200 * (1 - r / 500)),), width=5)
        K.label(d, "STYLIZED MAP")
    elif t < th:  # the runway
        sky(d, dark=0.4)
        d.polygon([(380, 1200), (700, 1200), (600, 620), (480, 620)], fill=(60, 60, 64, 255))
        for i in range(8):
            y = 640 + i * 70
            d.rectangle([536, y, 544, y + 36], fill=(230, 230, 220, 255))
        for i in range(90):
            x, y = 380 + (i * 37) % 340, 640 + (i * 59) % 560
            balloon(d, x + (y - 640) * 0.0, y, 0.6 + (y - 640) / 900, PALETTE[i % 7], string=False)
        K.stamp(d, "RUNWAY CLOSED", W / 2, 400, 90, RED, smoothstep(tr + 0.2, tr + 0.5, t))
        K.label(d, "ILLUSTRATION")
    else:  # spooked horses
        sky(d, dark=0.3)
        d.rectangle([0, 1000, W, 1220], fill=(90, 110, 60, 255))
        for x in range(0, W, 110):
            d.line([(x, 940), (x, 1010)], fill=(80, 60, 40, 255), width=8)
        d.line([(0, 960), (W, 960)], fill=(80, 60, 40, 255), width=5)
        cx, cy = W / 2, 760  # a horseshoe
        d.arc([cx - 190, cy - 210, cx + 190, cy + 210], 150, 390, fill=(52, 46, 44, 255), width=70)
        for g in (165, 200, 235, 305, 340, 375):
            a_ = np.deg2rad(g)
            d.ellipse([cx + 155 * np.cos(a_) - 9, cy + 175 * np.sin(a_) - 9, cx + 155 * np.cos(a_) + 9, cy + 175 * np.sin(a_) + 9], fill=(200, 190, 170, 255))
        swarm(d, t, n=60, top=300, bottom=1000, sink=True, speed=200)
        T(d, "SPOOKED HORSES", 320, 90, CREAM, fade(t, th), stroke=5)
        T(d, "PER THE OWNER'S LAWSUIT", 420, 40, AMBER, fade(t, th + 0.3), f="oswald")
        K.label(d, "ILLUSTRATION")
    return cam(img, t, 4, 0.4)


def s_search(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tc, td = wt("n5", 0.27), wt("n5", 0.72)
    for y in range(240, 1220, 10):  # grey lake from above
        d.rectangle([0, y, W, y + 10], fill=(46, 58, 66, 255))
    rng = np.random.default_rng(4)
    vis = 1.0 if t < td else 1 - smoothstep(td, td + 1.5, t) * 0.7
    for i in range(500):
        x, y = rng.uniform(0, W), rng.uniform(260, 1200)
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=PALETTE[i % 7] + (int(200 * vis),))
    if t > tc and t < td:  # a searchlight sweeping
        ang = np.sin((t - tc) * 1.2) * 0.6
        cx, cy = W / 2 + 380 * np.sin(ang), 760 + 200 * np.cos(ang * 2)
        d.ellipse([cx - 160, cy - 110, cx + 160, cy + 110], fill=(255, 250, 220, 90))
        d.rectangle([0, 260, W, 440], fill=(10, 8, 8, 210))
        T(d, "COAST GUARD SEARCH", 320, 70, CREAM, fade(t, tc), stroke=4)
        T(d, "HAMPERED BY BALLOONS, PER THE COAST GUARD", 400, 34, AMBER, fade(t, tc + 0.3), f="oswald")
    elif t <= tc:
        d.rectangle([0, 260, W, 400], fill=(10, 8, 8, 210))
        T(d, "2 FISHERMEN MISSING", 330, 80, CREAM, fade(t, 24.6), stroke=5)
    else:
        d.rectangle([0, 0, W, H], fill=(8, 6, 6, int(170 * smoothstep(td, td + 0.6, t))))
        T(d, "BOTH WERE LATER", 640, 70, CREAM, fade(t, td + 0.2), stroke=4)
        T(d, "FOUND DEAD", 760, 110, CREAM, fade(t, td + 0.4), stroke=5)
    K.label(d, "ILLUSTRATION")
    return cam(img, t, 5, 0.3)


def s_suits(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tw = wt("n6", 0.45)
    n = int(np.clip((t - 31.5) / 1.6, 0, 1) * 9)
    for i in range(n):  # stacks of lawsuits
        x, y = 160 + (i % 3) * 280, 1150 - (i // 3) * 70
        d.rectangle([x, y - 60, x + 240, y], fill=PAPER + (255,), outline=INKC + (255,), width=3)
        T(d, "LAWSUIT", y - 30, 30, INKC, x=x + 120, f="oswald")
    T(d, "LAWSUITS", 300, 110, CREAM, stroke=6)
    if t > tw:
        v = 3_200_000 * (1 - (1 - np.clip((t - tw) / 1.4, 0, 1)) ** 3)
        K.counter_box(d, f"${v:,.0f}", 600, 110, AMBER, sub="ONE WIDOW'S LAWSUIT (SETTLED, TERMS UNDISCLOSED)")
    return cam(img, t, 6, 0.3)


def s_loss(t):
    if t < 41.0:
        img = K.base()
        d = ImageDraw.Draw(img, "RGBA")
        tl = wt("n7", 0.4)
        d.line([(120, 800), (960, 800)], fill=CREAM + (160,), width=3)  # break-even line
        T(d, "BREAK-EVEN", 770, 30, CREAM, x=860, f="oswald")
        k = smoothstep(36.9, tl + 0.8, t)
        pts = [(120 + u * 840, 800 - 220 * np.sin(u * 2.4) + 380 * max(0, u - 0.5) ** 1.5 * 2) for u in np.linspace(0, k, 50)]
        if len(pts) > 1:
            d.line(pts, fill=(RED if t > tl else AMBER) + (255,), width=10, joint="curve")
        T(d, "THE FUNDRAISER", 330, 80, CREAM, stroke=5)
        if t > tl:
            K.stamp(d, "LOST MONEY", W / 2, 500, 100, RED, smoothstep(tl, tl + 0.25, t))
        K.label(d, "ILLUSTRATION · NOT TO SCALE")
        return cam(img, t, 7, 0.3)
    img = K.to_img(s_hook(t - 41.0 + 0.0, text=False)).convert("RGB")  # back to the sky full of balloons: the loop
    d = ImageDraw.Draw(img, "RGBA")
    if t < 42.3:
        d.rectangle([0, 220, W, 500], fill=(10, 8, 8, int(210 * fade(t, 41.0))))
        T(d, "1.5 MILLION BALLOONS", 310, 92, CREAM, fade(t, 41.0), stroke=6)
    K.wordmark(d, t, 42.3)
    return K.from_img(img)


SCENES = [(0.0, 5.35, s_hook), (5.35, 11.95, s_net), (11.95, 18.55, s_release), (18.55, 24.5, s_chaos),
          (24.5, 31.45, s_search), (31.45, 36.8, s_suits), (36.8, DURATION + 0.01, s_loss)]

if __name__ == "__main__":
    K.main(SCENES, DURATION, s_hook)
