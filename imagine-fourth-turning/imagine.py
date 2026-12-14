"""NO WAY. IMAGINE THIS, Episode 01: The World After the Fourth Turning (long form, 1920x1080, 30 fps, ~10 min).
Scenes are keyed to narration paragraphs in timeline.json (narrate.py), with sub-shots per sentence.
The IMAGINE THIS look: charcoal, muted white and electric green, a grain-and-vignette grade without the sepia toning
of the history episodes, slow camera drift, parallax layers. Every scene carries a mode tag so documented history,
theory and speculation are never confused. Everything is drawn in code; no stock imagery.
Usage: python3 imagine.py out.mp4 [--from S --to S] | prefix --frames N .. | out.srt --srt | thumb.png --thumb"""
import os
os.environ.setdefault("OT_W", "1920")
os.environ.setdefault("OT_H", "1080")
import bisect  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
from multiprocessing import Pool  # noqa: E402

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "molasses-flood"))
import common as C  # noqa: E402
from common import W, H, FPS, font, to_img, from_img, cam2d, shake, lerp, smoothstep, ease_in_out, ease_out, ease_out_back  # noqa: E402

# ---------------------------------------------------------------- palette (IMAGINE THIS)
INK = (16, 18, 20)          # charcoal
INK2 = (28, 31, 34)
WHITE = (226, 228, 222)     # muted white
DIM = (122, 128, 126)
GREEN = (94, 232, 150)      # electric green, used sparingly
GREEN_D = (40, 110, 72)
WARM = (255, 196, 120)      # the hopeful chapters
RED = (215, 70, 60)

TL = json.load(open(os.path.join(HERE, "timeline.json")))
DURATION = TL["duration"]
NFR = int(DURATION * FPS)
PARA = {p["id"]: p for p in TL["paragraphs"]}
ORDER = [p["id"] for p in TL["paragraphs"]]
STARTS = [p["start"] for p in TL["paragraphs"]]
SEC = TL["sections"]
CHAPTERS = TL.get("chapters", [])

MODE = {"open": "IMAGINE THIS", "seasons": "THEORY · DEBATED", "winter": "RECENT HISTORY",
        "reset": "POSSIBLE FUTURE · NOT A PREDICTION", "millennials": "POSSIBLE FUTURE · 2035–2040",
        "genz": "POSSIBLE FUTURE", "alpha": "POSSIBLE FUTURE · 2040–2050", "day": "POSSIBLE FUTURE · 2045",
        "risk": "POSSIBLE FUTURES", "end": ""}
MODE_PID = {"h1": "THEORY · STRAUSS & HOWE", "h10": "DOCUMENTED HISTORY", "w1": "THEORY · HOWE, 2023"}


def st(pid, i):
    s = PARA[pid]["sentences"]
    return s[min(i, len(s) - 1)][0] - PARA[pid]["start"]


def dur(pid):
    return PARA[pid]["dur"]


# ---------------------------------------------------------------- primitives
BG = None


def base(tone=0.0, warm=0.0):
    """Charcoal ground with a soft top light. tone lifts it; warm tints it toward dawn."""
    a = BG * (1 + tone)
    if warm:
        a = a * (1 - warm) + a * np.array([1.35, 1.08, 0.82], np.float32) * warm + np.float32(0.03 * warm)
    return to_img(np.clip(a, 0, 1)).convert("RGB")  # RGB canvas: ImageDraw(img, "RGBA") then blends translucency


def T(d, txt, x, y, size, col=WHITE, a=255, f="oswald", anchor="mm", spacing=0):
    if a <= 2:
        return
    fn = font(f, size)
    if spacing:
        txt = (" " * spacing).join(txt)
    d.text((x, y), txt, font=fn, fill=col + (int(a),), anchor=anchor)


def fi(L, t0, d=0.6):
    return smoothstep(t0, t0 + d, L)


def cam(img, t, seed, amp=0.25, zoom=1.0, cx=W / 2, cy=H / 2):
    sx, sy, sr = shake(t, amp, 0.6, seed=seed)
    return from_img(cam2d(img.convert("RGB"), zoom, cx, cy, sr * 0.3, sx, sy))


def drift(L, d, z0=1.0, z1=1.06):
    return lerp(z0, z1, ease_in_out(np.clip(L / max(d, 0.1), 0, 1)))


def glow_dot(d, x, y, r, col, a=255):
    for k in range(4, 0, -1):
        rr = r * (1 + k * 0.6)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col + (int(a * 0.08 * (5 - k)),))
    d.ellipse([x - r, y - r, x + r, y + r], fill=col + (int(a),))


def person(d, x, by, s=1.0, col=WHITE, a=255, child=False):
    s = s * (0.66 if child else 1.0)
    c = col + (int(a),)
    d.ellipse([x - 24 * s, by - 172 * s, x + 24 * s, by - 124 * s], fill=c)
    d.rounded_rectangle([x - 34 * s, by - 118 * s, x + 34 * s, by - 40 * s], int(16 * s), fill=c)
    d.rectangle([x - 26 * s, by - 50 * s, x - 6 * s, by], fill=c)
    d.rectangle([x + 6 * s, by - 50 * s, x + 26 * s, by], fill=c)


def skyline(d, t, y0=760, seed=3, col=(34, 38, 42), lights=0.0, a=255, dark=0.0, h=1.0, x_off=0.0):
    rng = np.random.default_rng(seed)
    x = -40 + x_off % 1
    while x < W + 40:
        w = rng.integers(60, 150)
        hh = rng.integers(120, 460) * h
        d.rectangle([x, y0 - hh, x + w, y0], fill=col + (int(a),))
        if lights:
            for yy in range(int(y0 - hh + 18), int(y0 - 10), 26):
                for xx in range(int(x + 10), int(x + w - 12), 22):
                    on = rng.random() < lights and rng.random() > dark
                    if on:
                        d.rectangle([xx, yy, xx + 9, yy + 12], fill=(240, 220, 160, int(a * rng.uniform(0.35, 0.9))))
        x += w + rng.integers(4, 24)


def stars(d, t, n=160, seed=1, a=255):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, 620)
        tw = 0.5 + 0.5 * np.sin(t * rng.uniform(0.5, 2) + rng.uniform(0, 6))
        r = rng.uniform(0.8, 2.2)
        d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE + (int(a * 0.5 * tw),))


def hills(d, y, col, a=255, amp=40, seed=0, warm=False):
    pts = [(x, y + amp * np.sin(x / 260 + seed) + amp * 0.4 * np.sin(x / 90 + seed * 2)) for x in range(0, W + 20, 20)]
    d.polygon(pts + [(W, H), (0, H)], fill=col + (int(a),))


def sun(d, x, y, r, col=WARM, a=255):
    for k in range(6, 0, -1):
        rr = r * (1 + k * 0.35)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col + (int(a * 0.035 * (7 - k)),))
    d.ellipse([x - r, y - r, x + r, y + r], fill=col + (int(a),))


def orb(d, x, y, r, t, col=GREEN, a=255):
    """The AI assistant: concentric pulsing rings."""
    for k in range(4):
        ph = (t * 0.6 + k / 4) % 1
        rr = r * (1 + ph * 1.6)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=col + (int(a * 0.6 * (1 - ph)),), width=3)
    glow_dot(d, x, y, r * 0.55, col, a)


def network(d, t, n=60, seed=4, x0=200, x1=1720, y0=160, y1=880, link=1.0, isolate=0.0, a=255, col=GREEN):
    rng = np.random.default_rng(seed)
    pts = [(rng.uniform(x0, x1) + 8 * np.sin(t * 0.4 + i), rng.uniform(y0, y1) + 8 * np.cos(t * 0.3 + i)) for i in range(n)]
    for i, (xa, ya) in enumerate(pts):
        for j in range(i + 1, n):
            xb, yb = pts[j]
            dd = np.hypot(xa - xb, ya - yb)
            if dd < 210 and rng.random() < link:
                d.line([(xa, ya), (xb, yb)], fill=col + (int(a * 0.35 * (1 - isolate)),), width=2)
    for (x, y) in pts:
        r = 6
        if isolate > 0:  # each node draws a small empty halo of its own
            rr = 26 * isolate
            d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=DIM + (int(a * 0.5 * isolate),), width=2)
        d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE + (int(a),))
    return pts


def chip_tag(d, txt, x, y, col=GREEN, a=255, size=26):
    f = font("oswald", size)
    w = d.textlength(txt, font=f)
    d.rounded_rectangle([x - 14, y - size * 0.8, x + w + 14, y + size * 0.8], 8, outline=col + (int(a),), width=2,
                        fill=(16, 18, 20, int(a * 0.7)))
    d.text((x, y), txt, font=f, fill=col + (int(a),), anchor="lm")


def line_graph(d, x0, y0, x1, y1, ys, k=1.0, col=GREEN, a=255, width=5, grid=True):
    if grid:
        for i in range(5):
            yy = lerp(y0, y1, i / 4)
            d.line([(x0, yy), (x1, yy)], fill=DIM + (int(a * 0.25),), width=1)
    n = max(2, int(len(ys) * k))
    pts = [(lerp(x0, x1, i / (len(ys) - 1)), lerp(y1, y0, v)) for i, v in enumerate(ys[:n])]
    d.line(pts, fill=col + (int(a),), width=width, joint="curve")
    if pts:
        glow_dot(d, pts[-1][0], pts[-1][1], 7, col, a)


def timeline(d, x0, x1, y, years, marks, k=1.0, a=255, col=WHITE, acc=GREEN):
    """years=(y_start, y_end); marks=[(year, label, color or None)]."""
    d.line([(x0, y), (x1, y)], fill=DIM + (int(a * 0.6),), width=3)
    xe = lerp(x0, x1, k)
    d.line([(x0, y), (xe, y)], fill=acc + (int(a),), width=4)
    for yr, lab, c in marks:
        x = lerp(x0, x1, (yr - years[0]) / (years[1] - years[0]))
        if x <= xe + 1:
            c = c or col
            d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=c + (int(a),))
            T(d, str(yr), x, y - 44, 34, c, a, f="oswald")
            for li, part in enumerate(lab.split("\n")):
                T(d, part, x, y + 46 + li * 34, 28, WHITE, a * 0.9)


SEASON = [("SPRING", "FIRST TURNING · A HIGH", (120, 210, 120)), ("SUMMER", "SECOND TURNING · AN AWAKENING", (250, 200, 90)),
          ("AUTUMN", "THIRD TURNING · AN UNRAVELING", (220, 120, 60)), ("WINTER", "FOURTH TURNING · A CRISIS", (170, 200, 230))]


def season_wheel(d, cx, cy, r, active=None, a=255, rot=0.0, fade_others=0.55):
    for i, (name, _, col) in enumerate(SEASON):
        a0 = -90 + i * 90 + rot
        on = active is None or active == i
        alpha = a if on else a * (1 - fade_others)
        d.pieslice([cx - r, cy - r, cx + r, cy + r], a0 + 1.5, a0 + 88.5, fill=col + (int(alpha * (0.85 if on else 0.35)),))
        mid = np.deg2rad(a0 + 45)
        T(d, name, cx + r * 0.62 * np.cos(mid), cy + r * 0.62 * np.sin(mid), 34, INK if on else WHITE, alpha)
    d.ellipse([cx - r * 0.28, cy - r * 0.28, cx + r * 0.28, cy + r * 0.28], fill=INK + (int(a),))
    T(d, "80–100", cx, cy - 12, 30, WHITE, a)
    T(d, "YEARS", cx, cy + 20, 22, DIM, a)


