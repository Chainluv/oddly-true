"""NO WAY. — America's Forgotten Attacks #2: the tree that nearly started a war (Panmunjom, August 1976). 45.5s, vertical.
CLAUDE.md structure: hook on frame 0, three escalating beats, a new visual every 2-3s, looping ending, series tag,
safe-zone captions. Serious tone: two U.S. officers were killed; their names appear on a plain memorial card with no
likeness and no depiction of the attack itself. Maps and the JSA layout are stylized reconstructions. Reuses
molasses-flood (grade, captions), zanzibar-war (backgrounds, caption timing), bonus-army (caption grouping) and
rap-grammy (stamp)."""
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ("bonus-army", "rap-grammy", "zanzibar-war", "molasses-flood"):
    sys.path.insert(0, os.path.join(HERE, "..", sub))
from common import W, H, FPS, font, to_img, from_img, cam2d, shake, grade, lerp, smoothstep, ease_in_out, ease_out, ease_out_back
import render as mf   # captions
import episode as zw  # dark_bg(), build_chunks()
import bonus as ba    # groups()
import grammy as gm   # stamp()

DURATION = 45.5
NFR = int(DURATION * FPS)
SERIES = "AMERICA'S FORGOTTEN ATTACKS #2"
AMBER, RED, CREAM, GREEN = mf.AMBER, (215, 60, 45), (236, 226, 205), (120, 200, 120)
LEAF, BARK, LAND, SEA, JET = (70, 100, 60), (70, 52, 40), (84, 76, 60), (34, 52, 62), (150, 154, 160)
VOICES = os.path.join(HERE, "voices")

NARR = {"n1": 0.1, "n2": 4.3, "n3": 12.25, "n4": 18.0, "n5": 22.5, "n6": 27.4, "n7": 34.7, "n8": 41.0, "n9": 44.0}
TEXT = {"n1": "AMERICA AND NORTH KOREA NEARLY WENT TO WAR OVER A TREE.",
        "n2": "AUGUST 18TH, 1976. THE KOREAN DMZ. A POPLAR TREE BLOCKS THE VIEW BETWEEN TWO U.N. COMMAND POSTS.",
        "n3": "SO A WORK CREW GOES TO TRIM IT. NORTH KOREAN SOLDIERS ORDER THEM TO STOP. THEY KEEP WORKING.",
        "n4": "THEN THE NORTH KOREANS ATTACK. TWO AMERICAN OFFICERS ARE KILLED.",
        "n5": "THREE DAYS LATER, THE U.S. COMES BACK. NOT TO TRIM THE TREE. TO CUT IT DOWN.",
        "n6": "WITH 27 HELICOPTERS OVERHEAD. B-52 BOMBERS. F-111 JETS. U.S. FORCES ON DEFCON 3.",
        "n7": "IT TAKES 42 MINUTES. NORTH KOREA DOESN'T FIGHT BACK. KIM IL-SUNG CALLS THE INCIDENT REGRETTABLE.",
        "n8": "ALL THAT FIREPOWER... FOR ONE TREE.",
        "n9": "NO WAY."}
zw.LINES = [(k, ba.groups(TEXT[k])) for k in NARR]
zw.NARR = NARR
zw.DUR = {k: sf.info(os.path.join(VOICES, f"{k}.wav")).duration for k in NARR}
zw.SPOKEN = {"18TH,": "eighteenth", "1976.": "nineteen seventy six", "DMZ.": "d m z", "U.N.": "u n", "U.S.": "u s",
             "27": "twenty seven", "B-52": "b fifty two", "F-111": "f one eleven", "DEFCON": "def con", "3.": "three",
             "42": "forty two", "IL-SUNG": "il sung"}
mf.CHUNKS = zw.build_chunks()
mf.KEYWORDS = {"WAR", "TREE.", "1976.", "DMZ.", "POPLAR", "STOP.", "KILLED.", "THREE", "DAYS", "DOWN.", "27",
               "HELICOPTERS", "B-52", "F-111", "DEFCON", "42", "MINUTES.", "REGRETTABLE.", "FIREPOWER...", "ONE",
               "WAY."}


def word_t(pid, frac):
    return NARR[pid] + zw.DUR[pid] * frac


