"""NO WAY. IMAGINE THIS · Short #1: What If Nobody Had to Work? 50.0s, vertical.
CLAUDE.md structure: hook on frame 0 (title + question), a new visual every 2-4s, looping ending (the closing question
leads back to the opening question; the last frame dissolves into frame 0), series tag, safe-zone captions.
IMAGINE THIS look (charcoal / muted white / electric green, no sepia), drawn on RGB canvases so translucency blends.
Every scene is tagged "HYPOTHETICAL · NOT A PREDICTION". Reuses the Episode 01 drawing kit (imagine-fourth-turning/
imagine.py) and the shared captions (molasses-flood/render.py)."""
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ("imagine-fourth-turning", "bonus-army", "zanzibar-war", "molasses-flood"):
    sys.path.insert(0, os.path.join(HERE, "..", sub))
from common import W, H, FPS, font, to_img, from_img, cam2d, shake, lerp, smoothstep, ease_in_out, ease_out  # noqa: E402
import render as mf   # noqa: E402  captions
import episode as zw  # noqa: E402  build_chunks
import bonus as ba    # noqa: E402  groups
import imagine as K   # noqa: E402  IMAGINE THIS drawing kit
from imagine import (T, fi, person, skyline, stars, hills, sun, orb, house, tree, glow_dot, WHITE, DIM, GREEN,  # noqa: E402
                     GREEN_D, WARM, RED, INK)

DURATION = 50.0
NFR = int(DURATION * FPS)
SERIES = "IMAGINE THIS · SHORT #1"
VOICES = os.path.join(HERE, "voices")
mf.AMBER = GREEN  # caption highlight colour for the IMAGINE THIS series

NARR = {"n1": 0.1, "n2": 5.5, "n3": 11.95, "n4": 16.6, "n5": 19.25, "n6": 26.4, "n7": 33.3, "n8": 39.15, "n9": 44.8,
        "n10": 48.9}
TEXT = {"n1": "IMAGINE THIS. IT'S 2045, AND MACHINES CAN DO NEARLY EVERY JOB BETTER THAN HUMANS.",
        "n2": "FOOD IS GROWN AUTOMATICALLY. HOMES ARE BUILT BY ROBOTS. ARTIFICIAL INTELLIGENCE RUNS ENTIRE INDUSTRIES.",
        "n3": "FOR THE FIRST TIME IN HUMAN HISTORY, WORKING TO SURVIVE COULD BECOME OPTIONAL.",
        "n4": "BUT SOMETHING UNEXPECTED HAPPENS.",
        "n5": "PEOPLE BEGIN STRUGGLING WITH THEIR IDENTITY. WITHOUT CAREERS, PROMOTIONS OR SALARIES, THE OLD MEASURES OF "
              "SUCCESS DISAPPEAR.",
        "n6": "SOME DEDICATE THEIR LIVES TO ART, EXPLORATION AND SPIRITUALITY. OTHERS STRUGGLE TO FIND A REASON TO GET "
              "OUT OF BED.",
        "n7": "AND IF THE MACHINES ARE OWNED BY A HANDFUL OF CORPORATIONS, HUMANITY COULD BECOME MORE DEPENDENT THAN EVER.",
        "n8": "PERHAPS THE GREATEST CHALLENGE OF A WORLD WITHOUT WORK WOULDN'T BE SURVIVING. IT WOULD BE FINDING A PURPOSE.",
        "n9": "SO WHAT WOULD YOU DO WITH YOUR LIFE, IF MONEY WAS NO LONGER A NECESSITY?",
        "n10": "NO WAY."}
zw.LINES = [(k, ba.groups(TEXT[k])) for k in NARR]
zw.NARR = NARR
zw.DUR = {k: sf.info(os.path.join(VOICES, f"{k}.wav")).duration for k in NARR}
zw.SPOKEN = {"2045,": "twenty forty five"}
mf.CHUNKS = zw.build_chunks()
mf.KEYWORDS = {"2045,", "EVERY", "JOB", "ROBOTS.", "OPTIONAL.", "UNEXPECTED", "IDENTITY.", "SUCCESS", "ART,",
               "EXPLORATION", "SPIRITUALITY.", "BED.", "HANDFUL", "DEPENDENT", "SURVIVING.", "PURPOSE.", "LIFE,",
               "NECESSITY?", "WAY."}


