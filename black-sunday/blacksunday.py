"""NO WAY. — The Day the Sky Turned Black Across America (Black Sunday, April 14, 1935). 39s, vertical.
CLAUDE.md structure (series tags paused): hook on frame 0, a new visual every 2-3s, looping ending, safe-zone
captions, NO WAY. film grade. Farmhouses, maps and the newspaper are generic illustrations. Built on shorts-kit."""
import os
import sys

import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import kit as K  # noqa: E402
from kit import W, H, T, fade, cam, lerp, smoothstep, ease_out, ease_in_out, AMBER, RED, CREAM, PAPER, INKC  # noqa: E402

DURATION = 39.0
NARR = {"n1": 0.1, "n2": 5.5, "n3": 10.8, "n4": 18.1, "n5": 23.95, "n6": 28.8, "n7": 33.7, "n8": 37.2}
TEXT = {"n1": "IN 1935, THE SKY OVER AMERICA TURNED BLACK. IN THE MIDDLE OF THE AFTERNOON.",
        "n2": "APRIL 14TH. PALM SUNDAY. THE DAY DAWNED CLEAR AND WARM ACROSS THE GREAT PLAINS.",
        "n3": "THEN THE TEMPERATURE DROPPED. BIRDS STARTED TO PANIC. AND ON THE HORIZON, A BLACK WALL OF DUST, "
              "HUNDREDS OF MILES LONG, ROLLED IN.",
        "n4": "IT TURNED DAY INTO NIGHT. FROM KANSAS TO TEXAS. WITNESSES SAID THEY COULDN'T SEE FIVE FEET AHEAD.",
        "n5": "THE NEXT DAY, AN AP REPORT GAVE THE REGION A NEW NAME. THE DUST BOWL.",
        "n6": "THIRTEEN DAYS LATER, PRESIDENT ROOSEVELT SIGNED A LAW TO SAVE AMERICA'S SOIL.",
        "n7": "ALL BECAUSE OF THE AFTERNOON THE SKY TURNED BLACK.",
        "n8": "NO WAY."}
SPOKEN = {"1935,": "nineteen thirty-five", "14TH.": "fourteenth", "AP": "a p"}
KEYWORDS = {"1935,", "BLACK.", "AFTERNOON.", "PALM", "SUNDAY.", "CLEAR", "DROPPED.", "PANIC.", "WALL", "DUST,",
            "HUNDREDS", "NIGHT.", "KANSAS", "TEXAS.", "FIVE", "FEET", "NAME.", "DUST", "BOWL.", "THIRTEEN",
            "LAW", "SOIL.", "WAY."}
K.setup(HERE, NARR, TEXT, SPOKEN, KEYWORDS)
wt = K.word_t
SKY_DAY, SKY_DUST = (120, 160, 200), (22, 16, 12)
GROUND = (150, 120, 80)


def prairie(d, dark=0.0, wall=None, t=0.0, house=True):
    """Flat plains: sky, a farmhouse, windmill and fence. dark 0..1 blacks out the sky; wall = x of a dust front."""
    for y in range(0, 1200, 10):
        k = y / 1200
        c = tuple(int(lerp(lerp(a, b, 0.25 * k), s, dark)) for a, b, s in zip(SKY_DAY, (210, 200, 170), SKY_DUST))
        d.rectangle([0, y, W, y + 10], fill=c + (255,))
    g = tuple(int(lerp(c, 30, dark * 0.8)) for c in GROUND)
    d.rectangle([0, 1100, W, H], fill=g + (255,))
    if wall is not None:  # a billowing black wall rolling in from the left
        rng = np.random.default_rng(5)
        d.rectangle([0, 200, max(0, wall - 80), 1200], fill=(28, 20, 16, 255))
        for i in range(26):
            yy = 220 + i * 38
            r = 90 + 40 * np.sin(t * 2 + i)
            xx = wall - 80 + rng.uniform(-30, 30) + 30 * np.sin(t * 3 + i * 0.7)
            d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(36, 26, 20, 255))
        for i in range(10):  # the top of the cloud, curling
            xx = wall - 200 - i * 120
            r = 120 + 30 * np.sin(t * 2 + i)
            d.ellipse([xx - r, 160 - r * 0.6, xx + r, 160 + r * 0.6], fill=(44, 32, 24, 255))
    if house:
        hc = tuple(int(lerp(c, 20, dark * 0.85)) for c in (120, 50, 40))
        d.rectangle([640, 950, 900, 1110], fill=hc + (255,))
        d.polygon([(620, 950), (770, 850), (920, 950)], fill=tuple(int(c * 0.7) for c in hc) + (255,))
        d.rectangle([750, 1030, 800, 1110], fill=(30, 24, 20, 255))
        wc = tuple(int(lerp(70, 18, dark)) for _ in range(3))
        d.line([(300, 1110), (340, 780), (380, 1110)], fill=wc + (255,), width=8)
        for k_ in range(6):  # spinning windmill blades
            g_ = t * 3 + k_ * np.pi / 3
            d.line([(340, 780), (340 + 90 * np.cos(g_), 780 + 90 * np.sin(g_))], fill=wc + (255,), width=10)
        for x in range(0, W, 90):
            d.line([(x, 1080), (x, 1130)], fill=wc + (255,), width=6)
        d.line([(0, 1095), (W, 1095)], fill=wc + (255,), width=3)


