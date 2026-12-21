"""NO WAY. — Michael Jackson Wanted to Buy Marvel (1990s). About 45.6s, vertical.
CLAUDE.md structure (series tags paused): hook on frame 0, a new visual every 2-3s, looping ending, safe-zone
captions, NO WAY. film grade (dark brown grain, cream type, mustard and burnt orange). No likenesses, logos or comic
art: a generic fedora-and-microphone silhouette, blank comic panels, a plain spiderweb and plain-type company names.
Hedged: the talks come from Stan Lee's interviews and Taj Jackson's recollection, and never became a deal.

    python3 marvel.py out.mp4          render
    python3 marvel.py prefix f1 f2 ... preview frames
    python3 marvel.py thumb out.png    vertical thumbnail
"""
import os
import sys

import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import kit as K  # noqa: E402
from kit import W, H, T, fade, cam, lerp, smoothstep, ease_out, AMBER, RED, CREAM, PAPER, INKC  # noqa: E402

NARR = {"n1": 0.1, "n2": 4.2, "n3": 8.0, "n4": 14.7, "n5": 19.15, "n6": 24.9, "n7": 30.4, "n8": 33.7, "n9": 38.3,
        "n10": 43.75}
DURATION = 45.6
TEXT = {"n1": "IMAGINE MICHAEL JACKSON OWNING MARVEL, INSTEAD OF DISNEY.",
        "n2": "BELIEVE IT OR NOT, SOMETHING LIKE THAT WAS ACTUALLY DISCUSSED.",
        "n3": "DURING THE 1990S, MARVEL WAS STRUGGLING FINANCIALLY, AND EVEN FILED FOR BANKRUPTCY IN 1996.",
        "n4": "MEANWHILE, MICHAEL JACKSON WAS INTERESTED IN MAKING A SPIDER-MAN MOVIE.",
        "n5": "ACCORDING TO MARVEL LEGEND STAN LEE, JACKSON APPROACHED HIM ABOUT GETTING THE RIGHTS TO THE CHARACTER.",
        "n6": "JACKSON'S NEPHEW LATER RECALLED THAT MICHAEL AND STAN LEE HAD DISCUSSED BUYING MARVEL ITSELF.",
        "n7": "THE IDEA NEVER BECAME A COMPLETED DEAL.",
        "n8": "IN 2009, DISNEY BOUGHT MARVEL FOR ABOUT $4 BILLION.",
        "n9": "BUT YEARS EARLIER, THE KING OF POP HAD APPARENTLY IMAGINED A VERY DIFFERENT FUTURE FOR MARVEL.",
        "n10": "NO WAY."}
SPOKEN = {"1990S,": "nineteen nineties", "1996.": "nineteen ninety-six", "2009,": "two thousand nine",
          "$4": "four billion dollars"}
KEYWORDS = {"MICHAEL", "JACKSON", "MARVEL,", "DISNEY.", "DISCUSSED.", "1990S,", "BANKRUPTCY", "1996.", "SPIDER-MAN",
            "MOVIE.", "STAN", "LEE,", "RIGHTS", "NEPHEW", "BUYING", "ITSELF.", "NEVER", "DEAL.", "2009,", "$4",
            "BILLION.", "KING", "POP", "DIFFERENT", "FUTURE", "WAY."}
K.setup(HERE, NARR, TEXT, SPOKEN, KEYWORDS)
wt = K.word_t
MUSTARD, ORANGE = (214, 168, 58), (196, 92, 40)
BG2 = (44, 32, 24)
SIL = (16, 12, 10)