def word_t(pid, frac):
    return NARR[pid] + zw.DUR[pid] * frac


def base(tone=0.0, warm=0.0):
    return K.base(tone, warm)


def cam(img, t, seed, amp=0.25, zoom=1.0, cx=W / 2, cy=H / 2):
    sx, sy, sr = shake(t, amp, 0.6, seed=seed)
    return from_img(cam2d(img.convert("RGB"), zoom, cx, cy, sr * 0.3, sx, sy))


def drift(t, t0, t1, z0=1.0, z1=1.06):
    return lerp(z0, z1, ease_in_out(np.clip((t - t0) / max(0.1, t1 - t0), 0, 1)))


def sky(d, warm=1.0, top=(26, 30, 40), low=(250, 170, 110), h=1100):
    for y in range(0, h, 8):
        k = (y / h) ** 1.5 * warm
        d.rectangle([0, y, W, y + 8], fill=tuple(int(lerp(a, b, k)) for a, b in zip(top, low)) + (255,))


def future_city(d, t, y0=1150, warm=1.0, lights=0.0, pods=True):
    """A believable 2045 skyline: towers with green roofs, a monorail, a few pods gliding."""
    rng = np.random.default_rng(5)
    x = -20
    while x < W + 20:
        w, h = rng.integers(70, 150), rng.integers(260, 760)
        d.rectangle([x, y0 - h, x + w, y0], fill=(52, 58, 64, 255))
        d.rectangle([x, y0 - h, x + w, y0 - h + 14], fill=(70, 130, 84, 255))  # roof gardens
        for yy in range(int(y0 - h + 30), y0 - 20, 34):
            for xx in range(int(x + 10), int(x + w - 14), 22):
                if lights and rng.random() < lights:
                    d.rectangle([xx, yy, xx + 9, yy + 14], fill=(255, 220, 160, 160))
        x += w + rng.integers(6, 30)
    d.line([(0, y0 - 220), (W, y0 - 260)], fill=(150, 160, 160, 220), width=6)    # monorail
    if pods:
        for i in range(3):
            px = (t * 120 + i * 420) % (W + 200) - 100
            py = y0 - 220 - 40 * px / W
            d.rounded_rectangle([px - 50, py - 26, px + 50, py], 12, fill=(220, 226, 226, 255))
            glow_dot(d, px + 40, py - 13, 4, GREEN)
    d.rectangle([0, y0, W, H], fill=(24, 28, 30, 255))


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = base(0.05, warm=0.6)
    d = ImageDraw.Draw(img, "RGBA")
    sky(d, 1.0)
    sun(d, 760, 1000, 90, col=(255, 200, 130))
    future_city(d, t)
    if text:  # on screen from frame 0; the tracking slowly opens like a title sequence
        sp = 1 + int(2 * smoothstep(0, 3.0, t))
        d.rectangle([0, 220, W, 720], fill=(12, 14, 16, 190))
        T(d, "I M A G I N E" if sp < 2 else "I  M  A  G  I  N  E", W / 2, 300, 64, GREEN, f="play")
        T(d, "T H I S" if sp < 2 else "T  H  I  S", W / 2, 380, 64, GREEN, f="play")
        d.rectangle([W / 2 - 120 - 60 * smoothstep(0, 2, t), 432, W / 2 + 120 + 60 * smoothstep(0, 2, t), 435], fill=GREEN + (220,))
        T(d, "WHAT IF NOBODY", W / 2, 530, 92, WHITE, f="anton")
        T(d, "HAD TO WORK?", W / 2, 640, 100, WHITE, f="anton")
    if text and t > 2.6:
        T(d, "2045", W / 2, 800, 60, WARM, 255 * fi(t, 2.6, 0.5), f="play")
    return cam(img, t, 1, 0.1, drift(t, 0, 5.4, 1.0, 1.05), cy=900)


