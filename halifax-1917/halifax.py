"""NO WAY. — The Ship That Exploded and Destroyed a City (Halifax Explosion, December 6, 1917). 44s, vertical.
CLAUDE.md structure (series tags paused): hook on frame 0, a new visual every 2-4s, looping ending, safe-zone
captions, NO WAY. film grade. Serious tone: about 2,000 people died. No victims are depicted; casualties are shown as
labeled estimates. The harbour map is stylized; ships and crowds are generic silhouettes. Built on shorts-kit."""
import os
import sys

import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import kit as K  # noqa: E402
from kit import W, H, T, fade, pop, cam, lerp, smoothstep, ease_out, ease_in_out, AMBER, RED, CREAM, PAPER, INKC  # noqa: E402

DURATION = 44.0
NARR = {"n1": 0.1, "n2": 3.6, "n3": 12.25, "n4": 20.0, "n5": 23.6, "n6": 31.15, "n7": 35.25, "n8": 42.3}
TEXT = {"n1": "A SHIP EXPLODED AND WIPED OUT PART OF A CITY.",
        "n2": "DECEMBER 6TH, 1917. HALIFAX, CANADA. A FRENCH CARGO SHIP, THE MONT-BLANC, IS CARRYING ABOUT 6 MILLION "
              "POUNDS OF EXPLOSIVES.",
        "n3": "IN THE HARBOR, IT COLLIDES WITH ANOTHER SHIP, THE IMO. FIRE BREAKS OUT. THE CREW ABANDONS SHIP. CROWDS "
              "GATHER TO WATCH IT BURN.",
        "n4": "JUST AFTER 9 A.M., IT EXPLODES.",
        "n5": "IT WAS ONE OF THE LARGEST EXPLOSIONS BEFORE THE ATOMIC BOMB. ABOUT 2,000 PEOPLE DIED. AROUND 9,000 WERE "
              "INJURED.",
        "n6": "WITHIN HOURS, A RELIEF TRAIN LEFT BOSTON FOR HALIFAX.",
        "n7": "THE NEXT YEAR, HALIFAX SENT BOSTON A CHRISTMAS TREE TO SAY THANK YOU. AND NOVA SCOTIA STILL SENDS ONE, "
              "EVERY YEAR.",
        "n8": "NO WAY."}
SPOKEN = {"6TH,": "sixth", "1917.": "nineteen seventeen", "6": "six", "MONT-BLANC,": "mont blanc", "9": "nine",
          "A.M.,": "a m", "2,000": "two thousand", "9,000": "nine thousand"}
KEYWORDS = {"EXPLODED", "CITY.", "1917.", "HALIFAX,", "6", "MILLION", "EXPLOSIVES.", "COLLIDES", "FIRE", "WATCH",
            "BURN.", "EXPLODES.", "LARGEST", "2,000", "DIED.", "9,000", "RELIEF", "TRAIN", "BOSTON", "CHRISTMAS", "TREE",
            "THANK", "EVERY", "YEAR.", "WAY."}
K.setup(HERE, NARR, TEXT, SPOKEN, KEYWORDS)
wt = K.word_t
SEA, LAND = (40, 58, 70), (86, 78, 64)
T_BOOM = 21.4


def ship(d, x, y, s=1.0, col=(40, 38, 36), a=255, smoke=0.0, fire=0.0, t=0.0):
    c = col + (int(a),)
    d.polygon([(x - 200 * s, y), (x + 220 * s, y), (x + 180 * s, y + 50 * s), (x - 170 * s, y + 50 * s)], fill=c)
    d.rectangle([x - 40 * s, y - 70 * s, x + 50 * s, y], fill=c)
    d.rectangle([x - 10 * s, y - 140 * s, x + 16 * s, y - 70 * s], fill=c)
    d.line([(x - 130 * s, y), (x - 130 * s, y - 130 * s)], fill=c, width=max(2, int(6 * s)))
    d.line([(x + 130 * s, y), (x + 130 * s, y - 120 * s)], fill=c, width=max(2, int(6 * s)))
    rng = np.random.default_rng(int(t * 8) + 3)
    for i in range(int(14 * fire)):
        fx, fy = x - 120 * s + rng.uniform(0, 240 * s), y - rng.uniform(0, 60 * s)
        r = rng.uniform(14, 34) * s
        fl = r * (2.2 + 0.6 * np.sin(t * 9 + i))
        d.polygon([(fx - r, fy), (fx, fy - fl), (fx + r, fy)], fill=(250, int(rng.integers(100, 190)), 50, 210))
    for i in range(int(12 * smoke)):
        ph = (t * 0.25 + i / 12) % 1
        sx, sy = x + 20 * s + 140 * ph * s, y - 140 * s - 600 * ph * s
        r = (30 + 90 * ph) * s
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(60, 56, 54, int(160 * (1 - ph))))