# ---------------------------------------------------------------- helpers
def base():
    return to_img(zw.DARK).convert("RGBA")


def cam(img, t, seed, amp=0.6, zoom=1.0, cy=H / 2, cx=W / 2):
    sx, sy, sr = shake(t, amp, 1.8, seed=seed)
    return from_img(cam2d(img.convert("RGB"), zoom, cx, cy, sr, sx, sy))


def T(d, txt, y, size, col=CREAM, a=255, x=W / 2, f="anton", stroke=0, anchor="mm"):
    if a <= 2:
        return
    d.text((x, y), txt, font=font(f, size), fill=col + (a,), anchor=anchor, stroke_width=stroke, stroke_fill=(8, 8, 10, a))


def fade(t, t0, dur=0.3):
    return int(255 * smoothstep(t0, t0 + dur, t))


def pop(t, t0, dur=0.3):
    return ease_out_back(np.clip((t - t0) / dur, 0, 1), 2.2) if t > t0 else 0.0


def poplar(d, x, by, s=1.0, a=255, fall=0.0, sway=0.0):
    """A tall poplar: trunk and a narrow column of foliage. fall 0..1 tips it over to the right."""
    ang = np.deg2rad(90 * ease_in_out(fall))
    h = 900 * s
    def pt(u, v):  # u along the trunk (up), v sideways
        return (x + v * np.cos(ang) + u * np.sin(ang), by - u * np.cos(ang) + v * np.sin(ang))
    d.polygon([pt(0, -22 * s), pt(0, 22 * s), pt(h * 0.45, 12 * s), pt(h * 0.45, -12 * s)], fill=BARK + (a,))
    for k in range(9):  # stacked leaf blobs
        u = h * (0.3 + k * 0.08)
        r = (110 - k * 9) * s
        c = pt(u, sway * k * 2)
        d.ellipse([c[0] - r * 0.7, c[1] - r, c[0] + r * 0.7, c[1] + r], fill=(LEAF[0] + k * 3, LEAF[1] + k * 4, LEAF[2]) + (a,))


def stump(d, x, by, s=1.0, a=255):
    d.polygon([(x - 26 * s, by), (x + 26 * s, by), (x + 22 * s, by - 50 * s), (x - 22 * s, by - 50 * s)], fill=BARK + (a,))
    d.ellipse([x - 22 * s, by - 58 * s, x + 22 * s, by - 42 * s], fill=(170, 140, 100, a))


def person(d, x, by, s, col=(170, 150, 130), a=255):
    c = col + (a,)
    d.ellipse([x - 26 * s, by - 170 * s, x + 26 * s, by - 118 * s], fill=c)
    d.rounded_rectangle([x - 32 * s, by - 116 * s, x + 32 * s, by], int(14 * s), fill=c)


def helicopter(d, x, y, s=1.0, t=0.0, a=255):
    c = (120, 130, 110, a)
    d.ellipse([x - 50 * s, y - 20 * s, x + 30 * s, y + 20 * s], fill=c)
    d.line([(x + 20 * s, y - 4 * s), (x + 95 * s, y - 10 * s)], fill=c, width=int(9 * s))
    d.line([(x + 95 * s, y - 24 * s), (x + 95 * s, y + 4 * s)], fill=c, width=int(5 * s))
    w = 80 * s * abs(np.sin(t * 30))
    d.line([(x - 10 * s - w, y - 28 * s), (x - 10 * s + w, y - 28 * s)], fill=(40, 40, 40, a), width=int(5 * s))
    d.line([(x - 10 * s, y - 28 * s), (x - 10 * s, y - 20 * s)], fill=c, width=int(4 * s))


def bomber(d, x, y, s=1.0, a=255):
    c = (150, 156, 164, a)
    d.rounded_rectangle([x - 150 * s, y - 10 * s, x + 150 * s, y + 10 * s], int(8 * s), fill=c)               # fuselage
    d.polygon([(x - 10 * s, y), (x - 80 * s, y - 130 * s), (x - 50 * s, y - 130 * s), (x + 50 * s, y)], fill=c)  # wing
    d.polygon([(x - 10 * s, y), (x - 80 * s, y + 130 * s), (x - 50 * s, y + 130 * s), (x + 50 * s, y)], fill=c)
    d.polygon([(x - 150 * s, y), (x - 180 * s, y - 40 * s), (x - 160 * s, y - 40 * s), (x - 130 * s, y)], fill=c)
    d.polygon([(x - 150 * s, y), (x - 180 * s, y + 40 * s), (x - 160 * s, y + 40 * s), (x - 130 * s, y)], fill=c)


