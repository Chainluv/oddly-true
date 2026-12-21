"""NO WAY. — The CIA's Submarine Heist (Project Azorian, 1974). About 47.4s, vertical.
CLAUDE.md structure (series tags paused): hook on frame 0, a new visual every 2-3s, looping ending, safe-zone
captions, NO WAY. film grade. Flat illustrations only: a generic ship with a derrick, a generic submarine
silhouette, a stylized Pacific map, a generic newspaper and a generic redacted memo; no photos, no real
mastheads, no likenesses. Every scene is labelled ILLUSTRATION / STYLIZED MAP / RECONSTRUCTION.

    python3 azorian.py out.mp4          render
    python3 azorian.py prefix f1 f2 ... preview frames
    python3 azorian.py thumb out.png    vertical thumbnail
"""
import os
import sys

import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import kit as K  # noqa: E402
from kit import W, H, T, fade, cam, lerp, smoothstep, ease_out, AMBER, RED, CREAM, PAPER, INKC  # noqa: E402

NARR = {"n1": 0.1, "n2": 5.6, "n3": 12.2, "n4": 16.75, "n5": 22.35, "n6": 27.85, "n7": 32.75, "n8": 36.9,
        "n9": 42.05, "n10": 45.4}
DURATION = 47.4
TEXT = {"n1": "IN 1974, THE CIA TRIED TO STEAL A SUNKEN SOVIET SUBMARINE.",
        "n2": "IN 1968, THE SOVIET SUB K-129 SANK IN THE PACIFIC, NUCLEAR MISSILES ABOARD.",
        "n3": "IT LAY MORE THAN THREE MILES DOWN. 16,500 FEET.",
        "n4": "SO THE CIA BUILT A GIANT SHIP, AND CALLED IT HOWARD HUGHES'S DEEP-SEA MINING PROJECT.",
        "n5": "IN THE SUMMER OF 1974, ITS GIANT CLAW GRABBED THE WRECK, AND STARTED LIFTING.",
        "n6": "THEN PART OF THE CLAW FAILED. MOST OF THE SUB FELL BACK. ONLY A SECTION CAME UP.",
        "n7": "IN 1975, REPORTERS EXPOSED THE WHOLE THING.",
        "n8": "AND THE CIA'S REPLY MADE A PHRASE FAMOUS. WE CAN NEITHER CONFIRM, NOR DENY.",
        "n9": "OFFICIALLY, IT WAS A MINING SHIP. IN REALITY...",
        "n10": "NO WAY."}
SPOKEN = {"1974": "nineteen seventy four", "1968": "nineteen sixty eight", "1975": "nineteen seventy five",
          "K-129": "K one twenty nine", "16,500": "sixteen thousand five hundred"}
KEYWORDS = {"1974,", "CIA", "STEAL", "SUNKEN", "SOVIET", "SUBMARINE.", "1968,", "K-129", "NUCLEAR", "MISSILES",
            "THREE", "MILES", "16,500", "FEET.", "GIANT", "SHIP,", "HOWARD", "HUGHES'S", "MINING", "CLAW", "LIFTING.",
            "FAILED.", "FELL", "SECTION", "1975,", "EXPOSED", "NEITHER", "CONFIRM,", "DENY.", "OFFICIALLY,",
            "REALITY...", "WAY."}
K.setup(HERE, NARR, TEXT, SPOKEN, KEYWORDS)
wt = K.word_t
MUSTARD = (214, 168, 58)
SEA_T, SEA_B = (40, 70, 92), (8, 14, 22)
HULL, HULL_D = (150, 150, 146), (96, 96, 94)
SUB = (30, 30, 32)
FLOOR = (58, 50, 42)
STEEL = (170, 164, 150)


# ---------------------------------------------------------------- drawing helpers
def sea(d, y0=200, y1=1240, depth=0.0):
    """Water gradient; depth 0 = surface colours, 1 = abyss."""
    for y in range(y0, y1, 10):
        k = min(1.0, (y - y0) / (y1 - y0) * 0.6 + depth)
        c = tuple(int(lerp(a, b, k)) for a, b in zip(SEA_T, SEA_B))
        d.rectangle([0, y, W, y + 10], fill=c + (255,))


