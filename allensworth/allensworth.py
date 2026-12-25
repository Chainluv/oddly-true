"""NO WAY. — Allen Allensworth and the town built for freedom (California, 1908). About 49.2s, vertical.
CLAUDE.md structure (series tags paused): hook on frame 0, a new visual every 2-3s, looping ending, safe-zone
captions, NO WAY. film grade (kit3d grade, which keeps the 3D light). The opener and the "schools, businesses" moment
are 3D shots from kit3d (renders/town from kit3d/town_1908.py, renders/school from school3d.py); everything else is
2D. Respectful: the portrait is a generic uniformed silhouette (no likeness), the map is stylized, the town is a
reconstruction.
Hedged: the land figure varies by account, so it reads "~800 ACRES · ACCOUNTS VARY".

    python3 allensworth.py out.mp4          render
    python3 allensworth.py prefix f1 f2 ... preview frames
    python3 allensworth.py thumb out.png    vertical thumbnail
"""
import os
import sys

import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import kit as K  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "kit3d"))
from kit import W, H, T, fade, cam, lerp, smoothstep, ease_out, AMBER, RED, CREAM, PAPER, INKC  # noqa: E402

NARR = {"n1": 0.1, "n2": 6.1, "n3": 8.67, "n4": 17.27, "n5": 20.63, "n6": 27.25, "n7": 30.46, "n8": 34.2,
        "n9": 38.3, "n10": 42.17, "n11": 47.4}
DURATION = 49.2
TEXT = {"n1": "IMAGINE BEING BORN INTO SLAVERY, AND LATER HELPING BUILD AN ENTIRE TOWN DEDICATED TO FREEDOM.",
        "n2": "THAT'S THE STORY OF ALLEN ALLENSWORTH.",
        "n3": "BORN IN KENTUCKY IN 1842, HE ESCAPED SLAVERY DURING THE CIVIL WAR, PURSUED AN EDUCATION, AND ROSE TO "
              "LIEUTENANT COLONEL IN THE U.S. ARMY.",
        "n4": "BUT HIS GREATEST AMBITION CAME AFTER RETIREMENT.",
        "n5": "IN 1908, HE AND FOUR OTHER FOUNDERS STARTED A CALIFORNIA TOWN WHERE BLACK AMERICANS COULD GOVERN "
              "THEMSELVES.",
        "n6": "TOGETHER, THEY ACQUIRED ABOUT 800 ACRES.",
        "n7": "THE TOWN GREW SCHOOLS, BUSINESSES, HOMES AND A LIBRARY.",
        "n8": "DESPITE HARDSHIP AND WATER SHORTAGES, ITS LEGACY SURVIVED.",
        "n9": "TODAY, ALLENSWORTH IS A CALIFORNIA STATE HISTORIC PARK.",
        "n10": "FROM SLAVERY TO BUILDING AN INDEPENDENT TOWN. NOW THAT'S HISTORY WORTH REMEMBERING.",
        "n11": "NO WAY."}
SPOKEN = {"1842,": "eighteen forty-two", "1908,": "nineteen oh eight", "800": "eight hundred"}
KEYWORDS = {"SLAVERY,", "TOWN", "FREEDOM.", "ALLEN", "ALLENSWORTH.", "1842,", "ESCAPED", "EDUCATION,", "LIEUTENANT",
            "COLONEL", "AMBITION", "1908,", "FOUNDERS", "GOVERN", "THEMSELVES.", "800", "ACRES.", "SCHOOLS,",
            "LIBRARY.", "WATER", "LEGACY", "SURVIVED.", "HISTORIC", "PARK.", "INDEPENDENT", "REMEMBERING.", "WAY."}
K.setup(HERE, NARR, TEXT, SPOKEN, KEYWORDS)
wt = K.word_t
GOLD, ORANGE = (206, 168, 90), (190, 110, 60)
SKY0, SKY1 = (58, 42, 30), (150, 104, 60)
SIL = (22, 16, 12)
WOOD = (120, 86, 58)


_PL = {}


def plate(name, t):
    """A frame of a kit3d shot (t = seconds from the start of that shot), as an RGB PIL image."""
    if name not in _PL:
        from plate3d import Plate
        _PL[name] = Plate(os.path.join(HERE, "renders", name))
    return _PL[name].at(t).convert("RGB")


