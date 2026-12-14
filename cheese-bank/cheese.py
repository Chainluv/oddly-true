"""NO WAY. — Numbers That Shouldn't Be Real #2: the Italian bank that takes Parmigiano-Reggiano as collateral. 44.6s,
vertical. CLAUDE.md structure: hook on frame 0, three escalating beats, a new visual every 2-3s, looping ending, series
tag, safe-zone captions. Brand visuals: year and month counters, a timeline, a wheel counter and a euro counter. The bank
and warehouse are generic drawings with the name set in the show's own type (no logos); the cheese wheels carry no
protected markings. Reuses molasses-flood (grade, captions), zanzibar-war (backgrounds, caption timing), bonus-army
(caption grouping) and rap-grammy (stamp)."""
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

DURATION = 44.6
NFR = int(DURATION * FPS)
SERIES = "NUMBERS THAT SHOULDN'T BE REAL #2"
AMBER, RED, CREAM, GREEN = mf.AMBER, (215, 60, 45), (236, 226, 205), (120, 200, 120)
RIND, PASTE, STEEL, GOLD = (196, 140, 60), (240, 214, 140), (120, 124, 128), (230, 180, 60)
VOICES = os.path.join(HERE, "voices")

NARR = {"n1": 0.1, "n2": 2.9, "n3": 5.45, "n4": 13.1, "n5": 20.15, "n6": 25.6, "n7": 33.9, "n8": 39.65, "n9": 43.1}
TEXT = {"n1": "THIS BANK'S VAULT IS FULL OF CHEESE.",
        "n2": "NOT GOLD. NOT CASH. CHEESE.",
        "n3": "IN ITALY, A BANK CALLED CREDEM LENDS MONEY AGAINST WHEELS OF PARMIGIANO-REGGIANO. IT'S BEEN DOING IT "
              "SINCE 1953.",
        "n4": "PARMESAN HAS TO AGE FOR AT LEAST A YEAR, OFTEN TWO OR MORE. THAT'S A LONG TIME FOR A CHEESEMAKER TO WAIT "
              "TO GET PAID.",
        "n5": "SO THEY DROP THEIR WHEELS OFF AT THE BANK'S WAREHOUSE. THE BANK LENDS THEM CASH AGAINST THE CHEESE.",
        "n6": "THE WHEELS SIT IN CLIMATE-CONTROLLED VAULTS, AGING. WHEN THE LOAN IS PAID OFF, THEY GET THEIR CHEESE "
              "BACK. AND IF THEY DON'T PAY? THE BANK SELLS THE CHEESE.",
        "n7": "RIGHT NOW, ABOUT HALF A MILLION WHEELS SIT IN THOSE VAULTS. WORTH OVER 300 MILLION EUROS.",
        "n8": "SO WOULD YOU PUT YOUR SAVINGS IN A BANK FULL OF CHEESE?",
        "n9": "NO WAY."}
zw.LINES = [(k, ba.groups(TEXT[k])) for k in NARR]
zw.NARR = NARR
zw.DUR = {k: sf.info(os.path.join(VOICES, f"{k}.wav")).duration for k in NARR}
zw.SPOKEN = {"1953.": "nineteen fifty three", "300": "three hundred", "PARMIGIANO-REGGIANO.": "parmigiano reggiano",
             "CLIMATE-CONTROLLED": "climate controlled"}
mf.CHUNKS = zw.build_chunks()
mf.KEYWORDS = {"VAULT", "CHEESE.", "GOLD.", "CASH.", "CREDEM", "PARMIGIANO-REGGIANO.", "1953.", "YEAR,", "TWO",
               "PAID.", "WAREHOUSE.", "CASH", "CLIMATE-CONTROLLED", "BACK.", "SELLS", "HALF", "MILLION", "WHEELS",
               "300", "EUROS.", "SAVINGS", "WAY."}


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


