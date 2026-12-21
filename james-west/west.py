"""NO WAY. — The Man Behind Almost Every Microphone (James Edward West). About 42.8s, vertical.
CLAUDE.md structure (series tags paused): hook on frame 0, a new visual every 2-3s, looping ending, safe-zone
captions, NO WAY. film grade. Flat illustrations only: a respectful generic portrait (labelled NOT A LIKENESS),
a stylized East Coast map, a conceptual microphone cross-section and generic device icons. The 90% figure is
attributed to the National Inventors Hall of Fame and the 2 billion a year to the Franklin Institute.

    python3 west.py out.mp4          render
    python3 west.py prefix f1 f2 ... preview frames
    python3 west.py thumb out.png    vertical thumbnail
"""
import os
import sys

import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import kit as K  # noqa: E402
from kit import W, H, T, fade, cam, lerp, smoothstep, ease_out, AMBER, RED, CREAM, PAPER, INKC  # noqa: E402

NARR = {"n1": 0.1, "n2": 4.3, "n3": 9.35, "n4": 13.55, "n5": 21.25, "n6": 27.7, "n7": 31.35, "n8": 34.45,
        "n9": 37.5, "n10": 40.75}
DURATION = 42.8
TEXT = {"n1": "ALMOST EVERY MICROPHONE AROUND YOU TRACES BACK TO ONE MAN.",
        "n2": "JAMES EDWARD WEST WAS BORN IN VIRGINIA, IN 1931.",
        "n3": "AT BELL LABS IN NEW JERSEY, HE TEAMED UP WITH GERHARD SESSLER.",
        "n4": "IN 1962, THEY INVENTED THE FOIL ELECTRET MICROPHONE. SMALL, CHEAP, AND TOUGH, WITH A CHARGE BUILT RIGHT IN.",
        "n5": "TODAY, ABOUT 90% OF MICROPHONES ARE BASED ON IT, ACCORDING TO THE NATIONAL INVENTORS HALL OF FAME.",
        "n6": "YOUR PHONE. HEARING AIDS. LAPTOPS. RECORDING GEAR.",
        "n7": "MORE THAN 2 BILLION ARE MADE EVERY YEAR.",
        "n8": "AND MOST PEOPLE HAVE NEVER HEARD HIS NAME.",
        "n9": "JAMES EDWARD WEST. REMEMBER THAT NAME.",
        "n10": "NO WAY."}
SPOKEN = {"1931.": "nineteen thirty one", "1962,": "nineteen sixty two", "90%": "ninety percent", "2": "two"}
KEYWORDS = {"EVERY", "MICROPHONE", "ONE", "MAN.", "JAMES", "EDWARD", "WEST", "VIRGINIA,", "1931.", "BELL", "LABS",
            "JERSEY,", "SESSLER.", "1962,", "FOIL", "ELECTRET", "SMALL,", "CHEAP,", "TOUGH,", "CHARGE", "90%",
            "PHONE.", "HEARING", "AIDS.", "LAPTOPS.", "RECORDING", "GEAR.", "2", "BILLION", "YEAR.", "NEVER",
            "NAME.", "WEST.", "REMEMBER", "WAY."}
K.setup(HERE, NARR, TEXT, SPOKEN, KEYWORDS)
wt = K.word_t
MUSTARD = (214, 168, 58)
WARM = (198, 140, 72)
BG = (34, 30, 28)
SKIN, HAIR, SUIT, SHIRT, TIE = (120, 78, 52), (28, 22, 20), (52, 60, 78), (232, 226, 212), (150, 56, 44)
METAL, METAL_D = (176, 170, 158), (120, 116, 108)
PCX, PCY = W / 2, 820   # portrait centre (shared by the hook and the loop)


