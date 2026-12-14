"""NO WAY. — The Pope Who Put a Dead Man on Trial (the Cadaver Synod, Rome, January 897). 42.8s, vertical.
CLAUDE.md structure (series tags paused): hook on frame 0, a new visual every 2-3s, looping ending, safe-zone
captions, NO WAY. film grade. All figures are generic silhouettes (no likenesses, no real artworks); the corpse is
a stylized robed skeleton, never gory. Details come from later chronicles and are attributed in sources.md.
Built on shorts-kit."""
import os
import sys

import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import kit as K  # noqa: E402
from kit import W, H, T, fade, cam, lerp, smoothstep, ease_out, ease_in_out, AMBER, RED, CREAM, PAPER, INKC  # noqa: E402

DURATION = 42.8
NARR = {"n1": 0.1, "n2": 5.2, "n3": 10.7, "n4": 18.4, "n5": 26.3, "n6": 31.15, "n7": 37.05, "n8": 41.05}
TEXT = {"n1": "IN 897, A POPE PUT A DEAD MAN ON TRIAL. THE DEFENDANT? A FORMER POPE.",
        "n2": "POPE STEPHEN VI HAD POPE FORMOSUS DUG UP. HE'D BEEN DEAD FOR ABOUT 7 MONTHS.",
        "n3": "THE CORPSE WAS DRESSED IN PAPAL ROBES AND PROPPED UP IN A CHAIR, IN FRONT OF A CHURCH COUNCIL. A DEACON "
              "WAS APPOINTED TO ANSWER FOR HIM.",
        "n4": "THE VERDICT: GUILTY. HIS PAPACY WAS DECLARED VOID. THE FINGERS HE'D USED FOR BLESSINGS WERE CUT OFF. AND "
              "THE BODY WAS THROWN INTO THE TIBER.",
        "n5": "MONTHS LATER, ROME TURNED ON STEPHEN. HE WAS THROWN IN PRISON, AND STRANGLED.",
        "n6": "THE NEXT POPES CLEARED FORMOSUS. THEN A LATER POPE REVERSED THAT, AND CONDEMNED THE DEAD MAN AGAIN.",
        "n7": "ALL BECAUSE ONE POPE DECIDED TO PUT A DEAD MAN ON TRIAL.",
        "n8": "NO WAY."}
SPOKEN = {"897,": "eight ninety-seven", "VI": "the sixth", "7": "seven"}
KEYWORDS = {"897,", "DEAD", "MAN", "TRIAL.", "FORMER", "POPE.", "DUG", "UP.", "7", "MONTHS.", "CORPSE", "ROBES",
            "CHAIR,", "DEACON", "GUILTY.", "VOID.", "FINGERS", "TIBER.", "STRANGLED.", "CLEARED", "AGAIN.", "WAY."}
K.setup(HERE, NARR, TEXT, SPOKEN, KEYWORDS)
wt = K.word_t
STONE, STONE2 = (64, 56, 50), (46, 40, 36)
ROBE, GOLD = (200, 190, 170), (200, 160, 70)
BONE = (220, 210, 186)


def hall(d, t):
    """A dim basilica: columns, arches and torchlight."""
    d.rectangle([0, 200, W, 1240], fill=STONE2 + (255,))
    for i in range(5):
        x = 40 + i * 250
        d.rectangle([x, 340, x + 60, 1100], fill=STONE + (255,))
        if i < 4:
            d.arc([x + 30, 220, x + 280, 470], 180, 360, fill=STONE + (255,), width=30)
    d.rectangle([0, 1100, W, 1240], fill=(56, 46, 40, 255))
    for i in range(0, W, 90):
        d.line([(i, 1100), (i - 60, 1240)], fill=(40, 34, 30, 255), width=3)
    for x in (100, 980):
        fl = 1 + 0.1 * np.sin(t * 11 + x)
        d.ellipse([x - 140 * fl, 500 - 140 * fl, x + 140 * fl, 500 + 140 * fl], fill=(250, 170, 80, 30))
        d.polygon([(x - 14, 520), (x, 470 - 10 * fl), (x + 14, 520)], fill=(255, 190, 90, 255))