def jet(d, x, y, s=1.0, a=255):
    c = (170, 176, 184, a)
    d.polygon([(x + 90 * s, y), (x - 70 * s, y - 12 * s), (x - 70 * s, y + 12 * s)], fill=c)
    d.polygon([(x + 10 * s, y), (x - 40 * s, y - 70 * s), (x - 20 * s, y - 70 * s), (x + 30 * s, y)], fill=c)
    d.polygon([(x + 10 * s, y), (x - 40 * s, y + 70 * s), (x - 20 * s, y + 70 * s), (x + 30 * s, y)], fill=c)


# Stylized Korean peninsula (a reconstruction, not to survey accuracy)
KOREA = [(124.3, 40.0), (125.0, 39.5), (125.4, 38.7), (124.8, 38.1), (126.1, 37.7), (126.6, 37.0), (126.2, 36.3),
         (126.5, 35.0), (126.3, 34.4), (127.5, 34.6), (128.6, 34.9), (129.3, 35.3), (129.6, 36.2), (129.4, 37.1),
         (128.6, 38.3), (127.6, 39.1), (127.4, 39.8), (128.4, 40.1), (129.7, 40.9), (129.7, 41.6), (130.6, 42.4),
         (129.0, 42.4), (128.1, 41.9), (126.9, 41.8), (126.0, 40.9)]
DMZ = [(126.1, 37.75), (126.68, 37.95), (127.2, 38.25), (128.0, 38.3), (128.4, 38.62)]
JSA = (126.68, 37.95)


def K(lon, lat):
    return (540 + (lon - 127.4) * 88, 300 + (42.6 - lat) * 108)


def korea_map(d, t, a=255):
    d.rectangle([60, 260, 1020, 1190], fill=SEA + (a,))
    d.polygon([K(*q) for q in KOREA], fill=LAND + (a,))
    d.line([K(*q) for q in DMZ], fill=RED + (a,), width=8)
    T(d, "NORTH KOREA", K(127.0, 40.4)[1], 40, CREAM, a, x=K(127.0, 40.4)[0], f="oswald")
    T(d, "SOUTH KOREA", K(127.9, 36.4)[1], 40, CREAM, a, x=K(127.9, 36.4)[0], f="oswald")
    T(d, "DMZ", K(127.7, 38.6)[1], 36, RED, a, x=K(128.3, 38.75)[0] + 40, f="oswald")
    p = K(*JSA)
    r = 16 + 40 * ((t * 1.2) % 1)
    d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], outline=AMBER + (int(a * (1 - (t * 1.2) % 1)),), width=6)
    d.ellipse([p[0] - 12, p[1] - 12, p[0] + 12, p[1] + 12], fill=AMBER + (a,))
    T(d, "JOINT SECURITY AREA", p[1] + 60, 34, AMBER, a, x=p[0] - 20, stroke=3)
    T(d, "STYLIZED MAP", 1166, 24, (190, 175, 160), int(a * 0.7), x=150, f="oswald")


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 1120, W, 1200], fill=(60, 54, 44, 255))
    d.line([(0, 1120), (W, 1120)], fill=RED + (200,), width=6)  # the line between two sides
    poplar(d, 700, 1120, 0.95, sway=np.sin(t * 1.3))
    if text:  # fully visible on frame 0
        d.rectangle([0, 230, W, 560], fill=(10, 10, 14, 200))
        T(d, "NEARLY WENT TO WAR", 330, 100, CREAM, stroke=7)
        T(d, "OVER A TREE", 470, 130, AMBER, stroke=7)
    return cam(img, t, 1, 0.4, 1.0 + 0.04 * min(t, 4) / 4, cy=800)