def wheel_side(d, x, y, r, a=255, age=0.0):
    """Side view of a wheel: drum with a rind, pale top. age 0..1 darkens the rind."""
    rind = tuple(int(lerp(c, c * 0.72, age)) for c in RIND)
    h = r * 0.62
    d.rectangle([x - r, y - h / 2, x + r, y + h / 2], fill=rind + (a,))
    d.ellipse([x - r, y + h / 2 - r * 0.28, x + r, y + h / 2 + r * 0.28], fill=rind + (a,))
    d.ellipse([x - r, y - h / 2 - r * 0.28, x + r, y - h / 2 + r * 0.28], fill=PASTE + (a,),
              outline=tuple(int(c * 0.8) for c in rind) + (a,), width=max(2, int(r / 30)))
    for k in range(9):  # dotted rind pattern (abstract, no lettering)
        dx = -r * 0.8 + k * r * 0.2
        for j in range(3):
            d.ellipse([x + dx - 2, y - h / 4 + j * h / 4 - 2, x + dx + 2, y - h / 4 + j * h / 4 + 2],
                      fill=tuple(int(c * 0.7) for c in rind) + (int(a * 0.7),))


def wheel_face(d, x, y, r, a=255, age=0.0):
    rind = tuple(int(lerp(c, c * 0.72, age)) for c in RIND)
    d.ellipse([x - r, y - r, x + r, y + r], fill=rind + (a,))
    d.ellipse([x - r * 0.84, y - r * 0.84, x + r * 0.84, y + r * 0.84], fill=tuple(int(lerp(p, p * 0.9, age)) for p in PASTE) + (a,))


def vault_door(d, cx, cy, R, open_k=1.0, a=255):
    """Round vault: dark interior stacked with wheels, steel door swung to the side."""
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(30, 28, 26, a), outline=STEEL + (a,), width=18)
    for row in range(4):  # wheels stacked inside
        for col in range(4):
            x = cx - R * 0.6 + col * R * 0.4
            y = cy - R * 0.55 + row * R * 0.36
            if (x - cx) ** 2 + (y - cy) ** 2 < (R * 0.82) ** 2:
                wheel_side(d, x, y, R * 0.16, a)
    dx = cx + R * (0.15 + 1.0 * open_k)  # the swung-open door, seen edge-on
    w = R * (1.0 - 0.75 * open_k)
    d.ellipse([dx - w, cy - R, dx + w, cy + R], fill=(150, 154, 158, a), outline=(80, 84, 88, a), width=8)
    for k in range(6):
        ang = k * np.pi / 3 + 0.4
        d.line([(dx, cy), (dx + w * 0.6 * np.cos(ang), cy + R * 0.6 * np.sin(ang))], fill=(90, 94, 98, a), width=10)
    d.ellipse([dx - w * 0.2, cy - R * 0.2, dx + w * 0.2, cy + R * 0.2], fill=(110, 114, 118, a))


def person(d, x, by, s, col=(170, 150, 130), a=255):
    c = col + (a,)
    d.ellipse([x - 30 * s, by - 190 * s, x + 30 * s, by - 130 * s], fill=c)
    d.rounded_rectangle([x - 40 * s, by - 128 * s, x + 40 * s, by], int(16 * s), fill=c)


def coin(d, x, y, r, a=255):
    d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD + (a,), outline=(120, 80, 30, a), width=3)
    T(d, "€", y, int(r * 1.2), (110, 70, 25), a, x=x)


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    vault_door(d, 470, 980, 330, open_k=1.0)
    d.rectangle([0, 230, W, 600], fill=(10, 10, 14, 200))
    if text:  # fully visible on frame 0
        T(d, "THIS BANK'S VAULT", 340, 104, CREAM, stroke=7)
        T(d, "IS FULL OF CHEESE", 480, 112, AMBER, stroke=7)
    return cam(img, t, 1, 0.4, 1.0 + 0.04 * min(t, 2.8) / 2.8, cy=900)