# ---------------------------------------------------------------- drawing helpers
def portrait(d, cx, cy, s=1.0, a=255):
    """A respectful generic flat bust (not a likeness): round frame, suit and tie, warm backdrop."""
    a = int(a)
    r = 230 * s
    d.ellipse([cx - r - 12 * s, cy - r - 12 * s, cx + r + 12 * s, cy + r + 12 * s], fill=MUSTARD + (a,))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(70, 56, 48, a))
    d.chord([cx - 170 * s, cy + 40 * s, cx + 170 * s, cy + 400 * s], 180, 360, fill=SUIT + (a,))
    d.polygon([(cx - 40 * s, cy + 50 * s), (cx + 40 * s, cy + 50 * s), (cx, cy + 150 * s)], fill=SHIRT + (a,))
    d.polygon([(cx - 14 * s, cy + 60 * s), (cx + 14 * s, cy + 60 * s), (cx + 20 * s, cy + 200 * s),
               (cx - 20 * s, cy + 200 * s)], fill=TIE + (a,))
    d.rectangle([cx - 30 * s, cy + 10 * s, cx + 30 * s, cy + 60 * s], fill=SKIN + (a,))
    d.ellipse([cx - 78 * s, cy - 160 * s, cx + 78 * s, cy + 30 * s], fill=SKIN + (a,))
    d.chord([cx - 80 * s, cy - 168 * s, cx + 80 * s, cy - 40 * s], 180, 360, fill=HAIR + (a,))


def mic_icon(d, x, y, s=1.0, col=CREAM, a=255):
    a = int(a)
    d.rounded_rectangle([x - 14 * s, y - 30 * s, x + 14 * s, y + 10 * s], int(14 * s), fill=col + (a,))
    d.arc([x - 22 * s, y - 14 * s, x + 22 * s, y + 22 * s], 0, 180, fill=col + (a,), width=max(1, int(4 * s)))
    d.line([(x, y + 22 * s), (x, y + 34 * s)], fill=col + (a,), width=max(1, int(4 * s)))
    d.line([(x - 12 * s, y + 34 * s), (x + 12 * s, y + 34 * s)], fill=col + (a,), width=max(1, int(4 * s)))


def hook_text(d, a=255):
    a = a / 255
    d.rectangle([0, 220, W, 470], fill=(14, 12, 12, int(215 * a)))
    T(d, "ALMOST EVERY MIC", 290, 96, CREAM, 255 * a, stroke=6)
    T(d, "TRACES BACK TO ONE MAN", 405, 72, MUSTARD, 255 * a, stroke=5)


def mic_field(d, t, k=1.0):
    """A ring of small microphone icons with lines converging on the portrait."""
    for i in range(36):
        ang = i / 36 * 2 * np.pi + 0.05 * t
        rr = 400 + 40 * (i % 3)
        x, y = PCX + rr * np.cos(ang), PCY + rr * 0.92 * np.sin(ang)
        if y < 490 or y > 1230:
            continue
        a = 255 * k
        e = smoothstep(0.0, 1.0, k)
        d.line([(x, y), (lerp(x, PCX, 0.45 * e), lerp(y, PCY, 0.45 * e))], fill=MUSTARD + (int(90 * k),), width=3)
        mic_icon(d, x, y, 0.9, CREAM, a)


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=BG + (255,))
    mic_field(d, t, 1.0 if not text else 0.4 + 0.6 * smoothstep(0.0, 2.0, t))
    portrait(d, PCX, PCY, 0.95)
    if text:
        hook_text(d)
    K.label(d, "ILLUSTRATION · NOT A LIKENESS", y=170)
    return cam(img, t, 1, 0.15, 1.0 + 0.04 * min(t, 4.3) / 4.3, cy=PCY)