def factory(d, t, x, y, s=1.0, a=255, arms=3):
    d.rectangle([x - 380 * s, y - 220 * s, x + 380 * s, y], fill=(40, 44, 48, int(a)))
    for i in range(arms):  # robot arms
        bx = x - 260 * s + i * 260 * s
        ang = np.sin(t * 1.6 + i) * 0.6
        ex, ey = bx + 90 * s * np.cos(-1.2 + ang), y - 60 * s + 90 * s * np.sin(-1.2 + ang)
        d.line([(bx, y - 40 * s), (ex, ey)], fill=(150, 160, 160, int(a)), width=int(14 * s))
        d.line([(ex, ey), (ex + 60 * s, ey + 30 * s)], fill=(150, 160, 160, int(a)), width=int(10 * s))
        glow_dot(d, ex, ey, 6 * s, GREEN, a)
    for k in range(8):  # boxes on a belt
        bxx = x - 380 * s + ((t * 90 + k * 100) % (760 * s))
        d.rectangle([bxx, y - 34 * s, bxx + 40 * s, y - 4 * s], fill=(180, 150, 100, int(a)))


def tower(d, x, y, w, h, t, dark=0.0, a=255, seed=0):
    rng = np.random.default_rng(seed)
    d.rectangle([x, y - h, x + w, y], fill=(36, 40, 44, int(a)))
    for yy in range(int(y - h + 14), int(y - 10), 24):
        for xx in range(int(x + 10), int(x + w - 14), 20):
            if rng.random() > dark:
                d.rectangle([xx, yy, xx + 10, yy + 12], fill=(230, 220, 170, int(a * 0.7)))


def house(d, x, y, s=1.0, a=255, solar=False, lit=True, col=(70, 74, 78)):
    d.rectangle([x - 90 * s, y - 110 * s, x + 90 * s, y], fill=col + (int(a),))
    d.polygon([(x - 110 * s, y - 110 * s), (x, y - 190 * s), (x + 110 * s, y - 110 * s)], fill=(54, 58, 62, int(a)))
    if solar:
        d.polygon([(x - 80 * s, y - 120 * s), (x - 10 * s, y - 175 * s), (x + 20 * s, y - 150 * s), (x - 50 * s, y - 100 * s)],
                  fill=(40, 70, 110, int(a)), outline=(120, 160, 200, int(a)))
    if lit:
        d.rectangle([x - 50 * s, y - 80 * s, x - 10 * s, y - 40 * s], fill=(255, 210, 140, int(a * 0.9)))
        d.rectangle([x + 20 * s, y - 80 * s, x + 60 * s, y - 40 * s], fill=(255, 210, 140, int(a * 0.9)))


def tree(d, x, y, s=1.0, a=255, col=(70, 140, 90)):
    d.rectangle([x - 6 * s, y - 60 * s, x + 6 * s, y], fill=(70, 55, 40, int(a)))
    d.ellipse([x - 40 * s, y - 130 * s, x + 40 * s, y - 50 * s], fill=col + (int(a),))


def heartbeat(d, x0, x1, y, t, a=255, col=GREEN, amp=60):
    pts = []
    for i in range(0, int(x1 - x0), 6):
        u = (i / 240 + t * 0.6) % 1
        v = 0
        if 0.40 < u < 0.44:
            v = -amp * 0.3
        elif 0.44 < u < 0.47:
            v = amp
        elif 0.47 < u < 0.50:
            v = -amp * 0.7
        pts.append((x0 + i, y - v))
    d.line(pts, fill=col + (int(a),), width=4)


def big_q(d, x, y, size, a=255, col=GREEN):
    T(d, "?", x, y, size, col, a, f="play")


def mode_tag(pil, t, sec, pid):
    txt = MODE_PID.get(pid, MODE.get(sec, ""))
    if not txt:
        return
    d = ImageDraw.Draw(pil, "RGBA")
    a = 200
    f = font("oswald", 30)
    x, y = 64, 58
    w = d.textlength(txt, font=f)
    col = GREEN if "FUTURE" in txt or "IMAGINE" in txt else (WHITE if "HISTORY" in txt else (230, 200, 120))
    d.rounded_rectangle([x - 16, y - 24, x + w + 16, y + 24], 6, outline=col + (a,), width=2, fill=(10, 12, 14, 150))
    d.text((x, y), txt, font=f, fill=col + (a,), anchor="lm")


# ---------------------------------------------------------------- 1. imagine this
def s_o1(t, L):
    img = base(-0.2)
    d = ImageDraw.Draw(img, "RGBA")
    k = fi(L, 0.0, 3.0)
    stars(d, t, a=255 * k)
    skyline(d, t, 900, seed=11, col=(22, 25, 28), lights=0.25, a=255 * k, h=0.9)
    skyline(d, t, 980, seed=12, col=(30, 33, 36), lights=0.35, a=255 * k)
    T(d, "2045", W / 2, 360, int(lerp(150, 170, L / 6)), WHITE, 255 * fi(L, 1.2, 1.5), f="play")
    return cam(img, t, 1, 0.1, drift(L, 7, 1.0, 1.06), cy=520)


def s_o2(t, L):
    img = base(-0.1)
    d = ImageDraw.Draw(img, "RGBA")
    stars(d, t)
    skyline(d, t, 760, seed=13, col=(30, 33, 36), lights=0.4, h=0.7, x_off=-L * 6)
    hills(d, 820, (22, 24, 26), amp=26, seed=1)
    person(d, 760 + L * 3, 840, 1.3, (12, 13, 14))
    person(d, 860 + L * 3, 840, 1.3, (12, 13, 14), child=True)
    return cam(img, t, 2, 0.1, drift(L, 6, 1.02, 1.07), cy=640)