def ship(d, cx, wl, s=1.0, a=255):
    """A generic drill-ship silhouette: long hull, bridge aft, a tall derrick amidships."""
    a = int(a)
    hw = 400 * s
    d.polygon([(cx - hw, wl - 50 * s), (cx + hw, wl - 50 * s), (cx + hw - 40 * s, wl + 40 * s),
               (cx - hw + 20 * s, wl + 40 * s)], fill=HULL + (a,))
    d.rectangle([cx - hw, wl - 50 * s, cx + hw, wl - 38 * s], fill=HULL_D + (a,))
    d.rectangle([cx + hw - 170 * s, wl - 140 * s, cx + hw - 40 * s, wl - 50 * s], fill=(200, 196, 186, a))
    for i in range(4):
        x = cx + hw - 155 * s + i * 30 * s
        d.rectangle([x, wl - 120 * s, x + 18 * s, wl - 104 * s], fill=(40, 44, 50, a))
    # derrick: a lattice tower
    bx0, bx1, top = cx - 70 * s, cx + 70 * s, wl - 330 * s
    d.line([(bx0, wl - 50 * s), (cx - 14 * s, top)], fill=STEEL + (a,), width=max(2, int(8 * s)))
    d.line([(bx1, wl - 50 * s), (cx + 14 * s, top)], fill=STEEL + (a,), width=max(2, int(8 * s)))
    for k in range(6):
        y = lerp(wl - 50 * s, top, k / 6)
        xl, xr = lerp(bx0, cx - 14 * s, k / 6), lerp(bx1, cx + 14 * s, k / 6)
        yn = lerp(wl - 50 * s, top, (k + 1) / 6)
        xln, xrn = lerp(bx0, cx - 14 * s, (k + 1) / 6), lerp(bx1, cx + 14 * s, (k + 1) / 6)
        d.line([(xl, y), (xrn, yn)], fill=STEEL + (a,), width=max(1, int(4 * s)))
        d.line([(xr, y), (xln, yn)], fill=STEEL + (a,), width=max(1, int(4 * s)))
    d.rectangle([cx - 30 * s, wl - 160 * s, cx + 30 * s, wl - 110 * s], fill=(120, 60, 46, a))


def sub(d, cx, cy, s=1.0, a=255, cut=None, col=SUB, tilt=0.0):
    """A generic diesel submarine silhouette (side view). cut=(x0, x1) in hull fraction draws only that part."""
    a = int(a)
    L, Hh = 520 * s, 86 * s
    x0 = cx - L / 2
    f0, f1 = cut if cut else (0.0, 1.0)
    pts_top = [(x0 + L * f, cy - Hh / 2 * (1 - (2 * f - 1) ** 8) - tilt * (f - 0.5) * L) for f in np.linspace(f0, f1, 24)]
    pts_bot = [(x0 + L * f, cy + Hh / 2 * (1 - (2 * f - 1) ** 8) - tilt * (f - 0.5) * L) for f in np.linspace(f1, f0, 24)]
    d.polygon(pts_top + pts_bot, fill=col + (a,))
    if f0 <= 0.42 <= f1:  # the tall sail
        sx = x0 + L * 0.34
        sy = cy - tilt * (0.38 - 0.5) * L
        d.rounded_rectangle([sx, sy - Hh / 2 - 90 * s, sx + 120 * s, sy - Hh / 2 + 6], int(12 * s), fill=col + (a,))


def claw(d, cx, top, y, s=1.0, open_=0.0, a=255, broken=False):
    """Pipe string from `top` down to a capture frame at y, with grabber arms."""
    a = int(a)
    d.line([(cx, top), (cx, y - 40 * s)], fill=STEEL + (a,), width=int(10 * s))
    d.rectangle([cx - 260 * s, y - 50 * s, cx + 260 * s, y - 20 * s], fill=STEEL + (a,))
    for i in range(6):
        if broken and i >= 3:
            continue
        x = cx - 230 * s + i * 92 * s
        sw = (open_ * 50 - 10) * s * (-1 if x < cx else 1)
        d.line([(x, y - 20 * s), (x + sw, y + 70 * s), (x + sw * 0.2, y + 140 * s)], fill=STEEL + (a,),
               width=int(14 * s), joint="curve")