def harbor_map(d, a=255):
    """Stylized Halifax Harbour: Halifax on the left, Dartmouth on the right, the Narrows up to Bedford Basin."""
    d.rectangle([60, 260, 1020, 1180], fill=SEA + (int(a),))
    d.polygon([(60, 260), (430, 260), (470, 560), (420, 820), (360, 1180), (60, 1180)], fill=LAND + (int(a),))
    d.polygon([(1020, 260), (640, 260), (580, 560), (640, 820), (760, 1180), (1020, 1180)], fill=LAND + (int(a),))
    T(d, "HALIFAX", 980, 40, CREAM, a, x=220, f="oswald")
    T(d, "DARTMOUTH", 980, 40, CREAM, a, x=880, f="oswald")
    T(d, "THE NARROWS", 520, 30, CREAM, a, x=525, f="oswald")
    T(d, "BEDFORD BASIN", 300, 30, CREAM, a, x=530, f="oswald")
    d.rectangle([60, 260, 1020, 1180], outline=CREAM + (int(a * 0.5),), width=3)
    K.label(d, "STYLIZED MAP")


BLAST = (500, 620)


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(600, 1250, 8):  # cold winter harbour
        k = (y - 600) / 650
        d.rectangle([0, y, W, y + 8], fill=(int(lerp(70, 30, k)), int(lerp(84, 44, k)), int(lerp(96, 56, k)), 255))
    for i in range(14):  # far shore houses
        x = 20 + i * 76
        d.rectangle([x, 560, x + 54, 610], fill=(60, 54, 48, 255))
        d.polygon([(x - 6, 560), (x + 27, 530), (x + 60, 560)], fill=(70, 50, 44, 255))
    ship(d, 560, 900, 1.6, smoke=0.6, t=t)
    if text:  # on screen from frame 0
        d.rectangle([0, 220, W, 500], fill=(10, 8, 8, 200))
        T(d, "A SHIP EXPLODED", 300, 100, CREAM, stroke=6)
        T(d, "AND WIPED OUT PART OF A CITY", 420, 60, AMBER, stroke=4)
    return cam(img, t, 1, 0.3, 1.0 + 0.03 * min(t, 3.4) / 3.4, cy=800)