# ---------------------------------------------------------------- drawing helpers
def fedora_mic(d, cx, cy, s=1.0, a=255, col=SIL):
    """A fedora floating over a vintage microphone on a stand: a generic showbiz silhouette, no likeness."""
    a = int(a)
    c = col + (a,)
    d.ellipse([cx - 230 * s, cy - 40 * s, cx + 230 * s, cy + 40 * s], fill=c)                        # brim
    d.polygon([(cx - 140 * s, cy - 10 * s), (cx - 120 * s, cy - 190 * s), (cx, cy - 160 * s), (cx + 120 * s, cy - 190 * s),
               (cx + 140 * s, cy - 10 * s)], fill=c)                                               # pinched crown
    d.rectangle([cx - 138 * s, cy - 50 * s, cx + 138 * s, cy - 14 * s], fill=MUSTARD + (a,))          # band
    my = cy + 150 * s
    d.rounded_rectangle([cx - 55 * s, my, cx + 55 * s, my + 170 * s], int(50 * s), fill=c)            # mic head
    for i in range(4):
        yy = my + 30 * s + i * 34 * s
        d.line([(cx - 45 * s, yy), (cx + 45 * s, yy)], fill=(70, 56, 44, a), width=max(2, int(5 * s)))
    d.rectangle([cx - 10 * s, my + 170 * s, cx + 10 * s, my + 520 * s], fill=c)                      # stand
    d.polygon([(cx - 130 * s, my + 560 * s), (cx + 130 * s, my + 560 * s), (cx + 20 * s, my + 510 * s), (cx - 20 * s, my + 510 * s)], fill=c)


def web(d, cx, cy, r, k=1.0, a=255, col=CREAM):
    """A plain spiderweb (generic, no character art), drawn outward with k."""
    a = int(a)
    spokes = 12
    for i in range(spokes):
        g = 2 * np.pi * i / spokes
        d.line([(cx, cy), (cx + r * k * np.cos(g), cy + r * k * np.sin(g))], fill=col + (a,), width=3)
    for ring in range(1, 7):
        rr = r * ring / 6
        if rr > r * k:
            break
        pts = [(cx + rr * np.cos(2 * np.pi * i / spokes), cy + rr * np.sin(2 * np.pi * i / spokes)) for i in range(spokes + 1)]
        d.line(pts, fill=col + (int(a * 0.8),), width=2)


def comic_page(d, x0, y0, w, h, a=255, seed=0, fill_k=1.0):
    """A blank comic page: panel grid, halftone dots, empty speech balloons. No real comic art."""
    a = int(a)
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=PAPER + (a,))
    rng = np.random.default_rng(seed)
    rows = 3
    for r in range(rows):
        ys, ye = y0 + 20 + r * (h - 20) / rows, y0 + (r + 1) * (h - 20) / rows
        cut = x0 + 20 + (w - 40) * rng.uniform(0.35, 0.65)
        for (xa, xb) in ((x0 + 20, cut - 8), (cut + 8, x0 + w - 20)):
            if rng.uniform() < fill_k:
                col = [ORANGE, MUSTARD, (120, 140, 150), (170, 90, 70)][int(rng.integers(4))]
                d.rectangle([xa, ys, xb, ye], fill=col + (int(a * 0.85),), outline=INKC + (a,), width=5)
                for yy in np.arange(ys + 12, ye, 22):                                              # halftone
                    for xx in np.arange(xa + 12, xb, 22):
                        d.ellipse([xx - 3, yy - 3, xx + 3, yy + 3], fill=(0, 0, 0, int(a * 0.12)))
                if rng.uniform() < 0.6:
                    bx, by = (xa + xb) / 2, ys + 40
                    d.ellipse([bx - 60, by - 26, bx + 60, by + 26], fill=(250, 246, 236, a), outline=INKC + (a,), width=3)
            else:
                d.rectangle([xa, ys, xb, ye], outline=INKC + (a,), width=5)


def paper_doc(d, x0, y0, w, h, a=255):
    a = int(a)
    d.rectangle([x0 + 10, y0 + 12, x0 + w + 10, y0 + h + 12], fill=(0, 0, 0, int(a * 0.4)))
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=PAPER + (a,))


def lines(d, x0, y0, w, n, a=255, gap=34):
    for i in range(n):
        ww = w - (i * 53 % 140)
        d.rectangle([x0, y0 + i * gap, x0 + ww, y0 + i * gap + 12], fill=(150, 136, 112, int(a)))