# ---------------------------------------------------------------- drawing helpers
def sky(d, y0=200, y1=1000, sun=(540, 820), heat=0.0):
    for y in range(y0, y1, 8):
        k = (y - y0) / (y1 - y0)
        c = tuple(int(lerp(a, b, k)) for a, b in zip(SKY0, SKY1))
        if heat:
            c = tuple(int(lerp(v, w, heat * 0.5)) for v, w in zip(c, (190, 120, 60)))
        d.rectangle([0, y, W, y + 8], fill=c + (255,))
    sx, sy = sun
    for r, a in ((260, 30), (180, 60)):
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=GOLD + (a,))
    d.ellipse([sx - 110, sy - 110, sx + 110, sy + 110], fill=(236, 206, 140, 255))


def building(d, kind, x, by, k=1.0, a=255):
    """Flat western-town buildings rising from the ground (k 0..1)."""
    if k <= 0:
        return
    a = int(a)
    hgt = {"school": 260, "store": 220, "home": 170, "library": 240, "church": 300, "tower": 330}[kind]
    w = {"school": 220, "store": 200, "home": 150, "library": 200, "church": 150, "tower": 90}[kind]
    h = hgt * ease_out(k)
    c = (WOOD if kind != "library" else (150, 110, 70)) + (a,)
    if kind == "tower":
        d.rectangle([x - 8, by - h, x - 2, by], fill=SIL + (a,))
        d.rectangle([x + w - 8, by - h, x + w - 2, by], fill=SIL + (a,))
        d.rectangle([x - 20, by - h - 10, x + w + 10, by - h + 90], fill=(90, 70, 50, a))
        return
    d.rectangle([x, by - h, x + w, by], fill=c)
    if kind in ("school", "home", "church", "library"):
        d.polygon([(x - 14, by - h), (x + w / 2, by - h - 70 * ease_out(k)), (x + w + 14, by - h)], fill=(80, 56, 38, a))
    if kind == "store":
        d.rectangle([x - 10, by - h - 50 * ease_out(k), x + w + 10, by - h], fill=(80, 56, 38, a))
    if kind == "church":
        d.rectangle([x + w / 2 - 14, by - h - 150, x + w / 2 + 14, by - h - 60], fill=(80, 56, 38, a))
    if k > 0.8:
        d.rectangle([x + w / 2 - 22, by - 70, x + w / 2 + 22, by], fill=SIL + (a,))
        for wx in (x + 24, x + w - 54):
            d.rectangle([wx, by - h + 40, wx + 30, by - h + 80], fill=(236, 206, 140, int(a * 0.85)))


TOWN = [("school", 60, 0.0), ("store", 310, 0.5), ("home", 540, 1.0), ("library", 720, 1.5), ("home", 935, 2.0)]


def town(d, t, t0=None, ground=1080, heat=0.0):
    """The town; with t0 set, it assembles building by building from t0."""
    sky(d, heat=heat)
    d.rectangle([0, ground, W, 1240], fill=(70, 52, 36, 255))
    d.rectangle([0, ground, W, ground + 14], fill=(110, 84, 58, 255))
    for kind, x, dt in TOWN:
        k = 1.0 if t0 is None else smoothstep(t0 + dt, t0 + dt + 0.6, t)
        building(d, kind, x, ground, k)


def officer(d, cx, cy, s=1.0, a=255):
    """A generic uniformed bust in flat shapes: no likeness. Collar insignia: a silver oak leaf (lt. colonel)."""
    a = int(a)
    coat = (46, 52, 70, a)
    d.pieslice([cx - 250 * s, cy + 40 * s, cx + 250 * s, cy + 520 * s], 180, 360, fill=coat)
    d.rectangle([cx - 46 * s, cy - 20 * s, cx + 46 * s, cy + 80 * s], fill=(92, 64, 46, a))              # neck
    d.ellipse([cx - 100 * s, cy - 230 * s, cx + 100 * s, cy + 20 * s], fill=(92, 64, 46, a))             # head
    d.ellipse([cx - 112 * s, cy - 250 * s, cx + 112 * s, cy - 150 * s], fill=coat)                       # cap
    d.rectangle([cx - 120 * s, cy - 170 * s, cx + 120 * s, cy - 140 * s], fill=(30, 30, 40, a))          # visor
    d.polygon([(cx - 60 * s, cy + 80 * s), (cx, cy + 200 * s), (cx + 60 * s, cy + 80 * s)], fill=(230, 224, 210, a))
    for side in (-1, 1):  # oak leaf insignia
        ox = cx + side * 150 * s
        d.ellipse([ox - 22 * s, cy + 150 * s, ox + 22 * s, cy + 190 * s], fill=(200, 200, 205, a))
    for i in range(4):
        d.ellipse([cx - 8 * s, cy + 230 * s + i * 60 * s, cx + 8 * s, cy + 246 * s + i * 60 * s], fill=GOLD + (a,))