def east_coast(d):
    d.rectangle([0, 200, W, 1240], fill=(30, 44, 58, 255))
    land = (88, 82, 70, 255)
    d.polygon([(0, 200), (760, 200), (800, 300), (740, 360), (780, 440), (700, 520), (730, 620), (660, 700),
               (690, 820), (620, 920), (640, 1040), (560, 1140), (540, 1240), (0, 1240)], fill=land)
    d.polygon([(250, 820), (560, 760), (640, 820), (600, 960), (260, 960)], fill=(110, 100, 84, 255))   # VA
    d.polygon([(640, 420), (720, 450), (700, 560), (650, 540)], fill=(110, 100, 84, 255))               # NJ
    T(d, "VIRGINIA", 900, 40, CREAM, 220, x=430, f="oswald")
    T(d, "NEW JERSEY", 380, 36, CREAM, 220, x=820, f="oswald")
    T(d, "ATLANTIC", 1000, 40, (140, 170, 190), 200, x=900, f="oswald")
    return (420, 860), (680, 500)


def s_born(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    va, nj = east_coast(d)
    tp = 4.6
    if t > tp:
        for k in range(3):
            r = ((t - tp) * 140 + k * 70) % 210
            d.ellipse([va[0] - r, va[1] - r, va[0] + r, va[1] + r], outline=MUSTARD + (int(220 * (1 - r / 210)),), width=5)
        d.ellipse([va[0] - 14, va[1] - 14, va[0] + 14, va[1] + 14], fill=MUSTARD + (255,))
    k = fade(t, wt("n2", 0.1))
    d.rectangle([80, 260, W - 80, 420], fill=(14, 12, 12, int(k * 0.86)))
    T(d, "JAMES EDWARD WEST", 320, 72, CREAM, k, stroke=3)
    T(d, "BORN 1931 · VIRGINIA", 390, 40, MUSTARD, fade(t, wt("n2", 0.6)), f="oswald")
    K.label(d, "STYLIZED MAP · NOT TO SCALE", y=170)
    return cam(img, t, 2, 0.12, 1.0 + 0.04 * smoothstep(4.3, 9.3, t), cx=va[0], cy=va[1])


def s_lab(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tm = wt("n3", 0.55)
    if t < tm:
        va, nj = east_coast(d)
        k = smoothstep(9.4, tm - 0.2, t)
        pts = [(lerp(va[0], nj[0], u), lerp(va[1], nj[1], u) - 120 * np.sin(np.pi * u)) for u in np.linspace(0, k, 30)]
        if len(pts) > 1:
            d.line(pts, fill=MUSTARD + (255,), width=8)
        d.ellipse([va[0] - 12, va[1] - 12, va[0] + 12, va[1] + 12], fill=MUSTARD + (255,))
        if k > 0.98:
            d.ellipse([nj[0] - 16, nj[1] - 16, nj[0] + 16, nj[1] + 16], fill=RED + (255,))
        d.rectangle([140, 1080, W - 140, 1170], fill=(14, 12, 12, 215))
        T(d, "BELL LABS · NEW JERSEY", 1125, 50, CREAM, fade(t, 10.2), stroke=2)
        K.label(d, "STYLIZED MAP · NOT TO SCALE", y=170)
        return cam(img, t, 3, 0.1)
    d.rectangle([0, 200, W, 1240], fill=(44, 46, 50, 255))
    d.rectangle([0, 980, W, 1240], fill=(60, 58, 54, 255))
    d.rectangle([140, 820, 940, 860], fill=(110, 96, 80, 255))                                     # lab bench
    for i in range(3):
        d.rectangle([200 + i * 240, 740, 300 + i * 240, 820], fill=METAL_D + (255,))
        d.ellipse([230 + i * 240, 760, 270 + i * 240, 800], fill=(90, 160, 110, 255))
    K.person(d, 340, 1060, 1.6, WARM)
    K.person(d, 740, 1060, 1.6, (150, 150, 160))
    T(d, "WEST", 1120, 44, MUSTARD, fade(t, tm), x=340, f="oswald")
    T(d, "SESSLER", 1120, 44, CREAM, fade(t, tm + 0.2), x=740, f="oswald")
    d.rectangle([200, 300, W - 200, 400], fill=(14, 12, 12, 215))
    T(d, "A TEAM", 350, 70, CREAM, fade(t, tm), stroke=3)
    K.label(d, "ILLUSTRATION · NOT LIKENESSES", y=170)
    return cam(img, t, 3, 0.1)


def mic_section(d, t, cx=W / 2, cy=760, s=1.0):
    """Conceptual cross-section of a foil electret capsule: housing, charged foil, air gap, backplate."""
    hw, hh = 300 * s, 260 * s
    d.rounded_rectangle([cx - hw, cy - hh, cx + hw, cy + hh], int(30 * s), fill=METAL_D + (255,))
    d.rounded_rectangle([cx - hw + 26 * s, cy - hh + 26 * s, cx + hw - 26 * s, cy + hh - 26 * s], int(20 * s),
                        fill=(30, 28, 28, 255))
    for i in range(7):  # front grille holes
        y = cy - hh + 60 * s + i * 66 * s
        d.rectangle([cx - hw - 4, y, cx - hw + 26 * s, y + 24 * s], fill=(30, 28, 28, 255))
    # the foil diaphragm vibrates with incoming sound
    fx = cx - 150 * s
    wob = 14 * s * np.sin(t * 22)
    pts = [(fx + wob * np.sin(np.pi * u), cy - 200 * s + 400 * s * u) for u in np.linspace(0, 1, 30)]
    d.line(pts, fill=MUSTARD + (255,), width=int(10 * s))
    for i in range(6):
        y = cy - 170 * s + i * 66 * s
        T(d, "+", y, int(34 * s), (240, 210, 120), 255, x=fx + 30 * s + wob * 0.7)
    d.rectangle([cx + 20 * s, cy - 200 * s, cx + 60 * s, cy + 200 * s], fill=METAL + (255,))   # backplate
    for i in range(5):
        y = cy - 160 * s + i * 80 * s
        d.rectangle([cx + 20 * s, y, cx + 60 * s, y + 20 * s], fill=(30, 28, 28, 255))
    for k in range(3):  # sound waves arriving
        r = ((t * 260) + k * 90) % 270
        d.arc([cx - hw - 80 - r, cy - r, cx - hw - 80 + r, cy + r], 120, 240, fill=CREAM + (int(200 * (1 - r / 270)),), width=5)


def s_mic(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=BG + (255,))
    K.stamp(d, "1962", 860, 300, 70, RED, smoothstep(13.6, 13.9, t))
    T(d, "FOIL ELECTRET MIC", 300, 60, CREAM, fade(t, wt("n4", 0.15)), x=400, stroke=3)
    mic_section(d, t, cy=720)
    tl = wt("n4", 0.3)
    T(d, "CHARGED FOIL", 1010, 36, MUSTARD, fade(t, tl), x=330, f="oswald")
    T(d, "BACKPLATE", 1010, 36, CREAM, fade(t, tl + 0.3), x=600, f="oswald")
    for i, (w, frac) in enumerate((("SMALL", 0.55), ("CHEAP", 0.62), ("TOUGH", 0.7))):
        tw = wt("n4", frac)
        if t > tw:
            k = ease_out(smoothstep(tw, tw + 0.25, t))
            x = 220 + i * 320
            d.rounded_rectangle([x - 130, 1090, x + 130, 1170], 12, fill=(14, 12, 12, 230))
            T(d, w, 1130, 50, AMBER, 255 * k, x=x)
    if t > wt("n4", 0.85):
        T(d, "A PERMANENT CHARGE, BUILT IN", 1215, 34, MUSTARD, fade(t, wt("n4", 0.85)), f="oswald")
    K.label(d, "CONCEPTUAL CROSS-SECTION · NOT TO SCALE", y=170)
    return cam(img, t, 4, 0.1)


def s_90(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=BG + (255,))
    k = smoothstep(21.4, wt("n5", 0.35), t)
    lit = int(90 * k)
    for i in range(100):
        r, c = divmod(i, 10)
        x, y = 190 + c * 78, 520 + r * 66
        mic_icon(d, x, y, 0.85, MUSTARD if i < lit else (80, 76, 70))
    K.counter_box(d, f"~{lit}%", 360, 120, AMBER)
    T(d, "OF MICROPHONES · PER THE NATIONAL INVENTORS HALL OF FAME", 1215, 26, CREAM,
      fade(t, wt("n5", 0.5)), f="oswald")
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 5, 0.08)


def phone(d, cx, cy, a=255):
    d.rounded_rectangle([cx - 110, cy - 220, cx + 110, cy + 220], 30, fill=(30, 30, 34, a))
    d.rounded_rectangle([cx - 94, cy - 190, cx + 94, cy + 180], 14, fill=(70, 90, 110, a))
    d.ellipse([cx - 8, cy + 194, cx + 8, cy + 210], fill=MUSTARD + (a,))


def hearing_aid(d, cx, cy, a=255):
    d.chord([cx - 90, cy - 160, cx + 90, cy + 60], 200, 340, fill=(200, 180, 160, a))
    d.rounded_rectangle([cx - 50, cy - 120, cx + 40, cy + 100], 40, fill=(200, 180, 160, a))
    d.line([(cx + 30, cy + 60), (cx + 70, cy + 160)], fill=(200, 180, 160, a), width=10)
    d.ellipse([cx - 14, cy - 60, cx + 6, cy - 40], fill=MUSTARD + (a,))


def laptop(d, cx, cy, a=255):
    d.rounded_rectangle([cx - 200, cy - 160, cx + 200, cy + 80], 12, fill=(30, 30, 34, a))
    d.rectangle([cx - 180, cy - 140, cx + 180, cy + 60], fill=(70, 90, 110, a))
    d.polygon([(cx - 240, cy + 90), (cx + 240, cy + 90), (cx + 270, cy + 130), (cx - 270, cy + 130)], fill=(90, 90, 96, a))
    d.ellipse([cx - 6, cy - 156, cx + 6, cy - 144], fill=MUSTARD + (a,))


def studio_mic(d, cx, cy, a=255):
    d.rounded_rectangle([cx - 70, cy - 200, cx + 70, cy + 40], 70, fill=METAL + (a,))
    for i in range(5):
        d.line([(cx - 60, cy - 160 + i * 36), (cx + 60, cy - 160 + i * 36)], fill=METAL_D + (a,), width=5)
    d.rectangle([cx - 12, cy + 40, cx + 12, cy + 180], fill=(60, 60, 64, a))
    d.ellipse([cx - 90, cy + 170, cx + 90, cy + 210], fill=(60, 60, 64, a))


def s_devices(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=BG + (255,))
    items = [(phone, "PHONES", 0.0), (hearing_aid, "HEARING AIDS", 0.28), (laptop, "LAPTOPS", 0.55),
             (studio_mic, "RECORDING GEAR", 0.75)]
    for i, (fn, lab, frac) in enumerate(items):
        t0 = wt("n6", frac) - 0.1
        if t < t0:
            continue
        x, y = (290 if i % 2 == 0 else 790), (520 if i < 2 else 960)
        k = ease_out(smoothstep(t0, t0 + 0.3, t))
        fn(d, x, y + 40 * (1 - k), int(255 * k))
        T(d, lab, y + 250 if i < 2 else y + 250, 36, MUSTARD, 255 * k, x=x, f="oswald")
    K.label(d, "ILLUSTRATION · GENERIC DEVICES", y=170)
    return cam(img, t, 6, 0.1)


def s_billion(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=BG + (255,))
    k = smoothstep(31.4, wt("n7", 0.6), t)
    for i in range(int(140 * k)):
        x, y = 90 + (i * 61) % 900, 700 + ((i * 47) % 500)
        mic_icon(d, x, y, 0.6, MUSTARD if i % 9 else CREAM, 200)
    n = int(2_000_000_000 * k)
    K.counter_box(d, f"{n:,}+" if k > 0.99 else f"{n:,}", 460, 86, AMBER, sub="MADE EVERY YEAR · PER THE FRANKLIN INSTITUTE")
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 7, 0.08)