def s_notgold(t):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    items = [("GOLD", 2.95, 330), ("CASH", word_t("n2", 0.3), 620)]
    for lab, t0, y in items:
        a = fade(t, t0, 0.15)
        if lab == "GOLD":
            d.polygon([(380, y + 60), (700, y + 60), (640, y - 50), (440, y - 50)], fill=GOLD + (a,), outline=(130, 90, 30, a))
        else:
            for k in range(4):
                d.rounded_rectangle([380 + k * 8, y - 50 - k * 12, 700 + k * 8, y + 50 - k * 12], 10,
                                    fill=(150, 160, 120, a), outline=(70, 80, 55, a), width=3)
        T(d, lab, y, 60, CREAM, a, x=200, stroke=3)
        if t > t0 + 0.35:
            d.line([(110, y + 20), (760, y - 20)], fill=RED + (255,), width=14)
    tc = word_t("n2", 0.72)
    if t > tc:
        k = pop(t, tc)
        wheel_side(d, W / 2, 1000, 190 * min(1.1, k) + 1)
        T(d, "CHEESE", 1190, int(110 * min(1.1, k)) + 1, AMBER, stroke=6)
    return cam(img, t, 2, 0.4)


def s_credem(t):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    if t < 9.3:  # a generic bank facade, name in the show's type
        d.polygon([(140, 520), (540, 300), (940, 520)], fill=(200, 190, 170, 255))
        d.rectangle([160, 520, 920, 1150], fill=(185, 175, 155, 255))
        for k in range(5):
            x = 230 + k * 155
            d.rectangle([x, 600, x + 60, 1080], fill=(225, 215, 195, 255))
        d.rectangle([140, 1080, 940, 1150], fill=(160, 150, 130, 255))
        d.rectangle([250, 450, 830, 520], fill=(40, 34, 30, 255))
        T(d, "CREDEM", 486, 62, AMBER)
        T(d, "ITALY", 250, 90, CREAM, fade(t, 5.5), stroke=5)
        tw = word_t("n3", 0.55)
        if t > tw:  # a wheel rolling up to the door
            x = lerp(-120, 540, ease_out(np.clip((t - tw) / 1.0, 0, 1)))
            wheel_face(d, x, 1080, 70)
    else:  # since 1953: year counter on a timeline
        T(d, "SINCE", 330, 90, CREAM, stroke=5)
        k = ease_in_out(np.clip((t - 9.5) / 2.6, 0, 1))
        T(d, "1953", 560, 260, AMBER, stroke=9)
        T(d, f"{int(73 * k)} YEARS AND COUNTING", 1030, 54, CREAM, fade(t, 9.6), stroke=3)
        y = 860
        d.line([(120, y), (960, y)], fill=(90, 84, 74, 255), width=6)
        d.line([(120, y), (120 + 840 * k, y)], fill=AMBER + (255,), width=10)
        for i in range(int(20 * k)):  # a wheel per few years
            wheel_face(d, 140 + i * 42, y - 50, 16)
        T(d, "1953", y + 50, 40, CREAM, x=150, f="oswald")
        T(d, "TODAY", y + 50, 40, CREAM, fade(t, 12.0), x=930, f="oswald")
    return cam(img, t, 3, 0.4)