def chair(d, x, by, s=1.0):
    d.rectangle([x - 110 * s, by - 520 * s, x + 110 * s, by - 240 * s], fill=(110, 40, 36, 255))   # back
    d.rectangle([x - 130 * s, by - 250 * s, x + 130 * s, by - 200 * s], fill=GOLD + (255,))
    for dx in (-120, 110):
        d.rectangle([x + dx * s, by - 210 * s, x + (dx + 14) * s, by], fill=GOLD + (255,))
    d.ellipse([x - 40 * s, by - 560 * s, x + 40 * s, by - 500 * s], fill=GOLD + (255,))


def corpse(d, x, by, s=1.0, robed=1.0):
    """A stylized robed skeleton slumped in the chair: a skull, a mitre, a robe."""
    if robed > 0:
        d.polygon([(x - 100 * s, by - 210 * s), (x - 60 * s, by - 420 * s), (x + 60 * s, by - 420 * s),
                   (x + 100 * s, by - 210 * s), (x + 80 * s, by - 40 * s), (x - 80 * s, by - 40 * s)],
                  fill=ROBE + (int(255 * robed),))
        d.rectangle([x - 12 * s, by - 420 * s, x + 12 * s, by - 60 * s], fill=GOLD + (int(255 * robed),))
        d.polygon([(x - 40 * s, by - 500 * s), (x, by - 590 * s), (x + 40 * s, by - 500 * s)], fill=ROBE + (int(255 * robed),))
    else:  # bare bones
        d.line([(x, by - 420 * s), (x + 10 * s, by - 200 * s)], fill=BONE + (255,), width=int(14 * s))
        for k in range(4):
            y = by - 400 * s + k * 40 * s
            d.arc([x - 50 * s, y - 20 * s, x + 50 * s, y + 30 * s], 200, 340, fill=BONE + (255,), width=int(8 * s))
    d.ellipse([x - 38 * s + 8 * s, by - 500 * s, x + 38 * s + 8 * s, by - 420 * s], fill=BONE + (255,))   # skull, tilted
    for ex in (-12, 22):
        d.ellipse([x + (ex - 9) * s, by - 474 * s, x + (ex + 9) * s, by - 456 * s], fill=(30, 24, 20, 255))
    for dx in (-80, 80):  # bony hands on the armrests
        d.line([(x + dx * s, by - 230 * s), (x + dx * 1.3 * s, by - 200 * s)], fill=BONE + (255,), width=int(8 * s))


def trial_room(d, t):
    hall(d, t)
    chair(d, W / 2, 1100, 1.0)
    corpse(d, W / 2, 1060, 1.0)
    for x in (110, 970):  # robed council members on either side
        for j in range(2):
            K.person(d, x + (60 if x < W / 2 else -60) * j, 1140, 1.2, (24, 20, 18))


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    trial_room(d, t)
    if text:  # on screen from frame 0
        d.rectangle([0, 220, W, 500], fill=(10, 8, 8, 215))
        T(d, "A POPE PUT A CORPSE", 300, 90, CREAM, stroke=6)
        T(d, "ON TRIAL", 420, 74, AMBER, stroke=4)
        if t > 2.7:
            d.rectangle([180, 505, 900, 565], fill=(10, 8, 8, int(220 * fade(t, 2.7))))
            T(d, "DEFENDANT: A FORMER POPE", 535, 40, CREAM, fade(t, 2.7), f="oswald")
    K.label(d, "ILLUSTRATION · ROME, 897")
    return cam(img, t, 1, 0.3, 1.0 + 0.04 * min(t, 5.2) / 5.2, cy=800)