def figure(d, x, by, s=1.0, col=(70, 56, 44), a=255, hat=False, glasses=False):
    """Generic standing silhouette (no likeness)."""
    a = int(a)
    c = col + (a,)
    d.ellipse([x - 40 * s, by - 330 * s, x + 40 * s, by - 250 * s], fill=c)
    d.rounded_rectangle([x - 70 * s, by - 240 * s, x + 70 * s, by - 80 * s], int(30 * s), fill=c)
    d.rectangle([x - 50 * s, by - 90 * s, x - 10 * s, by], fill=c)
    d.rectangle([x + 10 * s, by - 90 * s, x + 50 * s, by], fill=c)
    if hat:
        d.ellipse([x - 70 * s, by - 312 * s, x + 70 * s, by - 290 * s], fill=SIL + (a,))
        d.rectangle([x - 44 * s, by - 360 * s, x + 44 * s, by - 300 * s], fill=SIL + (a,))
    if glasses:
        d.rectangle([x - 34 * s, by - 300 * s, x + 34 * s, by - 286 * s], fill=SIL + (a,))


def bubble(d, x, y, txt, size=44, a=255, tail=(0, 1)):
    a = int(a)
    w = d.textlength(txt, font=K.font("anton", size)) / 2 + 40
    d.rounded_rectangle([x - w, y - size, x + w, y + size], 30, fill=(250, 246, 236, a), outline=INKC + (a,), width=4)
    d.polygon([(x - 20, y + size - 2), (x + 20, y + size - 2), (x + 30 * tail[0], y + size + 50 * tail[1])], fill=(250, 246, 236, a))
    T(d, txt, y, size, INKC, a, x=x)


def hook_title(d, a=255):
    d.rectangle([0, 220, W, 520], fill=(14, 10, 8, int(220 * a / 255)))
    T(d, "MICHAEL JACKSON", 310, 96, CREAM, a, stroke=6)
    T(d, "WANTED MARVEL?", 430, 110, MUSTARD, a, stroke=6)


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=BG2 + (255,))
    for i in range(14):  # spotlight rays
        g = np.deg2rad(60 + i * 4.3)
        d.polygon([(W / 2, 200), (W / 2 + 1600 * np.cos(g), 200 + 1600 * np.sin(g)),
                   (W / 2 + 1600 * np.cos(g + 0.03), 200 + 1600 * np.sin(g + 0.03))], fill=MUSTARD + (22,))
    if t > 1.9:  # comic pages fan in behind
        for j in range(2):
            k = ease_out(smoothstep(1.9 + j * 0.4, 2.4 + j * 0.4, t))
            comic_page(d, lerp(-500, 40 + j * 610, k) if j == 0 else lerp(W + 100, 640, k), 640 + j * 40, 400, 560, 200, seed=j)
    fedora_mic(d, W / 2, 700, 1.0)
    if text:
        hook_title(d)
    K.label(d, "ILLUSTRATION · NO LIKENESS", y=170)
    return cam(img, t, 1, 0.25, 1.0 + 0.04 * min(t, 4.2) / 4.2, cy=700)


def s_discussed(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=BG2 + (255,))
    for j in range(3):  # pages flipping
        k = ease_out(smoothstep(4.25 + j * 0.6, 4.75 + j * 0.6, t))
        if k > 0:
            comic_page(d, lerp(W + 50, 140 + j * 40, k), 380 + j * 30, 760, 760, 255, seed=10 + j)
    if t > 6.3:
        bubble(d, W / 2, 330, "IT WAS ACTUALLY DISCUSSED", 52, 255 * fade(t, 6.3, 0.2))
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 2, 0.25)