def floor(d, y=1120):
    d.rectangle([0, y, W, 1240], fill=FLOOR + (255,))
    for i in range(14):
        x = (i * 97) % W
        d.ellipse([x - 50, y - 12, x + 50, y + 14], fill=(72, 62, 52, 255))


def hook_text(d, a=255):
    a = a / 255
    d.rectangle([0, 220, W, 520], fill=(10, 12, 16, int(215 * a)))
    T(d, "THE CIA TRIED TO STEAL", 310, 82, CREAM, 255 * a, stroke=5)
    T(d, "A SUNKEN SOVIET SUB", 430, 100, MUSTARD, 255 * a, stroke=6)


def hook_art(d, t):
    sea(d, 640, 1240)
    d.rectangle([0, 520, W, 640], fill=(34, 40, 48, 255))
    ship(d, W / 2, 660, 0.85)
    y = lerp(720, 1000, smoothstep(0.3, 2.6, t))
    claw(d, W / 2, 640, y, 0.75, open_=1 - smoothstep(2.6, 3.4, t))
    floor(d, 1150)
    sub(d, W / 2, 1110, 0.95, tilt=0.06)


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    hook_art(d, t)
    if text:
        hook_text(d)
        K.stamp(d, "1974", 860, 1000, 70, RED, smoothstep(2.4, 2.7, t))
    K.label(d, "RECONSTRUCTION · NOT TO SCALE", y=170)
    return cam(img, t, 1, 0.25, 1.0 + 0.04 * min(t, 5.6) / 5.6, cy=900)


def pacific(d, t, pulse_t=None):
    d.rectangle([0, 200, W, 1240], fill=(24, 38, 52, 255))
    for i in range(1, 6):  # graticule
        d.line([(0, 200 + i * 170), (W, 200 + i * 170)], fill=(40, 58, 74, 255), width=2)
        d.line([(i * 180, 200), (i * 180, 1240)], fill=(40, 58, 74, 255), width=2)
    red = (110, 50, 44, 255)
    d.polygon([(0, 200), (420, 200), (380, 300), (260, 360), (200, 470), (120, 520), (60, 700), (0, 760)], fill=red)
    d.polygon([(250, 330), (300, 380), (270, 470), (230, 420)], fill=red)                      # Kamchatka
    blue = (70, 84, 96, 255)
    d.polygon([(W, 200), (720, 200), (780, 280), (880, 300), (960, 420), (1000, 640), (W, 760)], fill=blue)
    for x, y, r in ((860, 1000, 12), (880, 1016, 9), (900, 1030, 14)):                       # Hawaii
        d.ellipse([x - r, y - r, x + r, y + r], fill=blue)
    T(d, "USSR", 260, 40, CREAM, 220, x=170, f="oswald")
    T(d, "ALASKA", 250, 36, CREAM, 220, x=900, f="oswald")
    T(d, "HAWAII", 1070, 32, CREAM, 220, x=880, f="oswald")
    T(d, "PACIFIC OCEAN", 1180, 40, CREAM, 160, f="oswald")
    px, py = 560, 760
    if pulse_t is not None and t > pulse_t:
        for k in range(3):
            r = ((t - pulse_t) * 160 + k * 90) % 270
            d.ellipse([px - r, py - r, px + r, py + r], outline=RED + (int(220 * (1 - r / 270)),), width=6)
        d.ellipse([px - 16, py - 16, px + 16, py + 16], fill=RED + (255,))
    return px, py