def s_name(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=BG + (255,))
    for i in range(10):
        x, y = 130 + (i % 5) * 205, 820 + (i // 5) * 330
        K.person(d, x, y, 1.1, (110, 104, 96))
        k = fade(t, 34.6 + i * 0.08)
        d.ellipse([x + 10, y - 290, x + 100, y - 210], fill=CREAM + (k,))
        T(d, "?", y - 250, 50, INKC, k, x=x + 55)
    d.rectangle([140, 270, W - 140, 370], fill=(14, 12, 12, 215))
    T(d, "NEVER HEARD OF HIM?", 320, 64, CREAM, fade(t, 34.5), stroke=3)
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 8, 0.1)


def s_loop(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=BG + (255,))
    mic_field(d, t, 1.0)
    portrait(d, PCX, PCY, 0.95)
    if t < NARR["n10"]:
        k = fade(t, 37.55)
        d.rectangle([0, 220, W, 470], fill=(14, 12, 12, int(k * 0.86)))
        T(d, "JAMES EDWARD WEST", 300, 92, CREAM, k, stroke=5)
        T(d, "REMEMBER THAT NAME", 405, 60, MUSTARD, fade(t, wt("n9", 0.55)), stroke=4)
    K.wordmark(d, t, NARR["n10"])
    K.label(d, "ILLUSTRATION · NOT A LIKENESS", y=170)
    return cam(img, t, 1, 0.1, 1.0, cy=PCY)


