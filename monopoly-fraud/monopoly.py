"""NO WAY. — The McDonald's Monopoly Game Was Rigged for Years (the 1989–2001 prize fraud). 45.2s, vertical.
CLAUDE.md structure (series tags paused): hook on frame 0, a new visual every 2-3s, looping ending, safe-zone
captions, NO WAY. film grade. No logos, brand colours, board-game art or likenesses: game pieces, cheques, the
security badge and the film crew are generic illustrations. McDonald's was a victim of the fraud, and the video
says so. Built on shorts-kit."""
import os
import sys

import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import kit as K  # noqa: E402
from kit import W, H, T, fade, cam, lerp, smoothstep, ease_out, ease_in_out, AMBER, RED, CREAM, PAPER, INKC  # noqa: E402

DURATION = 45.2
NARR = {"n1": 0.1, "n2": 4.2, "n3": 11.4, "n4": 18.3, "n5": 25.9, "n6": 33.25, "n7": 39.0, "n8": 43.55}
TEXT = {"n1": "FOR ABOUT 12 YEARS, THE McDONALD'S MONOPOLY GAME WAS RIGGED.",
        "n2": "THE MAN RIGGING IT WAS SUPPOSED TO PROTECT IT. JEROME JACOBSON, HEAD OF SECURITY AT THE MARKETING FIRM "
              "THAT RAN THE GAME.",
        "n3": "STARTING AROUND 1989, HE STOLE THE TOP PRIZE PIECES, AND PASSED THEM TO RECRUITERS, WHO FOUND FAKE WINNERS.",
        "n4": "THOSE WINNERS CLAIMED PRIZES UP TO $1 MILLION, AND KICKED MONEY BACK UP THE CHAIN. ROUGHLY $24 MILLION "
              "IN TOTAL.",
        "n5": "IN 2000, A TIP REACHED THE FBI. AGENTS LATER POSED AS A FILM CREW, RECORDING THE WINNERS FOR FAKE "
              "COMMERCIALS.",
        "n6": "MORE THAN 50 PEOPLE WERE CONVICTED. JACOBSON PLEADED GUILTY, AND WENT TO FEDERAL PRISON.",
        "n7": "AND McDONALD'S? IT WAS THE VICTIM. ITS OWN GAME, RIGGED FOR 12 YEARS.",
        "n8": "NO WAY."}
SPOKEN = {"12": "twelve", "McDONALD'S": "mcdonald's", "1989,": "nineteen eighty-nine", "$1": "a", "$24": "twenty-four",
          "2000,": "two thousand", "FBI.": "f b i", "50": "fifty", "McDONALD'S?": "mcdonald's"}
KEYWORDS = {"12", "RIGGED.", "PROTECT", "SECURITY", "1989,", "STOLE", "PRIZE", "RECRUITERS,", "FAKE", "WINNERS.",
            "$1", "MILLION,", "KICKED", "$24", "TIP", "FBI.", "FILM", "CREW,", "COMMERCIALS.", "50", "CONVICTED.",
            "GUILTY,", "VICTIM.", "YEARS.", "WAY."}
K.setup(HERE, NARR, TEXT, SPOKEN, KEYWORDS)
wt = K.word_t
GREEN, TEAL, SLATE = (60, 140, 90), (50, 120, 130), (40, 44, 52)


def ticket(d, x, y, s=1.0, prize="$1,000,000", peel=1.0, a=255, rot_col=(200, 60, 60)):
    """A generic peel-off prize ticket: a coloured stripe, a big prize, a peel tab."""
    w, h = 300 * s, 180 * s
    d.rounded_rectangle([x - w, y - h, x + w, y + h], int(24 * s), fill=(244, 238, 222, int(a)), outline=(40, 34, 30, int(a)), width=int(5 * s))
    d.rectangle([x - w + 10 * s, y - h + 10 * s, x + w - 10 * s, y - h + 60 * s], fill=rot_col + (int(a),))
    T(d, "PRIZE GAME PIECE", y - h + 35 * s, int(30 * s), CREAM, a, x=x, f="oswald")
    T(d, prize, y + 20 * s, int(90 * s), (40, 34, 30), a, x=x)
    if peel < 1:  # the silver peel-off layer
        d.rectangle([x - w + 20 * s, y - 50 * s, x - w + 20 * s + (2 * w - 40 * s) * (1 - peel), y + 90 * s], fill=(170, 170, 176, int(a)))


