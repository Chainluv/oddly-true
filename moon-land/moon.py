"""NO WAY. — Black Markets for Normal Things #1: People Are Literally Selling Land on the Moon. 44s, vertical.
CLAUDE.md structure: hook on frame 0, a new visual every 2-4s, looping ending (the wide moon dissolves back into the
opening close-up), series tag, safe-zone captions, NO WAY. film grade. All imagery is coded: the advertisement,
deed, treaty page and 1960s launch are labeled ILLUSTRATION; no archival footage is imitated or invented, and no seller
is named or shown. Drawn on RGB canvases so translucency blends."""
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
from common import W, H, FPS, font, to_img, from_img, cam2d, shake, grade, lerp, smoothstep, ease_in_out, ease_out, ease_out_back  # noqa: E402
import render as mf   # noqa: E402  captions
import episode as zw  # noqa: E402  dark_bg, build_chunks
import bonus as ba    # noqa: E402  groups

DURATION = 44.0
NFR = int(DURATION * FPS)
SERIES = "BLACK MARKETS FOR NORMAL THINGS #1"
AMBER, RED, CREAM = mf.AMBER, (215, 60, 45), (236, 226, 205)
PAPER, INKC, MOON, SPACE = (232, 222, 196), (50, 40, 30), (196, 192, 184), (8, 9, 12)
VOICES = os.path.join(HERE, "voices")

NARR = {"n1": 0.1, "n2": 3.25, "n3": 5.95, "n4": 12.95, "n5": 17.8, "n6": 23.55, "n7": 25.95, "n8": 30.05, "n9": 34.65,
        "n10": 39.35, "n11": 42.4}
TEXT = {"n1": "PEOPLE ARE LITERALLY SELLING LAND ON THE MOON.",
        "n2": "AND NO, THIS ISN'T A VIDEO GAME.",
        "n3": "IN 1967, THE OUTER SPACE TREATY SAID NO NATION CAN CLAIM THE MOON, OR ANY OTHER CELESTIAL BODY.",
        "n4": "BUT THAT HASN'T STOPPED PRIVATE BUSINESSES FROM CLAIMING THEY CAN SELL PIECES OF IT.",
        "n5": "FOR A FEE, YOU GET A LUNAR PROPERTY DEED. COORDINATES, A CERTIFICATE, EVEN A MAP OF YOUR PLOT.",
        "n6": "THERE'S JUST ONE PROBLEM.",
        "n7": "THOSE CERTIFICATES DON'T GIVE YOU ANY LEGALLY RECOGNIZED OWNERSHIP.",
        "n8": "YOU'RE PAYING FOR LAND YOU CAN'T VISIT, CAN'T BUILD ON, AND DON'T LEGALLY OWN.",
        "n9": "AND YET, PEOPLE STILL BUY IT. ONE SELLER SAYS MILLIONS OF PEOPLE HAVE.",
        "n10": "TALK ABOUT OVERPRICED REAL ESTATE.",
        "n11": "NO WAY."}
zw.LINES = [(k, ba.groups(TEXT[k])) for k in NARR]
zw.NARR = NARR
zw.DUR = {k: sf.info(os.path.join(VOICES, f"{k}.wav")).duration for k in NARR}
zw.SPOKEN = {"1967,": "nineteen sixty seven"}
mf.CHUNKS = zw.build_chunks()
mf.KEYWORDS = {"LITERALLY", "LAND", "MOON.", "VIDEO", "GAME.", "1967,", "TREATY", "NO", "NATION", "PRIVATE",
               "SELL", "DEED.", "PROBLEM.", "LEGALLY", "OWNERSHIP.", "VISIT,", "BUILD", "OWN.", "MILLIONS",
               "OVERPRICED", "WAY."}


def word_t(pid, frac):
    return NARR[pid] + zw.DUR[pid] * frac


# ---------------------------------------------------------------- helpers
def base():
    return to_img(zw.DARK).convert("RGB")  # RGB canvas: ImageDraw(img, "RGBA") blends translucency


