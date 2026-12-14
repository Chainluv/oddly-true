"""NO WAY. — Michael Jordan Was Paid Millions Not to Play Basketball (1993–95). 40s, vertical.
CLAUDE.md structure (series tags paused): hook on frame 0, a new visual every 2-4s, looping ending, safe-zone
captions, NO WAY. film grade. No likeness and no team logos: generic silhouettes, team names in plain type.
The pay stub is an illustration. Built on shorts-kit."""
import os
import sys

import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import kit as K  # noqa: E402
from kit import W, H, T, fade, pop, cam, lerp, smoothstep, ease_out, AMBER, RED, CREAM, PAPER, INKC  # noqa: E402

DURATION = 40.0
NARR = {"n1": 0.1, "n2": 4.2, "n3": 9.35, "n4": 15.25, "n5": 20.55, "n6": 28.35, "n7": 32.7, "n8": 38.3}
TEXT = {"n1": "MICHAEL JORDAN WAS PAID MILLIONS NOT TO PLAY BASKETBALL.",
        "n2": "OCTOBER, 1993. THE BEST PLAYER IN THE WORLD RETIRES FROM THE BULLS.",
        "n3": "THEN HE SIGNS WITH THE CHICAGO WHITE SOX, AND SPENDS 1994 PLAYING IN THE MINOR LEAGUES.",
        "n4": "HERE'S THE TWIST. THE WHITE SOX AND THE BULLS HAD THE SAME OWNER. JERRY REINSDORF.",
        "n5": "AND BY REINSDORF'S OWN ACCOUNT, HE KEPT PAYING JORDAN HIS BASKETBALL CONTRACT THE WHOLE TIME. MORE THAN "
              "$3 MILLION A YEAR.",
        "n6": "HIS REASON? HE SAID JORDAN HAD BEEN UNDERPAID HIS ENTIRE CAREER.",
        "n7": "THEN IN MARCH 1995, JORDAN ANNOUNCED HIS RETURN IN TWO WORDS. I'M BACK.",
        "n8": "NO WAY."}
SPOKEN = {"1993.": "nineteen ninety three", "1994": "nineteen ninety four", "1995,": "nineteen ninety five",
          "$3": "three"}
KEYWORDS = {"PAID", "MILLIONS", "NOT", "PLAY", "RETIRES", "WHITE", "SOX,", "MINOR", "TWIST.", "SAME", "OWNER.",
            "KEPT", "PAYING", "$3", "MILLION", "UNDERPAID", "TWO", "WORDS.", "I'M", "BACK.", "WAY."}
K.setup(HERE, NARR, TEXT, SPOKEN, KEYWORDS)
wt = K.word_t
RED_J, WHITE_J = (180, 40, 40), (226, 226, 222)


def court(d, t, a=255):
    d.rectangle([0, 760, W, 1220], fill=(150, 104, 62, int(a)))
    for i in range(12):
        d.line([(0, 790 + i * 36), (W, 790 + i * 36)], fill=(130, 90, 54, int(a)), width=2)
    d.arc([240, 860, 840, 1300], 180, 360, fill=CREAM + (int(a * 0.8),), width=6)
    d.line([(0, 860), (W, 860)], fill=CREAM + (int(a * 0.8),), width=6)


def ball(d, x, y, r, a=255, spin=0.0):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(210, 110, 40, int(a)), outline=(60, 30, 10, int(a)), width=4)
    d.line([(x - r, y), (x + r, y)], fill=(60, 30, 10, int(a)), width=4)
    d.arc([x - r * 0.6, y - r, x + r * 0.6, y + r], 90 + spin, 270 + spin, fill=(60, 30, 10, int(a)), width=4)
    d.arc([x - r * 0.6, y - r, x + r * 0.6, y + r], -90 + spin, 90 + spin, fill=(60, 30, 10, int(a)), width=4)