def s_sank(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    px, py = pacific(d, t, 6.1)
    K.stamp(d, "1968", 320, 960, 80, RED, smoothstep(5.9, 6.2, t))
    if t > wt("n2", 0.35):
        k = fade(t, wt("n2", 0.35))
        d.rectangle([px - 150, py - 130, px + 150, py - 60], fill=(10, 12, 16, int(k * 0.85)))
        T(d, "K-129", py - 95, 52, CREAM, k, x=px)
    if t > wt("n2", 0.72):  # three missile icons
        for i in range(3):
            k = fade(t, wt("n2", 0.72) + i * 0.15)
            x = 360 + i * 180
            d.polygon([(x, 290), (x + 22, 330), (x + 22, 450), (x - 22, 450), (x - 22, 330)], fill=CREAM + (k,))
            d.polygon([(x - 22, 410), (x - 44, 460), (x - 22, 450)], fill=RED + (k,))
            d.polygon([(x + 22, 410), (x + 44, 460), (x + 22, 450)], fill=RED + (k,))
        d.rectangle([180, 480, 900, 550], fill=(10, 12, 16, int(fade(t, wt("n2", 0.72)) * 0.85)))
        T(d, "NUCLEAR MISSILES ABOARD", 515, 46, MUSTARD, fade(t, wt("n2", 0.72)), f="oswald")
    K.label(d, "STYLIZED MAP · NOT TO SCALE", y=170)
    return cam(img, t, 2, 0.15, 1.0 + 0.05 * smoothstep(5.6, 12.2, t), cx=px, cy=py)


def s_depth(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    k = smoothstep(12.4, 16.0, t)
    sea(d, 200, 1240, depth=k * 0.8)
    for i in range(30):  # particles drifting up past the camera
        x = (i * 151) % W
        y = 1240 - ((t * 260 * (0.5 + (i % 5) / 5) + i * 97) % 1040)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(200, 210, 220, 90))
    gx = 140
    d.line([(gx, 260), (gx, 1180)], fill=CREAM + (160,), width=4)
    for i in range(6):
        y = 260 + i * 184
        d.line([(gx, y), (gx + 30, y)], fill=CREAM + (160,), width=4)
        T(d, f"{i} MI" if i < 4 else "", y, 28, CREAM, 180, x=gx + 80, f="oswald")
    my = lerp(260, 260 + 3.13 * 184, k)
    d.polygon([(gx - 30, my - 18), (gx - 4, my), (gx - 30, my + 18)], fill=RED + (255,))
    ft = int(16500 * k)
    K.counter_box(d, f"{ft:,} FT", 640, 130, AMBER, sub="MORE THAN 3 MILES DOWN" if t > 15.6 else None)
    if t > 15.4:
        floor(d, 1130)
        sub(d, 640, 1090, 0.8, a=fade(t, 15.4), tilt=0.06)
    K.label(d, "ILLUSTRATION · DEPTH TO SCALE", y=170)
    return cam(img, t, 3, 0.12)


def s_ship(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 760], fill=(46, 52, 60, 255))
    sea(d, 760, 1240)
    xin = lerp(1500, W / 2, ease_out(smoothstep(16.8, 17.9, t)))
    ship(d, xin, 790, 1.15)
    for i in range(8):
        x = (i * 157 - t * 60) % (W + 100) - 50
        d.line([(x, 800 + (i % 3) * 30), (x + 90, 800 + (i % 3) * 30)], fill=(120, 150, 170, 140), width=3)
    tq = wt("n4", 0.52)
    if t > 18.2:
        d.rectangle([150, 280, W - 150, 370], fill=(10, 12, 16, 210))
        T(d, "\"DEEP-SEA MINING\"", 325, 58, CREAM, fade(t, 18.2), stroke=3)
    K.stamp(d, "COVER STORY", W / 2, 460, 70, RED, smoothstep(tq, tq + 0.3, t))
    if t > wt("n4", 0.3):
        k = fade(t, wt("n4", 0.3))
        d.rectangle([140, 1090, W - 140, 1190], fill=(10, 12, 16, int(k * 0.88)))
        T(d, "OWNER ON PAPER: HOWARD HUGHES", 1120, 40, MUSTARD, k, f="oswald")
        T(d, "SECRETLY BUILT FOR THE CIA", 1166, 30, CREAM, k, f="oswald")
    K.label(d, "ILLUSTRATION · GENERIC SHIP", y=170)
    return cam(img, t, 4, 0.2, 1.02)