def s_bank(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=BG2 + (255,))
    tb = wt("n3", 0.62)
    if t < tb:  # fortunes falling through the 90s
        x0, x1, y0, y1 = 120, 960, 420, 1080
        for i in range(5):
            d.line([(x0, y0 + i * 165), (x1, y0 + i * 165)], fill=(90, 74, 58, 255), width=2)
        pts = [(1990, 0.45), (1991, 0.6), (1992, 0.8), (1993, 0.95), (1994, 0.7), (1995, 0.45), (1996, 0.12)]
        k = smoothstep(8.1, tb - 0.2, t)
        xy = [(lerp(x0, x1, (yr - 1990) / 6), lerp(y1, y0, v)) for yr, v in pts]
        n = max(2, int(1 + k * (len(xy) - 1)))
        d.line(xy[:n], fill=ORANGE + (255,), width=10, joint="curve")
        for yr in (1990, 1993, 1996):
            T(d, str(yr), y1 + 50, 38, CREAM, x=lerp(x0, x1, (yr - 1990) / 6), f="oswald")
        T(d, "MARVEL'S FORTUNES", 300, 74, CREAM, stroke=4)
        T(d, "ILLUSTRATIVE TREND, NOT TO SCALE", 360, 28, MUSTARD, f="oswald")
        K.label(d, "ILLUSTRATION", y=170)
    else:  # the headline
        k = ease_out(smoothstep(tb, tb + 0.35, t))
        s = lerp(1.6, 1.0, k)
        x0, y0, w, h = W / 2 - 440 * s, 760 - 420 * s, 880 * s, 840 * s
        paper_doc(d, x0, y0, w, h, 255 * k)
        T(d, "THE DAILY LEDGER", y0 + 70 * s, int(46 * s), INKC, 255 * k)
        d.line([(x0 + 40 * s, y0 + 115 * s), (x0 + w - 40 * s, y0 + 115 * s)], fill=INKC + (int(255 * k),), width=4)
        T(d, "COMIC GIANT", y0 + 220 * s, int(100 * s), INKC, 255 * k)
        T(d, "FILES FOR", y0 + 330 * s, int(100 * s), INKC, 255 * k)
        T(d, "BANKRUPTCY", y0 + 450 * s, int(110 * s), (160, 60, 30), 255 * k)
        T(d, "DEC. 27, 1996 · CHAPTER 11", y0 + 560 * s, int(40 * s), INKC, 255 * k, f="oswald")
        lines(d, x0 + 60 * s, y0 + 620 * s, 760 * s, 5, 255 * k, 34 * s)
        K.label(d, "ILLUSTRATION · NOT A REAL PAPER", y=170)
    return cam(img, t, 3, 0.25)


def s_spidey(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=BG2 + (255,))
    web(d, W, 200, 900, smoothstep(14.75, 16.5, t), 120)
    web(d, 0, 1240, 700, smoothstep(15.2, 17.0, t), 90)
    fedora_mic(d, 300, 640, 0.55)
    k = ease_out(smoothstep(wt("n4", 0.5), wt("n4", 0.5) + 0.4, t))  # clapperboard
    if k > 0:
        cx, cy = lerp(1300, 720, k), 760
        d.rectangle([cx - 230, cy - 120, cx + 230, cy + 200], fill=SIL + (255,))
        d.polygon([(cx - 230, cy - 200), (cx + 230, cy - 260), (cx + 230, cy - 180), (cx - 230, cy - 120)], fill=CREAM + (255,))
        for i in range(5):
            x = cx - 200 + i * 95
            d.polygon([(x, cy - 196 - i * 13), (x + 45, cy - 208 - i * 13), (x + 20, cy - 130 - i * 13), (x - 25, cy - 118 - i * 13)], fill=SIL + (255,))
        T(d, "SCENE 1", cy - 40, 44, CREAM, x=cx, f="oswald")
        T(d, "A SPIDER-MAN", cy + 50, 56, MUSTARD, x=cx)
        T(d, "MOVIE?", cy + 130, 56, MUSTARD, x=cx)
    T(d, "HIS DREAM PROJECT", 300, 80, CREAM, fade(t, 14.8), stroke=5)
    K.label(d, "ILLUSTRATION · NO CHARACTER ART", y=170)
    return cam(img, t, 4, 0.25)