def s_age(t):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    tw = word_t("n4", 0.5)
    if t < tw:  # month counter while the wheel ages
        k = np.clip((t - 13.2) / 2.6, 0, 1)
        months = int(24 * k)
        wheel_face(d, W / 2, 760, 280, age=k)
        T(d, "AGING", 300, 90, CREAM, stroke=5)
        d.rounded_rectangle([290, 1090, 790, 1210], 16, fill=(14, 12, 10, 230), outline=AMBER + (255,), width=4)
        T(d, f"{months} MONTHS", 1150, 80, AMBER)
        T(d, "AT LEAST 12", 410, 50, AMBER, fade(t, 13.6), stroke=3)
    else:  # the cheesemaker waiting to get paid: empty wallet, calendar flipping
        person(d, 300, 1000, 2.2)
        T(d, "WAITING TO GET PAID", 300, 76, CREAM, stroke=5)
        months = ["JAN", "MAR", "MAY", "JUL", "SEP", "NOV", "JAN", "MAR"]
        i = int(np.clip((t - tw) / 0.4, 0, len(months) - 1))
        d.rectangle([600, 520, 940, 860], fill=(236, 226, 205, 255))
        d.rectangle([600, 520, 940, 600], fill=RED + (255,))
        T(d, "MONTH", 560, 40, CREAM, x=770, f="oswald")
        T(d, months[i], 730, 120, (30, 24, 20), x=770)
        d.rounded_rectangle([620, 940, 920, 1110], 14, fill=(90, 60, 40, 255))
        T(d, "€0", 1025, 90, CREAM, x=770)
    return cam(img, t, 4, 0.4)


def warehouse(d, a=255):
    d.rectangle([520, 560, 1040, 1180], fill=(110, 100, 88, a))
    d.polygon([(500, 560), (780, 400), (1060, 560)], fill=(90, 80, 70, a))
    d.rectangle([640, 820, 920, 1180], fill=(30, 28, 26, a))
    T(d, "BANK WAREHOUSE", 640, 44, CREAM, a, x=780, f="oswald")


def s_deposit(t):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    warehouse(d)
    person(d, 200, 1180, 1.6)
    tl = word_t("n5", 0.58)
    for i in range(4):  # wheels rolling in
        ti = 20.3 + i * 0.4
        if t > ti:
            x = lerp(260, 780, ease_in_out(np.clip((t - ti) / 1.2, 0, 1)))
            if x < 760:
                wheel_face(d, x, 1120, 52)
    T(d, "1. DEPOSIT THE WHEELS", 300, 70, CREAM, fade(t, 20.2), stroke=4)
    if t > tl:  # the loan comes back
        T(d, "2. GET A LOAN", 410, 70, AMBER, fade(t, tl), stroke=4)
        for i in range(6):
            ti = tl + i * 0.12
            k = ease_out(np.clip((t - ti) / 0.8, 0, 1))
            x, y = lerp(780, 230, k), lerp(900, 880 - 30 * i, k) - 120 * np.sin(np.pi * k)
            coin(d, x, y, 34)
    return cam(img, t, 5, 0.4)


def s_terms(t):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    tb = word_t("n6", 0.35)
    ts = word_t("n6", 0.72)
    if t < tb:  # shelves of wheels aging, climate readout
        k = np.clip((t - 25.6) / 3.0, 0, 1)
        for row in range(5):
            y = 420 + row * 170
            d.rectangle([60, y + 62, 1020, y + 74], fill=(90, 70, 50, 255))
            for col in range(7):
                wheel_face(d, 130 + col * 136, y, 58, age=k)
        T(d, "3. THE CHEESE AGES", 290, 70, CREAM, stroke=4)
        d.rounded_rectangle([700, 1260 - 190, 1000, 1260 - 100], 12, fill=(14, 12, 10, 230), outline=GREEN + (255,), width=3)
        T(d, "CLIMATE CONTROLLED", 1260 - 145, 30, GREEN, x=850, f="oswald")
    elif t < ts:  # repay -> cheese back
        T(d, "4. REPAY", 300, 90, GREEN, stroke=5)
        T(d, "GET THE CHEESE BACK", 410, 60, CREAM, stroke=4)
        k = ease_in_out(np.clip((t - tb - 0.2) / 1.0, 0, 1))
        for i in range(3):
            coin(d, lerp(200, 800, k), 700 + i * 70, 40)
        wheel_side(d, lerp(800, 260, k), 1000, 130)
    else:  # don't pay: SOLD
        T(d, "DON'T PAY?", 300, 100, RED, stroke=6)
        wheel_side(d, W / 2, 800, 220)
        gm.stamp(img, "BANK SELLS IT", W / 2, 1070, ease_out(min(1, (t - ts - 0.4) / 0.18)) if t > ts + 0.4 else 0,
                 angle=-8, size=96) if t > ts + 0.4 else None
    return cam(img, t, 6, 0.4)


