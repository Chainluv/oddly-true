"""NO WAY. — The Most Ridiculous Marathon Ever (1904 Olympic marathon, St. Louis). 40s, vertical.
CLAUDE.md structure (series tags paused): hook on frame 0, a new visual every 2-4s, looping ending, safe-zone
captions, NO WAY. film grade. Everything is drawn in code; the route map is stylized and the runners are generic
silhouettes (no likenesses). Built on shorts-kit."""
import os
import sys

import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import kit as K  # noqa: E402
from kit import W, H, T, fade, pop, cam, lerp, smoothstep, ease_out, ease_in_out, AMBER, RED, CREAM, PAPER, INKC  # noqa: E402

DURATION = 40.0
NARR = {"n1": 0.1, "n2": 5.8, "n3": 12.25, "n4": 18.6, "n5": 20.45, "n6": 27.85, "n7": 33.8, "n8": 38.5}
TEXT = {"n1": "THE MAN WHO WON THE 1904 OLYMPIC MARATHON WAS GIVEN RAT POISON. DURING THE RACE.",
        "n2": "ST. LOUIS. AROUND NINETY DEGREES, DUSTY ROADS, AND THE ORGANIZER KEPT WATER TO A MINIMUM, ON PURPOSE.",
        "n3": "FRED LORZ CROSSES THE FINISH LINE FIRST. ONE CATCH. HE'D RIDDEN ABOUT ELEVEN MILES OF THE RACE IN A CAR.",
        "n4": "HE'S DISQUALIFIED.",
        "n5": "THE REAL WINNER, THOMAS HICKS, HAD BEEN GIVEN STRYCHNINE, A COMMON RAT POISON, MIXED WITH BRANDY AND EGG "
              "WHITES. AS A STIMULANT.",
        "n6": "HE CROSSED THE LINE AND COLLAPSED. THE ORGANIZER LATER CALLED THE RACE INDEFENSIBLE, BUT HISTORIC.",
        "n7": "AND THE MAN WHO RODE IN THE CAR? HE WON THE BOSTON MARATHON THE NEXT YEAR.",
        "n8": "NO WAY."}
SPOKEN = {"1904": "nineteen oh four", "ST.": "saint"}
KEYWORDS = {"WON", "OLYMPIC", "MARATHON", "RAT", "POISON.", "NINETY", "WATER", "PURPOSE.", "FIRST.", "ELEVEN", "MILES",
            "CAR.", "DISQUALIFIED.", "STRYCHNINE,", "BRANDY", "EGG", "COLLAPSED.", "INDEFENSIBLE,", "HISTORIC.", "BOSTON",
            "NEXT", "YEAR.", "WAY."}
K.setup(HERE, NARR, TEXT, SPOKEN, KEYWORDS)
wt = K.word_t


def runner(d, x, by, s=1.0, ph=0.0, col=(170, 150, 130), lean=0.0):
    c = col + (255,)
    sw = np.sin(ph)
    hx = x + 20 * s * lean
    d.ellipse([hx - 22 * s, by - 190 * s, hx + 22 * s, by - 146 * s], fill=c)
    d.line([(hx, by - 146 * s), (x + 4 * s, by - 72 * s)], fill=c, width=int(24 * s))
    d.line([(x + 4 * s, by - 72 * s), (x + 4 * s + 46 * s * sw, by)], fill=c, width=int(16 * s))
    d.line([(x + 4 * s, by - 72 * s), (x + 4 * s - 46 * s * sw, by)], fill=c, width=int(16 * s))
    d.line([(hx, by - 130 * s), (hx - 44 * s * sw, by - 84 * s)], fill=c, width=int(12 * s))
    d.line([(hx, by - 130 * s), (hx + 44 * s * sw, by - 90 * s)], fill=c, width=int(12 * s))


def bottle(d, x, y, s=1.0, label="POISON", col=(60, 110, 80)):
    d.rounded_rectangle([x - 70 * s, y - 120 * s, x + 70 * s, y + 140 * s], int(26 * s), fill=col + (255,), outline=(30, 50, 40, 255), width=4)
    d.rectangle([x - 26 * s, y - 190 * s, x + 26 * s, y - 120 * s], fill=col + (255,))
    d.rectangle([x - 32 * s, y - 210 * s, x + 32 * s, y - 186 * s], fill=(120, 90, 60, 255))
    d.rectangle([x - 58 * s, y - 40 * s, x + 58 * s, y + 70 * s], fill=PAPER + (255,))
    T(d, label, y + 15 * s, int(min(28, 170 / max(1, len(label))) * s), INKC, f="oldb", x=x)