def cam(img, t, seed, amp=0.5, zoom=1.0, cx=W / 2, cy=H / 2):
    sx, sy, sr = shake(t, amp, 1.4, seed=seed)
    return from_img(cam2d(img.convert("RGB"), zoom, cx, cy, sr, sx, sy))


def T(d, txt, y, size, col=CREAM, a=255, x=W / 2, f="anton", stroke=0, anchor="mm"):
    if a <= 2:
        return
    d.text((x, y), txt, font=font(f, size), fill=col + (int(a),), anchor=anchor, stroke_width=stroke,
           stroke_fill=(8, 8, 10, int(a)))


def fade(t, t0, dur=0.3):
    return int(255 * smoothstep(t0, t0 + dur, t))


def pop(t, t0, dur=0.3):
    return ease_out_back(np.clip((t - t0) / dur, 0, 1), 2.2) if t > t0 else 0.0


def label(d, txt="ILLUSTRATION", x=W / 2, y=196, a=220):
    w = d.textlength(txt, font=font("oswald", 26)) / 2 + 20
    d.rounded_rectangle([x - w, y - 22, x + w, y + 22], 6, fill=(10, 10, 10, int(a * 0.7)), outline=CREAM + (int(a * 0.7),), width=2)
    T(d, txt, y, 26, CREAM, a, x=x, f="oswald")


CRATERS = [(-0.3, -0.25, 0.16), (0.25, -0.35, 0.10), (0.1, 0.2, 0.22), (-0.45, 0.25, 0.09), (0.45, 0.15, 0.07),
           (-0.1, -0.55, 0.06), (0.35, 0.5, 0.11), (-0.25, 0.6, 0.07), (0.6, -0.1, 0.05), (-0.6, -0.05, 0.08)]


def moon(d, cx, cy, r, a=255, light=0.75, grid=0.0, plots=0, t=0.0):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=MOON + (int(a),))
    for (u, v, s) in CRATERS:  # maria and craters
        x, y, rr = cx + u * r, cy + v * r, s * r
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(150, 146, 140, int(a)))
        d.arc([x - rr, y - rr, x + rr, y + rr], 200, 340, fill=(220, 216, 208, int(a)), width=max(2, int(r / 120)))
    if light < 0.98:  # terminator shadow on the right, clipped to the disc
        img = d._image
        m = Image.new("L", img.size, 0)
        md = ImageDraw.Draw(m)
        md.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
        sm = Image.new("L", img.size, 0)
        ImageDraw.Draw(sm).ellipse([cx - r + 2 * r * light, cy - r * 1.6, cx + r * 3.0, cy + r * 1.6], fill=int(210 * a / 255))
        from PIL import ImageChops
        img.paste((10, 10, 14), (0, 0), ImageChops.multiply(m, sm))
    if grid:  # property boundaries spreading across the surface
        for k in range(-6, 7):
            x = cx + k * r / 6
            hh = np.sqrt(max(0, r * r - (x - cx) ** 2))
            d.line([(x, cy - hh * grid), (x, cy + hh * grid)], fill=AMBER + (int(150 * grid),), width=2)
            y = cy + k * r / 6
            ww = np.sqrt(max(0, r * r - (y - cy) ** 2))
            d.line([(cx - ww * grid, y), (cx + ww * grid, y)], fill=AMBER + (int(150 * grid),), width=2)
    rng = np.random.default_rng(3)
    for i in range(plots):
        c, rr = rng.integers(-5, 5), rng.integers(-5, 5)
        x, y = cx + c * r / 6, cy + rr * r / 6
        if (x - cx) ** 2 + (y - cy) ** 2 < (r * 0.85) ** 2:
            d.rectangle([x, y, x + r / 6, y + r / 6], fill=AMBER + (90,), outline=AMBER + (220,), width=3)


def starfield(d, t, n=180, seed=2):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(0.8, 2.4)
        tw = 0.6 + 0.4 * np.sin(t * rng.uniform(0.5, 2) + rng.uniform(0, 6))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(230, 230, 240, int(200 * tw)))