def s_cargo(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tc = wt("n2", 0.4)
    if t < tc:
        d.rectangle([340, 340, 740, 740], fill=(236, 226, 205, 255))
        d.rectangle([340, 340, 740, 440], fill=RED + (255,))
        T(d, "DECEMBER", 390, 50, CREAM)
        T(d, "6", 590, 200, (30, 24, 20))
        T(d, "1917", 860, 100, AMBER, fade(t, 3.7, 0.2), stroke=5)
        T(d, "HALIFAX, CANADA", 980, 64, CREAM, fade(t, 5.6), stroke=4)
    else:  # the Mont-Blanc's hold
        d.polygon([(100, 700), (980, 700), (900, 1000), (180, 1000)], fill=(50, 46, 42, 255), outline=CREAM + (200,))
        n = int(np.clip((t - tc) / 2.4, 0, 1) * 30)
        for i in range(n):
            c, r = i % 10, i // 10
            d.rectangle([200 + c * 68, 900 - r * 64, 256 + c * 68, 950 - r * 64], fill=(150, 110, 60, 255), outline=(60, 40, 20, 255))
        T(d, "MONT-BLANC", 380, 90, CREAM, stroke=5)
        T(d, "FRENCH CARGO SHIP", 470, 40, CREAM, f="oswald")
        v = 6_000_000 * (1 - (1 - np.clip((t - tc) / 2.4, 0, 1)) ** 3)
        K.counter_box(d, f"{v:,.0f} LBS", 600, 76, AMBER)
        T(d, "OF EXPLOSIVES (ABOUT)", 1080, 40, CREAM, fade(t, tc + 1), f="oswald")
    return cam(img, t, 2, 0.3)


def s_collide(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tf, tw = wt("n3", 0.42), wt("n3", 0.78)
    if t < tf:  # converging in the Narrows
        harbor_map(d)
        k = ease_in_out(np.clip((t - 12.3) / 2.6, 0, 1))
        for (x0, y0, x1, y1, lab) in ((500, 1100, 505, 640, "MONT-BLANC"), (560, 300, 520, 600, "IMO")):
            x, y = lerp(x0, x1, k), lerp(y0, y1, k)
            d.ellipse([x - 22, y - 34, x + 22, y + 34], fill=(30, 30, 30, 255), outline=CREAM + (255,), width=3)
            T(d, lab, y, 30, CREAM, x=x + 120 if lab == "IMO" else x - 140, f="oswald")
        if k >= 1:
            r = 40 + 20 * np.sin(t * 20)
            d.ellipse([BLAST[0] - r, BLAST[1] - r, BLAST[0] + r, BLAST[1] + r], outline=AMBER + (220,), width=6)
            T(d, "COLLISION", 760, 56, AMBER, x=BLAST[0] + 230, stroke=3)
    elif t < tw:  # burning
        for y in range(640, 1250, 8):
            d.rectangle([0, y, W, y + 8], fill=(36, 50, 60, 255))
        ship(d, 540, 900, 1.5, fire=smoothstep(tf, tf + 1, t), smoke=1.0, t=t)
        T(d, "FIRE", 340, 120, RED, fade(t, tf), stroke=6)
    else:  # crowds watching from shore
        for y in range(640, 1250, 8):
            d.rectangle([0, y, W, y + 8], fill=(36, 50, 60, 255))
        ship(d, 760, 760, 0.8, fire=1.0, smoke=1.0, t=t)
        d.rectangle([0, 980, W, 1200], fill=(70, 64, 56, 255))
        for i in range(12):
            K.person(d, 60 + i * 86, 1170, 0.9, (40, 36, 34))
        T(d, "CROWDS WATCHED", 320, 80, CREAM, fade(t, tw), stroke=5)
    return cam(img, t, 3, 0.3)


def s_boom(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    if t < T_BOOM:  # the clock just after nine
        cx, cy, r = W / 2, 640, 230
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(236, 226, 205, 255), outline=(40, 30, 24, 255), width=10)
        for k in range(12):
            g = np.deg2rad(k * 30 - 90)
            d.line([(cx + 0.82 * r * np.cos(g), cy + 0.82 * r * np.sin(g)), (cx + 0.94 * r * np.cos(g), cy + 0.94 * r * np.sin(g))], fill=(40, 30, 24, 255), width=8)
        for ln, ang, w in ((0.5, 9 * 30 + 4 * 0.5 - 90, 16), (0.78, 4 * 6 - 90, 10)):
            a_ = np.deg2rad(ang)
            d.line([(cx, cy), (cx + ln * r * np.cos(a_), cy + ln * r * np.sin(a_))], fill=(30, 24, 20, 255), width=w)
        T(d, "9:04 A.M.", 1000, 100, AMBER, fade(t, 20.1), stroke=5)
    else:  # white flash, then the shockwave
        k = np.clip((t - T_BOOM) / 0.6, 0, 1)
        harbor_map(d, 255 * k)
        r = (t - T_BOOM) * 900
        for i in range(3):
            rr = r - i * 160
            if rr > 0:
                d.ellipse([BLAST[0] - rr, BLAST[1] - rr, BLAST[0] + rr, BLAST[1] + rr], outline=(255, 220, 160, int(220 * max(0, 1 - rr / 900))), width=10)
        d.rectangle([0, 0, W, H], fill=(255, 250, 235, int(255 * (1 - k))))
    amp = 0.3 + (26 * np.exp(-(t - T_BOOM) * 3) if t > T_BOOM else 0)
    return cam(img, t, 4, amp)


def s_toll(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    td = wt("n5", 0.55)
    harbor_map(d, 170)
    d.ellipse([BLAST[0] - 330, BLAST[1] - 330, BLAST[0] + 330, BLAST[1] + 330], fill=(30, 26, 24, 150), outline=RED + (200,), width=5)
    T(d, "DEVASTATED AREA (APPROX.)", BLAST[1] + 362, 32, RED, fade(t, 23.7), x=BLAST[0], f="oswald")
    if t < td:
        T(d, "ONE OF THE LARGEST", 1080, 60, CREAM, fade(t, 23.8), stroke=4)
        T(d, "BLASTS BEFORE THE ATOM BOMB", 1150, 44, AMBER, fade(t, 24.1), stroke=3)
    else:
        d.rectangle([60, 360, W - 60, 900], fill=(10, 8, 8, 220))
        v1 = 2000 * np.clip((t - td) / 1.2, 0, 1)
        T(d, f"~{v1:,.0f}", 480, 130, CREAM)
        T(d, "KILLED", 580, 50, CREAM, f="oswald")
        tv = wt("n5", 0.8)
        v2 = 9000 * np.clip((t - tv) / 1.2, 0, 1)
        T(d, f"~{v2:,.0f}", 720, 110, (190, 180, 170), fade(t, tv - 0.1))
        T(d, "INJURED", 810, 44, CREAM, fade(t, tv - 0.1), f="oswald")
        T(d, "ESTIMATES", 1150, 34, CREAM, fade(t, td + 0.5), f="oswald")
    return cam(img, t, 5, 0.3)


def s_train(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    # a simple coast: Boston bottom-left, Halifax top-right
    d.rectangle([60, 280, 1020, 1180], fill=SEA + (255,))
    d.polygon([(60, 280), (700, 280), (620, 520), (420, 760), (300, 1000), (60, 1180)], fill=LAND + (255,))
    d.polygon([(760, 280), (1020, 280), (1020, 640), (880, 560)], fill=LAND + (255,))
    pts = [(160, 1040), (300, 820), (440, 640), (600, 480), (760, 400), (900, 420)]
    k = smoothstep(31.3, 34.3, t)
    n = max(2, int(len(pts) * k) + 1)
    d.line(pts[:n], fill=AMBER + (255,), width=10, joint="curve")
    for (x, y), lab in ((pts[0], "BOSTON"), (pts[-1], "HALIFAX")):
        d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=CREAM + (255,))
        T(d, lab, y + 50, 40, CREAM, x=x, stroke=3)
    T(d, "RELIEF TRAIN", 1080, 70, AMBER, fade(t, 31.3), stroke=4)
    T(d, "WITHIN HOURS", 1150, 40, CREAM, fade(t, 31.8), f="oswald")
    K.label(d, "STYLIZED MAP")
    return cam(img, t, 6, 0.3)


def xmas_tree(d, x, by, s, t, lit=1.0):
    for i in range(4):
        w, top = (260 - i * 50) * s, by - (120 + i * 130) * s
        d.polygon([(x - w, top + 170 * s), (x, top - 60 * s), (x + w, top + 170 * s)], fill=(40, 100, 60, 255))
    d.rectangle([x - 26 * s, by - 10 * s, x + 26 * s, by + 60 * s], fill=(90, 60, 40, 255))
    rng = np.random.default_rng(8)
    for i in range(40):
        u, v = rng.uniform(-1, 1), rng.uniform(0, 1)
        yy = by - 650 * s * v
        xx = x + u * (260 - 220 * v) * s * 0.85
        tw = 0.5 + 0.5 * np.sin(t * 4 + i)
        d.ellipse([xx - 7, yy - 7, xx + 7, yy + 7], fill=(255, 210, 120, int(255 * lit * tw)))
    d.polygon([(x, by - 760 * s), (x + 30 * s, by - 700 * s), (x - 30 * s, by - 700 * s)], fill=AMBER + (255,))


def s_tree(t):
    if t < 42.25:
        img = K.base()
        d = ImageDraw.Draw(img, "RGBA")
        xmas_tree(d, W / 2, 1060, 1.0, t, lit=smoothstep(35.4, 36.4, t))
        T(d, "THANK YOU, BOSTON", 230, 70, AMBER, fade(t, 35.5), stroke=4)
        if t > wt("n7", 0.62):
            d.rectangle([60, 1100, W - 60, 1200], fill=(10, 8, 8, 200))
            K.timeline(d, 140, 940, 1150, (1918, 2026), [(1918, "", AMBER), (1971, "", CREAM), (2026, "", CREAM)],
                       k=smoothstep(wt("n7", 0.62), wt("n7", 0.62) + 1.2, t))
            T(d, "EVERY YEAR SINCE 1971", 1000, 44, CREAM, fade(t, wt("n7", 0.75)), f="oswald")
        return cam(img, t, 7, 0.3)
    img = K.to_img(s_hook(3.4, text=False)).convert("RGB")  # back to the harbour: the loop
    d = ImageDraw.Draw(img, "RGBA")
    K.wordmark(d, t, 42.3)
    return K.from_img(img)


SCENES = [(0.0, 3.4, s_hook), (3.4, 12.0, s_cargo), (12.0, 19.8, s_collide), (19.8, 23.4, s_boom), (23.4, 31.0, s_toll),
          (31.0, 35.1, s_train), (35.1, DURATION + 0.01, s_tree)]

if __name__ == "__main__":
    K.main(SCENES, DURATION, s_hook)