def s_auto(t):
    img = base(0.04, warm=0.35)
    d = ImageDraw.Draw(img, "RGBA")
    t1, t2 = word_t("n2", 0.3), word_t("n2", 0.62)
    if t < t1:  # automated farm: rows of crops, a drone sweeping
        sky(d, 0.6, h=600)
        for r in range(9):
            y = 640 + r * 62
            d.rectangle([0, y, W, y + 30], fill=(56 + r * 3, 110 + r * 4, 62, 255))
            for k in range(14):
                tree(d, 40 + k * 76 + (r % 2) * 38, y + 26, 0.25 + r * 0.02, 255, (90, 170, 90))
        dx = (t * 260) % (W + 200) - 100
        d.ellipse([dx - 60, 520, dx + 60, 556], fill=(200, 206, 210, 255))
        d.line([(dx, 556), (dx, 640)], fill=GREEN + (120,), width=30)
        T(d, "FOOD · AUTOMATED", W / 2, 360, 50, WHITE, 255 * fi(t, 5.6))
    elif t < t2:  # robotic construction
        d.rectangle([0, 1150, W, H], fill=(40, 40, 40, 255))
        n = int((t - t1) / 0.35) + 4
        for i in range(min(n, 18)):
            c, r = i % 3, i // 3
            d.rectangle([300 + c * 160, 1150 - (r + 1) * 110, 450 + c * 160, 1150 - r * 110 - 6], fill=(170, 160, 150, 255))
        bx, by = 900, 1150
        ang = -1.2 + 0.5 * np.sin(t * 2)
        ex, ey = bx + 420 * np.cos(ang), by - 380 + 420 * np.sin(ang) * 0.3
        d.line([(bx, by), (bx, by - 380)], fill=(230, 180, 60, 255), width=24)
        d.line([(bx, by - 380), (ex, ey - 200)], fill=(230, 180, 60, 255), width=18)
        glow_dot(d, ex, ey - 200, 10, GREEN)
        T(d, "HOMES · BUILT BY ROBOTS", W / 2, 360, 50, WHITE)
    else:  # AI runs industries: server racks, pods
        for i in range(5):
            x = 120 + i * 180
            d.rectangle([x, 520, x + 140, 1180], fill=(30, 34, 38, 255), outline=(60, 66, 70, 255), width=3)
            for j in range(20):
                if (j * 7 + i * 3 + int(t * 8)) % 5:
                    d.rectangle([x + 20, 550 + j * 30, x + 30, 560 + j * 30], fill=GREEN + (220,))
        orb(d, W / 2, 400, 40, t)
        T(d, "INDUSTRIES · RUN BY AI", W / 2, 260, 50, WHITE)
    return cam(img, t, 2, 0.1, drift(t, 5.4, 11.8, 1.0, 1.04))


def s_office(t):
    img = base(-0.05)
    d = ImageDraw.Draw(img, "RGBA")
    ts = word_t("n3", 0.55)
    for row in range(4):  # empty office: desks, empty chairs, lights off
        for col in range(3):
            x, y = 180 + col * 300, 620 + row * 150
            d.rectangle([x, y, x + 200, y + 20], fill=(70, 66, 60, 255))
            d.rectangle([x + 70, y - 70, x + 130, y - 10], fill=(40, 44, 48, 255))
            d.ellipse([x + 80, y + 30, x + 120, y + 70], outline=(80, 84, 88, 255), width=4)
    d.rectangle([0, 0, W, 540], fill=(20, 22, 24, 255))
    for i in range(6):
        d.rectangle([80 + i * 160, 120, 200 + i * 160, 440], fill=(60, 80, 100, 160))
    T(d, "THE OFFICE IS EMPTY", W / 2, 520 - 40, 44, DIM, 255 * fi(t, 12.0))
    if t > ts:
        k = fi(t, ts, 0.4)
        T(d, "WORK TO SURVIVE", W / 2, 300, 72, WHITE, 255 * k, f="anton")
        d.line([(W / 2 - 280, 302), (W / 2 - 280 + 560 * fi(t, ts + 0.5, 0.4), 302)], fill=RED + (255,), width=10)
        T(d, "OPTIONAL", W / 2, 420, 90, GREEN, 255 * fi(t, ts + 0.9, 0.4), f="anton")
    return cam(img, t, 3, 0.1, drift(t, 11.8, 16.5, 1.0, 1.04))