def space_bg(t):
    img = Image.new("RGB", (W, H), SPACE)
    d = ImageDraw.Draw(img, "RGBA")
    starfield(d, t)
    return img, d


def stamp(d, txt, x, y, size, col, k, angle_txt=None):
    if k <= 0:
        return
    s = 1.6 - 0.6 * k
    f = font("anton", int(size * s))
    w = d.textlength(txt, font=f)
    a = int(235 * min(1, k * 1.5))
    d.rectangle([x - w / 2 - 24, y - size * s * 0.75, x + w / 2 + 24, y + size * s * 0.75], outline=col + (a,), width=int(10 * s))
    d.text((x, y), txt, font=f, fill=col + (a,), anchor="mm")


def deed(d, t, a=255):
    """A novelty lunar deed (an illustration; no real seller's design)."""
    d.rectangle([140, 380, 940, 1120], fill=PAPER + (int(a),), outline=(150, 120, 70, int(a)), width=10)
    d.rectangle([170, 410, 910, 1090], outline=(150, 120, 70, int(a)), width=3)
    T(d, "CERTIFICATE OF", 480, 40, INKC, a, f="oldb")
    T(d, "LUNAR PROPERTY", 540, 60, INKC, a, f="play")
    T(d, "PLOT: 1 ACRE", 640, 34, INKC, a, f="type")
    T(d, "COORDINATES: ##°N ##°E", 690, 34, INKC, a, f="type")
    for i in range(4):
        d.line([(240, 760 + i * 46), (840, 760 + i * 46)], fill=(120, 100, 70, int(a * 0.7)), width=3)
    d.ellipse([700, 900, 860, 1060], fill=(180, 50, 40, int(a)), outline=(120, 30, 20, int(a)), width=4)
    T(d, "SEAL", 980, 30, PAPER, a, x=780, f="oswald")
    moon(d, 300, 960, 70, a, light=1.0)


def cash(d, x, y, s=1.0, a=255, rot=0):
    d.rounded_rectangle([x - 90 * s, y - 42 * s, x + 90 * s, y + 42 * s], 8, fill=(150, 170, 120, int(a)), outline=(70, 90, 55, int(a)), width=3)
    d.ellipse([x - 26 * s, y - 26 * s, x + 26 * s, y + 26 * s], outline=(70, 90, 55, int(a)), width=3)


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img, d = space_bg(t)
    moon(d, W / 2 + 80, 1000, 620, light=0.72)
    if text:  # on screen from frame 0
        d.rectangle([0, 250, W, 600], fill=(8, 8, 10, 190))
        T(d, "PEOPLE ARE SELLING", 350, 86, CREAM, stroke=5)
        T(d, "LAND ON THE MOON", 490, 112, AMBER, stroke=6)
        if t > 1.4:  # a FOR SALE sign pops onto the surface
            k = pop(t, 1.4)
            d.rectangle([480, 820 - 220 * k, 494, 820], fill=(120, 90, 60, 255))
            d.rectangle([380, 820 - 330 * k, 700, 820 - 200 * k], fill=(236, 226, 205, 255), outline=RED + (255,), width=6)
            T(d, "FOR SALE", 820 - 265 * k, int(54 * min(1.1, k)) + 1, RED, x=540)
    return cam(img, t, 1, 0.3, 1.0 + 0.06 * min(t, 3.1) / 3.1, cy=900)


def s_ad(t):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([110, 300, 970, 1140], fill=(240, 232, 210, 255), outline=(30, 30, 30, 255), width=8)
    T(d, "LUNAR ESTATES", 400, 86, (30, 30, 40), f="play")
    T(d, "PRIME CRATER VIEWS", 500, 52, RED, f="anton")
    moon(d, W / 2, 760, 190, light=1.0)
    T(d, "NO NEIGHBORS · NO TRAFFIC", 1010, 40, (30, 30, 40), f="oswald")
    T(d, "AIR NOT INCLUDED", 1070, 30, (90, 90, 90), fade(t, 4.4), f="type")
    label(d, "ILLUSTRATION · NOT A REAL AD")
    k = pop(t, word_t("n2", 0.55), 0.25)
    if k:
        stamp(d, "NOT A VIDEO GAME", W / 2, 700, 70, RED, k)
    return cam(img, t, 2, 0.4 + (8 * np.exp(-(t - word_t("n2", 0.55)) * 7) if t > word_t("n2", 0.55) else 0))