def s_dig(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tg = 7.6
    if t < tg:  # the two popes, as name cards
        for side, (name, role, col) in enumerate((("STEPHEN VI", "PROSECUTOR", CREAM), ("FORMOSUS", "DEFENDANT", AMBER))):
            x0 = 60 + side * 500
            k = ease_out(np.clip((t - 5.3 - side * 0.8) / 0.4, 0, 1))
            d.rectangle([x0, 420, x0 + 460, 1040], fill=(30, 24, 22, int(255 * k)), outline=col + (int(255 * k),), width=4)
            K.person(d, x0 + 230, 860, 2.0, (70, 60, 54) if side == 0 else (60, 56, 50), a=255 * k)
            if side == 1:
                d.ellipse([x0 + 190, 500, x0 + 270, 580], fill=BONE + (int(255 * k),))
            d.polygon([(x0 + 200, 520), (x0 + 230, 450), (x0 + 260, 520)], fill=ROBE + (int(255 * k),))
            T(d, name, 950, 56, col, 255 * k, x=x0 + 230)
            T(d, role, 1005, 32, CREAM, 255 * k, x=x0 + 230, f="oswald")
        T(d, "VS", 730, 90, RED, fade(t, 6.3), stroke=5)
        K.label(d, "ILLUSTRATION")
    else:  # dug up after ~7 months
        d.rectangle([0, 200, W, 1240], fill=(30, 26, 30, 255))
        d.rectangle([0, 820, W, 1240], fill=(66, 54, 42, 255))
        k = ease_out(smoothstep(tg, 9.0, t))
        y = lerp(1100, 860, k)  # the coffin rises
        d.polygon([(300, y), (780, y - 40), (800, y + 60), (320, y + 100)], fill=(90, 62, 40, 255), outline=(40, 28, 18, 255))
        d.line([(860, 600), (760, 900)], fill=(120, 100, 80, 255), width=12)  # a spade
        d.polygon([(740, 880), (790, 900), (770, 980), (720, 960)], fill=(150, 150, 150, 255))
        months = int(7 * smoothstep(wt("n2", 0.55), wt("n2", 0.9), t))
        K.counter_box(d, f"~{max(1, months)} MONTH{'S' if months > 1 else ''} DEAD", 420, 90, AMBER)
        K.label(d, "ILLUSTRATION")
    return cam(img, t, 2, 0.3)


def s_trial(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tc, tdc = wt("n3", 0.4), wt("n3", 0.75)
    if t < tc:  # dressed in papal robes, propped in a chair
        hall(d, t)
        chair(d, W / 2, 1100, 1.0)
        corpse(d, W / 2, 1060, 1.0, robed=smoothstep(10.9, 12.4, t))
        T(d, "PAPAL ROBES", 300, 90, AMBER, fade(t, 11.0), stroke=5)
        T(d, "PROPPED IN A CHAIR", 400, 50, CREAM, fade(t, wt("n3", 0.25)), stroke=3)
    else:  # the council, and a deacon answering for the dead man
        trial_room(d, t)
        if t > tdc:
            K.person(d, 760, 1140, 1.3, (80, 70, 60))
            k = smoothstep(tdc, tdc + 0.3, t)
            d.rounded_rectangle([620, 700, 920, 810], 30, fill=(236, 226, 205, int(255 * k)))
            d.polygon([(740, 810), (780, 810), (765, 880)], fill=(236, 226, 205, int(255 * k)))
            T(d, "\"NOT GUILTY...\"", 755, 34, INKC, 255 * k, x=770)
            T(d, "A DEACON ANSWERED FOR HIM", 300, 56, CREAM, fade(t, tdc), stroke=4)
        else:
            T(d, "A CHURCH COUNCIL", 300, 80, CREAM, fade(t, tc), stroke=5)
    K.label(d, "ILLUSTRATION")
    return cam(img, t, 3, 0.3)


def hand(d, x, y, s, cut=0.0):
    c = BONE + (255,)
    d.rounded_rectangle([x - 110 * s, y, x + 110 * s, y + 220 * s], int(50 * s), fill=c)
    fingers = [(-95, 140, -0.6), (-40, 210, 0), (15, 230, 0), (70, 200, 0), (115, 150, 0)]  # thumb..little
    for i, (dx, ln, lean) in enumerate(fingers):
        x0 = x + dx * s
        if i < 3 and cut > 0:  # the three blessing fingers: drawn as dashed outlines once "cut"
            for k in range(0, int(ln), 24):
                d.line([(x0 - 22 * s, y - k * s), (x0 - 22 * s, y - (k + 12) * s)], fill=RED + (int(255 * cut),), width=4)
                d.line([(x0 + 22 * s, y - k * s), (x0 + 22 * s, y - (k + 12) * s)], fill=RED + (int(255 * cut),), width=4)
            if cut < 1:
                d.rounded_rectangle([x0 - 22 * s, y - ln * s, x0 + 22 * s, y + 20], int(20 * s), fill=BONE + (int(255 * (1 - cut)),))
        else:
            d.rounded_rectangle([x0 - 22 * s, y - ln * s, x0 + 22 * s, y + 20], int(20 * s), fill=c)


def s_verdict(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tv, tf, tt = wt("n4", 0.2), wt("n4", 0.38), wt("n4", 0.72)
    if t < tv:  # guilty
        trial_room(d, t)
        d.rectangle([0, 0, W, H], fill=(10, 8, 8, 120))
        K.stamp(d, "GUILTY", W / 2, 620, 160, RED, smoothstep(18.5, 18.8, t))
    elif t < tf:  # his papacy declared void
        d.rectangle([160, 340, 920, 1140], fill=PAPER + (255,))
        T(d, "PAPACY OF FORMOSUS", 420, 50, INKC)
        for li in range(9):
            d.rectangle([220, 500 + li * 60, 860 - (li % 3) * 80, 520 + li * 60], fill=(170, 160, 140, 255))
        k = smoothstep(tv, tv + 0.4, t)
        d.line([(200, 1100), (200 + 680 * k, 380 + (1 - k) * 720)], fill=RED + (255,), width=14)
        K.stamp(d, "VOID", W / 2, 800, 150, RED, smoothstep(tv + 0.3, tv + 0.6, t))
    elif t < tt:  # the blessing fingers
        hand(d, W / 2, 700, 1.6, cut=smoothstep(tf + 1.0, tf + 1.6, t))
        T(d, "THE BLESSING FINGERS", 300, 70, CREAM, fade(t, tf), stroke=4)
        T(d, "CUT OFF", 1150, 90, RED, fade(t, tf + 1.2), stroke=5)
        K.label(d, "ILLUSTRATION")
    else:  # into the Tiber
        d.rectangle([0, 200, W, 1240], fill=(30, 34, 46, 255))
        for i in range(14):
            y = 640 + i * 44
            pts = [(x, y + 12 * np.sin(x / 60 + t * 3 + i)) for x in range(0, W + 40, 40)]
            d.line(pts, fill=(60, 90, 120, 255), width=10)
        k = smoothstep(tt, tt + 0.8, t)
        by = lerp(300, 700, k)
        d.rounded_rectangle([420, by - 40, 660, by + 40], 30, fill=ROBE + (int(255 * (1 - k * 0.7)),))
        if k >= 1:
            r = (t - tt - 0.8) * 300
            d.ellipse([540 - r, 720 - r * 0.3, 540 + r, 720 + r * 0.3], outline=CREAM + (int(255 * max(0, 1 - r / 400)),), width=5)
        T(d, "INTO THE TIBER", 330, 96, CREAM, fade(t, tt), stroke=6)
        K.label(d, "ILLUSTRATION")
    return cam(img, t, 4, 0.3 + (3 * np.exp(-(t - 18.6) * 4) if t > 18.6 else 0))


def s_turn(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tp = wt("n5", 0.45)
    if t < tp:  # Rome turns on Stephen
        d.rectangle([0, 200, W, 1240], fill=(30, 22, 20, 255))
        for i in range(12):
            x = 50 + i * 90
            K.person(d, x, 1200, 1.1 + 0.2 * (i % 2), (20, 16, 14))
            if i % 3 == 0:
                fl = 1 + 0.15 * np.sin(t * 12 + i)
                d.line([(x + 30, 1060), (x + 40, 880)], fill=(90, 70, 50, 255), width=8)
                d.ellipse([x + 20, 830 - 30 * fl, x + 60, 880], fill=(255, 170, 60, 255))
        T(d, "ROME TURNED ON STEPHEN", 330, 70, CREAM, fade(t, 26.4), stroke=4)
    else:  # prison
        d.rectangle([0, 200, W, 1240], fill=(24, 20, 20, 255))
        d.rectangle([200, 400, 880, 1100], fill=(16, 14, 14, 255), outline=(90, 84, 80, 255), width=10)
        for x in range(240, 880, 70):
            d.rectangle([x, 400, x + 18, 1100], fill=(110, 104, 100, 255))
        T(d, "IMPRISONED", 300, 90, CREAM, fade(t, tp), stroke=5)
        T(d, "AND STRANGLED", 1160, 70, RED, fade(t, wt("n5", 0.8)), stroke=4)
    K.label(d, "ILLUSTRATION")
    return cam(img, t, 5, 0.3)


def s_flip(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tc, ta = 31.3, wt("n6", 0.45)
    verdict = ("CLEARED", (110, 190, 110)) if t < ta else ("CONDEMNED AGAIN", RED)
    k = smoothstep(tc, tc + 0.3, t) if t < ta else smoothstep(ta, ta + 0.3, t)
    K.stamp(d, verdict[0], W / 2, 520, 110 if t < ta else 90, verdict[1], k)
    T(d, "THE DEAD POPE'S VERDICT", 300, 56, CREAM, stroke=3)
    d.rectangle([60, 860, W - 60, 1180], fill=(10, 8, 8, 200))
    for i, (when, what, col, t0) in enumerate((("JAN 897", "GUILTY", RED, 31.2), ("DEC 897", "CLEARED", (110, 190, 110), tc),
                                                ("C. 904", "GUILTY AGAIN", RED, ta))):
        x = 220 + i * 320
        a_ = 255 * fade(t, t0)
        if i:
            d.line([(x - 220, 1020), (x - 100, 1020)], fill=CREAM + (int(a_ * 0.6),), width=4)
        T(d, when, 960, 44, col, a_, x=x, stroke=2)
        T(d, what, 1060, 34, CREAM, a_, x=x, f="oswald")
    return cam(img, t, 6, 0.3)


def s_loop(t):
    img = K.to_img(s_hook(t - 37.05 + 2.0, text=False)).convert("RGB")  # back to the trial: the loop
    d = ImageDraw.Draw(img, "RGBA")
    if t < 41.05:
        d.rectangle([0, 220, W, 500], fill=(10, 8, 8, int(215 * fade(t, 37.2))))
        T(d, "A POPE PUT A CORPSE", 300, 90, CREAM, fade(t, 37.2), stroke=6)
        T(d, "ON TRIAL", 420, 74, AMBER, fade(t, 37.4), stroke=4)
    K.wordmark(d, t, 41.05)
    return K.from_img(img)


SCENES = [(0.0, 5.2, s_hook), (5.2, 10.7, s_dig), (10.7, 18.4, s_trial), (18.4, 26.3, s_verdict),
          (26.3, 31.15, s_turn), (31.15, 37.05, s_flip), (37.05, DURATION + 0.01, s_loop)]

if __name__ == "__main__":
    K.main(SCENES, DURATION, s_hook)