def plains_map(d, a=255):
    """Stylized southern Plains: Kansas over Oklahoma over the Texas panhandle, Colorado/New Mexico to the west."""
    boxes = {"COLORADO": (80, 300, 470, 620), "KANSAS": (470, 300, 1000, 620), "NEW MEXICO": (80, 620, 400, 1180),
             "OKLAHOMA": (400, 620, 1000, 860), "TEXAS": (400, 860, 1000, 1180)}
    for name, (x0, y0, x1, y1) in boxes.items():
        d.rectangle([x0, y0, x1, y1], fill=(96, 84, 64, int(a)), outline=CREAM + (int(a * 0.7),), width=3)
        T(d, name, (y0 + y1) / 2, 40, CREAM, a, x=(x0 + x1) / 2, f="oswald")
    K.label(d, "STYLIZED MAP")


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    prairie(d, dark=0.45, wall=650, t=t)
    if 2.8 < t < 5.6 and text:  # a sun being swallowed by dust: "in the middle of the afternoon"
        k = smoothstep(2.9, 4.6, t)
        d.ellipse([W / 2 - 110, 560 - 110, W / 2 + 110, 560 + 110], fill=(250, 210, 120, int(255 * (1 - k))))
        T(d, "3 P.M.", 800, 90, AMBER, fade(t, 3.0), stroke=5)
    if text:  # on screen from frame 0
        d.rectangle([0, 220, W, 500], fill=(10, 8, 8, 200))
        T(d, "THE SKY TURNED BLACK", 310, 92, CREAM, stroke=6)
        T(d, "APRIL 1935", 430, 60, AMBER, stroke=4)
    return cam(img, t, 1, 0.3, 1.0 + 0.03 * min(t, 5.5) / 5.5, cy=900)