def s_treaty(t):
    tr, ts = 8.6, word_t("n3", 0.55)
    if t < tr:  # 1960s space race: a launch, drawn in period style
        img = base()
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([0, 1080, W, H], fill=(60, 54, 46, 255))
        lift = ease_in_out(np.clip((t - 6.2) / 2.4, 0, 1)) * 200
        x, by = W / 2, 1080 - lift
        d.rectangle([x - 40, by - 360, x + 40, by - 60], fill=(226, 222, 210, 255))
        d.polygon([(x - 40, by - 360), (x, by - 440), (x + 40, by - 360)], fill=(226, 222, 210, 255))
        for k in (-1, 1):
            d.polygon([(x + 40 * k, by - 160), (x + 90 * k, by - 60), (x + 40 * k, by - 60)], fill=(180, 60, 50, 255))
        for i in range(10):  # exhaust plume
            r = 40 + i * 22
            d.ellipse([x - r, by - 40 + i * 40 - r * 0.4, x + r, by - 40 + i * 40 + r * 0.4], fill=(250, 210, 150, int(160 - i * 14)))
        d.rectangle([x - 260, 560, x - 230, 1080], fill=(90, 84, 76, 255))  # launch tower
        T(d, "THE SPACE RACE", 280, 90, CREAM, stroke=5)
        T(d, "1960s", 380, 60, AMBER, stroke=4)
        label(d)
        return cam(img, t, 3, 0.4 + 2.0 * smoothstep(6.0, 7.0, t))
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([140, 300, 940, 1120], fill=PAPER + (255,), outline=(120, 100, 70, 255), width=6)
    T(d, "OUTER SPACE TREATY", 390, 58, INKC, f="play")
    T(d, "1967", 460, 52, RED, f="anton")
    T(d, "ARTICLE II", 560, 40, INKC, f="oldb")
    for i, line in enumerate(["OUTER SPACE, INCLUDING THE MOON", "AND OTHER CELESTIAL BODIES, IS NOT",
                              "SUBJECT TO NATIONAL APPROPRIATION..."]):
        T(d, line, 640 + i * 50, 30, INKC, fade(t, tr + 0.3 + i * 0.3), f="type")
    for i in range(3):  # signature lines and pens moving
        y = 880 + i * 70
        d.line([(220, y), (500, y)], fill=INKC + (200,), width=2)
        k = np.clip((t - tr - 0.6 - i * 0.4) / 0.8, 0, 1)
        pts = [(230 + j * 9, y - 12 - 10 * np.sin(j * 0.9 + i)) for j in range(int(28 * k))]
        if len(pts) > 1:
            d.line(pts, fill=(30, 40, 90, 255), width=3)
    stamp(d, "NO NATIONAL CLAIMS", W / 2, 1000, 56, RED, pop(t, ts, 0.25))
    T(d, "TEXT: UN OUTER SPACE TREATY, ART. II", 1170, 26, CREAM, 220, f="oswald")
    return cam(img, t, 4, 0.3 + (6 * np.exp(-(t - ts) * 7) if t > ts else 0), 1.0 + 0.03 * (t - tr) / 4)


def s_sellers(t):
    img, d = space_bg(t)
    g = smoothstep(13.0, 14.8, t)
    plots = int(18 * smoothstep(14.5, 17.0, t))
    moon(d, W / 2, 760, 400, light=0.95, grid=g, plots=plots)
    T(d, "PRIVATE SELLERS", 240, 90, CREAM, fade(t, 13.0), stroke=5)
    T(d, "\"WE CAN SELL IT\"", 1240 - 160, 52, AMBER, fade(t, word_t("n4", 0.6)), stroke=4)
    return cam(img, t, 5, 0.3, 1.0 + 0.05 * (t - 12.8) / 4.8, cy=760)