def s_but(t):
    k = fi(t, 16.4, 1.6)
    img = base(0.05 - 0.15 * k, warm=0.6 * (1 - k))
    d = ImageDraw.Draw(img, "RGBA")
    sky(d, 1 - k, low=(int(lerp(250, 60, k)), int(lerp(170, 80, k)), int(lerp(110, 120, k))))
    future_city(d, t, lights=0.35 * k)
    T(d, "BUT...", W / 2, 520, 140, WHITE, 255 * fi(t, 16.7, 0.4), f="play")
    return cam(img, t, 4, 0.1 + 0.2 * k, drift(t, 16.4, 19.3, 1.05, 1.0), cy=900)


def s_identity(t):
    img = base(-0.05)
    d = ImageDraw.Draw(img, "RGBA")
    t2 = word_t("n5", 0.42)
    if t < t2:  # job titles peeling away from one person
        person(d, W / 2, 1180, 3.4, (60, 64, 70))
        for i, lab in enumerate(["ENGINEER", "MANAGER", "DRIVER", "ANALYST"]):
            k = fi(t, 19.6 + i * 0.6, 0.8)
            x = W / 2 + (i - 1.5) * 220
            y = lerp(760, 340, k)
            d.rounded_rectangle([x - 100, y - 30, x + 100, y + 30], 8, fill=(30, 34, 38, int(255 * (1 - k))),
                                outline=WHITE + (int(200 * (1 - k)),), width=2)
            T(d, lab, x, y, 28, WHITE, 255 * (1 - k))
        T(d, "WHO AM I?", W / 2, 260, 80, WHITE, 255 * fi(t, 20.5), f="play")
    else:  # the old measures of success disappear
        for i, lab in enumerate(["CAREER", "PROMOTION", "SALARY"]):
            ti = t2 + 0.3 + i * 0.5
            a = 255 * fi(t, ti, 0.3) * (1 - fi(t, ti + 1.4, 1.0))
            y = 460 + i * 170
            T(d, lab, W / 2, y, 96, WHITE, a, f="anton")
            if t > ti + 0.7:
                d.line([(W / 2 - 260, y), (W / 2 - 260 + 520 * fi(t, ti + 0.7, 0.3), y)], fill=RED + (int(a),), width=8)
        T(d, "SUCCESS?", W / 2, 1060, 80, GREEN, 255 * fi(t, t2 + 2.6), f="play")
    return cam(img, t, 5, 0.1, drift(t, 19.2, 26.4, 1.0, 1.04))


def s_lives(t):
    t_exp, t_med, t_oth = word_t("n6", 0.2), word_t("n6", 0.33), word_t("n6", 0.52)
    if t < t_exp:  # art: a canvas being painted
        img = base(0.06, warm=0.4)
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([180, 360, 900, 1000], fill=(232, 228, 216, 255))
        k = fi(t, 26.4, 1.6)
        pts = [(220 + i * 11, 680 + 180 * np.sin(i * 0.1)) for i in range(int(60 * k))]
        if len(pts) > 1:
            d.line(pts, fill=(40, 90, 150, 255), width=22, joint="curve")
        person(d, 900, 1200, 2.0, (60, 50, 40))
        T(d, "ART", W / 2, 260, 80, WARM, 255, f="play")
    elif t < t_med:  # exploration: mountains and a hiker
        img = base(0.08, warm=0.6)
        d = ImageDraw.Draw(img, "RGBA")
        sky(d, 0.8)
        d.polygon([(0, 1000), (300, 560), (520, 820), (760, 480), (1080, 960), (1080, 1300), (0, 1300)], fill=(70, 86, 96, 255))
        d.polygon([(260, 620), (300, 560), (340, 620)], fill=(230, 236, 240, 255))
        d.polygon([(720, 540), (760, 480), (800, 540)], fill=(230, 236, 240, 255))
        hills(d, 1150, (56, 90, 60), amp=20, seed=3)
        person(d, 420, 1180, 1.4, (30, 30, 30))
        T(d, "EXPLORATION", W / 2, 260, 80, WARM, 255, f="play")
    elif t < t_oth:  # spirituality: a seated figure, calm rings
        img = base(0.02, warm=0.2)
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(6):
            r = 160 + k * 70 + 10 * np.sin(t * 1.5 + k)
            d.ellipse([W / 2 - r, 760 - r, W / 2 + r, 760 + r], outline=GREEN + (int(120 - k * 18),), width=3)
        d.ellipse([W / 2 - 40, 600, W / 2 + 40, 680], fill=(200, 196, 186, 255))
        d.polygon([(W / 2 - 140, 900), (W / 2, 690), (W / 2 + 140, 900)], fill=(200, 196, 186, 255))
        T(d, "SPIRITUALITY", W / 2, 260, 80, WARM, 255, f="play")
    else:  # others: alone at an apartment window, night rain
        img = base(-0.1)
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([180, 300, 900, 1100], fill=(22, 30, 40, 255))
        skyline(d, t, 1100, seed=7, col=(34, 40, 48), lights=0.25, h=0.9)
        rng = np.random.default_rng(int(t * 12))
        for _ in range(80):
            x, y = rng.uniform(180, 900), rng.uniform(300, 1100)
            d.line([(x, y), (x - 6, y + 30)], fill=(160, 180, 200, 90), width=2)
        d.rectangle([160, 280, 920, 1120], outline=(60, 54, 48, 255), width=30)
        d.line([(540, 280), (540, 1120)], fill=(60, 54, 48, 255), width=16)
        person(d, 640, 1280, 3.0, (10, 10, 12))
        T(d, "OTHERS", W / 2, 250, 70, DIM, 255 * fi(t, t_oth, 0.4), f="play")
    return cam(img, t, 6, 0.1, drift(t, 26.4, 33.3, 1.0, 1.05))