def s_sunday(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tp = 8.0
    if t < tp:  # the calendar
        d.rectangle([340, 360, 740, 760], fill=(236, 226, 205, 255))
        d.rectangle([340, 360, 740, 460], fill=RED + (255,))
        T(d, "APRIL", 410, 56, CREAM)
        T(d, "14", 610, 200, (30, 24, 20))
        T(d, "1935", 880, 100, AMBER, stroke=5)
        T(d, "PALM SUNDAY", 1010, 72, CREAM, fade(t, wt("n2", 0.2)), stroke=4)
    else:  # a clear, warm day on the plains
        prairie(d, 0.0, t=t)
        d.ellipse([W / 2 + 200, 470, W / 2 + 400, 670], fill=(255, 226, 140, 255))
        T(d, "CLEAR & WARM", 290, 90, (40, 30, 20), fade(t, tp), stroke=0)
        T(d, "THE GREAT PLAINS", 390, 56, (40, 30, 20), fade(t, wt("n2", 0.75)))
    return cam(img, t, 2, 0.3)


def s_wall(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tb, tw = wt("n3", 0.2), wt("n3", 0.38)
    if t < tb:  # thermometer falling
        prairie(d, 0.1, t=t)
        k = smoothstep(10.9, tb, t)
        d.rounded_rectangle([490, 340, 590, 900], 50, fill=(236, 226, 205, 255), outline=(40, 30, 24, 255), width=6)
        d.ellipse([460, 860, 620, 1020], fill=RED + (255,))
        d.rectangle([525, lerp(420, 760, k), 555, 900], fill=RED + (255,))
        T(d, "TEMPERATURE DROPPED", 270, 70, (30, 24, 20), fade(t, 10.9))
    elif t < tw:  # birds fleeing across the sky
        prairie(d, 0.2, t=t)
        for i in range(34):
            ph = ((t - tb) * 0.9 + i * 0.037) % 1.4
            x = W + 100 - ph * 1100 - (i % 5) * 60
            y = 360 + (i * 37) % 420 + 20 * np.sin(t * 6 + i)
            fl = 18 * np.sin(t * 18 + i)
            d.line([(x - 30, y - fl), (x, y), (x + 30, y - fl)], fill=(30, 24, 20, 255), width=6)
        T(d, "BIRDS PANICKED", 270, 80, (30, 24, 20), fade(t, tb))
    else:  # the wall rolls in
        k = ease_in_out(np.clip((t - tw) / (18.1 - tw), 0, 1))
        prairie(d, 0.15 + 0.5 * k, wall=lerp(-200, 900, k), t=t)
        T(d, "A WALL OF DUST", 1260 - 1000, 84, CREAM, fade(t, tw), stroke=5)
        tm = wt("n3", 0.7)
        if t > tm:
            d.rectangle([60, 360, W - 60, 470], fill=(10, 8, 8, 210))
            T(d, "HUNDREDS OF MILES LONG", 415, 56, AMBER, fade(t, tm))
        K.label(d, "ILLUSTRATION")
    z = 1.0 + 0.06 * smoothstep(tw, 18.1, t)
    return cam(img, t, 3, 0.4 + (1.0 if t > tw else 0), zoom=z)


def s_night(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tv = wt("n4", 0.5)
    if t < tv:  # the dark spreading south across the map
        plains_map(d)
        k = smoothstep(18.2, tv, t)
        front = lerp(300, 1180, k)
        d.rectangle([80, 300, 1000, front], fill=(14, 10, 8, 200))
        for i in range(3):  # pulses along the front
            r = ((t * 260 + i * 120) % 360)
            d.ellipse([540 - r, front - r * 0.3, 540 + r, front + r * 0.3], outline=AMBER + (int(200 * (1 - r / 360)),), width=5)
        T(d, "DAY INTO NIGHT", 240, 70, CREAM, fade(t, 18.2), stroke=5)
    else:  # near-zero visibility
        prairie(d, 1.0, t=t)
        d.rectangle([0, 0, W, H], fill=(20, 14, 10, 225))
        d.line([(240, 820), (840, 820)], fill=CREAM + (255,), width=6)
        for x in (240, 840):
            d.line([(x, 790), (x, 850)], fill=CREAM + (255,), width=6)
        T(d, "5 FT", 700, 150, AMBER, fade(t, tv), stroke=5)
        T(d, "OF VISIBILITY, PER WITNESSES", 920, 44, CREAM, fade(t, tv + 0.3), f="oswald")
    return cam(img, t, 4, 0.4)


def s_name(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([110, 300, 970, 1180], fill=PAPER + (255,))
    T(d, "APRIL 15, 1935", 360, 38, INKC, f="oswald")
    d.line([(150, 400), (930, 400)], fill=INKC + (255,), width=4)
    msg = "...LIFE IN THE DUST BOWL OF THE CONTINENT..."
    n = int(len(msg) * smoothstep(24.1, 26.0, t))
    for li, chunk in enumerate((msg[:n][:24], msg[:n][24:])):
        d.text((160, 450 + li * 60), chunk, font=K.font("oswald", 44), fill=INKC + (255,))
    for li in range(6):
        d.rectangle([160, 640 + li * 50, 920 - (li % 3) * 90, 660 + li * 50], fill=(170, 160, 140, 255))
    T(d, "AN AP REPORT", 250, 60, CREAM, fade(t, 24.1), stroke=4)
    K.stamp(d, "DUST BOWL", W / 2, 1040, 130, RED, smoothstep(wt("n5", 0.72), wt("n5", 0.72) + 0.25, t))
    K.label(d, "ILLUSTRATION")
    return cam(img, t, 5, 0.3)


def s_law(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    ts = wt("n6", 0.45)
    if t < ts:  # counting the days
        days = int(13 * smoothstep(28.9, ts - 0.2, t))
        K.counter_box(d, f"{days} DAYS", 560, 150, AMBER)
        d.rectangle([60, 860, W - 60, 1180], fill=(10, 8, 8, 200))
        K.timeline(d, 160, 900, 1030, (14, 27), [(14, "APR", CREAM), (27, "APR", AMBER)],
                   k=smoothstep(28.9, ts - 0.2, t))
    else:  # the signed law
        d.rectangle([180, 320, 900, 1180], fill=PAPER + (255,))
        T(d, "AN ACT", 400, 56, INKC)
        T(d, "SOIL CONSERVATION", 490, 60, INKC)
        T(d, "APRIL 27, 1935", 570, 40, INKC, f="oswald")
        for li in range(6):
            d.rectangle([240, 650 + li * 48, 840 - (li % 2) * 120, 668 + li * 48], fill=(170, 160, 140, 255))
        k = smoothstep(ts, ts + 1.2, t)  # a signature being written
        pts = [(lerp(300, 780, u), 1060 + 30 * np.sin(u * 22) * (1 - u * 0.5)) for u in np.linspace(0, k, 60)]
        if len(pts) > 1 and k > 0:
            d.line(pts, fill=(30, 40, 90, 255), width=6, joint="curve")
        d.line([(280, 1100), (800, 1100)], fill=INKC + (255,), width=3)
        K.label(d, "ILLUSTRATION")
    return cam(img, t, 6, 0.3)


def s_loop(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    k = smoothstep(33.8, 36.4, t)  # the clear afternoon goes black again, back to the hook composition
    prairie(d, lerp(0.0, 0.45, k), wall=lerp(-200, 650, ease_in_out(k)), t=t)
    if t < 37.2:
        d.ellipse([W / 2 + 160, 500, W / 2 + 380, 720], fill=(250, 210, 120, int(255 * (1 - k))))
    K.wordmark(d, t, 37.2)
    return cam(img, t, 1, 0.3, 1.03, cy=900)


SCENES = [(0.0, 5.5, s_hook), (5.5, 10.8, s_sunday), (10.8, 18.1, s_wall), (18.1, 23.95, s_night),
          (23.95, 28.8, s_name), (28.8, 33.7, s_law), (33.7, DURATION + 0.01, s_loop)]

if __name__ == "__main__":
    K.main(SCENES, DURATION, s_hook)