def s_deed(t):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    tc = word_t("n5", 0.45)
    deed(d, t, 255 * fade(t, 17.9, 0.4) / 255)
    label(d, "ILLUSTRATION")
    if t < tc:  # cash slides in
        for i in range(4):
            k = ease_out(np.clip((t - 18.0 - i * 0.2) / 0.6, 0, 1))
            cash(d, lerp(-120, 300 + i * 40, k), 300 + i * 26, 1.0)
        T(d, "FOR A FEE", 250, 70, AMBER, 255, x=760, stroke=4)
    else:  # what you get: highlights on the deed
        for i, (y, lab) in enumerate(((690, "COORDINATES"), (540, "CERTIFICATE"), (960, "MAP"))):
            a = fade(t, tc + i * 0.6)
            d.rounded_rectangle([600, y - 34, 940, y + 34], 10, fill=(12, 10, 10, int(a * 0.85)), outline=AMBER + (a,), width=3)
            T(d, lab, y, 36, AMBER, a, x=770)
    return cam(img, t, 6, 0.3, 1.0 + 0.04 * (t - 17.6) / 5.6)


def s_problem(t):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    k = pop(t, 23.6, 0.25)
    T(d, "ONE", 560, int(240 * min(1.1, k)) + 1, CREAM, stroke=8)
    T(d, "PROBLEM", 780, int(150 * min(1.1, k)) + 1, RED, stroke=7)
    return cam(img, t, 7, 0.5, 1.0 + 0.04 * (t - 23.3) / 2.5)


def s_void(t):
    img = base()
    d = ImageDraw.Draw(img, "RGBA")
    deed(d, t)
    ts = word_t("n7", 0.55)
    stamp(d, "NO LEGAL OWNERSHIP", W / 2, 760, 70, RED, pop(t, ts, 0.25))
    T(d, "SOLD AS A \"NOVELTY\"", 1170, 46, AMBER, fade(t, ts + 0.8), stroke=3)
    return cam(img, t, 8, 0.3 + (10 * np.exp(-(t - ts) * 7) if t > ts else 0))


def s_house(t):
    img, d = space_bg(t)
    d.ellipse([700, 300, 900, 500], fill=(70, 120, 190, 255))  # Earth, far away
    d.ellipse([740, 330, 820, 400], fill=(90, 150, 90, 255))
    d.polygon([(0, 1000), (300, 960), (700, 990), (W, 950), (W, H), (0, H)], fill=(150, 146, 140, 255))
    for (x, y, r) in ((160, 1060, 40), (820, 1100, 60), (520, 1160, 30)):
        d.ellipse([x - r, y - r * 0.4, x + r, y + r * 0.4], fill=(120, 116, 110, 255))
    hx, hy = 440, 990  # an imaginary house, alone
    d.rectangle([hx - 120, hy - 150, hx + 120, hy], fill=(200, 180, 150, 255))
    d.polygon([(hx - 145, hy - 150), (hx, hy - 260), (hx + 145, hy - 150)], fill=(150, 70, 60, 255))
    d.rectangle([hx - 30, hy - 90, hx + 30, hy], fill=(90, 60, 40, 255))
    d.rectangle([hx + 50, hy - 120, hx + 100, hy - 70], fill=(255, 220, 150, 220))
    label(d, "IMAGINARY HOUSE")
    for i, (lab, frac) in enumerate((("CAN'T VISIT", 0.38), ("CAN'T BUILD", 0.58), ("DON'T OWN", 0.85))):
        ti = word_t("n8", frac) - 0.4
        a = fade(t, ti, 0.2)
        y = 260 + i * 110
        T(d, lab, y, 64, CREAM, a, x=600, stroke=4)
        if a:
            d.line([(200, y - 24), (260, y + 24)], fill=RED + (a,), width=10)
            d.line([(260, y - 24), (200, y + 24)], fill=RED + (a,), width=10)
    return cam(img, t, 9, 0.3, 1.0 + 0.05 * (t - 30.0) / 4.4, cy=800)


