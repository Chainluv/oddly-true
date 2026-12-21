"""NO WAY. — A Secret City Under a Hotel (the Greenbrier bunker). About 45.2s, vertical.
CLAUDE.md structure (series tags paused): hook on frame 0, a new visual every 2-3s, looping ending, safe-zone
captions, NO WAY. film grade. Flat illustrations only: a generic white grand hotel in cream shapes (not the real
facade), a conceptual cross-section, 535 generic silhouettes, bunks, food shelves, a generic retro TV and a
generic newspaper with no real masthead. Every scene is labelled ILLUSTRATION / CONCEPTUAL CROSS-SECTION.

    python3 greenbrier.py out.mp4          render
    python3 greenbrier.py prefix f1 f2 ... preview frames
    python3 greenbrier.py thumb out.png    vertical thumbnail
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import kit as K  # noqa: E402
from kit import W, H, T, fade, cam, lerp, smoothstep, ease_out, AMBER, RED, CREAM, PAPER, INKC  # noqa: E402

NARR = {"n1": 0.1, "n2": 4.45, "n3": 10.35, "n4": 16.05, "n5": 19.9, "n6": 26.25, "n7": 30.25, "n8": 36.45,
        "n9": 38.9, "n10": 43.2}
DURATION = 45.2
TEXT = {"n1": "UNDER A LUXURY HOTEL, THERE WAS A SECRET CITY, BUILT FOR CONGRESS.",
        "n2": "IN 1962, A BUNKER WAS FINISHED BENEATH THE GREENBRIER RESORT, IN WEST VIRGINIA.",
        "n3": "IT WAS BUILT TO SHELTER ALL 535 MEMBERS OF CONGRESS, AFTER A NUCLEAR ATTACK.",
        "n4": "BUNKS. FOOD FOR MONTHS. EVEN A HALL WHERE CONGRESS COULD MEET.",
        "n5": "AND HOTEL GUESTS HELD CONVENTIONS IN THAT SAME HALL, WITH A 25-TON BLAST DOOR HIDDEN IN THE WALL.",
        "n6": "THE MEN WHO KEPT IT READY POSED AS A TV REPAIR COMPANY.",
        "n7": "FOR 30 YEARS, THE SECRET HELD. THEN, IN 1992, THE WASHINGTON POST EXPOSED IT.",
        "n8": "TODAY, YOU CAN TAKE THE TOUR.",
        "n9": "SO NEXT TIME YOU CHECK INTO A FANCY HOTEL, ASK WHAT'S UNDERNEATH.",
        "n10": "NO WAY."}
SPOKEN = {"1962,": "nineteen sixty two", "535": "five hundred thirty five", "25-TON": "twenty five ton",
          "30": "thirty", "1992,": "nineteen ninety two"}
KEYWORDS = {"LUXURY", "HOTEL,", "SECRET", "CITY,", "CONGRESS.", "1962,", "BUNKER", "GREENBRIER", "WEST",
            "VIRGINIA.", "535", "MEMBERS", "NUCLEAR", "ATTACK.", "BUNKS.", "FOOD", "MONTHS.", "HALL", "MEET.",
            "CONVENTIONS", "25-TON", "BLAST", "DOOR", "HIDDEN", "TV", "REPAIR", "30", "YEARS,", "1992,",
            "EXPOSED", "TOUR.", "FANCY", "UNDERNEATH.", "WAY."}
K.setup(HERE, NARR, TEXT, SPOKEN, KEYWORDS)
wt = K.word_t
MUSTARD = (214, 168, 58)
SKY = (52, 60, 70)
LAWN = (58, 78, 52)
HOTEL, HOTEL_D = (234, 226, 208), (196, 186, 166)
EARTH, EARTH_D = (84, 66, 50), (62, 48, 38)
CONC, CONC_D = (128, 126, 120), (92, 90, 86)
LIGHT = (240, 206, 120)
GROUND = 760


# ---------------------------------------------------------------- drawing helpers
def hotel(d, cx, base, s=1.0, a=255):
    """A generic white grand hotel in cream shapes: long wings, a columned portico, rows of windows."""
    a = int(a)
    w, h = 900 * s, 300 * s
    x0 = cx - w / 2
    d.rectangle([x0, base - h, x0 + w, base], fill=HOTEL + (a,))
    d.rectangle([x0 - 10 * s, base - h - 20 * s, x0 + w + 10 * s, base - h], fill=HOTEL_D + (a,))
    for r in range(4):
        for c in range(16):
            if 6 <= c <= 9 and r >= 1:
                continue
            x, y = x0 + 30 * s + c * 54 * s, base - h + 30 * s + r * 62 * s
            d.rectangle([x, y, x + 26 * s, y + 36 * s], fill=(70, 74, 84, a))
    px0, px1 = cx - 150 * s, cx + 150 * s
    d.polygon([(px0 - 20 * s, base - h + 40 * s), (cx, base - h - 70 * s), (px1 + 20 * s, base - h + 40 * s)],
              fill=HOTEL + (a,))
    d.polygon([(px0, base - h + 30 * s), (cx, base - h - 50 * s), (px1, base - h + 30 * s)], fill=HOTEL_D + (a,))
    for i in range(6):
        x = px0 + 10 * s + i * 54 * s
        d.rectangle([x, base - h + 40 * s, x + 18 * s, base], fill=(250, 246, 236, a))
    d.rectangle([cx - 30 * s, base - 80 * s, cx + 30 * s, base], fill=(90, 70, 56, a))


def scene_top(d, t, base=GROUND):
    d.rectangle([0, 200, W, base], fill=SKY + (255,))
    for i in range(7):  # trees
        x = 40 + i * 170
        d.ellipse([x - 60, base - 150, x + 60, base - 20], fill=(40, 56, 40, 255))
    hotel(d, W / 2, base, 0.8)
    d.rectangle([0, base, W, base + 20], fill=LAWN + (255,))


def bunker(d, t, base=GROUND, reveal=1.0, lights=1.0, build=1.0):
    """Conceptual cross-section under the hotel: earth, a concrete shell, rooms on two levels."""
    d.rectangle([0, base + 20, W, 1240], fill=EARTH + (255,))
    for i in range(40):
        x, y = (i * 211) % W, base + 40 + (i * 97) % (1200 - base)
        d.ellipse([x - 10, y - 5, x + 10, y + 5], fill=EARTH_D + (255,))
    if reveal <= 0:
        return
    x0, x1, y0, y1 = 110, W - 110, base + 70, 1200
    yb = lerp(y0, y1, build)
    d.rectangle([x0, y0, x1, yb], fill=CONC + (int(255 * reveal),))
    rooms = [(x0 + 20, y0 + 16, 420, 140), (x0 + 460, y0 + 16, 380, 140),
             (x0 + 20, y0 + 172, 260, 140), (x0 + 300, y0 + 172, 260, 140), (x0 + 580, y0 + 172, 260, 140)]
    for i, (rx, ry, rw, rh) in enumerate(rooms):
        if ry + rh > yb:
            continue
        on = smoothstep(i * 0.2, i * 0.2 + 0.2, lights)
        c = tuple(int(lerp(a, b, on)) for a, b in zip((40, 40, 42), (66, 60, 48)))
        d.rectangle([rx, ry, rx + rw, ry + rh], fill=c + (int(255 * reveal),))
        d.rectangle([rx + rw / 2 - 40, ry + 6, rx + rw / 2 + 40, ry + 14], fill=LIGHT + (int(255 * reveal * on),))
    d.line([(W / 2, base), (W / 2, y0)], fill=CONC_D + (int(255 * reveal),), width=20)  # shaft


def hook_text(d, a=255):
    a = a / 255
    d.rectangle([0, 220, W, 500], fill=(12, 12, 14, int(215 * a)))
    T(d, "A SECRET CITY", 300, 106, CREAM, 255 * a, stroke=6)
    T(d, "UNDER A HOTEL", 420, 106, MUSTARD, 255 * a, stroke=6)


def hook_art(d, t, lights=1.0):
    scene_top(d, t)
    bunker(d, t, reveal=1.0, lights=lights)


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    hook_art(d, t, lights=smoothstep(0.0, 2.5, t) if text else 1.0)
    if text:
        hook_text(d)
        if t > wt("n1", 0.85):
            K.stamp(d, "FOR CONGRESS", W / 2, 1020, 60, RED, smoothstep(wt("n1", 0.85), wt("n1", 0.85) + 0.3, t))
    K.label(d, "ILLUSTRATION · CONCEPTUAL CROSS-SECTION", y=170)
    return cam(img, t, 1, 0.2, 1.0 + 0.04 * min(t, 4.4) / 4.4, cy=900)


def s_built(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tsw = wt("n2", 0.45)
    if t < tsw:  # timeline
        d.rectangle([0, 200, W, 1240], fill=(30, 30, 32, 255))
        k = smoothstep(4.5, tsw - 0.2, t)
        K.timeline(d, 140, 940, 720, (1958, 1963), [(1958, "WORK\nBEGINS", None), (1962, "BUNKER\nFINISHED", AMBER)], k)
        T(d, "COLD WAR", 420, 70, CREAM, fade(t, 4.6), stroke=3)
        K.label(d, "TIMELINE", y=170)
        return cam(img, t, 2, 0.1)
    scene_top(d, t)
    bunker(d, t, reveal=1.0, lights=0.0, build=smoothstep(tsw, tsw + 2.2, t))
    d.rectangle([140, 260, W - 140, 380], fill=(12, 12, 14, 210))
    T(d, "WHITE SULPHUR SPRINGS", 300, 44, CREAM, fade(t, tsw), f="oswald")
    T(d, "WEST VIRGINIA", 350, 40, MUSTARD, fade(t, tsw + 0.2), f="oswald")
    K.stamp(d, "1962", 840, 1100, 70, RED, smoothstep(tsw + 2.0, tsw + 2.3, t))
    K.label(d, "ILLUSTRATION · CONCEPTUAL CROSS-SECTION", y=170)
    return cam(img, t, 2, 0.15, 1.02)


def s_535(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=(26, 26, 30, 255))
    k = smoothstep(10.5, wt("n3", 0.55), t)
    n = int(535 * k)
    cols = 27
    for i in range(n):
        r, c = divmod(i, cols)
        x, y = 120 + c * 31.5, 560 + r * 33
        col = (150, 140, 120) if i < 435 else MUSTARD
        K.person(d, x, y + 28, 0.17, col)
    K.counter_box(d, f"{n}", 380, 120, AMBER)
    T(d, "MEMBERS OF CONGRESS", 490, 40, CREAM, fade(t, 10.6), f="oswald")
    if t > wt("n3", 0.6):
        k2 = fade(t, wt("n3", 0.6))
        T(d, "435 HOUSE", 1240 - 60, 36, (190, 180, 160), k2, x=330, f="oswald")
        T(d, "100 SENATE", 1240 - 60, 36, MUSTARD, k2, x=760, f="oswald")
    if t > wt("n3", 0.82):
        K.stamp(d, "NUCLEAR SHELTER", W / 2, 840, 60, RED, smoothstep(wt("n3", 0.82), wt("n3", 0.82) + 0.3, t))
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 3, 0.1)


def s_inside(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=(46, 46, 44, 255))
    t1, t2 = wt("n4", 0.2), wt("n4", 0.5)
    if t < t1 + 0.3:  # bunks
        for r in range(3):
            for c in range(4):
                x, y = 120 + c * 220, 380 + r * 260
                for lv in range(2):
                    yy = y + lv * 110
                    d.rectangle([x, yy, x + 190, yy + 18], fill=(120, 112, 98, 255))
                    d.rectangle([x + 8, yy - 28, x + 182, yy], fill=(176, 168, 150, 255))
                    d.rectangle([x + 10, yy - 26, x + 50, yy - 6], fill=(220, 214, 200, 255))
                d.line([(x, y - 40), (x, y + 130)], fill=(90, 88, 84, 255), width=6)
                d.line([(x + 190, y - 40), (x + 190, y + 130)], fill=(90, 88, 84, 255), width=6)
        lab = "BUNKS"
    elif t < t2 + 0.3:  # food shelves
        for r in range(5):
            y = 360 + r * 170
            d.rectangle([100, y + 120, W - 100, y + 136], fill=(110, 96, 80, 255))
            for c in range(13):
                x = 120 + c * 65
                col = [(170, 60, 50), (200, 170, 80), (120, 140, 90)][(r + c) % 3]
                d.rectangle([x, y + 40, x + 52, y + 120], fill=col + (255,))
                d.rectangle([x, y + 64, x + 52, y + 84], fill=PAPER + (255,))
        lab = "FOOD FOR MONTHS"
    else:  # the meeting hall
        for r in range(7):
            for c in range(9):
                x, y = 120 + c * 100 + (r % 2) * 20, 560 + r * 80
                d.rounded_rectangle([x, y, x + 70, y + 40], 8, fill=(110, 40, 40, 255))
        d.rectangle([380, 380, 700, 480], fill=(90, 70, 56, 255))
        lab = "A HALL TO MEET IN"
    d.rectangle([180, 240, W - 180, 330], fill=(12, 12, 14, 215))
    T(d, lab, 285, 58, CREAM, stroke=3)
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 4, 0.15, 1.03)


def hall_room(d, x0, x1, convention):
    d.rectangle([x0, 260, x1, 1220], fill=(70, 64, 58, 255))
    d.rectangle([x0, 1060, x1, 1220], fill=(96, 84, 70, 255))
    if convention:
        for i in range(3):
            bx = x0 + 40 + i * 160
            d.rectangle([bx, 640, bx + 130, 760], fill=[(150, 60, 50), (60, 90, 130), (190, 150, 70)][i] + (255,))
            d.rectangle([bx + 10, 660, bx + 120, 690], fill=PAPER + (255,))
        for i in range(5):
            K.person(d, x0 + 70 + i * 100, 1090, 0.7, (150, 140, 120))
    else:
        for r in range(4):
            for c in range(4):
                d.rounded_rectangle([x0 + 50 + c * 115, 760 + r * 80, x0 + 130 + c * 115, 800 + r * 80], 8,
                                    fill=(110, 40, 40, 255))


def s_hall(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=(24, 24, 26, 255))
    tdoor = wt("n5", 0.7)
    if t < tdoor:  # before/after split
        hall_room(d, 0, W / 2 - 6, True)
        hall_room(d, W / 2 + 6, W, False)
        d.rectangle([W / 2 - 6, 200, W / 2 + 6, 1240], fill=CREAM + (255,))
        for side, lab, c in ((0, "HOTEL CONVENTIONS", CREAM), (1, "CONGRESS, IN A WAR", MUSTARD)):
            d.rectangle([side * W / 2 + 20, 300, side * W / 2 + W / 2 - 20, 380], fill=(12, 12, 14, 215))
            T(d, lab, 340, 38, c, fade(t, 20.0 + side * 0.6), x=side * W / 2 + W / 4, f="oswald")
        T(d, "SAME HALL", 520, 80, CREAM, fade(t, wt("n5", 0.45)), stroke=4)
        lab = "ILLUSTRATION · BEFORE / AFTER"
    else:  # the wall panel slides away to show the blast door
        d.rectangle([0, 260, W, 1220], fill=(70, 64, 58, 255))
        dx, dy = 240, 380
        d.rectangle([dx, dy, dx + 600, dy + 720], fill=(110, 112, 110, 255))
        d.rectangle([dx + 20, dy + 20, dx + 580, dy + 700], fill=(140, 142, 138, 255))
        for i in range(4):
            d.ellipse([dx + 520, dy + 120 + i * 150, dx + 560, dy + 160 + i * 150], fill=(90, 92, 90, 255))
        d.ellipse([dx + 230, dy + 290, dx + 370, dy + 430], outline=(80, 80, 80, 255), width=14)
        slide = ease_out(smoothstep(tdoor, tdoor + 0.8, t))
        d.rectangle([dx - 20 + 660 * slide, dy - 20, dx + 620 + 660 * slide, dy + 740], fill=(210, 196, 170, 255))
        for i in range(6):
            x = dx + 20 + i * 100 + 660 * slide
            d.line([(x, dy - 20), (x, dy + 740)], fill=(186, 170, 146, 255), width=4)
        K.counter_box(d, "~25 TONS", 1140, 70, AMBER, a=fade(t, tdoor + 0.6))
        T(d, "HIDDEN BEHIND THE WALL", 310, 50, CREAM, fade(t, tdoor), stroke=3)
        lab = "ILLUSTRATION · DOOR WEIGHT PER TOUR ACCOUNTS"
    K.label(d, lab, y=170)
    return cam(img, t, 5, 0.1)


def s_tv(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=(40, 36, 34, 255))
    k = ease_out(smoothstep(26.3, 26.8, t))
    cx, cy = W / 2, lerp(1400, 720, k)
    d.rounded_rectangle([cx - 300, cy - 240, cx + 300, cy + 220], 30, fill=(120, 86, 56, 255))
    d.rounded_rectangle([cx - 250, cy - 200, cx + 140, cy + 170], 40, fill=(30, 34, 38, 255))
    for i in range(3):
        d.ellipse([cx + 180, cy - 160 + i * 110, cx + 250, cy - 90 + i * 110], fill=(60, 50, 40, 255))
    d.line([(cx - 60, cy - 240), (cx - 160, cy - 360)], fill=(160, 150, 140, 255), width=6)
    d.line([(cx + 20, cy - 240), (cx + 120, cy - 360)], fill=(160, 150, 140, 255), width=6)
    for i in range(14):  # static
        y = cy - 190 + ((i * 29 + t * 400) % 350)
        d.line([(cx - 240, y), (cx + 130, y)], fill=(120, 130, 140, 90), width=3)
    d.rectangle([160, 260, W - 160, 360], fill=(12, 12, 14, 215))
    T(d, "\"TV REPAIR\"", 310, 66, CREAM, fade(t, 26.4), stroke=3)
    tc = wt("n6", 0.75)
    K.stamp(d, "COVER STORY", W / 2, 1070, 64, RED, smoothstep(tc, tc + 0.3, t))
    T(d, "A FRONT CALLED FORSYTHE ASSOCIATES", 1180, 32, MUSTARD, fade(t, tc + 0.3), f="oswald")
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 6, 0.12)


def s_exposed(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=(30, 28, 26, 255))
    tp = wt("n7", 0.55)
    if t < tp:
        k = smoothstep(30.4, tp - 0.3, t)
        yr = int(lerp(1962, 1992, k))
        K.counter_box(d, str(yr), 560, 160, AMBER, sub=f"{yr - 1962} YEARS SECRET")
        K.timeline(d, 140, 940, 980, (1962, 1992), [(1962, "", None), (1992, "", RED)], k)
        K.label(d, "TIMELINE", y=170)
        return cam(img, t, 7, 0.08)
    k = ease_out(smoothstep(tp, tp + 0.5, t))
    pap = Image.new("RGBA", (760, 880), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pap, "RGBA")
    pd.rectangle([0, 0, 760, 880], fill=PAPER + (255,))
    T(pd, "MAY 1992", 60, 34, INKC, x=380, f="oswald")
    pd.line([(30, 100), (730, 100)], fill=INKC + (255,), width=4)
    T(pd, "THE BUNKER", 190, 100, INKC, x=380)
    T(pd, "UNDER THE HOTEL", 300, 80, INKC, x=380)
    T(pd, "Congress's secret shelter revealed", 390, 32, INKC, x=380, f="oswald")
    for i in range(14):
        y = 450 + i * 28
        pd.rectangle([40, y, 360 if i % 4 else 300, y + 12], fill=(150, 140, 120, 255))
        pd.rectangle([400, y, 720 if i % 5 else 640, y + 12], fill=(150, 140, 120, 255))
    pap = pap.rotate(lerp(20, -3, k), expand=True, resample=3)
    sc = lerp(1.7, 1.0, k)
    pap = pap.resize((int(pap.width * sc), int(pap.height * sc)))
    img.paste(pap, (int(W / 2 - pap.width / 2), int(720 - pap.height / 2)), pap)
    d = ImageDraw.Draw(img, "RGBA")
    K.stamp(d, "EXPOSED", 790, 1130, 66, RED, smoothstep(wt("n7", 0.9), wt("n7", 0.9) + 0.3, t))
    K.label(d, "ILLUSTRATION · NOT THE REAL PAGE", y=170)
    return cam(img, t, 7, 0.1)


def s_tour(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=(80, 80, 76, 255))
    d.rectangle([0, 1000, W, 1240], fill=(64, 62, 58, 255))
    d.rectangle([700, 420, 1040, 1000], fill=(30, 30, 30, 255))                                   # open doorway
    d.polygon([(700, 420), (560, 380), (560, 1040), (700, 1000)], fill=(140, 142, 138, 255))    # swung-open door
    for i in range(7):
        x = lerp(-100, 820, smoothstep(36.4, 39.0, t)) - i * 110
        K.person(d, x, 1040, 1.0, (190, 176, 150) if i else MUSTARD)
        if i == 0:
            d.line([(x + 30, 870), (x + 30, 720)], fill=CREAM + (255,), width=5)
            d.rectangle([x + 30, 720, x + 100, 760], fill=RED + (255,))
    d.rectangle([140, 260, W - 140, 360], fill=(12, 12, 14, 215))
    T(d, "NOW OPEN FOR TOURS", 310, 64, CREAM, fade(t, 36.5), stroke=3)
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 8, 0.12)


def s_loop(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tq = wt("n9", 0.72)
    reveal = smoothstep(tq - 0.2, tq + 0.4, t)
    scene_top(d, t)
    bunker(d, t, reveal=reveal, lights=1.0)
    if t < NARR["n10"]:
        if t < tq:
            d.rectangle([140, 300, W - 140, 400], fill=(12, 12, 14, 215))
            T(d, "CHECKING IN?", 350, 64, CREAM, fade(t, 39.0), stroke=3)
        else:
            hook_text(d, fade(t, tq, 0.25))
            d.rectangle([180, 1040, W - 180, 1120], fill=(12, 12, 14, int(215 * reveal)))
            T(d, "ASK WHAT'S UNDERNEATH", 1080, 46, MUSTARD, 255 * reveal, f="oswald")
    K.wordmark(d, t, NARR["n10"])
    K.label(d, "ILLUSTRATION · CONCEPTUAL CROSS-SECTION", y=170)
    return cam(img, t, 1, 0.1, 1.0, cy=900)


SCENES = [(0.0, 4.45, s_hook), (4.45, 10.35, s_built), (10.35, 16.05, s_535), (16.05, 19.9, s_inside),
          (19.9, 26.25, s_hall), (26.25, 30.25, s_tv), (30.25, 36.45, s_exposed), (36.45, 38.9, s_tour),
          (38.9, DURATION + 0.01, s_loop)]


def thumbnail(out):
    from common import grade, to_img
    K._init()
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 0, W, H], fill=EARTH + (255,))
    sub = K.to_img(K.from_img(img)).copy()
    sd = ImageDraw.Draw(sub, "RGBA")
    scene_top(sd, 0.0)
    bunker(sd, 0.0, reveal=1.0, lights=1.0)
    img.paste(sub.crop((0, 380, W, 1240)).resize((W, 1009)), (0, 720))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 1729, W, H], fill=EARTH_D + (255,))
    for i in range(4):
        K.person(d, 250 + i * 190, 1605, 0.7, MUSTARD)
    d.rectangle([0, 190, W, 720], fill=(12, 12, 14, 230))
    T(d, "A SECRET CITY", 320, 140, CREAM, stroke=8)
    T(d, "UNDER A HOTEL?", 520, 150, MUSTARD, stroke=8)
    K.counter_box(d, "BUILT FOR 535 IN CONGRESS", 1700, 54, RED)
    d.rectangle([150, 1820, W - 150, 1900], fill=(12, 12, 14, 220))
    T(d, "WEST VIRGINIA · 1962", 1860, 44, CREAM, f="oswald")
    K.label(d, "ILLUSTRATION", y=140)
    g = grade(K.from_img(img), 0, 0.0, keep_color=0.6, grain=0.05, flicker=0.0, dust=True)
    to_img(g).convert("RGB").save(out)


if __name__ == "__main__":
    if sys.argv[1] == "thumb":
        thumbnail(sys.argv[2])
    else:
        K.main(SCENES, DURATION, s_hook)