def s_stan(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=BG2 + (255,))
    tdoc = wt("n5", 0.62)
    if t < tdoc:  # two generic silhouettes meet
        k = ease_out(smoothstep(19.2, 19.9, t))
        figure(d, lerp(-200, 330, k), 1150, 1.4, (60, 46, 36), hat=True)
        figure(d, lerp(W + 200, 760, k), 1150, 1.4, (88, 70, 54), glasses=True)
        T(d, "MJ", 1190, 34, MUSTARD, 255 * k, x=330, f="oswald")
        T(d, "STAN LEE", 1190, 34, MUSTARD, 255 * k, x=760, f="oswald")
        if t > 20.6:
            bubble(d, 360, 420, "THE RIGHTS?", 60, 255 * fade(t, 20.6, 0.2), tail=(0, 1))
        if t > 22.0:
            bubble(d, 740, 560, "ASK THE COMPANY", 44, 255 * fade(t, 22.0, 0.2), tail=(0, 1))
        K.label(d, "PER STAN LEE'S INTERVIEWS · NO LIKENESS", y=170)
    else:  # the request on paper
        paper_doc(d, 170, 340, 740, 820)
        T(d, "RIGHTS INQUIRY", 430, 64, INKC)
        T(d, "CHARACTER: SPIDER-MAN", 520, 40, (150, 60, 30), f="oswald")
        lines(d, 230, 600, 620, 9)
        web(d, 910, 340, 220, 1.0, 140, col=INKC)
        K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 5, 0.25)


def s_nephew(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=BG2 + (255,))
    for j in range(3):  # a stack of business documents sliding in
        k = ease_out(smoothstep(24.95 + j * 0.35, 25.5 + j * 0.35, t))
        paper_doc(d, lerp(W + 100, 160 + j * 24, k), 330 + j * 24, 760, 840)
    x0, y0 = 208, 378
    T(d, "PROPOSAL", y0 + 90, 72, INKC, x=x0 + 380)
    T(d, "ACQUIRE: MARVEL (THE WHOLE COMPANY)", y0 + 170, 36, (150, 60, 30), fade(t, 26.0), x=x0 + 380, f="oswald")
    lines(d, x0 + 60, y0 + 240, 640, 7, 255 * fade(t, 26.3))
    T(d, "PARTIES:", y0 + 520, 34, INKC, fade(t, wt("n6", 0.6)), x=x0 + 130, f="oswald")
    T(d, "M. JACKSON  &  S. LEE", y0 + 580, 50, INKC, fade(t, wt("n6", 0.65)), x=x0 + 380)
    d.line([(x0 + 100, y0 + 700), (x0 + 660, y0 + 700)], fill=INKC + (255,), width=3)
    T(d, "SIGNATURE", y0 + 730, 26, INKC, x=x0 + 380, f="oswald")
    d.rectangle([60, 230, W - 60, 310], fill=(14, 10, 8, 220))
    T(d, "AS RECALLED BY HIS NEPHEW, TAJ JACKSON", 270, 34, MUSTARD, f="oswald")
    K.label(d, "ILLUSTRATION · NOT A REAL DOCUMENT", y=170)
    return cam(img, t, 6, 0.25)


def s_nodeal(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=BG2 + (255,))
    x0, y0 = 208, 378
    paper_doc(d, x0 - 48, y0 - 48, 760, 840)
    T(d, "PROPOSAL", y0 + 90, 72, INKC, x=x0 + 380)
    lines(d, x0 + 60, y0 + 240, 640, 7)
    d.line([(x0 + 100, y0 + 700), (x0 + 660, y0 + 700)], fill=INKC + (255,), width=3)
    K.stamp(d, "NO DEAL", W / 2, 760, 130, RED, smoothstep(wt("n7", 0.55), wt("n7", 0.55) + 0.25, t))
    T(d, "NEVER GOT PAST TALKS", 1140, 44, CREAM, fade(t, wt("n7", 0.7)), stroke=3)
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 7, 0.25)