def s_buyers(t):
    img, d = space_bg(t)
    moon(d, W / 2, 420, 230, light=0.9, grid=0.6)
    n = int(140 * smoothstep(word_t("n9", 0.35), word_t("n9", 0.95), t))
    rng = np.random.default_rng(9)
    for i in range(max(12, n)):  # a growing crowd of buyers
        x, y = rng.uniform(80, 1000), rng.uniform(760, 1180)
        s = 0.25 + (y - 760) / 1600
        c = (220, 210, 190, 255)
        d.ellipse([x - 20 * s, y - 150 * s, x + 20 * s, y - 110 * s], fill=c)
        d.rectangle([x - 26 * s, y - 108 * s, x + 26 * s, y], fill=c)
    T(d, "STILL BUYING", 740, 80, AMBER, fade(t, 34.8), stroke=5)
    ts = word_t("n9", 0.55)
    if t > ts:
        T(d, "\"MILLIONS\"", 620, 96, CREAM, fade(t, ts, 0.2), stroke=5)
        T(d, "PER ONE SELLER'S OWN CLAIM", 690, 32, CREAM, fade(t, ts + 0.3), f="oswald")
    return cam(img, t, 10, 0.3, 1.0 + 0.04 * (t - 34.4) / 4.4)


def s_end(t):
    img, d = space_bg(t)
    k = ease_in_out(np.clip((t - 38.9) / 3.0, 0, 1))
    r = lerp(330, 260, k)
    moon(d, W / 2, 820, r, light=0.72)
    T(d, "OVERPRICED", 300, 110, CREAM, fade(t, 39.4) * (1 - smoothstep(42.1, 42.4, t)), stroke=6)
    T(d, "REAL ESTATE", 430, 100, AMBER, fade(t, 39.9) * (1 - smoothstep(42.1, 42.4, t)), stroke=6)
    if t > 42.4:  # NO WAY. appears dramatically
        k2 = ease_out_back((t - 42.4) / 0.3, 2.5)
        f = font("anton", int(190 * k2) + 1)
        w = d.textlength("NO WAY.", font=f)
        cy = 300
        d.rectangle([W / 2 - 360, cy - 10, W / 2 + 360, cy + 250], fill=(20, 16, 12, int(235 * min(1, k2))))
        d.text((W / 2 - w / 2, cy + 125 - 125 * k2), "NO WAY.", font=f, fill=(245, 236, 215, 255))
        d.rectangle([W / 2 - 240 * k2, cy + 225, W / 2 + 240 * k2, cy + 238], fill=RED + (255,))
    return cam(img, t, 11, 0.2, 1.0)


SCENES = [(0.0, 3.1, s_hook), (3.1, 5.8, s_ad), (5.8, 12.8, s_treaty), (12.8, 17.6, s_sellers), (17.6, 23.3, s_deed),
          (23.3, 25.8, s_problem), (25.8, 30.0, s_void), (30.0, 34.4, s_house), (34.4, 38.9, s_buyers),
          (38.9, DURATION + 0.01, s_end)]


def series_tag(pil):
    d = ImageDraw.Draw(pil, "RGBA")
    f = font("oswald", 32)
    w = d.textlength(SERIES, font=f)
    d.rounded_rectangle([W / 2 - w / 2 - 22, 92, W / 2 + w / 2 + 22, 146], 10, fill=(14, 12, 10, 255),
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
    if t > 43.5:  # dissolve back into frame 0 for the loop
        if FIRST is None:
            FIRST = s_hook(0.0)
        k = smoothstep(43.5, 43.97, t)
        img = img * (1 - k) + FIRST * k
    out = grade(img, idx, t, keep_color=0.55, grain=0.05, flicker=0.02, dust=True)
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