def s_setup(t):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    if t < 7.7:
        korea_map(d, t)
        T(d, "AUGUST 18, 1976", 220, 70, CREAM, fade(t, 4.35, 0.2), stroke=4)
    else:  # JSA schematic: the tree blocks the line of sight between two UNC posts
        d.rectangle([60, 300, 1020, 1180], fill=LAND + (255,))
        d.rectangle([60, 300, 220, 1180], fill=SEA + (255,))  # river
        d.rectangle([60, 900, 260, 940], fill=(150, 140, 120, 255))
        T(d, "BRIDGE OF NO RETURN", 975, 28, CREAM, x=170, f="oswald")
        posts = [((330, 1000), "UNC CHECKPOINT"), ((860, 460), "UNC OBSERVATION POST")]
        for (x, y), lab in posts:
            d.rectangle([x - 50, y - 40, x + 50, y + 40], fill=(200, 190, 170, 255), outline=(60, 50, 40, 255), width=4)
            T(d, lab, y + 70 if y > 700 else y - 70, 32, CREAM, x=min(max(x, 220), 860), stroke=3)
        k = np.clip((t - 8.0) / 1.0, 0, 1)
        (x0, y0), (x1, y1) = posts[0][0], posts[1][0]
        n = 14
        for i in range(int(n * k)):
            if i % 2 == 0:
                d.line([(lerp(x0, x1, i / n), lerp(y0, y1, i / n)), (lerp(x0, x1, (i + 1) / n), lerp(y0, y1, (i + 1) / n))],
                       fill=AMBER + (255,), width=6)
        tx, ty = lerp(x0, x1, 0.5), lerp(y0, y1, 0.5)
        for r, c in ((150, (60, 90, 54)), (110, (74, 108, 62)), (70, (90, 126, 74))):  # tree from above
            d.ellipse([tx - r, ty - r, tx + r, ty + r], fill=c + (255,))
        if t > word_t("n2", 0.75):
            T(d, "VIEW BLOCKED", ty, 60, RED, fade(t, word_t("n2", 0.75), 0.15), x=tx, stroke=4)
        T(d, "THE JOINT SECURITY AREA", 230, 60, CREAM, stroke=4)
        T(d, "SCHEMATIC", 1160, 24, (190, 175, 160), x=960, f="oswald")
    return cam(img, t, 2, 0.4)


def s_crew(t):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    tk = word_t("n4", 0.0)
    if t < tk - 0.2:
        d.rectangle([0, 1080, W, 1200], fill=(60, 54, 44, 255))
        poplar(d, 540, 1080, 0.85)
        for i, x in enumerate((360, 440, 650, 730)):  # the work party
            person(d, x, 1080, 1.0, (150, 160, 130))
        d.line([(430, 1080), (500, 700)], fill=(150, 120, 80, 255), width=8)   # ladder rails
        d.line([(470, 1080), (540, 700)], fill=(150, 120, 80, 255), width=8)
        T(d, "THE WORK CREW", 300, 80, CREAM, fade(t, 12.3), stroke=5)
        ts = word_t("n3", 0.45)
        if t > ts:  # North Korean soldiers arrive from the north side
            k = ease_out(np.clip((t - ts) / 1.0, 0, 1))
            for i in range(4):
                person(d, lerp(1180, 860 + i * 50, k), 1080, 1.0, (110, 100, 90))
            T(d, "ORDERED TO STOP", 420, 96, RED, fade(t, ts + 0.3, 0.15), stroke=6)
        if t > word_t("n3", 0.8):
            T(d, "THEY KEPT WORKING", 1150, 50, AMBER, fade(t, word_t("n3", 0.8)), x=380, stroke=3)
        return cam(img, t, 3, 0.4)
    # memorial card: plain, no depiction of the attack
    d.rectangle([0, 0, W, H], fill=(8, 7, 6, 255))
    a = fade(t, tk + 0.3, 0.6)
    T(d, "AUGUST 18, 1976", 380, 52, (190, 175, 160), a, f="oswald")
    T(d, "TWO U.S. ARMY OFFICERS", 500, 76, CREAM, a, stroke=4)
    T(d, "KILLED", 610, 110, RED, a, stroke=5)
    d.line([(300, 700), (780, 700)], fill=(120, 110, 96, a), width=3)
    T(d, "CPT. ARTHUR BONIFAS", 790, 56, CREAM, fade(t, tk + 1.4, 0.6), f="oswald")
    T(d, "1LT. MARK BARRETT", 880, 56, CREAM, fade(t, tk + 1.9, 0.6), f="oswald")
    return cam(img, t, 3, 0.15)