def s_disney(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=BG2 + (255,))
    T(d, "2009", 330, 140, CREAM, stroke=6)
    T(d, "DISNEY BUYS MARVEL", 450, 62, ORANGE, fade(t, wt("n8", 0.3)), stroke=4)
    v = 4e9 * (1 - (1 - smoothstep(wt("n8", 0.45), wt("n8", 0.95), t)) ** 3)
    K.counter_box(d, f"${v:,.0f}", 700, 104, MUSTARD)
    T(d, "ABOUT $4 BILLION · REPORTS RANGE TO $4.2B", 860, 30, CREAM, fade(t, wt("n8", 0.9)), f="oswald")
    for i in range(8):  # stacks of cash
        k = smoothstep(wt("n8", 0.5) + i * 0.15, wt("n8", 0.5) + i * 0.15 + 0.2, t)
        x = 170 + i * 105
        for j in range(int(5 * k)):
            d.rectangle([x - 40, 1100 - j * 26, x + 40, 1120 - j * 26], fill=(120, 140, 96, 255), outline=(60, 70, 48, 255), width=2)
    K.label(d, "ILLUSTRATION", y=170)
    return cam(img, t, 8, 0.25)


def s_loop(t):
    t_back = 41.3
    if t < t_back:  # two futures branch from 1996
        img = K.base()
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([0, 200, W, 1240], fill=BG2 + (255,))
        k = smoothstep(38.35, 39.4, t)
        d.line([(140, 720), (lerp(140, 440, k), 720)], fill=CREAM + (255,), width=8)
        T(d, "1996", 790, 40, CREAM, x=160, f="oswald")
        k2 = smoothstep(39.3, 40.4, t)
        if k2 > 0:
            d.line([(440, 720), (lerp(440, 900, k2), lerp(720, 470, k2))], fill=MUSTARD + (255,), width=8)
            d.line([(440, 720), (lerp(440, 900, k2), lerp(720, 970, k2))], fill=(110, 96, 80, 255), width=8)
            T(d, "WHAT HE IMAGINED", 400, 44, MUSTARD, 255 * k2, x=760, f="oswald")
            T(d, "WHAT HAPPENED: 2009", 1040, 44, CREAM, 255 * k2, x=740, f="oswald")
        T(d, "A VERY DIFFERENT FUTURE", 300, 64, CREAM, fade(t, 38.4), stroke=4)
        K.label(d, "ILLUSTRATION", y=170)
        return cam(img, t, 9, 0.25)
    img = K.to_img(s_hook(t - t_back + 2.4, text=False)).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    if t < NARR["n10"]:
        hook_title(d, 255 * fade(t, t_back))
    K.wordmark(d, t, NARR["n10"])
    return K.from_img(img)


SCENES = [(0.0, 4.2, s_hook), (4.2, 8.0, s_discussed), (8.0, 14.7, s_bank), (14.7, 19.15, s_spidey),
          (19.15, 24.9, s_stan), (24.9, 30.4, s_nephew), (30.4, 33.7, s_nodeal), (33.7, 38.3, s_disney),
          (38.3, DURATION + 0.01, s_loop)]


def thumbnail(out):
    from common import grade, to_img
    K._init()
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 0, W, H], fill=BG2 + (255,))
    web(d, W, 700, 1100, 1.0, 90)
    comic_page(d, 60, 900, 420, 600, 230, seed=3)
    comic_page(d, 600, 940, 420, 600, 230, seed=4)
    fedora_mic(d, W / 2, 900, 1.2)
    d.rectangle([0, 200, W, 720], fill=(14, 10, 8, 230))
    T(d, "MJ WANTED", 330, 150, CREAM, stroke=8)
    T(d, "TO BUY MARVEL", 560, 150, MUSTARD, stroke=8)
    d.rectangle([150, 1660, W - 150, 1760], fill=(14, 10, 8, 220))
    T(d, "THE 1990s DEAL THAT NEVER HAPPENED", 1710, 44, CREAM, f="oswald")
    K.label(d, "ILLUSTRATION · NO LIKENESS", y=150)
    g = grade(K.from_img(img), 0, 0.0, keep_color=0.6, grain=0.05, flicker=0.0, dust=True)
    to_img(g).convert("RGB").save(out)


if __name__ == "__main__":
    if sys.argv[1] == "thumb":
        thumbnail(sys.argv[2])
    else:
        K.main(SCENES, DURATION, s_hook)