def player(d, x, by, s=1.0, jersey=RED_J, num="23", bat=False, a=255):
    skin = (90, 64, 50, int(a))
    d.ellipse([x - 30 * s, by - 330 * s, x + 30 * s, by - 270 * s], fill=skin)
    d.rounded_rectangle([x - 60 * s, by - 268 * s, x + 60 * s, by - 120 * s], int(20 * s), fill=jersey + (int(a),))
    T(d, num, by - 190 * s, int(64 * s), CREAM if jersey == RED_J else RED_J, a, x=x)
    d.rectangle([x - 50 * s, by - 124 * s, x - 10 * s, by], fill=skin)
    d.rectangle([x + 10 * s, by - 124 * s, x + 50 * s, by], fill=skin)
    if bat:
        d.line([(x + 50 * s, by - 220 * s), (x + 150 * s, by - 380 * s)], fill=(190, 150, 90, int(a)), width=int(14 * s))


def counter(t, t0, t1, v1):
    k = np.clip((t - t0) / (t1 - t0), 0, 1)
    return v1 * k


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    court(d, t)
    ball(d, 540, 1000, 90)  # a ball that never moves
    if text:  # on screen from frame 0
        d.rectangle([0, 220, W, 700], fill=(10, 8, 8, 200))
        T(d, "PAID MILLIONS", 320, 120, AMBER, stroke=6)
        T(d, "NOT TO PLAY", 460, 104, CREAM, stroke=6)
        v = 2_800_000 + counter(t, 0.0, 3.8, 200_000)
        T(d, f"${v:,.0f}" + ("+" if v >= 3_000_000 else ""), 610, 84, (120, 200, 120), stroke=4)
    return cam(img, t, 1, 0.3, 1.0 + 0.03 * min(t, 4) / 4, cy=800)