def s_owners(t):
    img = base(-0.08)
    d = ImageDraw.Draw(img, "RGBA")
    t2 = word_t("n7", 0.55)
    for i, x in enumerate((240, 540, 840)):  # three giant towers owning the machines
        d.rectangle([x - 90, 300, x + 90, 1000], fill=(40, 44, 50, 255), outline=(200, 120, 110, 200), width=3)
        glow_dot(d, x, 360, 12, RED, 220)
    rng = np.random.default_rng(3)
    for i in range(24):  # control lines down to farms, robots, pods, servers
        sx = (240, 540, 840)[i % 3]
        ex, ey = rng.uniform(60, 1020), rng.uniform(1080, 1130)
        k = fi(t, 33.5 + i * 0.05, 1.0)
        d.line([(sx, 1000), (lerp(sx, ex, k), lerp(1000, ey, k))], fill=(200, 120, 110, 130), width=2)
    T(d, "A HANDFUL OF OWNERS", W / 2, 240, 52, (220, 150, 140), 255 * fi(t, 33.6), f="play")
    if t > t2:  # everyone else, small and dependent
        for i in range(14):
            person(d, 80 + i * 72, 1170, 0.42, WHITE, 255 * fi(t, t2 + i * 0.05, 0.3))
        T(d, "DEPENDENT", W / 2, 1040, 60, WHITE, 255 * fi(t, t2 + 0.6), f="anton")
    return cam(img, t, 7, 0.1, drift(t, 33.2, 39.2, 1.0, 1.04), cy=800)


def s_purpose(t):
    tp = word_t("n8", 0.62)
    if t < tp:
        img = base(-0.05)
        d = ImageDraw.Draw(img, "RGBA")
        T(d, "SURVIVING", W / 2, 620, 110, WHITE, 255 * fi(t, 39.3, 0.4), f="anton")
        if t > word_t("n8", 0.45):
            d.line([(W / 2 - 280, 624), (W / 2 - 280 + 560 * fi(t, word_t("n8", 0.45), 0.4), 624)], fill=RED + (255,), width=12)
    else:  # loved ones around a table; the word that matters
        img = base(0.08, warm=0.7)
        d = ImageDraw.Draw(img, "RGBA")
        d.ellipse([W / 2 - 360, 80, W / 2 + 360, 360], fill=WARM + (40,))
        d.rounded_rectangle([200, 900, 880, 960], 20, fill=(120, 80, 50, 255))
        for k, x in enumerate((260, 420, 660, 820)):
            person(d, x, 1000, 1.3, (60, 50, 40), child=(k == 2))
        T(d, "PURPOSE", W / 2, 520, 130, GREEN, 255 * fi(t, tp, 0.5), f="anton")
    return cam(img, t, 8, 0.1, drift(t, 39.1, 44.8, 1.0, 1.05))