def road(d, t, dust=0.0):
    d.polygon([(380, 600), (700, 600), (1080, 1200), (0, 1200)], fill=(150, 130, 100, 255))
    rng = np.random.default_rng(int(t * 10))
    for _ in range(int(60 * dust)):
        x, y, r = rng.uniform(0, W), rng.uniform(600, 1180), rng.uniform(30, 90)
        d.ellipse([x - r, y - r * 0.5, x + r, y + r * 0.5], fill=(200, 180, 140, 40))


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    bottle(d, 760, 900, 1.6, "POISON")
    d.ellipse([720, 760, 800, 840], outline=INKC + (255,), width=6)  # a small drawn skull mark on the label
    runner(d, 300, 1180, 1.9, t * 7, (150, 136, 118))
    if text:  # on screen from frame 0
        d.rectangle([0, 220, W, 560], fill=(10, 8, 8, 200))
        T(d, "THE OLYMPIC MARATHON WINNER", 300, 62, CREAM, stroke=4)
        T(d, "WAS GIVEN RAT POISON", 420, 96, AMBER, stroke=6)
        T(d, "ST. LOUIS · 1904", 510, 40, CREAM, f="oswald")
    return cam(img, t, 1, 0.4, 1.0 + 0.04 * min(t, 5.6) / 5.6, cy=800)