def frame_card(d, x0, y0, w, h, a=255):
    a = int(a)
    d.rectangle([x0 - 16, y0 - 16, x0 + w + 16, y0 + h + 16], fill=GOLD + (a,))
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(40, 32, 26, a))


def person(d, x, by, s=1.0, col=(70, 52, 40), a=255, hat=True):
    a = int(a)
    c = col + (a,)
    d.ellipse([x - 26 * s, by - 190 * s, x + 26 * s, by - 138 * s], fill=c)
    d.rounded_rectangle([x - 40 * s, by - 132 * s, x + 40 * s, by - 46 * s], int(18 * s), fill=c)
    d.rectangle([x - 30 * s, by - 56 * s, x - 6 * s, by], fill=c)
    d.rectangle([x + 6 * s, by - 56 * s, x + 30 * s, by], fill=c)
    if hat:
        d.ellipse([x - 44 * s, by - 186 * s, x + 44 * s, by - 170 * s], fill=SIL + (a,))
        d.rectangle([x - 26 * s, by - 214 * s, x + 26 * s, by - 178 * s], fill=SIL + (a,))


def hook_text(d, a=255):
    a = a / 255
    d.rectangle([0, 220, W, 520], fill=(18, 13, 10, int(215 * a)))
    T(d, "BORN INTO SLAVERY.", 310, 92, CREAM, 255 * a, stroke=5)
    T(d, "HE HELPED BUILD A TOWN.", 430, 78, GOLD, 255 * a, stroke=5)


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = plate("town", t)
    d = ImageDraw.Draw(img, "RGBA")
    if t > 2.8:  # a freedom timeline strip
        k = smoothstep(2.8, 4.4, t)
        d.rectangle([90, 600, W - 90, 690], fill=(18, 13, 10, 200))
        d.line([(160, 645), (lerp(160, 920, k), 645)], fill=GOLD + (255,), width=8)
        T(d, "1842", 645, 40, CREAM, x=110, f="oswald", stroke=2)
        if k > 0.95:
            T(d, "1908", 645, 40, GOLD, x=880, f="oswald", stroke=2)
        T(d, "ENSLAVED  ...  FOUNDER", 715, 30, CREAM, 255 * k, f="oswald")
    if text:
        hook_text(d)
    K.label(d, "3D RECONSTRUCTION", y=170)
    return K.from_img(img)


def s_name(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=(30, 24, 20, 255))
    k = ease_out(smoothstep(6.15, 6.7, t))
    frame_card(d, 240, lerp(1300, 300, k), 600, 600)
    officer(d, W / 2, lerp(1300, 300, k) + 300, 0.85)
    T(d, "ALLEN ALLENSWORTH", 1010, 84, CREAM, fade(t, 6.5), stroke=4)
    T(d, "1842 – 1914", 1100, 44, GOLD, fade(t, 6.8), f="oswald")
    K.label(d, "RESPECTFUL RECONSTRUCTION · NO LIKENESS", y=170)
    return cam(img, t, 2, 0.2)


def s_life(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=(30, 24, 20, 255))
    tp = wt("n3", 0.66)
    if t < tp:  # life timeline, read top to bottom
        steps = (("1842", "BORN ENSLAVED", "LOUISVILLE, KENTUCKY", 8.8), ("1862", "ESCAPES TO UNION LINES", "DURING THE CIVIL WAR", wt("n3", 0.22)),
                 ("1860s–80s", "SCHOOL, MINISTRY", "A HARD-WON EDUCATION", wt("n3", 0.42)))
        d.line([(200, 340), (200, lerp(340, 1140, smoothstep(8.7, tp - 0.3, t)))], fill=GOLD + (255,), width=8)
        for i, (yr, a1, a2, t0) in enumerate(steps):
            y = 400 + i * 270
            al = 255 * fade(t, t0, 0.3)
            if al <= 2:
                continue
            d.ellipse([180, y - 20, 220, y + 20], fill=GOLD + (int(al),))
            T(d, yr, y - 20, 64, GOLD, al, x=260, anchor="lm", stroke=3)
            T(d, a1, y + 50, 48, CREAM, al, x=260, anchor="lm")
            T(d, a2, y + 100, 32, CREAM, al * 0.8, x=260, anchor="lm", f="oswald")
        K.label(d, "TIMELINE", y=170)
    else:  # the military portrait
        frame_card(d, 240, 300, 600, 600)
        officer(d, W / 2, 600, 0.85)
        k = smoothstep(tp, tp + 0.4, t)
        d.rectangle([90, 940, W - 90, 1170], fill=(18, 13, 10, int(220 * k)))
        T(d, "LIEUTENANT COLONEL", 1000, 70, GOLD, 255 * k, stroke=3)
        T(d, "U.S. ARMY · RETIRED 1906", 1070, 40, CREAM, 255 * k, f="oswald")
        T(d, "HIGHEST-RANKING BLACK OFFICER OF HIS TIME", 1125, 30, CREAM, 255 * fade(t, tp + 0.6), f="oswald")
        K.label(d, "RESPECTFUL RECONSTRUCTION · NO LIKENESS", y=170)
    return cam(img, t, 3, 0.2)