def s_numbers(t):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    te = word_t("n7", 0.62)
    k = np.clip((t - 34.0) / 2.4, 0, 1)
    n = int(500000 * (1 - (1 - k) ** 3))
    cols, rows = 18, 13
    shown = int(cols * rows * k)
    for i in range(shown):  # each dot = many wheels
        c, r = i % cols, i // cols
        wheel_face(d, 90 + c * 53, 560 + r * 50, 20)
    d.rectangle([60, 250, W - 60, 470], fill=(12, 10, 10, 230))
    if t < te:
        T(d, f"{n:,}", 340, 130, AMBER, stroke=4)
        T(d, "WHEELS (ABOUT)", 430, 42, CREAM, f="oswald")
    else:
        k2 = np.clip((t - te) / 1.4, 0, 1)
        v = 300_000_000 * (1 - (1 - k2) ** 3)
        T(d, f"€{v:,.0f}" + ("+" if k2 >= 1 else ""), 340, 104, GREEN, stroke=4)
        T(d, "IN CHEESE", 430, 42, CREAM, f="oswald")
    return cam(img, t, 7, 0.4)


def s_end(t):
    if t < 43.0:
        img = base()
        d = ImageDraw.Draw(img, "RGBA")
        T(d, "WOULD YOU BANK", 440, 120, CREAM, stroke=7)
        T(d, "ON CHEESE?", 590, 140, AMBER, stroke=7)
        for i, (lab, col) in enumerate((("YES", GREEN), ("NO", RED))):
            a = fade(t, 40.6 + i * 0.3)
            x = 330 + i * 420
            d.rounded_rectangle([x - 150, 780, x + 150, 920], 30, fill=col + (int(a * 0.9),), outline=CREAM + (a,), width=4)
            T(d, lab, 850, 80, CREAM, a, x=x, stroke=3)
        wheel_side(d, W / 2, 1110, 90)
        return cam(img, t, 8, 0.4)
    img = to_img(s_hook(2.8, text=t < 43.05)).convert("RGBA")  # back to the vault: the loop
    d = ImageDraw.Draw(img, "RGBA")
    if t > 43.1:
        k2 = ease_out_back((t - 43.1) / 0.25, 2.5)
        f = font("anton", int(170 * k2) + 1)
        w = d.textlength("NO WAY.", font=f)
        cy = 300
        d.rectangle([W / 2 - 330, cy - 10, W / 2 + 330, cy + 230], fill=(20, 16, 12, int(235 * min(1, k2))))
        d.text((W / 2 - w / 2, cy + 115 - 115 * k2), "NO WAY.", font=f, fill=(245, 236, 215, 255))
        d.rectangle([W / 2 - 220 * k2, cy + 205, W / 2 + 220 * k2, cy + 218], fill=RED + (255,))
    return from_img(img.convert("RGB"))


SCENES = [(0.0, 2.8, s_hook), (2.8, 5.3, s_notgold), (5.3, 12.95, s_credem), (12.95, 20.0, s_age),
          (20.0, 25.45, s_deposit), (25.45, 33.75, s_terms), (33.75, 39.5, s_numbers), (39.5, DURATION + 0.01, s_end)]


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
    if t > 44.1:  # dissolve into frame 0 so the rewatch is seamless
        if FIRST is None:
            FIRST = s_hook(0.0)
        k = smoothstep(44.1, 44.57, t)
        img = img * (1 - k) + FIRST * k
    out = grade(img, idx, t, keep_color=0.55)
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