def s_end(t):
    """A solitary person overlooking the city at sunset; the question; then subtle NO WAY. branding."""
    img = base(0.05, warm=0.8)
    d = ImageDraw.Draw(img, "RGBA")
    sky(d, 1.0, low=(250, 130, 90))
    sun(d, 760, 1060, 100, col=(255, 150, 90))
    future_city(d, t, lights=0.3)
    d.polygon([(0, 1250), (520, 1180), (700, 1300), (700, H), (0, H)], fill=(20, 22, 20, 255))
    person(d, 300, 1210, 1.8, (8, 8, 8))
    qa = 255 * fi(t, 44.9, 0.5) * (1 - fi(t, 48.75, 0.3))
    T(d, "WHAT WOULD YOU DO", W / 2, 330, 80, WHITE, qa, f="anton")
    T(d, "WITH YOUR LIFE?", W / 2, 430, 92, GREEN, qa, f="anton")
    if t > 48.85:  # subtle branding
        k = fi(t, 48.85, 0.3)
        T(d, "NO WAY.", W / 2, 400, 110, WHITE, 255 * k, f="anton")
        d.rectangle([W / 2 - 130 * k, 468, W / 2 + 130 * k, 474], fill=RED + (255,))
        T(d, "IMAGINE THIS", W / 2, 540, 40, GREEN, 255 * k, f="play")
    return cam(img, t, 9, 0.1, drift(t, 44.7, 50.0, 1.0, 1.05), cy=900)


SCENES = [(0.0, 5.4, s_hook), (5.4, 11.8, s_auto), (11.8, 16.45, s_office), (16.45, 19.15, s_but),
          (19.15, 26.3, s_identity), (26.3, 33.2, s_lives), (33.2, 39.05, s_owners), (39.05, 44.7, s_purpose),
          (44.7, DURATION + 0.01, s_end)]


def overlay(pil, t):
    d = ImageDraw.Draw(pil, "RGBA")
    f = font("oswald", 32)
    w = d.textlength(SERIES, font=f)
    d.rounded_rectangle([W / 2 - w / 2 - 22, 92, W / 2 + w / 2 + 22, 146], 10, fill=(10, 12, 14, 255),
                        outline=GREEN + (230,), width=3)
    d.text((W / 2, 119), SERIES, font=f, fill=WHITE + (255,), anchor="mm")
    if t > 5.4:  # the hypothetical label, under the tag
        f2 = font("oswald", 26)
        txt = "HYPOTHETICAL · NOT A PREDICTION"
        w2 = d.textlength(txt, font=f2)
        d.text((W / 2, 176), txt, font=f2, fill=(170, 176, 172, 255), anchor="mm")


FIRST = None


def frame(idx):
    global FIRST
    t = idx / FPS
    img = None
    for i, (t0, t1, fn) in enumerate(SCENES):
        if t0 <= t < t1:
            img = fn(t)
            if i + 1 < len(SCENES) and t > t1 - 0.35:
                k = smoothstep(t1 - 0.35, t1, t)
                img = img * (1 - k) + SCENES[i + 1][2](t1) * k
            break
    if t > 49.65:  # dissolve into frame 0 for the loop
        if FIRST is None:
            FIRST = s_hook(0.0)
        k = smoothstep(49.65, 49.97, t)
        img = img * (1 - k) + FIRST * k
    out = K.finish(img, idx, t)
    pil = to_img(out).convert("RGBA")
    cap = mf.caption_layer(t)
    if cap is not None:
        pil = Image.alpha_composite(pil, cap)
    overlay(pil, t)
    return np.asarray(pil.convert("RGB")).tobytes()


def _init():
    K._init()


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        _init()
        for fi_ in map(int, sys.argv[2:]):
            Image.frombytes("RGB", (W, H), frame(fi_)).save(f"{out}_{fi_:04d}.png")
        sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
                           "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    with Pool(int(os.environ.get("JOBS", 4)), initializer=_init) as pool:
        for fb in pool.imap(frame, range(NFR), chunksize=4):
            ff.stdin.write(fb)
    ff.stdin.close()
    ff.wait()