US = [(90, 420), (300, 380), (560, 390), (800, 360), (1000, 380), (1010, 520), (960, 640), (980, 760), (880, 880),
      (700, 860), (540, 960), (400, 900), (250, 840), (140, 720), (80, 560)]
KY, CA = (760, 600), (170, 650)


def s_map(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([40, 250, W - 40, 1210], fill=(34, 30, 28, 255))
    d.polygon(US, fill=(96, 84, 66, 255), outline=CREAM + (255,))
    k = smoothstep(17.6, 19.8, t)
    pts = []
    for u in np.linspace(0, k, 40):
        pts.append((lerp(KY[0], CA[0], u), lerp(KY[1], CA[1], u) - 220 * np.sin(np.pi * u)))
    if len(pts) > 1:
        d.line(pts, fill=GOLD + (255,), width=8)
    for (x, y), lab, al in ((KY, "KENTUCKY", 255), (CA, "CALIFORNIA", 255 * smoothstep(0.85, 1.0, k))):
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=ORANGE + (int(al),))
        T(d, lab, y + 60, 40, CREAM, al, x=x + (40 if lab == "CALIFORNIA" else 0), f="oswald", stroke=2)
    T(d, "AFTER RETIREMENT:", 320, 52, CREAM, stroke=3)
    T(d, "A BIGGER DREAM", 1050, 70, GOLD, fade(t, 18.4), stroke=4)
    K.label(d, "STYLIZED MAP", y=170)
    return cam(img, t, 4, 0.2)


def s_found(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    sky(d, sun=(540, 900))
    d.rectangle([0, 1080, W, 1240], fill=(70, 52, 36, 255))
    T(d, "1908", 320, 150, GOLD, stroke=6)
    T(d, "FIVE FOUNDERS", 440, 64, CREAM, fade(t, 20.8), stroke=4)
    for i in range(5):
        k = ease_out(smoothstep(21.0 + i * 0.3, 21.5 + i * 0.3, t))
        person(d, 220 + i * 160, 1080, 1.35, a=255 * k, hat=(i % 2 == 0))
    kk = smoothstep(wt("n5", 0.7), wt("n5", 0.7) + 0.4, t)
    if kk > 0:
        d.rectangle([70, 540, W - 70, 680], fill=(18, 13, 10, int(210 * kk)))
        T(d, "A TOWN WHERE BLACK AMERICANS", 585, 44, CREAM, 255 * kk, f="oswald")
        T(d, "GOVERNED THEMSELVES", 640, 50, GOLD, 255 * kk)
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 5, 0.2)


def s_land(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=(30, 24, 20, 255))
    cols, rows = 10, 8
    x0, y0, cw = 140, 460, 80
    n = int(cols * rows * smoothstep(27.35, 29.6, t))
    for i in range(cols * rows):
        r, c = divmod(i, cols)
        fill = (150, 120, 70, 255) if i < n else (60, 48, 38, 255)
        d.rectangle([x0 + c * cw + 3, y0 + r * cw + 3, x0 + (c + 1) * cw - 3, y0 + (r + 1) * cw - 3], fill=fill)
    v = 800 * smoothstep(27.35, 29.6, t)
    T(d, f"~{v:,.0f} ACRES", 330, 110, GOLD, stroke=5)
    T(d, "TULARE COUNTY · ACCOUNTS VARY", 1150, 34, CREAM, fade(t, 28.0), f="oswald")
    K.label(d, "ILLUSTRATION · NOT TO SCALE", y=170)
    return cam(img, t, 6, 0.2)