def badge(d, x, y, s=1.0, a=255):
    d.rounded_rectangle([x - 200 * s, y - 120 * s, x + 200 * s, y + 120 * s], int(16 * s), fill=(236, 230, 214, int(a)), outline=SLATE + (int(a),), width=int(5 * s))
    d.rectangle([x - 200 * s, y - 120 * s, x + 200 * s, y - 70 * s], fill=SLATE + (int(a),))
    T(d, "SECURITY", y - 95 * s, int(32 * s), CREAM, a, x=x, f="oswald")
    d.ellipse([x - 170 * s, y - 50 * s, x - 70 * s, y + 70 * s], fill=(120, 110, 100, int(a)))
    for k in range(3):
        d.rectangle([x - 40 * s, y - 30 * s + k * 34 * s, x + 170 * s - k * 40 * s, y - 14 * s + k * 34 * s], fill=(150, 144, 130, int(a)))


def node(d, x, y, r, col, label, a=255, sub=None):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col + (int(a),), outline=CREAM + (int(a),), width=3)
    T(d, label, y, int(r * 0.42), CREAM, a, x=x, f="oswald")
    if sub:
        T(d, sub, y + r + 26, 26, CREAM, a, x=x, f="oswald")


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=(46, 36, 30, 255))
    for i in range(8):  # scattered pieces on a table
        x, y = 140 + (i * 211) % 820, 620 + (i * 137) % 520
        ticket(d, x, y, 0.35, ["$100", "$1,000", "$5,000"][i % 3], rot_col=[(200, 60, 60), GREEN, TEAL][i % 3])
    ticket(d, W / 2, 820, 1.0, peel=1.0)
    if text:  # on screen from frame 0
        d.rectangle([0, 220, W, 500], fill=(10, 8, 8, 215))
        T(d, "THE MONOPOLY GAME", 300, 92, CREAM, stroke=6)
        T(d, "WAS RIGGED", 420, 74, AMBER, stroke=4)
        if t > 2.0:
            K.stamp(d, "1989 – 2001", W / 2, 565, 56, RED, smoothstep(2.0, 2.3, t))
    K.label(d, "ILLUSTRATION")
    return cam(img, t, 1, 0.3, 1.0 + 0.04 * min(t, 4.2) / 4.2, cy=800)