def s_back(t):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    tc = word_t("n5", 0.5)
    if t < tc:  # calendar 18 -> 21
        day = 18 + int(np.clip((t - 22.6) / 1.4, 0, 1) * 3)
        d.rectangle([340, 420, 740, 860], fill=(236, 226, 205, 255))
        d.rectangle([340, 420, 740, 520], fill=RED + (255,))
        T(d, "AUGUST 1976", 470, 46, CREAM)
        T(d, str(day), 700, 230, (30, 24, 20))
        T(d, "3 DAYS LATER", 1000, 80, AMBER, fade(t, 22.6), stroke=5)
    else:  # Operation Paul Bunyan
        d.rectangle([0, 1080, W, 1200], fill=(60, 54, 44, 255))
        poplar(d, 540, 1080, 0.85)
        gm.stamp(img, "OPERATION PAUL BUNYAN", W / 2, 380, ease_out(min(1, (t - tc) / 0.18)), angle=-4, size=64)
        T(d, "CUT IT DOWN", 1150, 60, AMBER, fade(t, word_t("n5", 0.8)), stroke=4)
    return cam(img, t, 4, 0.4)


def s_force(t):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    tb, tj, td = word_t("n6", 0.36), word_t("n6", 0.56), word_t("n6", 0.74)
    d.rectangle([0, 1080, W, 1200], fill=(60, 54, 44, 255))
    poplar(d, 540, 1080, 0.55)
    n = int(27 * np.clip((t - 27.5) / 1.8, 0, 1))  # helicopters counting up
    for i in range(n):
        c, r = i % 7, i // 7
        helicopter(d, 130 + c * 135 + (r % 2) * 50, 540 + r * 105 + 6 * np.sin(t * 3 + i), 0.85, t + i)
    d.rectangle([180, 250, 900, 440], fill=(12, 10, 10, 220))
    if t < tb:
        T(d, f"{n}", 330, 120, AMBER)
        T(d, "HELICOPTERS", 410, 44, CREAM, f="oswald")
    elif t < tj:
        T(d, "B-52 BOMBERS", 345, 96, AMBER)
        x = lerp(-300, 1400, (t - tb) / 1.6)
        bomber(d, x, 860, 0.9)
        bomber(d, x - 380, 940, 0.7)
    elif t < td:
        T(d, "F-111 JETS", 345, 96, AMBER)
        for i in range(3):
            jet(d, lerp(-200, 1300, (t - tj) / 1.0) - i * 160, 850 + i * 60, 0.8)
    else:  # DEFCON readout
        T(d, "DEFCON", 345, 96, AMBER)
        lvl = 5 - int(np.clip((t - td) / 0.9, 0, 1) * 2)
        for i, k in enumerate((5, 4, 3, 2, 1)):
            x = 220 + i * 160
            on = k == lvl
            d.rounded_rectangle([x - 60, 760, x + 60, 900], 12, fill=(RED if on else (40, 36, 32)) + (255,),
                                outline=CREAM + (200,), width=3)
            T(d, str(k), 830, 80, CREAM if on else (120, 110, 96), x=x)
    return cam(img, t, 5, 0.6)


def s_cut(t):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    tq = word_t("n7", 0.62)
    if t < tq:
        d.rectangle([0, 1080, W, 1200], fill=(60, 54, 44, 255))
        fall = np.clip((t - 35.6) / 1.4, 0, 1)
        if fall < 1:
            poplar(d, 540, 1080, 0.85, fall=fall)
        else:
            stump(d, 540, 1080, 1.4)
            for k in range(9):  # the felled trunk on the ground
                d.ellipse([560 + k * 50, 1040, 640 + k * 50, 1080], fill=(LEAF[0] + k * 3, LEAF[1] + k * 4, LEAF[2], 255))
        m = int(42 * np.clip((t - 34.8) / 1.5, 0, 1))
        d.rectangle([260, 250, 820, 440], fill=(12, 10, 10, 220))
        T(d, f"{m} MIN", 345, 120, AMBER)
        T(d, "NORTH KOREA DIDN'T FIGHT BACK", 540, 50, CREAM, fade(t, word_t("n7", 0.3)), stroke=3)
    else:  # Kim's message
        d.rounded_rectangle([110, 420, 970, 900], 20, fill=(236, 226, 205, 255))
        T(d, "KIM IL-SUNG'S MESSAGE", 500, 44, (90, 80, 70), f="oswald")
        T(d, "CALLED IT", 600, 60, (60, 50, 40))
        T(d, "REGRETTABLE", 720, 130, (30, 24, 20))
    return cam(img, t, 6, 0.4)