SCENES = [(0.0, 4.3, s_hook), (4.3, 9.35, s_born), (9.35, 13.55, s_lab), (13.55, 21.25, s_mic),
          (21.25, 27.7, s_90), (27.7, 31.35, s_devices), (31.35, 34.45, s_billion), (34.45, 37.5, s_name),
          (37.5, DURATION + 0.01, s_loop)]


def thumbnail(out):
    from common import grade, to_img
    K._init()
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 0, W, H], fill=BG + (255,))
    sub = K.to_img(K.from_img(img)).copy()
    sd = ImageDraw.Draw(sub, "RGBA")
    sd.rectangle([0, 200, W, 1240], fill=BG + (255,))
    mic_field(sd, 0.0, 1.0)
    portrait(sd, PCX, PCY, 0.95)
    img.paste(sub.crop((0, 380, W, 1240)), (0, 820))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 190, W, 760], fill=(14, 12, 12, 230))
    T(d, "HE CHANGED", 290, 130, CREAM, stroke=8)
    T(d, "THE WORLD", 440, 130, CREAM, stroke=8)
    T(d, "OF SOUND", 600, 150, MUSTARD, stroke=8)
    d.rectangle([110, 1760, W - 110, 1880], fill=(14, 12, 12, 225))
    T(d, "JAMES EDWARD WEST · 1962", 1800, 46, CREAM, f="oswald")
    T(d, "~90% OF MICS · PER NATIONAL INVENTORS HALL OF FAME", 1852, 26, MUSTARD, f="oswald")
    K.label(d, "ILLUSTRATION · NOT A LIKENESS", y=140)
    g = grade(K.from_img(img), 0, 0.0, keep_color=0.6, grain=0.05, flicker=0.0, dust=True)
    to_img(g).convert("RGB").save(out)


if __name__ == "__main__":
    if sys.argv[1] == "thumb":
        thumbnail(sys.argv[2])
    else:
        K.main(SCENES, DURATION, s_hook)