def s_retire(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    court(d, t)
    x = lerp(540, 1000, smoothstep(5.2, 8.8, t))
    player(d, x, 1120, 1.4)
    d.rectangle([90, 280, 470, 600], fill=(236, 226, 205, 255))
    d.rectangle([90, 280, 470, 360], fill=RED + (255,))
    T(d, "OCTOBER", 320, 40, CREAM, x=280)
    T(d, "1993", 480, 110, (30, 24, 20), x=280)
    K.stamp(d, "RETIRES", 760, 420, 90, RED, pop(t, wt("n2", 0.82), 0.25))
    return cam(img, t, 2, 0.4)


def s_baseball(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.polygon([(540, 620), (900, 900), (540, 1180), (180, 900)], fill=(80, 130, 70, 255))  # infield
    d.polygon([(540, 700), (820, 900), (540, 1100), (260, 900)], fill=(170, 130, 90, 255))
    for (x, y) in ((540, 700), (820, 900), (260, 900), (540, 1100)):
        d.rectangle([x - 14, y - 14, x + 14, y + 14], fill=CREAM + (255,))
    player(d, 380, 1180, 1.0, WHITE_J, "45", bat=True)
    T(d, "CHICAGO WHITE SOX", 300, 70, CREAM, fade(t, 9.5), stroke=4)
    T(d, "ORGANIZATION", 390, 46, CREAM, fade(t, 9.7), f="oswald")
    if t > wt("n3", 0.6):
        T(d, "1994 · MINOR LEAGUES", 500, 66, AMBER, fade(t, wt("n3", 0.6)), stroke=4)
    return cam(img, t, 3, 0.4)


def s_owner(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    T(d, "THE TWIST", 260, 100, RED, fade(t, 15.3), stroke=6)
    a = fade(t, 15.8)
    d.rounded_rectangle([110, 420, 430, 700], 30, fill=RED_J + (a,))
    T(d, "BULLS", 560, 60, CREAM, a, x=270)
    d.rounded_rectangle([650, 420, 970, 700], 30, fill=WHITE_J + (a,))
    T(d, "WHITE SOX", 560, 54, (30, 30, 40), a, x=810)
    to = wt("n4", 0.7)
    if t > to:
        k = smoothstep(to, to + 0.6, t)
        d.line([(270, 700), (lerp(270, 540, k), lerp(700, 800, k))], fill=AMBER + (255,), width=8)
        d.line([(810, 700), (lerp(810, 540, k), lerp(700, 800, k))], fill=AMBER + (255,), width=8)
        K.person(d, 540, 1040, 1.3, (150, 136, 118), int(255 * k))
        T(d, "SAME OWNER", 1110, 64, AMBER, int(255 * k), x=540, stroke=4)
        T(d, "JERRY REINSDORF", 1180, 40, CREAM, int(255 * k), x=540, f="oswald")
    return cam(img, t, 4, 0.4)


def s_pay(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([110, 300, 970, 1120], fill=PAPER + (255,), outline=(120, 100, 70, 255), width=6)
    T(d, "PAY STUB", 380, 60, INKC, f="play")
    rows = [("PAYEE", "M. JORDAN"), ("CONTRACT", "BASKETBALL"), ("SPORT PLAYED", "BASEBALL"), ("NBA GAMES", "0")]
    for i, (k_, v) in enumerate(rows):
        a = fade(t, 20.7 + i * 0.5)
        y = 480 + i * 90
        T(d, k_, y, 38, INKC, a, x=180, f="type", anchor="lm")
        T(d, v, y, 40, RED if k_ in ("NBA GAMES", "SPORT PLAYED") else INKC, a, x=900, f="oldb", anchor="rm")
    d.line([(180, 860), (900, 860)], fill=INKC + (200,), width=3)
    tm = wt("n5", 0.72)
    v = counter(t, tm, tm + 1.4, 3_000_000)
    T(d, f"${v:,.0f}+ / YEAR" if t > tm else "", 960, 66, (40, 110, 60), 255, f="anton")
    T(d, "PER REINSDORF'S OWN ACCOUNT", 1050, 30, INKC, fade(t, tm + 0.6), f="oswald")
    K.label(d, "ILLUSTRATION")
    return cam(img, t, 5, 0.3, 1.0 + 0.04 * (t - 20.4) / 7.8)


def s_reason(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    T(d, "HIS REASON?", 330, 100, CREAM, fade(t, 28.4), stroke=6)
    k = pop(t, wt("n6", 0.5), 0.3)
    T(d, "UNDERPAID", 560, int(150 * min(1.1, k)) + 1, AMBER, stroke=7)
    T(d, "HIS ENTIRE CAREER", 700, 70, CREAM, fade(t, wt("n6", 0.75)), stroke=4)
    T(d, "REINSDORF'S VIEW", 820, 36, CREAM, fade(t, wt("n6", 0.8)), f="oswald")
    return cam(img, t, 6, 0.4)


def s_back(t):
    if t < 38.25:
        img = K.base()
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([150, 360, 930, 1100], fill=(240, 238, 232, 255), outline=(120, 120, 120, 255), width=4)  # a fax page
        for i in range(4):
            d.line([(200, 420 + i * 30), (600, 420 + i * 30)], fill=(150, 150, 150, 255), width=3)
        T(d, "MARCH 1995", 600, 50, INKC, fade(t, 32.8), f="type")
        k = pop(t, wt("n7", 0.8), 0.3)
        T(d, "I'M BACK.", 800, int(150 * min(1.1, k)) + 1, (20, 20, 24))
        K.label(d, "ILLUSTRATION")
        return cam(img, t, 7, 0.4)
    img = K.to_img(s_hook(3.9, text=False)).convert("RGB")  # back to the still ball: the loop
    d = ImageDraw.Draw(img, "RGBA")
    K.wordmark(d, t, 38.3)
    return K.from_img(img)


SCENES = [(0.0, 4.1, s_hook), (4.1, 9.2, s_retire), (9.2, 15.1, s_baseball), (15.1, 20.4, s_owner), (20.4, 28.2, s_pay),
          (28.2, 32.6, s_reason), (32.6, DURATION + 0.01, s_back)]

if __name__ == "__main__":
    K.main(SCENES, DURATION, s_hook)