def s_loop(t):
    if t < 43.9:
        img = base()
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([0, 1080, W, 1200], fill=(60, 54, 44, 255))
        stump(d, 540, 1080, 2.0)
        T(d, "ALL THAT FIREPOWER", 420, 96, CREAM, fade(t, 41.05, 0.2), stroke=6)
        T(d, "FOR ONE TREE", 560, 120, AMBER, fade(t, word_t("n8", 0.6), 0.15), stroke=7)
        return cam(img, t, 7, 0.3)
    img = to_img(s_hook(4.0, text=t < 43.95)).convert("RGBA")  # the tree again: the loop
    d = ImageDraw.Draw(img, "RGBA")
    if t > 44.0:
        k2 = ease_out_back((t - 44.0) / 0.25, 2.5)
        f = font("anton", int(170 * k2) + 1)
        w = d.textlength("NO WAY.", font=f)
        cy = 300
        d.rectangle([W / 2 - 330, cy - 10, W / 2 + 330, cy + 230], fill=(20, 16, 12, int(235 * min(1, k2))))
        d.text((W / 2 - w / 2, cy + 115 - 115 * k2), "NO WAY.", font=f, fill=(245, 236, 215, 255))
        d.rectangle([W / 2 - 220 * k2, cy + 205, W / 2 + 220 * k2, cy + 218], fill=RED + (255,))
    return from_img(img.convert("RGB"))


SCENES = [(0.0, 4.1, s_hook), (4.1, 12.0, s_setup), (12.0, 22.2, s_crew), (22.2, 27.15, s_back),
          (27.15, 34.5, s_force), (34.5, 40.85, s_cut), (40.85, DURATION + 0.01, s_loop)]


def series_tag(pil):
    d = ImageDraw.Draw(pil, "RGBA")
    f = font("oswald", 34)
    w = d.textlength(SERIES, font=f)
    d.rounded_rectangle([W / 2 - w / 2 - 22, 92, W / 2 + w / 2 + 22, 146], 10, fill=(14, 12, 10, 200),
                        outline=RED + (230,), width=3)
    d.text((W / 2, 119), SERIES, font=f, fill=CREAM + (255,), anchor="mm")


FIRST = None


def frame(idx):
    global FIRST
    t = idx / FPS
    img = None
    for i, (t0, t1, fn) in enumerate(SCENES):
        if t0 <= t < t1:
            img = fn(t)
            if i + 1 < len(SCENES) and t > t1 - 0.25:
                k = smoothstep(t1 - 0.25, t1, t)
                img = img * (1 - k) + SCENES[i + 1][2](t1) * k
            break
    if t > 45.0:  # dissolve into frame 0 so the rewatch is seamless
        if FIRST is None:
            FIRST = s_hook(0.0)
        k = smoothstep(45.0, 45.47, t)
        img = img * (1 - k) + FIRST * k
    out = grade(img, idx, t, keep_color=0.5)
    pil = to_img(out).convert("RGBA")
    cap = mf.caption_layer(t)
    if cap is not None:
        pil = Image.alpha_composite(pil, cap)
    series_tag(pil)
    return np.asarray(pil.convert("RGB")).tobytes()


def _init():
    zw.DARK = zw.dark_bg()


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        _init()
        for fi in map(int, sys.argv[2:]):
            Image.frombytes("RGB", (W, H), frame(fi)).save(f"{out}_{fi:04d}.png")
        sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
                           "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    with Pool(int(os.environ.get("JOBS", 4)), initializer=_init) as pool:
        for fb in pool.imap(frame, range(NFR), chunksize=4):
            ff.stdin.write(fb)
    ff.stdin.close()
    ff.wait()