def s_guard(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tn = wt("n2", 0.36)
    if t < tn:  # the man meant to protect the pieces
        d.rectangle([0, 200, W, 1240], fill=(30, 32, 38, 255))
        d.rounded_rectangle([300, 680, 780, 1000], 20, fill=(60, 60, 66, 255), outline=(150, 150, 160, 255), width=6)
        d.rectangle([500, 640, 580, 690], outline=(150, 150, 160, 255), width=8)
        d.ellipse([515, 810, 565, 860], fill=AMBER + (255,))
        K.person(d, 880, 1160, 1.6, (70, 74, 84))
        T(d, "THE MAN PROTECTING IT...", 320, 70, CREAM, fade(t, 4.3), stroke=4)
        K.stamp(d, "WAS RIGGING IT", W / 2, 470, 76, RED, smoothstep(wt("n2", 0.12), wt("n2", 0.12) + 0.25, t))
    else:  # his name and job
        d.rectangle([0, 200, W, 1240], fill=(30, 32, 38, 255))
        badge(d, W / 2, 720, 1.4)
        T(d, "JEROME JACOBSON", 360, 86, CREAM, fade(t, tn), stroke=5)
        T(d, "HEAD OF SECURITY", 1000, 60, AMBER, fade(t, tn + 0.3), stroke=3)
        T(d, "AT THE GAME'S MARKETING FIRM", 1075, 38, CREAM, fade(t, wt("n2", 0.6)), f="oswald")
    K.label(d, "ILLUSTRATION")
    return cam(img, t, 2, 0.3)


def s_scheme(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tr = wt("n3", 0.55)
    if t < tr:  # top-prize pieces slipping out
        d.rectangle([0, 200, W, 1240], fill=(30, 32, 38, 255))
        K.counter_box(d, "FROM ~1989", 340, 80, AMBER)
        for i in range(3):
            k = smoothstep(11.6 + i * 0.6, 12.6 + i * 0.6, t)
            x, y = lerp(300, 820, k), lerp(760, 1040, k) - 200 * np.sin(np.pi * k)
            ticket(d, x, y, 0.45, "$1,000,000", a=255 * (1 - 0.6 * (k >= 1)))
        d.rounded_rectangle([700, 960, 960, 1160], 20, fill=(50, 44, 40, 255))
        T(d, "THE TOP PRIZES", 1180 - 40, 40, CREAM, fade(t, 12.0), x=830, f="oswald")
    else:  # the network: Jacobson, recruiters, fake winners
        d.rectangle([0, 200, W, 1240], fill=(24, 26, 30, 255))
        k = smoothstep(tr, tr + 2.2, t)
        top = (540, 430)
        recs = [(260, 720), (540, 720), (820, 720)]
        node(d, *top, 90, RED, "JACOBSON")
        for i, (x, y) in enumerate(recs):
            kk = np.clip(k * 3 - i * 0.5, 0, 1)
            if kk <= 0:
                continue
            d.line([top, (x, y)], fill=CREAM + (int(200 * kk),), width=4)
            node(d, x, y, 70, SLATE, "RECRUITER", 255 * kk)
            for j in range(2):
                kj = np.clip(k * 3 - i * 0.5 - 0.8 - j * 0.3, 0, 1)
                if kj <= 0:
                    continue
                wx, wy = x - 80 + j * 160, 1000
                d.line([(x, y), (wx, wy)], fill=CREAM + (int(160 * kj),), width=3)
                node(d, wx, wy, 50, GREEN, "WINNER", 255 * kj)
        T(d, "FAKE WINNERS", 1120, 60, AMBER, fade(t, wt("n3", 0.85)), stroke=3)
        r = (t * 260) % 420
        d.ellipse([top[0] - r, top[1] - r, top[0] + r, top[1] + r], outline=RED + (int(160 * (1 - r / 420)),), width=4)
        K.label(d, "ILLUSTRATION · SIMPLIFIED")
    return cam(img, t, 3, 0.3)


def s_money(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tk, tt = wt("n4", 0.45), wt("n4", 0.74)
    if t < tk:  # a fake winner with a giant cheque
        d.rectangle([0, 200, W, 1240], fill=(52, 48, 56, 255))
        K.person(d, 300, 1160, 1.8, (120, 100, 90))
        k = ease_out(smoothstep(18.4, 19.0, t))
        d.rectangle([380, 640, 380 + 560 * k, 900], fill=(236, 240, 226, 255), outline=(40, 60, 40, 255), width=6)
        if k > 0.9:
            T(d, "PAY TO: \"WINNER\"", 700, 32, (40, 60, 40), x=650, f="oswald")
            T(d, "$1,000,000", 790, 80, (40, 60, 40), x=660)
        T(d, "UP TO $1 MILLION", 330, 84, CREAM, fade(t, 18.4), stroke=5)
        K.label(d, "ILLUSTRATION")
    elif t < tt:  # kickbacks up the chain
        d.rectangle([0, 200, W, 1240], fill=(24, 26, 30, 255))
        for i, (lab, y, col) in enumerate((("JACOBSON", 420, RED), ("RECRUITER", 700, SLATE), ("WINNER", 980, GREEN))):
            node(d, W / 2, y, 80 if i == 0 else 70, col, lab)
        for i in range(10):
            ph = (t * 0.9 + i / 10) % 1
            y = lerp(940, 470, ph)
            x = W / 2 + 160 + 20 * np.sin(i)
            T(d, "$", y, 50, (110, 200, 110), 255 * (1 - ph), x=x)
        T(d, "KICKBACKS", 300 - 60, 70, CREAM, fade(t, tk), stroke=4)
    else:  # ~$24 million
        d.rectangle([0, 200, W, 1240], fill=(24, 26, 30, 255))
        v = 24_000_000 * (1 - (1 - np.clip((t - tt) / 1.4, 0, 1)) ** 3)
        K.counter_box(d, f"${v:,.0f}", 640, 110, AMBER, sub="IN PRIZES, ROUGHLY")
    return cam(img, t, 4, 0.3)


def s_fbi(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tc = wt("n5", 0.3)
    if t < tc:  # an anonymous tip
        d.rectangle([0, 200, W, 1240], fill=(30, 32, 38, 255))
        k = ease_out(smoothstep(26.0, 26.6, t))
        d.rectangle([260, 560, 820, 900 - 30 * (1 - k)], fill=(236, 226, 205, 255), outline=(60, 50, 40, 255), width=5)
        d.line([(260, 560), (540, 760), (820, 560)], fill=(60, 50, 40, 255), width=5)
        T(d, "AN ANONYMOUS TIP", 1000, 60, CREAM, fade(t, 26.0), stroke=3)
        K.counter_box(d, "2000", 340, 90, AMBER)
    else:  # agents posing as a film crew
        d.rectangle([0, 200, W, 1240], fill=(60, 52, 46, 255))
        d.rounded_rectangle([120, 860, 560, 1020], 30, fill=(110, 60, 50, 255))  # sofa
        K.person(d, 340, 1000, 1.3, (130, 110, 96))
        d.line([(820, 1160), (780, 860)], fill=(30, 30, 30, 255), width=8)   # tripod
        d.line([(820, 1160), (860, 860)], fill=(30, 30, 30, 255), width=8)
        d.rounded_rectangle([700, 760, 940, 880], 16, fill=(30, 30, 34, 255))
        d.ellipse([650, 780, 730, 860], fill=(50, 50, 60, 255), outline=(120, 120, 130, 255), width=4)
        if int(t * 2) % 2:
            d.ellipse([890, 780, 916, 806], fill=RED + (255,))
        T(d, "REC", 740, 30, RED, 255 * (int(t * 2) % 2), x=870, f="oswald")
        K.person(d, 960, 1160, 1.4, (34, 34, 40))  # the "crew"
        T(d, "A FAKE COMMERCIAL", 320, 80, CREAM, fade(t, tc), stroke=5)
        T(d, "THE CREW: UNDERCOVER FBI AGENTS", 420, 40, AMBER, fade(t, wt("n5", 0.45)), f="oswald")
        K.label(d, "ILLUSTRATION")
    return cam(img, t, 5, 0.3)


def s_convict(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tj = wt("n6", 0.48)
    if t < tj:  # 50+ convicted
        n = int(52 * smoothstep(33.4, tj - 0.3, t))
        for i in range(n):
            x, y = 150 + (i % 10) * 82, 620 + (i // 10) * 110
            K.person(d, x, y + 90, 0.5, (150, 60, 50) if i < 50 else (120, 110, 100))
        K.counter_box(d, f"{min(n, 50)}{'+' if n >= 50 else ''} CONVICTED", 360, 90, AMBER)
    else:  # Jacobson pleads guilty; prison
        d.rectangle([0, 200, W, 1240], fill=(24, 20, 20, 255))
        d.rectangle([220, 460, 860, 1120], fill=(16, 14, 14, 255), outline=(90, 84, 80, 255), width=10)
        for x in range(260, 860, 70):
            d.rectangle([x, 460, x + 18, 1120], fill=(110, 104, 100, 255))
        T(d, "JACOBSON", 300, 90, CREAM, fade(t, tj), stroke=5)
        T(d, "PLEADED GUILTY", 390, 56, AMBER, fade(t, tj + 0.2), stroke=3)
        K.label(d, "ILLUSTRATION")
    return cam(img, t, 6, 0.3)


def s_loop(t):
    if t < 41.6:  # the twist: the brand was the victim
        img = K.base()
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([0, 200, W, 1240], fill=(30, 32, 38, 255))
        T(d, "THE COMPANY?", 380, 90, CREAM, stroke=5)
        K.stamp(d, "THE VICTIM", W / 2, 640, 120, AMBER, smoothstep(wt("n7", 0.3), wt("n7", 0.3) + 0.25, t))
        T(d, "ITS OWN GAME, RIGGED", 900, 60, CREAM, fade(t, wt("n7", 0.55)), stroke=3)
        return cam(img, t, 7, 0.3)
    img = K.to_img(s_hook(t - 41.6 + 2.5, text=False)).convert("RGB")  # back to the prize piece: the loop
    d = ImageDraw.Draw(img, "RGBA")
    if t < 43.55:
        d.rectangle([0, 220, W, 500], fill=(10, 8, 8, int(215 * fade(t, 41.6))))
        T(d, "THE MONOPOLY GAME", 300, 92, CREAM, fade(t, 41.6), stroke=6)
        T(d, "WAS RIGGED", 420, 74, AMBER, fade(t, 41.8), stroke=4)
    K.wordmark(d, t, 43.55)
    return K.from_img(img)


SCENES = [(0.0, 4.2, s_hook), (4.2, 11.4, s_guard), (11.4, 18.3, s_scheme), (18.3, 25.9, s_money),
          (25.9, 33.25, s_fbi), (33.25, 39.0, s_convict), (39.0, DURATION + 0.01, s_loop)]

if __name__ == "__main__":
    K.main(SCENES, DURATION, s_hook)