def s_lift(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    sea(d, 200, 1240, depth=0.55)
    floor(d, 1150)
    tg = wt("n5", 0.52)    # "grabbed"
    tl = wt("n5", 0.8)     # "lifting"
    y = lerp(260, 1000, smoothstep(22.4, tg, t))
    rise = smoothstep(tl, 27.9, t) * 120
    claw(d, W / 2, 200, y - rise, 1.0, open_=1 - smoothstep(tg - 0.3, tg + 0.2, t))
    sub(d, W / 2, 1110 - rise, 1.0, tilt=0.06 * (1 - smoothstep(tl, 27.9, t)))
    d.rectangle([220, 280, W - 220, 360], fill=(10, 12, 16, 210))
    T(d, "SUMMER 1974", 320, 54, CREAM, fade(t, 22.5), stroke=3)
    if t > tg:
        K.stamp(d, "GRABBED", 820, 620, 56, MUSTARD, smoothstep(tg, tg + 0.3, t))
    if t > tl:
        T(d, f"LIFTING · UP {int(rise * 2.5)} FT", 480, 44, AMBER, fade(t, tl), f="oswald", stroke=2)
    K.label(d, "RECONSTRUCTION · NOT TO SCALE", y=170)
    return cam(img, t, 5, 0.12)


def s_fail(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    sea(d, 200, 1240, depth=0.5)
    floor(d, 1150)
    tf = wt("n6", 0.12)
    tback = wt("n6", 0.4)
    tsec = wt("n6", 0.75)
    if t < tsec:
        cy = 800
        claw(d, W / 2, 200, cy - 80, 1.0, open_=0.0, broken=t > tf)
        fall = smoothstep(tf, tback + 0.6, t)
        sub(d, W / 2, cy, 1.0, cut=(0.0, 0.38))
        sub(d, W / 2 + 40 * fall, lerp(cy, 1110, fall), 1.0, cut=(0.38, 1.0), tilt=-0.05 * fall)
        if t > tf:
            for i in range(8):
                x = W / 2 + 20 + ((i * 37) % 120)
                yy = cy + (t - tf) * (120 + i * 30)
                d.ellipse([x - 6, yy - 6, x + 6, yy + 6], fill=(200, 210, 220, 110))
            K.stamp(d, "CLAW FAILED", W / 2, 400, 66, RED, smoothstep(tf, tf + 0.3, t))
    else:  # what came up: a bar diagram of the hull
        d.rectangle([0, 200, W, 1240], fill=(20, 22, 26, 255))
        sub(d, W / 2, 760, 1.6, col=(60, 60, 64))
        k = smoothstep(tsec, tsec + 0.5, t)
        sub(d, W / 2, 760, 1.6, cut=(0.0, 0.38 * k + 0.001), col=MUSTARD)
        T(d, "RECOVERED", 560, 48, MUSTARD, fade(t, tsec + 0.4), x=340, f="oswald")
        T(d, "FELL BACK", 960, 48, CREAM, fade(t, tsec + 0.4), x=700, f="oswald")
        d.rectangle([120, 1080, W - 120, 1180], fill=(10, 12, 16, 210))
        T(d, "ONLY A SECTION CAME UP", 1130, 50, CREAM, fade(t, tsec + 0.2), stroke=2)
    K.label(d, "RECONSTRUCTION · NOT TO SCALE" if t < tsec else "ILLUSTRATION · SHARES APPROXIMATE", y=170)
    return cam(img, t, 6, 0.15 if t < tsec else 0.05)


def s_news(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=(30, 28, 26, 255))
    k = ease_out(smoothstep(32.8, 33.4, t))
    ang = lerp(-25, -3, k)
    from PIL import Image
    pap = Image.new("RGBA", (760, 900), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pap, "RGBA")
    pd.rectangle([0, 0, 760, 900], fill=PAPER + (255,))
    T(pd, "THE MORNING DISPATCH", 70, 52, INKC, x=380)
    pd.line([(30, 110), (730, 110)], fill=INKC + (255,), width=4)
    T(pd, "MARCH 1975", 140, 28, INKC, x=380, f="oswald")
    T(pd, "CIA SECRETLY", 240, 92, INKC, x=380)
    T(pd, "RAISED SOVIET SUB", 350, 76, INKC, x=380)
    T(pd, "'Mining ship' was a cover", 440, 36, INKC, x=380, f="oswald")
    for i in range(14):
        y = 500 + i * 26
        pd.rectangle([40, y, 360 if i % 4 else 300, y + 12], fill=(150, 140, 120, 255))
        pd.rectangle([400, y, 720 if i % 5 else 640, y + 12], fill=(150, 140, 120, 255))
    pap = pap.rotate(ang, expand=True, resample=3)
    sc = lerp(1.8, 1.0, k)
    pap = pap.resize((int(pap.width * sc), int(pap.height * sc)))
    img.paste(pap, (int(W / 2 - pap.width / 2), int(740 - pap.height / 2)), pap)
    d = ImageDraw.Draw(img, "RGBA")
    K.stamp(d, "EXPOSED", 780, 1140, 70, RED, smoothstep(wt("n7", 0.7), wt("n7", 0.7) + 0.3, t))
    K.label(d, "ILLUSTRATION · GENERIC NEWSPAPER", y=170)
    return cam(img, t, 7, 0.1)


def s_glomar(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=(26, 24, 22, 255))
    d.rectangle([150, 260, W - 150, 1220], fill=PAPER + (255,))
    T(d, "CLASSIFIED", 320, 54, RED)
    d.line([(190, 370), (W - 190, 370)], fill=INKC + (255,), width=3)
    T(d, "RE: YOUR REQUEST ABOUT THE SHIP", 410, 30, INKC, f="oswald")
    for i in range(9):
        y = 470 + i * 50
        k = smoothstep(36.95 + i * 0.12, 37.15 + i * 0.12, t)
        x1 = 200 + (W - 400) * (0.6 + 0.4 * ((i * 7) % 5) / 5)
        d.rectangle([200, y, lerp(200, x1, k), y + 30], fill=(16, 14, 14, 255))
    tp = wt("n8", 0.62)
    if t > tp:
        k = smoothstep(tp, tp + 0.3, t)
        d.rectangle([190, 920, W - 190, 1080], fill=(250, 244, 230, int(255 * k)))
        T(d, "WE CAN NEITHER", 960, 58, INKC, 255 * k)
        T(d, "CONFIRM NOR DENY", 1040, 58, RED, 255 * k)
    if t > wt("n8", 0.9):
        T(d, "STILL CALLED THE \"GLOMAR RESPONSE\"", 1180, 30, INKC, fade(t, wt("n8", 0.9)), f="oswald")
    K.label(d, "ILLUSTRATION · NOT A REAL DOCUMENT", y=170)
    return cam(img, t, 8, 0.08, 1.0 + 0.04 * smoothstep(36.9, 42, t), cy=900)


def s_loop(t):
    img = K.to_img(s_hook(0.3 + (t - 42.05) * 0.2, text=False)).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    if t < NARR["n10"]:
        tr = wt("n9", 0.62)
        if t < tr:
            d.rectangle([200, 300, W - 200, 400], fill=(10, 12, 16, 215))
            T(d, "OFFICIALLY: MINING", 350, 60, CREAM, fade(t, 42.1), stroke=3)
        else:
            hook_text(d, fade(t, tr, 0.25))
    K.wordmark(d, t, NARR["n10"])
    return K.from_img(img)


SCENES = [(0.0, 5.6, s_hook), (5.6, 12.2, s_sank), (12.2, 16.75, s_depth), (16.75, 22.35, s_ship),
          (22.35, 27.85, s_lift), (27.85, 32.75, s_fail), (32.75, 36.9, s_news), (36.9, 42.05, s_glomar),
          (42.05, DURATION + 0.01, s_loop)]


def thumbnail(out):
    from common import grade, to_img
    K._init()
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    sea(d, 0, H)
    d.rectangle([0, 0, W, 760], fill=(34, 40, 48, 255))
    ship(d, W / 2, 800, 1.1)
    claw(d, W / 2, 780, 1460, 1.0, open_=0.0)
    sub(d, W / 2, 1560, 1.25, tilt=0.04)
    d.rectangle([0, 1700, W, H], fill=FLOOR + (255,))
    d.rectangle([0, 190, W, 640], fill=(10, 12, 16, 230))
    T(d, "THE CIA'S", 300, 130, CREAM, stroke=8)
    T(d, "SUBMARINE HEIST", 480, 140, MUSTARD, stroke=8)
    K.stamp(d, "16,500 FT DOWN", W / 2, 1100, 64, RED, 1.0)
    d.rectangle([150, 1790, W - 150, 1870], fill=(10, 12, 16, 220))
    T(d, "PROJECT AZORIAN · 1974", 1830, 44, CREAM, f="oswald")
    K.label(d, "RECONSTRUCTION", y=140)
    g = grade(K.from_img(img), 0, 0.0, keep_color=0.6, grain=0.05, flicker=0.0, dust=True)
    to_img(g).convert("RGB").save(out)


if __name__ == "__main__":
    if sys.argv[1] == "thumb":
        thumbnail(sys.argv[2])
    else:
        K.main(SCENES, DURATION, s_hook)