def s_heat(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tw = wt("n2", 0.6)
    road(d, t, dust=smoothstep(6.0, 8.0, t))
    for i in range(3):
        runner(d, 300 + i * 220, 1100 - i * 120, 1.2 - i * 0.25, t * 6 + i, (120, 108, 92))
    if t < tw:  # thermometer climbing
        k = np.clip((t - 6.0) / 2.0, 0, 1)
        d.rounded_rectangle([880, 240, 940, 620], 30, outline=CREAM + (255,), width=5)
        d.ellipse([860, 590, 960, 690], fill=RED + (255,))
        d.rectangle([896, 600 - 330 * k, 924, 620], fill=RED + (255,))
        T(d, f"{int(60 + 30 * k)}°F", 330, 120, AMBER, x=560, stroke=6)
        T(d, "DUSTY ROADS", 470, 60, CREAM, fade(t, 7.6), x=560, stroke=4)
    else:  # water kept to a minimum
        d.polygon([(540, 230), (620, 380), (460, 380)], fill=(110, 170, 220, 255))
        d.ellipse([460, 320, 620, 470], fill=(110, 170, 220, 255))
        d.line([(400, 470), (680, 230)], fill=RED + (255,), width=14)
        T(d, "WATER: MINIMAL", 560, 90, CREAM, stroke=5)
        K.stamp(d, "ON PURPOSE", W / 2, 720, 90, RED, pop(t, wt("n2", 0.88), 0.25))
    return cam(img, t, 2, 0.6, 1.0 + 0.03 * (t - 5.6) / 6.5)


def route(d, k_car=0.0, a=255):
    """A stylized out-and-back course; the car segment highlighted."""
    pts = [(160, 1100), (240, 820), (420, 700), (620, 760), (820, 600), (900, 400), (760, 260), (540, 300), (380, 460), (200, 520)]
    d.line(pts, fill=CREAM + (int(a),), width=10, joint="curve")
    seg = pts[2:6]
    n = max(2, int(len(seg) * k_car + 1))
    if k_car > 0:
        d.line(seg[:n], fill=RED + (int(a),), width=16, joint="curve")
        x, y = seg[min(n - 1, len(seg) - 1)]
        d.rounded_rectangle([x - 46, y - 26, x + 46, y + 14], 10, fill=(40, 40, 46, 255))
        d.ellipse([x - 38, y + 4, x - 14, y + 28], fill=(20, 20, 20, 255))
        d.ellipse([x + 14, y + 4, x + 38, y + 28], fill=(20, 20, 20, 255))
    T(d, "START / FINISH", 1150, 32, CREAM, a, x=200, f="oswald")
    K.label(d, "STYLIZED COURSE")


def s_lorz(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tc = wt("n3", 0.4)
    if t < tc:  # first across the line
        d.line([(0, 900), (W, 900)], fill=CREAM + (255,), width=6)
        d.rectangle([60, 600, 90, 1000], fill=(120, 90, 60, 255))
        d.rectangle([990, 600, 1020, 1000], fill=(120, 90, 60, 255))
        k = ease_out(np.clip((t - 12.2) / 1.6, 0, 1))
        runner(d, lerp(-120, 560, k), 1060, 2.2, t * 6, (190, 170, 140))
        tape_x = lerp(-120, 560, k) + 60
        d.line([(75, 680), (tape_x if tape_x < 1005 else 1005, 680)], fill=RED + (255,), width=6)
        T(d, "FIRST ACROSS THE LINE", 330, 70, CREAM, fade(t, 12.4), stroke=4)
        T(d, "FRED LORZ", 440, 90, AMBER, fade(t, 12.6), stroke=5)
    else:
        route(d, smoothstep(tc + 0.4, tc + 2.6, t))
        T(d, "~11 MILES", 900, 100, RED, fade(t, wt("n3", 0.7)), x=W / 2 + 160, stroke=6)
        T(d, "BY CAR", 1010, 80, CREAM, fade(t, wt("n3", 0.8)), x=W / 2 + 160, stroke=5)
    return cam(img, t, 3, 0.4)


def s_dq(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    route(d, 1.0, a=120)
    K.stamp(d, "DISQUALIFIED", W / 2, 700, 110, RED, pop(t, 18.65, 0.22))
    return cam(img, t, 4, 0.4 + (12 * np.exp(-(t - 18.85) * 7) if t > 18.85 else 0))


def s_hicks(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tb = wt("n5", 0.3)
    if t < tb:  # the real winner, struggling
        road(d, t, 0.6)
        runner(d, 540 + 20 * np.sin(t * 3), 1120, 2.4, t * 4, (200, 180, 150), lean=0.8 * np.sin(t * 2))
        T(d, "THE REAL WINNER", 300, 70, CREAM, fade(t, 20.5), stroke=4)
        T(d, "THOMAS HICKS", 410, 96, AMBER, fade(t, 20.8), stroke=5)
    else:  # the mixture
        bottle(d, 260, 760, 1.2, "STRYCHNINE")
        d.polygon([(560, 640), (700, 640), (680, 860), (580, 860)], fill=(170, 100, 50, 220), outline=CREAM + (200,))  # brandy
        T(d, "BRANDY", 920, 40, CREAM, x=630, f="oswald")
        for i in range(2):  # eggs
            d.ellipse([820 + i * 110, 720, 900 + i * 110, 830], fill=(240, 232, 210, 255))
        T(d, "EGG WHITES", 920, 40, CREAM, x=910, f="oswald")
        for i, x in enumerate((420, 760)):
            T(d, "+", 760, 90, AMBER, fade(t, tb + 0.4 + i * 0.5), x=x)
        T(d, "THEN USED AS A STIMULANT", 1080, 44, AMBER, fade(t, wt("n5", 0.85)), stroke=3)
        T(d, "WHAT HE WAS GIVEN", 320, 66, CREAM, fade(t, tb), stroke=4)
    return cam(img, t, 5, 0.4)


def s_finish(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tq = wt("n6", 0.42)
    if t < tq:
        k = np.clip((t - 27.9) / 1.6, 0, 1)
        secs = 3 * 3600 + 28 * 60 + 53
        v = secs * (1 - (1 - k) ** 3)
        K.counter_box(d, f"{int(v // 3600)}:{int(v % 3600 // 60):02d}:{int(v % 60):02d}", 380, 120, AMBER, "WINNING TIME")
        d.line([(0, 1000), (W, 1000)], fill=CREAM + (255,), width=6)
        fall = smoothstep(29.0, 29.8, t)
        if fall < 1:
            runner(d, 540, 1120, 2.2, 0, (200, 180, 150), lean=fall * 3)
        else:  # collapsed
            d.ellipse([340, 1060, 390, 1110], fill=(200, 180, 150, 255))
            d.rounded_rectangle([390, 1070, 700, 1110], 14, fill=(200, 180, 150, 255))
        T(d, "COLLAPSED", 760, 80, RED, fade(t, 29.8), stroke=4)
    else:  # the organizer's verdict
        d.rectangle([90, 420, 990, 980], fill=PAPER + (255,), outline=(120, 100, 70, 255), width=6)
        T(d, "\"INDEFENSIBLE", 560, 84, INKC, fade(t, tq), f="play")
        T(d, "ON ANY GROUND,", 670, 70, INKC, fade(t, tq + 0.3), f="play")
        T(d, "BUT HISTORIC.\"", 790, 84, RED, fade(t, tq + 0.8), f="play")
        T(d, "JAMES E. SULLIVAN, ORGANIZER", 900, 34, INKC, fade(t, tq + 1.2), f="oswald")
    return cam(img, t, 6, 0.4)


def s_boston(t):
    if t < 38.45:
        img = K.base()
        d = ImageDraw.Draw(img, "RGBA")
        K.timeline(d, 140, 900, 760, (1904, 1905), [(1904, "OLYMPICS:\nDISQUALIFIED", RED), (1905, "BOSTON\nMARATHON", AMBER)],
                   k=smoothstep(34.0, 35.6, t))
        T(d, "THE MAN IN THE CAR", 320, 72, CREAM, fade(t, 33.9), stroke=4)
        if t > wt("n7", 0.55):
            K.stamp(d, "WINNER", W / 2, 500, 100, AMBER, pop(t, wt("n7", 0.55), 0.25))
        return cam(img, t, 7, 0.4)
    img = K.to_img(s_hook(5.6, text=False)).convert("RGB")  # back to the opening: the loop
    d = ImageDraw.Draw(img, "RGBA")
    K.wordmark(d, t, 38.5)
    return K.from_img(img)


SCENES = [(0.0, 5.6, s_hook), (5.6, 12.1, s_heat), (12.1, 18.4, s_lorz), (18.4, 20.3, s_dq), (20.3, 27.7, s_hicks),
          (27.7, 33.6, s_finish), (33.6, DURATION + 0.01, s_boston)]

if __name__ == "__main__":
    K.main(SCENES, DURATION, s_hook)