def s_town(t):
    img = plate("school", t - 30.46)
    d = ImageDraw.Draw(img, "RGBA")
    heat = smoothstep(34.3, 35.3, t) * (1 - smoothstep(37.0, 38.0, t))
    if heat:
        d.rectangle([0, 0, W, H], fill=(190, 96, 40, int(80 * heat)))
    labels = (("SCHOOLS", 330, 560, 30.9), ("BUSINESSES", 750, 560, wt("n7", 0.35)),
              ("HOMES", 330, 650, wt("n7", 0.6)), ("A LIBRARY", 750, 650, wt("n7", 0.82)))
    for lab, x, y, t0 in labels:
        a = fade(t, t0) * (1 - heat)
        if a > 0:
            d.rounded_rectangle([x - 170, y - 36, x + 170, y + 36], 10, fill=(18, 13, 10, int(0.8 * a)))
            T(d, lab, y, 44, CREAM, a, x=x, f="oswald")
    if t > 34.2:  # hardship: the water runs low, but the town stands
        kt = smoothstep(34.4, 36.4, t)
        d.rectangle([60, 260, W - 60, 380], fill=(18, 13, 10, 210))
        T(d, "WATER SHORTAGES" if t < 36.6 else "THE LEGACY SURVIVED", 320, 70, ORANGE if t < 36.6 else GOLD, stroke=4)
        if t < 36.6:
            d.rounded_rectangle([70, 480, 150, 760], 12, fill=(18, 13, 10, 210), outline=CREAM + (200,), width=3)
            d.rectangle([82, 492 + int(256 * kt), 138, 748], fill=(90, 130, 160, 255))
            T(d, "WATER", 800, 30, CREAM, x=110, f="oswald", stroke=2)
    K.label(d, "3D RECONSTRUCTION", y=170)
    return K.from_img(img)


def s_park(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    town(d, t)
    k = ease_out(smoothstep(38.35, 38.9, t))  # a park sign rises
    by = lerp(1300, 1060, k)
    d.rectangle([300, by - 40, 320, by + 60], fill=SIL + (255,))
    d.rectangle([760, by - 40, 780, by + 60], fill=SIL + (255,))
    d.rectangle([180, by - 330, 900, by - 40], fill=(70, 52, 36, 255), outline=GOLD + (255,), width=8)
    T(d, "COLONEL ALLENSWORTH", by - 250, 60, CREAM)
    T(d, "STATE HISTORIC PARK", by - 170, 56, GOLD)
    T(d, "CALIFORNIA STATE PARKS", by - 95, 30, CREAM, f="oswald")
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 8, 0.2)


def s_loop(t):
    t_card = wt("n10", 0.45)
    img = K.to_img(s_hook(max(0.0, 1.6 - (t - 42.17) * 0.25), text=False)).convert("RGB")   # pulls back to frame 0
    d = ImageDraw.Draw(img, "RGBA")
    if t < NARR["n11"]:
        if t < t_card:
            hook_text(d, 255 * fade(t, 42.2))
        else:  # the end card
            a = fade(t, t_card)
            d.rectangle([0, 220, W, 520], fill=(18, 13, 10, 215))
            T(d, "ALLENSWORTH, CALIFORNIA", 320, 78, CREAM, 255 * a, stroke=5)
            T(d, "EST. 1908", 430, 80, GOLD, 255 * a, stroke=5)
    K.wordmark(d, t, NARR["n11"])
    return K.from_img(img)


GRADE3D = dict(keep_color=0.8, contrast=1.08, grain=0.035, flicker=0.012, dust=True)   # kit3d README grade
SCENES = [(0.0, 6.1, s_hook), (6.1, 8.67, s_name), (8.67, 17.27, s_life), (17.27, 20.63, s_map),
          (20.63, 27.25, s_found), (27.25, 30.46, s_land), (30.46, 38.3, s_town), (38.3, 42.17, s_park),
          (42.17, DURATION + 0.01, s_loop)]


def thumbnail(out):
    from common import grade, to_img
    K._init()
    img = plate("town", 6.0)
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 700], fill=(18, 13, 10, 215))
    T(d, "THEY BUILT", 340, 150, CREAM, stroke=8)
    T(d, "THEIR OWN TOWN", 550, 140, GOLD, stroke=8)
    d.rectangle([150, 1780, W - 150, 1870], fill=(18, 13, 10, 210))
    T(d, "ALLENSWORTH, CALIFORNIA · 1908", 1825, 48, CREAM, f="oswald")
    K.label(d, "3D RECONSTRUCTION", y=150)
    g = grade(K.from_img(img), 0, 0.0, **GRADE3D)
    to_img(g).convert("RGB").save(out)


if __name__ == "__main__":
    if sys.argv[1] == "thumb":
        thumbnail(sys.argv[2])
    else:
        K.main(SCENES, DURATION, s_hook, GRADE3D)