def s_o3(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    dark = smoothstep(st("o3", 1), st("o3", 1) + 3.5, L)
    for i, (x, w, h) in enumerate([(220, 200, 640), (470, 260, 760), (780, 220, 560), (1050, 280, 720), (1380, 240, 620)]):
        tower(d, x, 900, w, h, t, dark=min(1, dark * (1 + i * 0.15)), seed=i)
    if L < st("o3", 1):
        orb(d, W / 2, 210, 36, t)
    T(d, "INDUSTRIES", W / 2, 180, 56, WHITE, 255 * fi(L, st("o3", 1)) * (1 - dark * 0.4), f="play")
    return cam(img, t, 3, 0.1, drift(L, 8, 1.0, 1.05))


def s_o4(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    s1, s2 = st("o4", 1), st("o4", 2)
    if L < s1:  # neighborhoods become communities: houses linked by light
        xs = [360, 620, 880, 1140, 1400, 1660]
        for i, x in enumerate(xs):
            house(d, x - 100, 760, 0.9)
        k = fi(L, 0.6, 2.0)
        for i in range(len(xs) - 1):
            d.arc([xs[i] - 100, 520, xs[i + 1] - 100, 700], 200, 340, fill=GREEN + (int(200 * k),), width=4)
    elif L < s2:  # education: memorized facts dissolve into a web of ideas
        k = fi(L, s1, 2.5)
        for i in range(14):
            y = 260 + i * 42
            T(d, "MEMORIZE · REPEAT · TEST", W / 2, y, 30, DIM, 160 * (1 - k))
        network(d, t, n=30, seed=7, x0=560, x1=1360, y0=240, y1=820, a=255 * k)
    else:  # medicine: prevention
        heartbeat(d, 300, 1620, 560, t, 255)
        d.rounded_rectangle([860, 360, 1060, 760], 90, outline=GREEN + (200,), width=5)
        T(d, "PREVENT", W / 2, 840, 60, WHITE, 255 * fi(L, s2 + 0.4), f="play")
    return cam(img, t, 4, 0.1, drift(L, 10, 1.0, 1.04))


def s_o5(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    s1, s2 = st("o5", 1), st("o5", 2)
    figs = 18
    for i in range(figs):  # a crowd, heads slowly lifting
        x = 140 + i * 95
        person(d, x, 900, 0.9, (50, 54, 58))
    a1 = 255 * fi(L, s1) * (1 - 0.6 * fi(L, s2))
    T(d, "HOW DO I SURVIVE?", W / 2, 300, 84, WHITE, a1, f="play")
    if L > s2:
        k = fi(L, s2, 0.5)
        w = 470 * k
        d.line([(W / 2 - w, 300), (W / 2 + w, 300)], fill=DIM + (220,), width=4)
        T(d, "WHAT DO I WANT TO CONTRIBUTE?", W / 2, 460, 80, GREEN, 255 * fi(L, s2 + 0.4), f="play")
    return cam(img, t, 5, 0.1, drift(L, 10, 1.0, 1.05))


def s_o6(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    order = fi(L, st("o6", 1), 4.0)
    rng = np.random.default_rng(6)
    for i in range(70):  # chaotic strokes resolving into parallel lines
        y0 = 160 + i * 10
        pts = []
        for x in range(160, 1780, 40):
            noise = (1 - order) * 140 * np.sin(x * rng.uniform(0.005, 0.03) + t * rng.uniform(0.5, 2) + i)
            pts.append((x, y0 + noise))
        d.line(pts, fill=(GREEN if i % 9 == 0 else DIM) + (int(90 + 100 * order) if i % 9 == 0 else 70,), width=2)
    T(d, "CHAOS", W / 2, 420, 120, WHITE, 200 * (1 - order), f="play")
    T(d, "OR TRANSFORMATION?", W / 2, 640, 92, WHITE, 255 * order, f="play")
    return cam(img, t, 6, 0.1, drift(L, 8, 1.0, 1.04))


def s_o7(t, L):
    img = base(-0.1)
    d = ImageDraw.Draw(img, "RGBA")
    s1 = st("o7", 1)
    cx, cy, r = W / 2, 520, 300
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=DIM + (200,), width=3)
    for k in range(-3, 4):  # meridians turning
        ph = (t * 0.08 + k / 7) % 1
        rx = abs(np.cos(ph * np.pi)) * r
        d.ellipse([cx - rx, cy - r, cx + rx, cy + r], outline=DIM + (90,), width=2)
    for k in range(1, 4):
        yy = cy - r + k * r / 2
        hw = np.sqrt(max(0, r * r - (yy - cy) ** 2))
        d.line([(cx - hw, yy), (cx + hw, yy)], fill=DIM + (90,), width=2)
    T(d, "THE WORLD ISN'T ENDING", W / 2, 140, 54, WHITE, 255 * fi(L, 0.3), f="play")
    if L > s1:  # an era bar closes
        k = fi(L, s1, 1.5)
        d.rectangle([460, 900, 1460, 906], fill=DIM + (120,))
        d.rectangle([460, 900, 460 + 1000 * k, 906], fill=GREEN + (230,))
        T(d, "AN ERA IS", W / 2, 960 - 100, 72, GREEN, 255 * k, f="play")
    return cam(img, t, 7, 0.1, drift(L, 6, 1.0, 1.05))


def s_title(t, L):
    img = base(-0.25)
    d = ImageDraw.Draw(img, "RGBA")
    k = ease_out_back(np.clip(L / 0.5, 0, 1), 2.0)
    T(d, "NO WAY.", W / 2, 330, int(120 * min(1.08, k)) + 1, WHITE, f="anton")
    d.rectangle([W / 2 - 150 * k, 398, W / 2 + 150 * k, 404], fill=RED + (255,))
    a = 255 * fi(L, 0.8, 0.8)
    T(d, "I M A G I N E   T H I S", W / 2, 520, 92, GREEN, a, f="play")
    T(d, "EPISODE 01", W / 2, 640, 30, DIM, 255 * fi(L, 1.5), f="oswald")
    T(d, "THE WORLD AFTER THE FOURTH TURNING", W / 2, 700, 54, WHITE, 255 * fi(L, 1.8, 0.8), f="oswald")
    return cam(img, t, 8, 0.05, 1.0 + 0.02 * L)


def s_chapter(t, L, title, n):
    img = base(-0.2)
    d = ImageDraw.Draw(img, "RGBA")
    out = 1 - smoothstep(2.3, 2.8, L)
    a = 255 * fi(L, 0.0, 0.5) * out
    T(d, f"CHAPTER {n + 1:02d}", W / 2, 420, 30, GREEN, a, f="oswald")
    T(d, title, W / 2, 520, 78 if len(title) < 26 else 62, WHITE, a, f="play")
    w = 220 * ease_out(np.clip(L / 0.9, 0, 1))
    d.rectangle([W / 2 - w, 600, W / 2 + w, 603], fill=GREEN + (int(a),))
    return cam(img, t, 9, 0.05, 1.0 + 0.015 * L)


# ---------------------------------------------------------------- 2. history moves in seasons
def book(d, x, y, title, year, a=255, col=(60, 64, 70), w=220, h=300):
    d.rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], fill=col + (int(a),), outline=WHITE + (int(a * 0.5),), width=2)
    for i, part in enumerate(title.split("\n")):
        T(d, part, x, y - 60 + i * 38, 30, WHITE, a, f="play")
    T(d, year, x, y + h / 2 - 34, 30, GREEN, a, f="oswald")


def s_h1(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    person(d, 640, 820, 1.6, (60, 64, 70), 255 * fi(L, 0.3))
    person(d, 820, 820, 1.6, (60, 64, 70), 255 * fi(L, 0.6))
    T(d, "WILLIAM STRAUSS & NEIL HOWE", 730, 300, 42, WHITE, 255 * fi(L, 1.0))
    book(d, 1220, 560, "GENERATIONS", "1991", 255 * fi(L, 1.8))
    book(d, 1500, 560, "THE FOURTH\nTURNING", "1997", 255 * fi(L, 2.4), col=(40, 60, 54))
    return cam(img, t, 10, 0.1, drift(L, dur("h1"), 1.0, 1.04))


def s_h2(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    k = fi(L, 0.3, 4.0)
    x0, x1, y = 160, 1760, 520
    d.line([(x0, y), (x1, y)], fill=DIM + (150,), width=2)
    for c in range(4):  # repeating cycles
        a0 = x0 + c * 400
        if (c + 1) / 4 <= k + 0.25:
            d.arc([a0, y - 160, a0 + 400, y + 160], 180, 360, fill=GREEN + (int(220 * min(1, (k * 4 - c))),), width=4)
    T(d, "ROUGHLY 80–100 YEARS", 360, 300, 46, GREEN, 255 * fi(L, st("h2", 0) + 2.0))
    if L > dur("h2") * 0.6:  # a long human life alongside
        kk = fi(L, dur("h2") * 0.6, 1.0)
        d.rectangle([160, 760, 160 + 400 * kk, 790], fill=WHITE + (200,))
        T(d, "A LONG HUMAN LIFE", 360, 840, 34, WHITE, 255 * kk)
    T(d, "ONE CYCLE = ONE 'SAECULUM'", W / 2, 180, 40, DIM, 255 * fi(L, 1.0))
    return cam(img, t, 11, 0.1, drift(L, dur("h2"), 1.0, 1.03))


def s_h3(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    k = ease_out(np.clip(L / 1.5, 0, 1))
    season_wheel(d, W / 2, 520, 340 * k + 1, rot=-30 * (1 - k))
    T(d, "FOUR TURNINGS", W / 2, 110, 46, WHITE, 255 * fi(L, 0.6), f="play")
    return cam(img, t, 12, 0.1, drift(L, dur("h3"), 1.0, 1.04))


def season_scene(t, L, i, pid):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    name, sub, col = SEASON[i]
    season_wheel(d, 460, 520, 300, active=i, rot=0)
    T(d, name, 1260, 300, 110, col, 255 * fi(L, 0.2), f="play")
    T(d, sub, 1260, 400, 38, WHITE, 255 * fi(L, 0.6))
    vx, vy = 1260, 640  # a small emblem for each season
    if i == 0:  # institutions standing: pillars rise
        for k in range(5):
            h = 220 * fi(L, 0.8 + k * 0.2, 0.6)
            d.rectangle([vx - 220 + k * 100, vy + 160 - h, vx - 180 + k * 100, vy + 160], fill=WHITE + (200,))
        d.rectangle([vx - 250, vy + 160, vx + 230, vy + 176], fill=WHITE + (200,))
    elif i == 1:  # awakening: figures stepping out of a line
        for k in range(7):
            off = (k % 2) * 60 * fi(L, 1.0 + k * 0.15)
            person(d, vx - 300 + k * 100, vy + 180 - off, 0.8, col)
    elif i == 2:  # unraveling: a network pulling apart
        network(d, t, n=22, seed=9, x0=vx - 320, x1=vx + 320, y0=vy - 60, y1=vy + 200, link=1 - fi(L, 1.0, 3.0), isolate=fi(L, 1.5, 3.0))
    else:  # crisis: storm lines
        rng = np.random.default_rng(int(t * 12))
        for _ in range(60):
            x, y = rng.uniform(vx - 340, vx + 340), rng.uniform(vy - 120, vy + 200)
            d.line([(x, y), (x - 10, y + 28)], fill=(200, 220, 240, 140), width=2)
    return cam(img, t, 13 + i, 0.1, drift(L, dur(pid), 1.0, 1.03))


def s_h4(t, L):
    return season_scene(t, L, 0, "h4")


def s_h5(t, L):
    return season_scene(t, L, 1, "h5")


def s_h6(t, L):
    return season_scene(t, L, 2, "h6")


def s_h7(t, L):
    return season_scene(t, L, 3, "h7")


def s_h8(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    season_wheel(d, W / 2, 520, 340, rot=-L * 25)
    d.polygon([(W / 2 - 18, 150), (W / 2 + 18, 150), (W / 2, 186)], fill=GREEN + (255,))
    return cam(img, t, 17, 0.1, drift(L, dur("h8"), 1.0, 1.04))


def s_h9(t, L):
    img = base(-0.05)
    d = ImageDraw.Draw(img, "RGBA")
    hills(d, 760, (230, 234, 238), a=60, amp=20)
    rng = np.random.default_rng(int(t * 10))
    for _ in range(80):
        x, y = rng.uniform(0, W), rng.uniform(0, 760)
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=WHITE + (110,))
    g = fi(L, 0.5, 2.5)  # a sprout pushing through the snow
    x, y = W / 2, 760
    d.line([(x, y), (x, y - 160 * g)], fill=(110, 200, 120, 255), width=8)
    if g > 0.4:
        d.ellipse([x - 70 * g, y - 170 * g, x, y - 120 * g], fill=(110, 200, 120, 255))
        d.ellipse([x, y - 150 * g, x + 70 * g, y - 100 * g], fill=(110, 200, 120, 255))
    T(d, "SOMETHING NEW", W / 2, 250, 70, GREEN, 255 * fi(L, 1.0), f="play")
    return cam(img, t, 18, 0.1, drift(L, dur("h9") + 1.4, 1.0, 1.06), cy=600)


def s_h10(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    k = fi(L, 0.3, 5.0)
    marks = [(1775, "AMERICAN\nREVOLUTION", WHITE), (1861, "CIVIL WAR", WHITE), (1929, "DEPRESSION &\nWORLD WAR II", WHITE)]
    shown = [m for i, m in enumerate(marks) if L > st("h10", i + 1) - 0.2]
    timeline(d, 160, 1760, 520, (1760, 1960), shown, k=k)
    T(d, "THREE CRISES, AS STRAUSS & HOWE COUNT THEM", W / 2, 200, 40, WHITE, 255 * fi(L, 0.4))
    for yr0, yr1 in ((1775, 1783), (1861, 1865), (1929, 1945)):  # the actual spans
        if any(m[0] == yr0 for m in shown):
            xa = lerp(160, 1760, (yr0 - 1760) / 200)
            xb = lerp(160, 1760, (yr1 - 1760) / 200)
            d.rectangle([xa, 506, max(xa + 6, xb), 534], fill=GREEN + (200,))
    return cam(img, t, 19, 0.1, drift(L, dur("h10"), 1.0, 1.03))


def stamp_text(d, txt, x, y, size, col, a, angle_jitter=0):
    f = font("oswald", size)
    w = d.textlength(txt, font=f)
    d.rectangle([x - w / 2 - 20, y - size * 0.75, x + w / 2 + 20, y + size * 0.75], outline=col + (int(a),), width=5)
    d.text((x, y), txt, font=f, fill=col + (int(a),), anchor="mm")


def s_h12(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    season_wheel(d, W / 2, 520, 300, a=110)
    k = fi(L, 0.3, 0.4)
    stamp_text(d, "A THEORY, NOT A LAW", W / 2, 260, 70, (230, 200, 120), 255 * k)
    s1 = st("h12", 1)
    T(d, "CRITICS: TOO LOOSE TO TEST", W / 2, 860, 46, WHITE, 255 * fi(L, s1 + 1.0))
    return cam(img, t, 20, 0.1, drift(L, dur("h12"), 1.0, 1.03))


def s_h13(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    k = fi(L, 0.2, 3.0)
    marks = [(1775, "", DIM), (1861, "", DIM), (1929, "", DIM), (2008, "?", GREEN)]
    timeline(d, 160, 1760, 520, (1760, 2050), marks, k=k)
    if L > st("h13", 1):
        big_q(d, lerp(160, 1760, (2008 - 1760) / 290), 330, 200, 255 * fi(L, st("h13", 1)))
    return cam(img, t, 21, 0.1, drift(L, dur("h13"), 1.0, 1.05))


# ---------------------------------------------------------------- 3. the winter of an era
def s_w1(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    book(d, 480, 520, "THE FOURTH\nTURNING\nIS HERE", "2023", 255 * fi(L, 0.3), col=(40, 60, 54), w=260, h=360)
    ys = [0.7, 0.72, 0.75, 0.74, 0.78, 0.8, 0.79, 0.62, 0.35, 0.3, 0.38, 0.45, 0.5]
    line_graph(d, 900, 300, 1700, 760, ys, k=fi(L, 1.0, 3.0), col=WHITE)
    x08 = lerp(900, 1700, 7.5 / 12)
    if L > 3.0:
        d.line([(x08, 280), (x08, 780)], fill=RED + (200,), width=3)
        T(d, "2008", x08, 250, 44, RED, 255 * fi(L, 3.0))
    T(d, "ILLUSTRATIVE", 1640, 800, 22, DIM, 200, f="oswald")
    return cam(img, t, 22, 0.1, drift(L, dur("w1"), 1.0, 1.03))


PRESSURES = ["ECONOMIC INSTABILITY", "HOUSING COSTS", "POLARIZATION", "FALLING TRUST", "A PANDEMIC", "ARTIFICIAL INTELLIGENCE"]


def s_w3(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    n = sum(1 for i in range(6) if L > st("w3", i) - 0.1)
    for i in range(n):  # weights stacking on a beam that bends
        y = 760 - i * 92
        k = fi(L, st("w3", i), 0.35)
        x = lerp(1200, W / 2, ease_out(k))
        d.rounded_rectangle([x - 300, y - 38, x + 300, y + 38], 10, fill=(44, 48, 52, 255),
                            outline=(GREEN if i == 5 else WHITE) + (200,), width=3)
        T(d, PRESSURES[i], x, y, 34, GREEN if i == 5 else WHITE)
    bend = 6 * n
    d.line([(400, 820), (W / 2, 820 + bend), (1520, 820)], fill=WHITE + (220,), width=8)
    return cam(img, t, 23, 0.1 + 0.05 * n, drift(L, dur("w3"), 1.0, 1.03))


def s_w4(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    d.line([(0, 820), (W, 820)], fill=DIM + (160,), width=3)
    px = 400 + L * 60
    person(d, px, 820, 1.4, (70, 74, 78))
    tx = 1100 + L * 110  # the target keeps moving away
    for r, c in ((90, WHITE), (60, INK), (30, GREEN)):
        d.ellipse([tx - r, 560 - r, tx + r, 560 + r], fill=c + (230,))
    T(d, "ADULTHOOD", tx, 420, 40, WHITE, 255 * fi(L, 0.4))
    return cam(img, t, 24, 0.1, drift(L, dur("w4"), 1.0, 1.03))


STEPS = ["SCHOOL", "JOB", "WORK HARD", "HOME", "FAMILY", "RETIRE"]


def stairs(d, L, pid, crumble=0.0, t=0.0):
    for i, lab in enumerate(STEPS):
        ti = st(pid, i + 1) if pid == "w5" else 0
        k = fi(L, ti, 0.4) if pid == "w5" else 1.0
        x, y = 300 + i * 230, 860 - i * 90
        drop = 0
        if crumble and i >= 3:
            drop = 200 * smoothstep(0.2 * (i - 3), 0.2 * (i - 3) + 0.4, crumble)
        a = 255 * k * (1 - (0.7 if drop > 0 else 0) * min(1, drop / 200))
        d.rectangle([x, y + drop, x + 220, y + 30 + drop], fill=WHITE + (int(a * 0.8),))
        T(d, lab, x + 110, y - 30 + drop, 30, GREEN if i == 5 else WHITE, a)


def s_w5(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    T(d, "THE PROMISE", W / 2, 160, 56, WHITE, 255 * fi(L, 0.1), f="play")
    stairs(d, L, "w5")
    return cam(img, t, 25, 0.1, drift(L, dur("w5"), 1.0, 1.03))


def s_w6(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    T(d, "THE PROMISE", W / 2, 160, 56, DIM, 200, f="play")
    stairs(d, L, "w6", crumble=fi(L, 0.6, 3.0), t=t)
    return cam(img, t, 26, 0.15, drift(L, dur("w6"), 1.0, 1.03))


def s_w7(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    s1 = st("w7", 1)
    if L < s1:
        network(d, t, n=70, seed=12, isolate=fi(L, 1.5, 2.5))
        T(d, "CONNECTED · ISOLATED", W / 2, 940 - 80, 40, WHITE, 255 * fi(L, 1.5))
    else:
        rng = np.random.default_rng(int(t * 8))
        for _ in range(240):  # information: a storm of particles
            x, y = rng.uniform(140, 900), rng.uniform(200, 820)
            d.rectangle([x, y, x + 6, y + 6], fill=WHITE + (120,))
        T(d, "INFORMATION", 520, 160, 46, WHITE, 255)
        k = 1 - 0.75 * fi(L, s1 + 0.5, 2.5)  # trust: a meter draining
        d.rounded_rectangle([1240, 220, 1400, 820], 20, outline=WHITE + (180,), width=3)
        d.rounded_rectangle([1250, 820 - 590 * k, 1390, 810], 14, fill=GREEN + (220,))
        T(d, "TRUST", 1320, 160, 46, GREEN, 255)
    return cam(img, t, 27, 0.1, drift(L, dur("w7"), 1.0, 1.03))


def s_w8(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    skyline(d, t, 900, seed=21, col=(34, 38, 42), lights=0.35, dark=0.0)
    k = fi(L, 0.4, 2.0)
    orb(d, W / 2, lerp(-100, 380, ease_out(k)), 60, t)
    for i in range(12):  # rays reaching into the city
        x = 200 + i * 140
        d.line([(W / 2, lerp(-100, 380, ease_out(k))), (x, 760)], fill=GREEN + (int(60 * fi(L, 2.0, 1.5)),), width=2)
    return cam(img, t, 28, 0.1, drift(L, dur("w8"), 1.0, 1.05))


def s_w9(t, L):
    img = base(-0.15)
    d = ImageDraw.Draw(img, "RGBA")
    s1 = st("w9", 1)
    T(d, "ECONOMIC?", 640, 400, 60, DIM, 255 * fi(L, 0.3) * (1 - fi(L, s1)), f="play")
    T(d, "POLITICAL?", 1280, 400, 60, DIM, 255 * fi(L, 0.8) * (1 - fi(L, s1)), f="play")
    T(d, "A CRISIS OF MEANING", W / 2, 520, 96, WHITE, 255 * fi(L, s1 + 0.3, 1.2), f="play")
    return cam(img, t, 29, 0.05, drift(L, dur("w9") + 2, 1.0, 1.08))


# ---------------------------------------------------------------- 4. the reset (speculative)
def s_r1(t, L):
    img = base(-0.1)
    d = ImageDraw.Draw(img, "RGBA")
    T(d, "IMAGINE THIS", W / 2, 400, 96, GREEN, 255 * fi(L, 0.2), f="play")
    T(d, "A POSSIBLE FUTURE · 2030–2035", W / 2, 520, 50, WHITE, 255 * fi(L, 0.8))
    T(d, "NOT A PREDICTION", W / 2, 610, 34, DIM, 255 * fi(L, st("r1", 1)), spacing=1)
    return cam(img, t, 30, 0.05, 1.0 + 0.01 * L)


def s_r2(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    cx, cy, r = W / 2, 560, 280
    d.arc([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=DIM + (200,), width=14)
    k = fi(L, 0.3, 6.0)
    ang = np.deg2rad(180 + 170 * k + 3 * np.sin(t * 9) * k)
    col = (int(lerp(94, 230, k)), int(lerp(232, 90, k)), int(lerp(150, 70, k)))
    d.arc([cx - r, cy - r, cx + r, cy + r], 180, 180 + 170 * k, fill=col + (255,), width=14)
    d.line([(cx, cy), (cx + (r - 30) * np.cos(ang), cy + (r - 30) * np.sin(ang))], fill=WHITE + (255,), width=6)
    T(d, "PRESSURE", W / 2, cy + 80, 44, WHITE)
    T(d, "NOT ONE CATASTROPHE · MANY CHANGES", W / 2, 860, 36, DIM, 255 * fi(L, st("r2", 1)))
    return cam(img, t, 31, 0.1 + 0.2 * k, drift(L, dur("r2"), 1.0, 1.03))


def s_r3(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    s1, s2 = st("r3", 1), st("r3", 2)
    if L < s2:
        factory(d, t, W / 2, 760, 1.2)
        if L > s1:  # output up, headcount down
            ys = [0.2, 0.25, 0.3, 0.38, 0.5, 0.62, 0.75, 0.86]
            line_graph(d, 220, 180, 760, 420, ys, k=fi(L, s1, 2.0), grid=False)
            T(d, "OUTPUT", 300, 160, 30, GREEN, 255)
            n = int(10 - 6 * fi(L, s1, 2.5))
            for i in range(n):
                person(d, 1220 + i * 50, 420, 0.5, WHITE)
            T(d, "PEOPLE", 1280, 200, 30, WHITE, 255)
    else:  # workers at a crossroads
        d.line([(W / 2, 960), (W / 2, 560)], fill=DIM + (200,), width=8)
        d.line([(W / 2, 560), (520, 260)], fill=DIM + (200,), width=8)
        d.line([(W / 2, 560), (1400, 260)], fill=DIM + (200,), width=8)
        d.line([(W / 2, 560), (W / 2, 220)], fill=DIM + (200,), width=8)
        for i in range(5):
            person(d, W / 2 - 160 + i * 80, 900, 0.8, (90, 94, 98))
        T(d, "WHAT NOW?", W / 2, 160, 50, WHITE, 255 * fi(L, s2 + 0.5), f="play")
    return cam(img, t, 32, 0.1, drift(L, dur("r3"), 1.0, 1.04))


def s_r4(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    s1 = st("r4", 1)
    if L < s1:
        for i, lab in enumerate(["TAXATION", "EMPLOYMENT", "EDUCATION", "WEALTH"]):
            x = 360 + i * 400
            a = 255 * fi(L, 0.3 + i * 0.4)
            d.ellipse([x - 110, 440, x + 110, 660], outline=WHITE + (int(a),), width=4)
            ang = np.deg2rad(-90 + 140 * np.sin(t * 0.8 + i))
            d.line([(x, 550), (x + 90 * np.cos(ang), 550 + 90 * np.sin(ang))], fill=GREEN + (int(a),), width=6)
            T(d, lab, x, 720, 32, WHITE, a)
        T(d, "RETHINK", W / 2, 260, 64, WHITE, 255 * fi(L, 0.3), f="play")
    else:  # the link between labor and survival stretches
        k = fi(L, s1 + 0.4, 2.5)
        xa, xb = 560 - 120 * k, 1360 + 120 * k
        T(d, "LABOR", xa, 540, 64, WHITE, f="play")
        T(d, "SURVIVAL", xb, 540, 64, WHITE, f="play")
        gap = 80 * k
        d.line([(xa + 130, 540), (W / 2 - gap, 540)], fill=GREEN + (230,), width=6)
        d.line([(W / 2 + gap, 540), (xb - 170, 540)], fill=GREEN + (230,), width=6)
    return cam(img, t, 33, 0.1, drift(L, dur("r4"), 1.0, 1.03))


EXPERIMENTS = ["GUARANTEED INCOME", "COOPERATIVES", "SHORTER WEEKS", "PUBLIC TECH", "NEW OWNERSHIP"]


def s_r5(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(5):  # a neighborhood grid; blocks light up as experiments
        for j in range(3):
            x, y = 260 + i * 300, 300 + j * 190
            on = (j == 1) and L > 0.5 + i * (dur("r5") - 1.5) / 5
            d.rounded_rectangle([x, y, x + 240, y + 140], 14, fill=(GREEN_D if on else (34, 38, 42)) + (255,),
                                outline=(GREEN if on else (60, 64, 68)) + (255,), width=3)
            if on:
                T(d, EXPERIMENTS[i], x + 120, y + 70, 26, WHITE)
    T(d, "LOCAL EXPERIMENTS", W / 2, 180, 44, WHITE, 255 * fi(L, 0.2), f="play")
    return cam(img, t, 34, 0.1, drift(L, dur("r5"), 1.0, 1.03))


def s_r6(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    k = fi(L, 0.6, 3.0)
    up = [0.5 + 0.4 * (i / 20) ** 1.5 for i in range(21)]
    down = [0.5 - 0.3 * (i / 20) ** 1.2 for i in range(21)]
    line_graph(d, 300, 220, 1620, 820, up, k=k, col=GREEN)
    line_graph(d, 300, 220, 1620, 820, down, k=k, col=(200, 120, 110), grid=False)
    T(d, "SOME BENEFIT", 1640, 300, 34, GREEN, 255 * fi(L, st("r6", 1)), anchor="rm")
    T(d, "OTHERS STRUGGLE", 1640, 760, 34, (220, 140, 130), 255 * fi(L, st("r6", 2)), anchor="rm")
    T(d, "UNCOMFORTABLE", W / 2, 140, 54, WHITE, 255 * fi(L, 0.2), f="play")
    return cam(img, t, 35, 0.1, drift(L, dur("r6"), 1.0, 1.03))


def s_r7(t, L):
    img = base(-0.1)
    d = ImageDraw.Draw(img, "RGBA")
    cx, cy, r = W / 2, 500, 230
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=WHITE + (200,), width=4)
    for k in range(12):
        a_ = np.deg2rad(k * 30)
        d.line([(cx + 0.88 * r * np.cos(a_), cy + 0.88 * r * np.sin(a_)), (cx + r * np.cos(a_), cy + r * np.sin(a_))], fill=WHITE + (200,), width=3)
    for ln, sp, w_ in ((0.55, 0.05, 10), (0.82, 0.6, 5)):
        a_ = t * sp
        d.line([(cx, cy), (cx + ln * r * np.sin(a_), cy - ln * r * np.cos(a_))], fill=GREEN + (255,), width=w_)
    T(d, "WHAT SHOULD HUMANS DO", W / 2, 840, 56, WHITE, 255 * fi(L, st("r7", 1) + 1.5), f="play")
    T(d, "WITH THEIR TIME?", W / 2, 920, 56, GREEN, 255 * fi(L, st("r7", 1) + 2.2), f="play")
    return cam(img, t, 36, 0.05, drift(L, dur("r7") + 1.6, 1.0, 1.06))


# ---------------------------------------------------------------- 5. millennials
def s_m1(t, L):
    img = base(0.03)
    d = ImageDraw.Draw(img, "RGBA")
    k = fi(L, 0.3, dur("m1"))
    d.line([(0, 860), (W, 860)], fill=DIM + (160,), width=3)
    for i in range(int(12 * k)):  # a frame going up, beam by beam
        x = 760 + (i % 4) * 140
        d.line([(x, 860), (x, 520)], fill=WHITE + (200,), width=8) if i < 4 else None
        if i >= 4:
            y = 860 - (i - 3) * 90
            d.line([(760, y), (1180, y)], fill=WHITE + (200,), width=6)
    person(d, 560, 860, 1.4, GREEN)
    T(d, "REBUILD", 560, 520, 50, GREEN, 255 * fi(L, 2.0), f="play")
    return cam(img, t, 37, 0.1, drift(L, dur("m1"), 1.0, 1.04))


def polaroid(d, x, y, cap, draw, a=255, rot=0.0):
    d.rectangle([x - 150, y - 160, x + 150, y + 170], fill=(220, 220, 214, int(a)))
    d.rectangle([x - 130, y - 140, x + 130, y + 100], fill=(36, 40, 44, int(a)))
    draw(x, y - 20, a)
    T(d, cap, x, y + 136, 26, INK, a)


def s_m2(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    def crash(x, y, a):
        line_graph(d, x - 110, y - 80, x + 110, y + 80, [0.8, 0.82, 0.78, 0.3, 0.25, 0.35], grid=False, col=RED, a=a)
    def phone(x, y, a):
        d.rounded_rectangle([x - 50, y - 90, x + 50, y + 90], 14, outline=WHITE + (int(a),), width=4)
    def split(x, y, a):
        d.rectangle([x - 110, y - 80, x - 6, y + 80], fill=(180, 80, 80, int(a)))
        d.rectangle([x + 6, y - 80, x + 110, y + 80], fill=(80, 110, 180, int(a)))
    def virus(x, y, a):
        d.ellipse([x - 50, y - 50, x + 50, y + 50], outline=GREEN + (int(a),), width=5)
        for k in range(10):
            g = np.deg2rad(k * 36)
            d.line([(x + 50 * np.cos(g), y + 50 * np.sin(g)), (x + 72 * np.cos(g), y + 72 * np.sin(g))], fill=GREEN + (int(a),), width=4)
    items = [("FINANCIAL CRISES", crash), ("TECH REVOLUTIONS", phone), ("DIVISION", split), ("A PANDEMIC", virus)]
    for i, (cap, fn) in enumerate(items):
        polaroid(d, 330 + i * 420, 540 + (i % 2) * 30, cap, fn, 255 * fi(L, 0.5 + i * (dur("m2") - 1.5) / 4))
    T(d, "WHAT THEY REMEMBER", W / 2, 160, 46, WHITE, 255 * fi(L, 0.2), f="play")
    return cam(img, t, 38, 0.1, drift(L, dur("m2"), 1.0, 1.03))


def s_m3(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    k = fi(L, st("m3", 1), 1.5)
    d.line([(W / 2, 160), (W / 2, 900)], fill=DIM + (160,), width=3)
    d.rounded_rectangle([420, 420, 780, 640], 16, fill=(60, 54, 48, 255))  # a cassette
    d.ellipse([480, 490, 560, 570], outline=WHITE + (200,), width=5)
    d.ellipse([640, 490, 720, 570], outline=WHITE + (200,), width=5)
    T(d, "ANALOG", 600, 760, 50, WHITE, 255, f="play")
    d.rounded_rectangle([1240, 330, 1440, 730], 30, outline=GREEN + (int(255 * k),), width=6)  # a phone
    d.rounded_rectangle([1260, 370, 1420, 690], 10, fill=GREEN_D + (int(200 * k),))
    T(d, "DIGITAL", 1340, 800, 50, GREEN, 255 * k, f="play")
    return cam(img, t, 39, 0.1, drift(L, dur("m3"), 1.0, 1.03))


def s_m4(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    s1 = st("m4", 1)
    labels = ["COMMUNITY", "STABILITY", "BURNOUT", "SKILLS", "DEBT", "FAMILY", "ISOLATION", "HEALTH"]
    keep = {0, 1, 3, 5, 7}
    d.rounded_rectangle([560, 640, 1360, 900], 20, outline=GREEN + (220,), width=4)
    T(d, "WORTH KEEPING", W / 2, 940 - 70, 40, GREEN, 255 * fi(L, s1))
    for i, lab in enumerate(labels):
        k = fi(L, s1 + 0.4 + i * 0.35, 0.8)
        x0, y0 = 260 + (i % 4) * 460, 240 + (i // 4) * 130
        if i in keep:
            x, y = lerp(x0, 720 + (sorted(keep).index(i) % 3) * 240, ease_in_out(k)), lerp(y0, 715 + (sorted(keep).index(i) // 3) * 80, ease_in_out(k))
            T(d, lab, x, y, 34, WHITE if k < 1 else GREEN)
        else:
            T(d, lab, x0, y0, 34, DIM, 255 * (1 - 0.8 * k))
    return cam(img, t, 40, 0.1, drift(L, dur("m4"), 1.0, 1.03))


def s_m5(t, L):
    img = base(0.02)
    d = ImageDraw.Draw(img, "RGBA")
    icons = ["COMMUNITY", "FINANCIAL LITERACY", "WELL-BEING"]
    for i, lab in enumerate(icons):
        a = 255 * fi(L, st("m5", i), 0.5)
        x = 400 + i * 560
        if i == 0:
            for k in range(6):
                g = np.deg2rad(k * 60)
                person(d, x + 90 * np.cos(g), 540 + 60 * np.sin(g) + 40, 0.45, WHITE, a)
        elif i == 1:
            for k in range(5):
                d.ellipse([x - 60, 560 - k * 24, x + 60, 600 - k * 24], fill=(220, 190, 100, int(a)), outline=INK + (int(a),))
        else:
            heartbeat(d, x - 160, x + 160, 560, t, a)
        T(d, lab, x, 760, 34, GREEN if i == 2 else WHITE, a)
    return cam(img, t, 41, 0.1, drift(L, dur("m5"), 1.0, 1.03))


ROLES = ["PARENTS", "TEACHERS", "ENTREPRENEURS", "ENGINEERS", "ORGANIZERS", "LEADERS"]


def s_m6(t, L):
    img = base(0.04)
    d = ImageDraw.Draw(img, "RGBA")
    for i, lab in enumerate(ROLES):
        a = 255 * fi(L, 0.3 + i * 0.6)
        x = 220 + i * 296
        person(d, x, 760, 1.0, GREEN if i % 2 == 0 else WHITE, a, child=False)
        if i == 0:
            person(d, x + 60, 760, 1.0, WHITE, a, child=True)
        T(d, lab, x, 820, 28, WHITE, a)
    T(d, "SUCCESS, REDEFINED", W / 2, 240, 60, WHITE, 255 * fi(L, st("m6", 1)), f="play")
    return cam(img, t, 42, 0.1, drift(L, dur("m6"), 1.0, 1.03))


# ---------------------------------------------------------------- 6. gen z
def s_g1(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    rng = np.random.default_rng(31)
    for i in range(30):
        x, y = rng.uniform(100, 1820), rng.uniform(640, 900)
        person(d, x, y, 0.7, (52, 56, 60))
        glow_dot(d, x + 12, y - 110 * 0.7, 6, GREEN, 200)  # phone glow
    T(d, "GENERATION Z", W / 2, 300, 96, GREEN, 255 * fi(L, st("g1", 1)), f="play")
    return cam(img, t, 43, 0.1, drift(L, dur("g1"), 1.0, 1.04))


def s_g2(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([760, 120, 1160, 920], 40, outline=WHITE + (200,), width=5)
    off = (L * 220) % 200  # an endless feed
    for i in range(-1, 6):
        y = 160 + i * 200 - off
        if 130 < y < 880:
            d.rounded_rectangle([790, y, 1130, y + 170], 14, fill=(44, 48, 52, 255))
            d.ellipse([810, y + 20, 850, y + 60], fill=GREEN + (200,))
            d.rectangle([870, y + 30, 1100, y + 46], fill=DIM + (200,))
            d.rectangle([810, y + 80, 1110, y + 150], fill=(60, 64, 68, 255))
    T(d, "POSSIBILITY", 400, 400, 54, GREEN, 255 * fi(L, 1.0), f="play")
    T(d, "PRESSURE", 1520, 600, 54, (220, 140, 130), 255 * fi(L, 2.5), f="play")
    return cam(img, t, 44, 0.1, drift(L, dur("g2"), 1.0, 1.03))


def tiles(d, t, L, unique=0.0, n_cols=16, n_rows=8):
    for i in range(n_cols):
        for j in range(n_rows):
            x, y = 140 + i * 104, 180 + j * 90
            d.rounded_rectangle([x, y, x + 90, y + 76], 8, fill=(46, 50, 54, 255))
            d.rectangle([x + 10, y + 12, x + 80, y + 18], fill=DIM + (120,))
    if unique:
        x, y = 140 + 9 * 104, 180 + 4 * 90
        d.rounded_rectangle([x - 6, y - 6, x + 96, y + 82], 10, fill=WARM + (int(255 * unique),))


def s_g3(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    k = fi(L, 0.3, dur("g3") - 1)
    n = int(16 * 8 * k)
    for idx in range(n):
        i, j = idx % 16, idx // 16
        x, y = 140 + i * 104, 180 + j * 90
        d.rounded_rectangle([x, y, x + 90, y + 76], 8, fill=(46, 50, 54, 255))
        d.rectangle([x + 10, y + 12, x + 80, y + 18], fill=DIM + (120,))
    T(d, "ENDLESS CONTENT", W / 2, 960 - 60, 34, DIM, 255 * fi(L, 0.6))
    return cam(img, t, 45, 0.1, drift(L, dur("g3"), 1.0, 1.03))


def s_g4(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    tiles(d, t, L, unique=fi(L, 0.2, 0.8))
    d.rectangle([0, 0, W, H], fill=INK + (int(150 * fi(L, 0.6)),))
    words = ["AUTHENTICITY", "HUMAN EXPERIENCE", "ORIGINAL PERSPECTIVE", "PHYSICAL CONNECTION"]
    for i, w_ in enumerate(words):
        T(d, w_, W / 2, 300 + i * 120, 60, WARM if i == 0 else WHITE, 255 * fi(L, st("g4", i)), f="play")
    return cam(img, t, 46, 0.05, drift(L, dur("g4") + 1.2, 1.0, 1.05))


def s_g5(t, L):
    img = base(0.02)
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([560, 200, 1360, 760], fill=(232, 228, 216, 255))  # a canvas, being painted
    k = fi(L, 0.3, dur("g5"))
    pts = [(600 + i * 12, 480 + 160 * np.sin(i * 0.11) * np.cos(i * 0.03)) for i in range(int(62 * k))]
    if len(pts) > 1:
        d.line(pts, fill=(40, 80, 140, 255), width=18, joint="curve")
    pts2 = [(620 + i * 11, 380 + 90 * np.cos(i * 0.09)) for i in range(int(64 * k))]
    if len(pts2) > 1:
        d.line(pts2, fill=(220, 140, 60, 255), width=12, joint="curve")
    d.line([(1400, 840), (1400 - 160 * (1 - k) + 0, 540)], fill=(120, 90, 60, 255), width=10)  # easel leg / brush
    return cam(img, t, 47, 0.1, drift(L, dur("g5"), 1.0, 1.04))


def s_g6(t, L):
    img = base(0.03)
    d = ImageDraw.Draw(img, "RGBA")
    s1 = st("g6", 1)
    if L < s1:  # an instrument, not the center: a tool in a hand-drawn studio
        orb(d, 1460, 300, 30, t)
        person(d, 700, 820, 1.4, WHITE)
        d.rectangle([520, 700, 1000, 740], fill=(90, 70, 50, 255))   # desk
        d.rectangle([840, 560, 980, 700], fill=(40, 44, 48, 255), outline=GREEN + (200,), width=3)
        T(d, "AN INSTRUMENT", 1460, 420, 40, GREEN, 255 * fi(L, 1.0), f="play")
    else:  # music, film, architecture: three panels
        for i, lab in enumerate(["MUSIC", "FILM", "DESIGN"]):
            a = 255 * fi(L, s1 + i * 0.8)
            x = 380 + i * 580
            d.rounded_rectangle([x - 240, 260, x + 240, 760], 20, fill=(34, 38, 42, int(a)), outline=WHITE + (int(a * 0.6),), width=3)
            if i == 0:
                pts = [(x - 200 + k * 8, 510 + 120 * np.sin(k * 0.3 + t * 4) * np.exp(-((k - 25) / 20) ** 2)) for k in range(50)]
                d.line(pts, fill=GREEN + (int(a),), width=4)
            elif i == 1:
                for k in range(4):
                    d.rectangle([x - 200, 300 + k * 110, x + 200, 380 + k * 110], outline=WHITE + (int(a),), width=3)
            else:
                for k in range(6):
                    d.line([(x - 200 + k * 80, 720), (x, 320)], fill=WARM + (int(a * 0.8),), width=2)
            T(d, lab, x, 820, 40, WHITE, a)
    return cam(img, t, 48, 0.1, drift(L, dur("g6"), 1.0, 1.03))


def s_g7(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    for k in range(5, 0, -1):  # a human outline glowing against a grid
        g = (k / 5)
        person(d, W / 2, 900, 3.2 + 0.05 * k, GREEN, int(30 * g))
    person(d, W / 2, 900, 3.2, (20, 22, 24))
    for x in range(0, W, 80):
        d.line([(x, 0), (x, H)], fill=DIM + (25,), width=1)
    T(d, "HUMAN", 400, 420, 90, WHITE, 255 * fi(L, 1.0), f="play")
    T(d, "ARTIFICIAL", 1520, 420, 70, DIM, 255 * fi(L, 1.6), f="play")
    return cam(img, t, 49, 0.05, drift(L, dur("g7") + 1.2, 1.0, 1.05))


# ---------------------------------------------------------------- 7. generation alpha (warmer)
def s_a1(t, L):
    img = base(0.05, warm=0.25)
    d = ImageDraw.Draw(img, "RGBA")
    hills(d, 820, (40, 46, 40), amp=24, seed=3)
    person(d, 860, 840, 2.0, (20, 22, 24), child=True)
    orb(d, 1060, 560, 28, t, col=GREEN)
    T(d, "GENERATION ALPHA", W / 2, 240, 90, WARM, 255 * fi(L, 0.3), f="play")
    return cam(img, t, 50, 0.1, drift(L, dur("a1"), 1.0, 1.05))


def s_a2(t, L):
    img = base(0.05, warm=0.25)
    d = ImageDraw.Draw(img, "RGBA")
    x = 620  # a light bulb, then an orb: both ordinary
    d.ellipse([x - 90, 360, x + 90, 540], outline=WARM + (230,), width=6)
    d.rectangle([x - 40, 540, x + 40, 600], fill=(150, 150, 150, 255))
    T(d, "ELECTRICITY", x, 680, 40, WHITE, 255 * fi(L, 0.3))
    orb(d, 1300, 450, 50, t)
    T(d, "AI", 1300, 680, 40, GREEN, 255 * fi(L, 1.5))
    T(d, "ORDINARY", W / 2, 860, 60, WHITE, 255 * fi(L, 2.6), f="play")
    return cam(img, t, 51, 0.1, drift(L, dur("a2"), 1.0, 1.04))


def s_a3(t, L):
    img = base(0.05, warm=0.3)
    d = ImageDraw.Draw(img, "RGBA")
    s1 = st("a3", 1)
    if L < s1:  # walking through an ancient colonnade, drawn in light
        for i in range(8):
            z = (i * 0.15 + L * 0.06) % 1.2
            sc = 0.4 + z
            for side in (-1, 1):
                x = W / 2 + side * 260 * sc
                d.rectangle([x - 18 * sc, 820 - 420 * sc, x + 18 * sc, 820], outline=GREEN + (int(80 + 120 * z / 1.2),), width=2)
        d.polygon([(W / 2 - 360, 400), (W / 2, 260), (W / 2 + 360, 400)], outline=GREEN + (180,))
        person(d, W / 2, 900, 1.4, (20, 22, 24), child=True)
    else:  # personalized paths branching from one start
        for k in range(7):
            pts = [(300 + i * 60, 540 + (k - 3) * 60 * (i / 22) ** 1.3 + 10 * np.sin(i * 0.4 + k)) for i in range(23)]
            n = int(23 * fi(L, s1 + k * 0.15, 2.0))
            if n > 1:
                d.line(pts[:n], fill=(GREEN if k == 3 else WARM) + (220,), width=4)
        glow_dot(d, 300, 540, 14, WARM)
        T(d, "ONE CHILD · MANY PATHS", W / 2, 200, 46, WHITE, 255 * fi(L, s1 + 0.6), f="play")
    return cam(img, t, 52, 0.1, drift(L, dur("a3"), 1.0, 1.04))


def s_a4(t, L):
    img = base(0.06, warm=0.35)
    d = ImageDraw.Draw(img, "RGBA")
    s1 = st("a4", 1)
    if L < s1:  # a scan line passing over a figure; something found early
        person(d, W / 2, 900, 4.2, (50, 56, 60))
        y = 200 + ((L * 0.35) % 1) * 700
        d.rectangle([600, y, 1320, y + 4], fill=GREEN + (220,))
        if L > 1.5:
            glow_dot(d, W / 2 + 40, 560, 10, WARM)
            T(d, "EARLY", W / 2 + 200, 560, 40, WARM, 255 * fi(L, 1.5), anchor="lm")
    else:  # a green, walkable city
        skyline(d, t, 760, seed=40, col=(60, 70, 66), lights=0.2, h=0.8)
        for i in range(14):
            tree(d, 80 + i * 136, 860, 1.0)
        d.rectangle([0, 860, W, 900], fill=(80, 84, 80, 255))
        for i in range(6):
            person(d, 200 + i * 300 + (L * 30) % 100, 900, 0.6, WHITE)
        sun(d, 1600, 220, 60)
    return cam(img, t, 53, 0.1, drift(L, dur("a4"), 1.0, 1.04))


def s_a6(t, L):
    img = base(0.06, warm=0.3)
    d = ImageDraw.Draw(img, "RGBA")
    rows = [("MILLENNIALS", "RESILIENCE", WHITE), ("GENERATION Z", "IMAGINATION", WARM), ("GENERATION ALPHA", "WHAT TO BUILD NEXT", GREEN)]
    for i, (g, v, c) in enumerate(rows):
        a = 255 * fi(L, st("a6", i))
        y = 340 + i * 180
        T(d, g, 620, y, 50, WHITE, a, anchor="rm", f="play")
        d.line([(680, y), (900, y)], fill=c + (int(a),), width=4)
        T(d, v, 940, y, 54, c, a, anchor="lm", f="play")
    return cam(img, t, 54, 0.1, drift(L, dur("a6"), 1.0, 1.03))


def s_a7(t, L):
    img = base(0.06, warm=0.35)
    d = ImageDraw.Draw(img, "RGBA")
    k = fi(L, 0.3, dur("a7") - 1)
    for i in range(30):  # a blueprint city drawing itself
        if i / 30 < k:
            x = 160 + i * 54
            h = 120 + (i * 37 % 7) * 50
            d.rectangle([x, 820 - h, x + 44, 820], outline=WARM + (200,), width=2)
    for x in range(160, 1780, 54):
        d.line([(x, 840), (x, 860)], fill=DIM + (120,), width=1)
    T(d, "ARCHITECTS OF RENEWAL", W / 2, 200, 70, WARM, 255 * fi(L, 0.4), f="play")
    T(d, "EVERY GENERATION INHERITS THE LAST ONE'S DECISIONS", W / 2, 900, 32, WHITE, 255 * fi(L, st("a7", 1) + 1.0))
    return cam(img, t, 55, 0.1, drift(L, dur("a7"), 1.0, 1.04))


# ---------------------------------------------------------------- 8. a day in 2045 (continuous street)
def street_2045(d, t, L, dawn=1.0, people=6, gardens=True, factory_far=False, a=255):
    """A believable 2045 street: ordinary houses with solar roofs, trees, a tram line, a learning center."""
    sun(d, 1550, lerp(760, 240, dawn), 70, a=a)
    if factory_far:
        d.rectangle([1200, 560, 1600, 700], fill=(60, 64, 66, int(a)))
        for i in range(3):
            d.rectangle([1240 + i * 120, 470, 1270 + i * 120, 560], fill=(60, 64, 66, int(a)))
    hills(d, 700, (56, 66, 58), a=a, amp=20, seed=5)
    for i in range(6):
        house(d, 160 + i * 320, 820, 1.0, a, solar=True, lit=dawn < 0.6, col=(90 + i * 6, 92, 94))
        tree(d, 320 + i * 320, 830, 1.1, a)
    if gardens:
        for i in range(10):
            d.rectangle([60 + i * 190, 840, 200 + i * 190, 858], fill=(70, 130, 70, int(a)))
    d.rectangle([0, 858, W, 960], fill=(64, 66, 66, int(a)))
    d.line([(0, 900), (W, 900)], fill=(120, 120, 110, int(a)), width=2)
    for i in range(people):
        x = (200 + i * 330 + L * 40 * (1 if i % 2 else -0.6)) % (W + 200) - 100
        person(d, x, 940, 0.55, (230, 226, 216) if i % 2 else (170, 190, 200), a, child=(i == 2))


def s_d1(t, L):
    img = base(0.05, warm=0.6 * fi(L, 0, 4))
    d = ImageDraw.Draw(img, "RGBA")
    street_2045(d, t, L, dawn=fi(L, 0.0, 6.0), people=1)
    T(d, "TUESDAY · 7:02 AM", 160, 270, 44, WHITE, 255 * fi(L, 0.6), anchor="lm")
    T(d, "2045", 160, 330, 36, GREEN, 255 * fi(L, 0.9), anchor="lm")
    return cam(img, t, 60, 0.05, drift(L, dur("d1") + 1.2, 1.0, 1.05), cy=640)


def s_d2(t, L):
    img = base(0.08, warm=0.5)
    d = ImageDraw.Draw(img, "RGBA")
    s1 = st("d2", 1)
    house(d, 700, 840, 2.6, solar=True, lit=False, col=(110, 112, 110))
    sun(d, 200, 200, 50)
    k = (L * 0.6) % 1  # energy flowing from the roof
    for i in range(5):
        u = (k + i / 5) % 1
        glow_dot(d, lerp(560, 700, u), lerp(420, 700, u), 6, GREEN)
    if L > s1:
        orb(d, 1380, 440, 40, t)
        for i, lab in enumerate(["CALENDAR", "HEALTH", "PAPERWORK"]):
            a = 255 * fi(L, s1 + 0.5 + i * 0.6)
            d.rounded_rectangle([1240, 560 + i * 90, 1520, 630 + i * 90], 12, fill=(30, 36, 34, int(a)), outline=GREEN + (int(a),), width=2)
            T(d, lab, 1380, 595 + i * 90, 28, WHITE, a)
    return cam(img, t, 61, 0.05, drift(L, dur("d2"), 1.0, 1.03))


def s_d3(t, L):
    img = base(0.08, warm=0.5)
    d = ImageDraw.Draw(img, "RGBA")
    street_2045(d, t, L, people=4)
    d.rectangle([1380, 600, 1800, 858], fill=(150, 140, 120, 255))  # the learning center
    d.rectangle([1420, 640, 1760, 760], fill=(255, 220, 160, 200))
    T(d, "LEARNING CENTER", 1590, 820, 30, INK)
    x = lerp(300, 1500, fi(L, 0.3, dur("d3")))
    person(d, x, 940, 0.9, WARM, child=True)
    return cam(img, t, 62, 0.05, drift(L, dur("d3"), 1.0, 1.04), cx=lerp(W / 2, W / 2 + 120, L / dur("d3")))


def s_d4(t, L):
    img = base(0.08, warm=0.45)
    d = ImageDraw.Draw(img, "RGBA")
    cx, cy, r = W / 2, 520, 300
    segs = [("WORK", 0.45, WHITE), ("CREATE", 0.2, WARM), ("LEARN", 0.17, GREEN), ("COMMUNITY", 0.18, (150, 190, 230))]
    a0 = -90
    for i, (lab, frac, col) in enumerate(segs):
        tt = 0.4 if i == 0 else st("d4", 2 + i)
        if L > tt - 0.2:
            k = fi(L, tt - 0.2, 0.8)
            d.pieslice([cx - r, cy - r, cx + r, cy + r], a0, a0 + 360 * frac * k, fill=col + (220,))
            mid = np.deg2rad(a0 + 180 * frac)
            T(d, lab, cx + (r + 110) * np.cos(mid), cy + (r + 60) * np.sin(mid), 36, col, 255 * k)
        a0 += 360 * frac
    d.ellipse([cx - 120, cy - 120, cx + 120, cy + 120], fill=INK + (255,))
    T(d, "A WEEK", cx, cy, 40, WHITE)
    return cam(img, t, 63, 0.05, drift(L, dur("d4"), 1.0, 1.03))


def s_d5(t, L):
    img = base(0.08, warm=0.5)
    d = ImageDraw.Draw(img, "RGBA")
    street_2045(d, t, L, people=6, factory_far=True)
    for i, lab in enumerate(["BAKERY", "REPAIR", "BOOKS"]):
        x = 260 + i * 360
        d.rectangle([x, 700, x + 220, 858], fill=(170, 120, 80, 255))
        d.rectangle([x, 680, x + 220, 710], fill=(200, 80, 60, 255))
        T(d, lab, x + 110, 696, 24, WHITE)
    T(d, "LOCAL + AUTOMATED", W / 2, 180, 44, WHITE, 255 * fi(L, 0.6), f="play")
    return cam(img, t, 64, 0.05, drift(L, dur("d5"), 1.0, 1.04), cx=lerp(W / 2 - 100, W / 2 + 100, L / dur("d5")))


def s_d6(t, L):
    img = base(0.05, warm=0.5)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([440, 260, 700, 760], 30, outline=DIM + (200,), width=5)  # a phone, dimming
    d.rounded_rectangle([460, 300, 680, 720], 12, fill=(60, 64, 68, int(200 * (1 - fi(L, 1.0, 2.0)))))
    d.rectangle([1160, 260, 1560, 760], fill=(255, 210, 150, 220))  # a warm window
    d.line([(1360, 260), (1360, 760)], fill=(90, 70, 50, 255), width=10)
    d.line([(1160, 510), (1560, 510)], fill=(90, 70, 50, 255), width=10)
    person(d, 1300, 760, 1.0, (60, 50, 40))
    person(d, 1440, 760, 0.9, (60, 50, 40))
    T(d, "CAN'T BE DOWNLOADED", W / 2, 900, 46, WARM, 255 * fi(L, st("d6", 1) + 1.0), f="play")
    return cam(img, t, 65, 0.05, drift(L, dur("d6"), 1.0, 1.03))


def s_d7(t, L):
    img = base(0.06, warm=0.6)
    d = ImageDraw.Draw(img, "RGBA")
    i = sum(1 for k in range(1, 4) if L > st("d7", k))
    if i == 0:  # a conversation with a friend
        person(d, 820, 820, 2.0, (70, 60, 50))
        person(d, 1100, 820, 2.0, (90, 70, 60))
        for k in range(3):
            d.arc([900 + k * 20, 400, 1020 + k * 20, 520], 200, 340, fill=WARM + (150,), width=3)
    elif i == 1:  # a meal with family
        d.rounded_rectangle([560, 640, 1360, 700], 20, fill=(120, 80, 50, 255))
        for k, x in enumerate((640, 820, 1100, 1280)):
            person(d, x, 760, 1.2, (70, 60, 50), child=k == 2)
        for x in (760, 960, 1160):
            d.ellipse([x - 40, 620, x + 40, 650], fill=(236, 232, 220, 255))
        d.ellipse([W / 2 - 300, 80, W / 2 + 300, 240], fill=WARM + (40,))  # a lamp's glow
    elif i == 2:  # hands making a bowl on a wheel
        d.ellipse([760, 600, 1160, 700], fill=(90, 80, 70, 255))
        w_ = 120 + 30 * np.sin(t * 2)
        d.polygon([(W / 2 - w_, 600), (W / 2 + w_, 600), (W / 2 + 90, 480), (W / 2 - 90, 480)], fill=(190, 130, 90, 255))
        d.ellipse([W / 2 - 220, 470, W / 2 - 120, 540], fill=(200, 160, 130, 255))
        d.ellipse([W / 2 + 120, 470, W / 2 + 220, 540], fill=(200, 160, 130, 255))
    else:  # a sunset, no phone raised
        hills(d, 760, (50, 40, 40), amp=30, seed=7)
        sun(d, 1200, lerp(640, 720, fi(L, st("d7", 3), 4)), 90, col=(255, 160, 90))
        person(d, 760, 780, 1.6, (20, 18, 18))
    return cam(img, t, 66, 0.05, drift(L, dur("d7") + 2.2, 1.0, 1.05))


def s_d8(t, L):
    img = base(0.04, warm=0.55)
    d = ImageDraw.Draw(img, "RGBA")
    street_2045(d, t, L, dawn=1 - fi(L, 0.0, dur("d8")) * 0.8, people=3)
    T(d, "WHAT IS TECHNOLOGY FOR?", W / 2, 180, 60, WHITE, 255 * fi(L, st("d8", 1) + 0.5), f="play")
    return cam(img, t, 67, 0.05, drift(L, dur("d8"), 1.0, 1.04))


# ---------------------------------------------------------------- 9. the future is not guaranteed (darker)
def s_k1(t, L):
    img = base(0.04, warm=0.5 * (1 - fi(L, 0.2, 2.5)))
    d = ImageDraw.Draw(img, "RGBA")
    k = fi(L, 0.2, 2.5)
    street_2045(d, t, L, dawn=1 - 0.8 * k, people=3, a=255 * (1 - 0.6 * k))
    d.rectangle([0, 0, W, H], fill=INK + (int(160 * k),))
    T(d, "NOT GUARANTEED", W / 2, 480, 90, WHITE, 255 * fi(L, 0.6), f="play")
    return cam(img, t, 70, 0.05, drift(L, dur("k1") + 1.2, 1.0, 1.04))


def s_k2(t, L):
    img = base(-0.05)
    d = ImageDraw.Draw(img, "RGBA")
    rng = np.random.default_rng(71)
    k = fi(L, 1.0, dur("k2") - 1)
    tx, ty = 1500, 520
    for i in range(140):  # many small dots drifting into one large one
        x0, y0 = rng.uniform(150, 1100), rng.uniform(180, 860)
        u = np.clip(k * 1.4 - rng.uniform(0, 0.4), 0, 1)
        d.ellipse([lerp(x0, tx, u) - 6, lerp(y0, ty, u) - 6, lerp(x0, tx, u) + 6, lerp(y0, ty, u) + 6], fill=WHITE + (200,))
    r = 30 + 120 * k
    d.ellipse([tx - r, ty - r, tx + r, ty + r], fill=(200, 120, 110, 220))
    T(d, "CONCENTRATED", tx, ty + r + 50, 40, (220, 140, 130), 255 * fi(L, 2.0))
    return cam(img, t, 71, 0.1, drift(L, dur("k2"), 1.0, 1.03))


def s_k3(t, L):
    img = base(-0.05)
    d = ImageDraw.Draw(img, "RGBA")
    d.line([(W / 2, 120), (W / 2, 900)], fill=DIM + (180,), width=3)
    for i in range(4):  # left: cameras watching a grid
        for j in range(3):
            x, y = 200 + i * 170, 260 + j * 190
            d.rectangle([x, y, x + 120, y + 80], outline=(200, 120, 110, 200), width=3)
            glow_dot(d, x + 60, y + 40, 8, RED, 200)
    T(d, "CONTROL", 520, 880 - 30, 44, (220, 140, 130), 255 * fi(L, 0.6), f="play")
    network(d, t, n=24, seed=73, x0=1080, x1=1780, y0=240, y1=780, a=255 * fi(L, st("k3", 1)))
    T(d, "CONNECTION", 1430, 880 - 30, 44, GREEN, 255 * fi(L, st("k3", 1)), f="play")
    return cam(img, t, 72, 0.05, drift(L, dur("k3"), 1.0, 1.02))


def s_k4(t, L):
    img = base(-0.05)
    d = ImageDraw.Draw(img, "RGBA")
    s1 = st("k4", 1)
    d.line([(W / 2, 960), (W / 2, 620)], fill=DIM + (200,), width=8)
    d.line([(W / 2, 620), (500, 300)], fill=DIM + (200,), width=8)
    d.line([(W / 2, 620), (1420, 300)], fill=DIM + (200,), width=8)
    if L > s1:
        k = fi(L, s1, 2.0)
        for i in range(4):  # renewal: columns rising on the right
            h = 200 * k
            d.rectangle([1340 + i * 50, 290 - h, 1370 + i * 50, 290], fill=GREEN + (200,))
        for i in range(4):  # failure: columns broken on the left
            h = 200 * (1 - 0.6 * k) * (1 if i % 2 else 0.5)
            d.rectangle([420 + i * 50, 290 - h, 450 + i * 50, 290], fill=(150, 140, 130, 200))
        T(d, "RENEWAL", 1420, 230 - 200, 40, GREEN, 255 * k)
        T(d, "DECLINE", 500, 230 - 200, 40, (200, 180, 170), 255 * k)
    T(d, "A CRISIS ISN'T A GUARANTEE", W / 2, 940 - 40, 42, WHITE, 255 * fi(L, 0.4), f="play")
    return cam(img, t, 73, 0.05, drift(L, dur("k4"), 1.0, 1.03))


def s_k5(t, L):
    img = base(-0.05)
    d = ImageDraw.Draw(img, "RGBA")
    season_wheel(d, W / 2, 500, 260, a=90 * (1 - fi(L, st("k5", 2))))
    stamp_text(d, "A THEORY, NOT A PROPHECY", W / 2, 240, 62, (230, 200, 120), 255 * fi(L, 0.3, 0.4))
    if L > st("k5", 2):
        for i in range(9):  # many people, many choices
            person(d, 360 + i * 150, 840, 0.9, GREEN if i % 3 == 0 else WHITE, 255 * fi(L, st("k5", 2) + i * 0.1))
        T(d, "CHOICES", W / 2, 520, 90, WHITE, 255 * fi(L, st("k5", 2) + 0.6), f="play")
    return cam(img, t, 74, 0.05, drift(L, dur("k5") + 1.6, 1.0, 1.04))


# ---------------------------------------------------------------- 10. the beginning of something new
def s_e1(t, L):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    marks = [(1760, "INDUSTRIAL\nREVOLUTION", WHITE), (1929, "GREAT\nDEPRESSION", WHITE), (2008, "EARLY 21ST\nCENTURY", GREEN)]
    timeline(d, 200, 1720, 520, (1740, 2040), marks, k=fi(L, 0.3, 4.0))
    T(d, "HOW WILL THEY REMEMBER US?", W / 2, 220, 52, WHITE, 255 * fi(L, 1.0), f="play")
    return cam(img, t, 80, 0.05, drift(L, dur("e1"), 1.0, 1.03))


def s_e2(t, L):
    k = fi(L, 0.3, dur("e2"))
    img = base(0.04 * k, warm=0.4 * k)
    d = ImageDraw.Draw(img, "RGBA")
    skyline(d, t, 860, seed=81, col=(36, 40, 44), lights=0.3, a=255 * (1 - k))
    for i in range(12):  # the new city: lower, greener, lit by day
        x = 100 + i * 150
        h = 140 + (i * 53 % 5) * 50
        d.rectangle([x, 860 - h, x + 110, 860], fill=(120, 130, 120, int(255 * k)))
        tree(d, x + 130, 870, 0.9, 255 * k)
    return cam(img, t, 81, 0.05, drift(L, dur("e2"), 1.0, 1.04))


def overlook(t, L, rise=0.0, child=True, warm=0.8):
    """The final image: a child on a green hill above a city at sunrise."""
    img = base(0.1, warm=warm)
    d = ImageDraw.Draw(img, "RGBA")
    sun(d, 1280, lerp(720, 460, rise), 80, col=(255, 200, 130))
    for i in range(16):
        x = 520 + i * 90
        h = 90 + (i * 37 % 6) * 40
        d.rectangle([x, 720 - h, x + 70, 720], fill=(110, 120, 116, 255))
        if i % 3 == 0:
            tree(d, x + 80, 726, 0.7)
    hills(d, 720, (70, 96, 70), amp=14, seed=2)
    d.polygon([(0, 800), (300, 760), (700, 790), (900, 900), (0, 900)], fill=(60, 110, 66, 255))
    d.rectangle([0, 880, W, H], fill=(60, 110, 66, 255))
    if child:
        person(d, 380, 790, 1.5, (22, 26, 22), child=True)
    return img, d


def s_e4(t, L):
    img, d = overlook(t, L, rise=fi(L, 0, dur("e4") + dur("e5") + 4) * 0.6)
    return cam(img, t, 82, 0.05, drift(L, dur("e4"), 1.0, 1.05), cx=lerp(W / 2, W / 2 - 80, L / 12))


def s_e5(t, L):
    L2 = L + dur("e4") + 1.2
    img, d = overlook(t, L2, rise=fi(L2, 0, dur("e4") + dur("e5") + 4) * 0.6)
    return cam(img, t, 82, 0.05, drift(L2, dur("e4") + dur("e5") + 1.2, 1.0, 1.08), cx=lerp(W / 2, W / 2 - 80, min(1, L2 / 12)))


def s_e6(t, L):
    d6 = dur("e6")
    if L < d6 + 0.6:
        L2 = L + dur("e4") + dur("e5") + 2.4
        img, d = overlook(t, L2, rise=0.6 + 0.1 * fi(L, 0, d6))
        d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(200 * fi(L, d6 - 0.6, 1.2))))
        return cam(img, t, 82, 0.05, 1.08, cx=W / 2 - 80)
    img = base(-0.6)  # fade to black, then the two lines
    d = ImageDraw.Draw(img, "RGBA")
    L3 = L - d6 - 0.6
    a1 = 255 * fi(L3, 0.6, 1.2) * (1 - fi(L3, 5.6, 0.6))
    T(d, "THE FUTURE ISN'T WRITTEN.", W / 2, 470, 70, WHITE, a1, f="play")
    T(d, "WE ARE WRITING IT.", W / 2, 580, 70, GREEN, 255 * fi(L3, 2.6, 1.2) * (1 - fi(L3, 5.6, 0.6)), f="play")
    return from_img(img.convert("RGB"))


def logo(t, L, question=0.0):
    img = base(-0.4)
    d = ImageDraw.Draw(img, "RGBA")
    k = ease_out_back(np.clip(L / 0.5, 0, 1), 2.0)
    T(d, "NO WAY.", W / 2, 360, int(130 * min(1.08, k)) + 1, WHITE, f="anton")
    d.rectangle([W / 2 - 160 * k, 432, W / 2 + 160 * k, 438], fill=RED + (255,))
    T(d, "I M A G I N E   T H I S", W / 2, 540, 70, GREEN, 255 * fi(L, 0.6), f="play")
    if question:
        T(d, "WHAT DO YOU THINK THE WORLD WILL LOOK LIKE IN 2045?", W / 2, 720, 40, WHITE, 255 * question, f="oswald")
        for x in (480, 1440):  # room for YouTube end-screen elements
            d.rounded_rectangle([x - 300, 790, x + 300, 940], 16, outline=DIM + (int(150 * question),), width=3)
    return img


def s_e7(t, L):
    img = logo(t, L, question=fi(L, 2.0, 1.0))
    return cam(img, t, 83, 0.03, 1.0 + 0.005 * L)


SCENE = {k[2:]: v for k, v in globals().items() if k.startswith("s_") and k not in ("s_chapter", "s_title")}
CONTINUE = {}


def scene_at(t):
    for i, (c0, c1, title) in enumerate(CHAPTERS):
        if c0 <= t < c1:
            return s_chapter(t, t - c0, title, i + 1), "chapter", ""
    if SEC["title"][0] <= t < SEC["title"][1]:
        return s_title(t, t - SEC["title"][0]), "title", ""
    if t < PARA[ORDER[0]]["start"]:
        return s_o1(t, 0.0), "open", "o1"
    i = max(0, bisect.bisect_right(STARTS, t) - 1)
    pid = ORDER[i]
    p = PARA[pid]
    return SCENE[pid](t, t - p["start"]), p["section"], pid


# ---------------------------------------------------------------- subtitles + srt (same scheme as the earlier long forms)
SUBS = []
for p in TL["paragraphs"]:
    for s0, s1, text in p["sentences"]:
        words = text.split()
        chunks, cur = [], []
        for w_ in words:
            if len(" ".join(cur + [w_])) > 50 and cur:
                chunks.append(cur)
                cur = []
            cur.append(w_)
        if cur:
            chunks.append(cur)
        tot = sum(len(" ".join(c)) for c in chunks)
        tt = s0
        for c in chunks:
            dd = (s1 - s0) * len(" ".join(c)) / tot
            SUBS.append([tt, tt + dd, " ".join(c)])
            tt += dd
for i in range(len(SUBS) - 1):
    SUBS[i][1] = min(SUBS[i + 1][0], SUBS[i][1] + 0.6)


def subtitle(t):
    for s0, s1, text in SUBS:
        if s0 <= t < s1:
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)
            f = font("oswaldm", 44)
            tw = d.textlength(text, font=f)
            d.rounded_rectangle([W / 2 - tw / 2 - 24, 968, W / 2 + tw / 2 + 24, 1036], 12, fill=(0, 0, 0, 160))
            d.text((W / 2, 1002), text, font=f, fill=(240, 242, 236), anchor="mm")
            return layer
    return None


def write_srt(path):
    def ts(x):
        h, m = int(x // 3600), int(x % 3600 // 60)
        s = x % 60
        return f"{h:02d}:{m:02d}:{int(s):02d},{int((s % 1) * 1000):03d}"
    with open(path, "w") as fh:
        for i, (s0, s1, text) in enumerate(SUBS, 1):
            fh.write(f"{i}\n{ts(s0)} --> {ts(s1)}\n{text}\n\n")


BOUNDS = [c[0] for c in CHAPTERS] + [SEC["title"][0], SEC["title"][1]] + [p["start"] for p in TL["paragraphs"]]


def finish(img, idx, t):
    """IMAGINE THIS grade: gentle contrast, vignette, fine grain, no sepia toning."""
    lum = img[..., 0] * 0.3 + img[..., 1] * 0.59 + img[..., 2] * 0.11
    out = np.clip((img - 0.5) * 1.06 + 0.5, 0, 1)
    rng = np.random.default_rng(idx * 7 + 3)
    out = out * (C.VIGNETTE * 0.85 + 0.15) * (1 + (rng.random() - 0.5) * 0.012)
    g = C.GRAIN[rng.integers(len(C.GRAIN))]
    out = out + g[..., None] * 0.03 * (0.4 + lum[..., None] * (1 - lum[..., None]) * 2.4)
    return np.clip(out, 0, 1)


def frame(idx):
    t = idx / FPS
    img, section, pid = scene_at(t)
    for b in BOUNDS:
        if b <= t < b + 0.6 and b > 0.5:
            old, _, _ = scene_at(b - 0.01)
            k = smoothstep(b, b + 0.6, t)
            img = old * (1 - k) + img * k
            break
    out = finish(img, idx, t)
    out = out * smoothstep(0.0, 2.5, t) * (1 - smoothstep(DURATION - 1.0, DURATION, t))
    pil = to_img(out).convert("RGBA")
    if section not in ("chapter", "title"):
        mode_tag(pil, t, section, pid)
    sub = subtitle(t)
    if sub is not None:
        pil = Image.alpha_composite(pil, sub)
    return np.asarray(pil.convert("RGB")).tobytes()


def _init():
    global BG
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    light = 1.0 - 0.45 * np.clip(np.hypot((xx - W / 2) / W, (yy - H * 0.3) / H) * 1.6, 0, 1)
    tex = 0.012 * C.tex(C.NOISE2, xx * 0.12, yy * 0.12)
    v = (0.075 + tex) * light
    BG = (v[..., None] * np.array([0.92, 1.0, 1.04], np.float32)).astype(np.float32)


def thumbnail(path):
    """A 1280x720 YouTube thumbnail: a child on a green hill facing a city at sunrise, big type on clean sky."""
    _init()
    img = base(0.25, warm=1.0)
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(0, 720, 6):  # dawn gradient
        k = y / 720
        d.rectangle([0, y, W, y + 6], fill=(int(lerp(30, 250, k ** 1.6)), int(lerp(34, 160, k ** 1.6)), int(lerp(44, 110, k ** 1.8)), 255))
    sun(d, 1300, 640, 130, col=(255, 214, 150))
    for i in range(18):
        x = 760 + i * 66
        h = 90 + (i * 37 % 6) * 45
        d.rectangle([x, 760 - h, x + 52, 760], fill=(70, 74, 80, 255))
    hills(d, 760, (52, 104, 62), amp=14, seed=2)
    d.polygon([(900, 1080), (1150, 820), (1500, 790), (1920, 860), (1920, 1080)], fill=(36, 80, 46, 255))
    person(d, 1560, 830, 3.4, (16, 20, 16), child=True)
    T(d, "2045", 90, 300, 330, WHITE, f="play", anchor="lm")
    d.rounded_rectangle([80, 500, 1010, 690], 16, fill=(12, 14, 16, 215))
    T(d, "AFTER THE", 110, 545, 74, WHITE, f="anton", anchor="lm")
    T(d, "FOURTH TURNING", 110, 635, 96, GREEN, f="anton", anchor="lm")
    chip_tag(d, "NO WAY. · IMAGINE THIS", 104, 90, GREEN, 255, 44)
    out = finish(from_img(img.convert("RGB")), 1, 0.0)
    to_img(out).resize((1280, 720), Image.LANCZOS).save(path)


if __name__ == "__main__":
    out = sys.argv[1]
    if "--srt" in sys.argv:
        write_srt(out)
        sys.exit()
    if "--thumb" in sys.argv:
        thumbnail(out)
        sys.exit()
    if "--frames" in sys.argv:
        _init()
        for fi_ in map(int, sys.argv[sys.argv.index("--frames") + 1:]):
            Image.frombytes("RGB", (W, H), frame(fi_)).save(f"{out}_{fi_:05d}.png")
        sys.exit()
    f0 = int(float(sys.argv[sys.argv.index("--from") + 1]) * FPS) if "--from" in sys.argv else 0
    f1 = int(float(sys.argv[sys.argv.index("--to") + 1]) * FPS) if "--to" in sys.argv else NFR
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                           "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    with Pool(int(os.environ.get("JOBS", 4)), initializer=_init) as pool:
        for fb in pool.imap(frame, range(f0, min(f1, NFR)), chunksize=4):
            ff.stdin.write(fb)
    ff.stdin.close()
    ff.wait()
