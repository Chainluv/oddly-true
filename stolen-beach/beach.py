"""NO WAY. — They Stole a Beach (Coral Spring, Trelawny, Jamaica, 2008). 43s, vertical.
CLAUDE.md structure (series tags paused): hook on frame 0, a new visual every 2-3s, looping ending, safe-zone
captions, NO WAY. film grade (dark grainy paper, cream type, mustard and burnt orange). The map, beach, trucks
and case file are flat illustrations; the truckload count is the early estimate, and the outcome is hedged.
Built on shorts-kit.

    python3 beach.py out.mp4          render
    python3 beach.py prefix f1 f2 ... preview frames
    python3 beach.py thumb out.png    vertical thumbnail
"""
import os
import sys

import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import kit as K  # noqa: E402
from kit import W, H, T, fade, cam, lerp, smoothstep, ease_out, ease_in_out, AMBER, RED, CREAM, PAPER, INKC  # noqa: E402

DURATION = 43.0
NARR = {"n1": 0.1, "n2": 5.5, "n3": 12.1, "n4": 14.5, "n5": 22.9, "n6": 29.7, "n7": 36.5, "n8": 41.2}
TEXT = {"n1": "IN 2008, SOMEONE STOLE A BEACH. ONE OF THE STRANGEST ROBBERIES IN HISTORY.",
        "n2": "IN CORAL SPRING, JAMAICA, DEVELOPERS WERE PLANNING A LUXURY RESORT ALONG A STRETCH OF BEAUTIFUL WHITE SAND.",
        "n3": "THEN THE SAND DISAPPEARED.",
        "n4": "INVESTIGATORS ESTIMATED THAT AROUND 500 TRUCKLOADS HAD BEEN REMOVED, LEAVING THE DEVELOPERS WITHOUT THE "
              "PROPERTY'S MOST VALUABLE FEATURE.",
        "n5": "THE SUSPECTED MOTIVE? SAND ITSELF IS WORTH MONEY, ESPECIALLY TO THE ISLAND'S CONSTRUCTION AND TOURISM "
              "INDUSTRIES.",
        "n6": "POLICE SUSPECTED IT WAS SOLD ON TO OTHER BUSINESSES. ARRESTS WERE REPORTED, BUT THE CASE WAS NEVER CLEARLY "
              "SOLVED.",
        "n7": "IMAGINE PAYING FOR BEACHFRONT PROPERTY, AND SOMEONE STEALS THE BEACH.",
        "n8": "NO WAY."}
SPOKEN = {"2008,": "two thousand eight", "500": "five hundred"}
KEYWORDS = {"2008,", "STOLE", "BEACH.", "STRANGEST", "CORAL", "SPRING,", "JAMAICA,", "LUXURY", "RESORT", "WHITE",
            "SAND.", "DISAPPEARED.", "500", "TRUCKLOADS", "VALUABLE", "MOTIVE?", "MONEY,", "CONSTRUCTION", "TOURISM",
            "SOLD", "NEVER", "SOLVED.", "STEALS", "WAY."}
K.setup(HERE, NARR, TEXT, SPOKEN, KEYWORDS)
wt = K.word_t
MUSTARD, ORANGE = (214, 168, 58), (196, 92, 40)
SAND, SAND_D, SEA, SEA_L = (234, 216, 172), (200, 178, 132), (38, 92, 108), (70, 138, 146)
DIRT, ROCK, PALM = (92, 74, 58), (70, 60, 52), (52, 96, 60)
RNG = np.random.default_rng(21)
GX, GY = RNG.uniform(0, W, 900), RNG.uniform(0, 1, 900)   # sand grains (y as a fraction of the beach band)


def palm(d, x, by, s=1.0, sway=0.0):
    pts = [(x + 30 * s * np.sin(u * 1.4) + sway * u * 20, by - u * 380 * s) for u in np.linspace(0, 1, 12)]
    d.line(pts, fill=(96, 70, 44, 255), width=int(22 * s), joint="curve")
    tx, ty = pts[-1]
    for k in range(7):
        g = np.deg2rad(-160 + k * 23 + sway * 8)
        ex, ey = tx + 170 * s * np.cos(g), ty + 170 * s * np.sin(g) + 60 * s
        d.line([(tx, ty), ((tx + ex) / 2, ty + 10 * s * np.sin(g) - 40 * s), (ex, ey)], fill=PALM + (255,), width=int(20 * s), joint="curve")


def beach(d, t, sand=1.0, y0=700, y1=1240, palms=True):
    """Sky, sea and a beach band. sand 1..0 removes the sand grain by grain, exposing dirt and rock."""
    for y in range(200, y0, 10):
        k = (y - 200) / (y0 - 200)
        d.rectangle([0, y, W, y + 10], fill=(int(lerp(70, 150, k)), int(lerp(110, 170, k)), int(lerp(130, 170, k)), 255))
    d.ellipse([W - 300, 300, W - 160, 440], fill=(240, 210, 130, 255))
    d.rectangle([0, y0, W, y0 + 170], fill=SEA + (255,))
    for i in range(5):  # waves
        yy = y0 + 30 + i * 30
        pts = [(x, yy + 6 * np.sin(x / 50 + t * 2 + i)) for x in range(0, W + 40, 40)]
        d.line(pts, fill=SEA_L + (200,), width=4)
    top = y0 + 170
    d.rectangle([0, top, W, y1], fill=DIRT + (255,))       # what's underneath
    for i in range(18):
        x, y = (i * 173) % W, top + 40 + (i * 97) % (y1 - top - 60)
        d.ellipse([x - 40, y - 18, x + 40, y + 18], fill=ROCK + (255,))
    if sand > 0:
        n_keep = int(len(GX) * sand)
        if sand >= 0.999:
            d.polygon([(0, top + 30), (W, top - 10), (W, y1), (0, y1)], fill=SAND + (255,))
        else:
            for i in range(n_keep):  # grains left
                x, y = GX[i], top + GY[i] * (y1 - top)
                d.ellipse([x - 22, y - 14, x + 22, y + 14], fill=SAND + (255,))
        d.line([(0, top + 30), (W, top - 10)], fill=(250, 245, 230, int(200 * sand)), width=8)  # surf line
    if palms:
        palm(d, 140, top + 90, 1.0, np.sin(t * 1.3))
        palm(d, 960, top + 60, 0.8, np.sin(t * 1.1 + 1))


def jamaica(d, a=255):
    """A stylized outline of Jamaica (not to scale)."""
    pts = [(80, 760), (170, 700), (300, 690), (420, 650), (560, 640), (700, 660), (820, 700), (930, 760), (1000, 820),
           (960, 860), (860, 870), (760, 900), (640, 930), (520, 920), (400, 900), (300, 880), (190, 860), (110, 820)]
    d.polygon(pts, fill=(120, 140, 90, int(a)), outline=CREAM + (int(a),))


CORAL = (330, 676)   # Coral Spring, Trelawny: on the north coast, west of centre


def truck(d, x, y, s=1.0, load=1.0, col=ORANGE):
    d.rectangle([x - 120 * s, y - 70 * s, x + 50 * s, y], fill=col + (255,))                        # bed
    if load > 0:
        d.pieslice([x - 120 * s, y - 70 * s - 60 * s * load, x + 50 * s, y - 70 * s + 60 * s * load], 180, 360, fill=SAND + (255,))
    d.rectangle([x + 55 * s, y - 60 * s, x + 120 * s, y], fill=MUSTARD + (255,))                    # cab
    d.rectangle([x + 70 * s, y - 50 * s, x + 110 * s, y - 28 * s], fill=(60, 80, 90, 255))
    for wx in (-90, 0, 90):
        d.ellipse([x + (wx - 20) * s, y - 14 * s, x + (wx + 20) * s, y + 26 * s], fill=(30, 26, 24, 255))


# ---------------------------------------------------------------- scenes
def s_hook(t, text=True):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    beach(d, t)
    if text:  # on screen from frame 0
        d.rectangle([0, 220, W, 500], fill=(16, 12, 10, 215))
        T(d, "THEY STOLE A BEACH", 310, 104, CREAM, stroke=6)
        T(d, "JAMAICA, 2008", 430, 62, MUSTARD, stroke=4)
        if t > 2.7:  # crime tape across the sand
            k = ease_out(np.clip((t - 2.7) / 0.5, 0, 1))
            d.polygon([(0, 1060), (W * k, 1000), (W * k, 1060), (0, 1120)], fill=MUSTARD + (255,))
            for i in range(6):
                x = 90 + i * 180
                if x < W * k - 60:
                    T(d, "DO NOT CROSS", 1060 - x * 0.055, 26, (30, 24, 16), x=x, f="oswald")
    K.label(d, "ILLUSTRATION")
    return cam(img, t, 1, 0.3, 1.0 + 0.04 * min(t, 5.5) / 5.5, cy=800)


def s_map(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tr = wt("n2", 0.45)
    if t < tr:  # Jamaica, Coral Spring pulsing
        d.rectangle([60, 300, W - 60, 1180], fill=SEA + (255,))
        jamaica(d)
        for i in range(3):
            r = ((t - 5.5) * 220 + i * 120) % 360
            d.ellipse([CORAL[0] - r, CORAL[1] - r, CORAL[0] + r, CORAL[1] + r], outline=MUSTARD + (int(230 * (1 - r / 360)),), width=6)
        d.ellipse([CORAL[0] - 16, CORAL[1] - 16, CORAL[0] + 16, CORAL[1] + 16], fill=ORANGE + (255,))
        T(d, "CORAL SPRING", 520, 60, CREAM, fade(t, 5.7), x=CORAL[0] + 60, stroke=4)
        T(d, "TRELAWNY, NORTH COAST", 580, 34, MUSTARD, fade(t, 6.0), x=CORAL[0] + 60, f="oswald")
        T(d, "JAMAICA", 1080, 70, CREAM, fade(t, 5.6), stroke=3)
        K.label(d, "STYLIZED MAP")
    else:  # the planned resort, drawn as a blueprint over the beach
        beach(d, t)
        k = smoothstep(tr, tr + 1.6, t)
        for i in range(4):
            kk = np.clip(k * 4 - i, 0, 1)
            if kk <= 0:
                continue
            x0, h = 120 + i * 230, 200 + (i % 2) * 120
            y1 = 1080
            for (a0, b0, a1, b1) in ((x0, y1, x0 + 180, y1), (x0 + 180, y1, x0 + 180, y1 - h * kk),
                                     (x0 + 180, y1 - h * kk, x0, y1 - h * kk), (x0, y1 - h * kk, x0, y1)):
                n = int(np.hypot(a1 - a0, b1 - b0) / 24)
                for j in range(0, n, 2):  # dashed blueprint lines
                    u0, u1 = j / max(n, 1), (j + 1) / max(n, 1)
                    d.line([(lerp(a0, a1, u0), lerp(b0, b1, u0)), (lerp(a0, a1, u1), lerp(b0, b1, u1))], fill=CREAM + (230,), width=5)
        d.rectangle([60, 260, W - 60, 420], fill=(16, 12, 10, 210))
        T(d, "A LUXURY RESORT", 320, 76, CREAM, fade(t, tr))
        T(d, "PLANNED ON THE SAND", 390, 40, MUSTARD, fade(t, tr + 0.3), f="oswald")
        K.label(d, "ILLUSTRATION")
    return cam(img, t, 2, 0.3)


def s_vanish(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    k = smoothstep(12.3, 14.4, t)
    beach(d, t, sand=1 - k)
    T(d, "THEN THE SAND", 300, 90, CREAM, fade(t, 12.15), stroke=5)
    T(d, "DISAPPEARED", 410, 100, ORANGE, fade(t, 12.6), stroke=5)
    K.label(d, "ILLUSTRATION")
    return cam(img, t, 3, 0.3, 1.0 + 0.05 * k)


def s_trucks(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    ts = wt("n4", 0.62)
    if t < ts:  # a convoy hauling the sand away, with the count
        d.rectangle([0, 200, W, 1240], fill=(46, 38, 32, 255))
        d.rectangle([0, 980, W, 1100], fill=(70, 62, 54, 255))
        for x in range(0, W, 120):
            d.rectangle([x + ((t * 300) % 120), 1036, x + 60 + ((t * 300) % 120), 1044], fill=MUSTARD + (180,))
        for i in range(4):
            x = ((t - 14.5) * 420 + i * 330) % (W + 400) - 200
            truck(d, x, 990, 1.1)
        v = 500 * (1 - (1 - np.clip((t - 14.6) / (ts - 15.0), 0, 1)) ** 2)
        K.counter_box(d, f"~{v:,.0f}", 460, 160, MUSTARD)
        T(d, "TRUCKLOADS OF SAND", 620, 56, CREAM, stroke=3)
        T(d, "EARLY ESTIMATE", 690, 34, ORANGE, fade(t, 15.2), f="oswald")
        K.label(d, "ILLUSTRATION")
    else:  # before/after
        xs = W // 2
        for side in (0, 1):
            from PIL import Image
            sub = Image.new("RGB", (W, H), (20, 16, 14))
            sd = ImageDraw.Draw(sub, "RGBA")
            beach(sd, t, sand=1.0 if side == 0 else 0.0, palms=False)
            img.paste(sub.crop((side * xs, 0, side * xs + xs, H)), (side * xs, 0))
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([xs - 4, 200, xs + 4, 1240], fill=CREAM + (255,))
        for side, lab in ((0, "BEFORE"), (1, "AFTER")):
            T(d, lab, 300, 72, CREAM, fade(t, ts + side * 0.5), x=xs / 2 + side * xs, stroke=4)
        T(d, "THE BEST FEATURE: GONE", 520, 56, MUSTARD, fade(t, wt("n4", 0.82)), stroke=4)
        K.label(d, "ILLUSTRATION")
    return cam(img, t, 4, 0.3)


def s_motive(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    tb = wt("n5", 0.5)
    d.rectangle([0, 200, W, 1240], fill=(40, 32, 28, 255))
    cx, cy = W / 2, 820 if t < tb else 960
    d.pieslice([cx - 260, cy - 200, cx + 260, cy + 200], 180, 360, fill=SAND + (255,))          # a sand pile
    d.rectangle([cx - 260, cy - 4, cx + 260, cy + 10], fill=SAND_D + (255,))
    if t < tb:  # a price tag on the pile
        k = ease_out(smoothstep(22.95, 23.5, t))
        d.line([(cx + 120, cy - 150), (cx + 220, cy - 260)], fill=CREAM + (255,), width=4)
        d.polygon([(cx + 200, cy - 300), (cx + 380 * k + 20 * (1 - k), cy - 300), (cx + 380 * k + 20 * (1 - k), cy - 220), (cx + 200, cy - 220), (cx + 170, cy - 260)], fill=MUSTARD + (255,))
        T(d, "$$$", cy - 260, 50, (40, 28, 12), 255 * k, x=cx + 290)
        T(d, "THE MOTIVE?", 330, 110, CREAM, stroke=6)
        T(d, "SAND IS WORTH MONEY", 460, 56, MUSTARD, fade(t, wt("n5", 0.2)), stroke=3)
    else:  # where sand is valuable: construction and tourism
        T(d, "WHO WANTS SAND?", 300, 84, CREAM, stroke=5)
        for side, (lab, x) in enumerate((("CONSTRUCTION", 270), ("TOURISM", 810))):
            k = smoothstep(tb + side * 0.6, tb + side * 0.6 + 0.6, t)
            d.line([(cx, cy - 200), (lerp(cx, x, k), lerp(cy - 200, 640, k))], fill=MUSTARD + (255,), width=8)
            if k >= 1:
                if side == 0:  # a building under construction
                    d.rectangle([x - 90, 460, x + 90, 640], outline=CREAM + (255,), width=6)
                    for yy in (520, 580):
                        d.line([(x - 90, yy), (x + 90, yy)], fill=CREAM + (200,), width=4)
                    d.line([(x + 110, 640), (x + 110, 420), (x - 40, 420)], fill=ORANGE + (255,), width=8)
                else:  # a hotel beach with an umbrella
                    d.rectangle([x - 110, 600, x + 110, 650], fill=SAND + (255,))
                    d.line([(x, 600), (x, 480)], fill=CREAM + (255,), width=6)
                    d.pieslice([x - 90, 440, x + 90, 530], 180, 360, fill=ORANGE + (255,))
                T(d, lab, 700, 44, CREAM, x=x, f="oswald")
        T(d, "PER POLICE AND COURT CLAIMS", 1180, 32, CREAM, fade(t, tb + 1.4), f="oswald")
    K.label(d, "ILLUSTRATION")
    return cam(img, t, 5, 0.3)


def s_case(t):
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 200, W, 1240], fill=(30, 26, 24, 255))
    k = ease_out(smoothstep(29.75, 30.3, t))
    y0 = lerp(1300, 300, k)
    d.rounded_rectangle([110, y0 - 50, 420, y0 + 10], 14, fill=(196, 160, 96, 255))                   # folder tab
    d.rectangle([110, y0, 970, y0 + 880], fill=(206, 172, 108, 255))
    d.rectangle([150, y0 + 40, 930, y0 + 840], fill=PAPER + (255,))
    T(d, "CASE FILE", y0 + 100, 64, INKC)
    T(d, "THE STOLEN BEACH", y0 + 170, 42, ORANGE, f="oswald")
    rows = (("LOCATION", "CORAL SPRING, JAMAICA"), ("WHEN", "MAY–JULY 2008"), ("MISSING", "~500 TRUCKLOADS (EST.)"),
            ("SUSPECTED", "SOLD ON TO BUSINESSES"), ("ARRESTS", "REPORTED"), ("STATUS", "NEVER CLEARLY SOLVED"))
    for i, (key, val) in enumerate(rows):
        a = 255 * fade(t, 30.2 + i * 0.6)
        y = y0 + 270 + i * 82
        d.text((190, y), key, font=K.font("oswald", 32), fill=(120, 100, 80, int(a)), anchor="lm")
        d.text((450, y), val, font=K.font("oswald", 36), fill=INKC + (int(a),), anchor="lm")
        d.line([(190, y + 34), (890, y + 34)], fill=(200, 188, 160, int(a)), width=2)
    K.stamp(d, "UNRESOLVED", W / 2, y0 + 775, 76, RED, smoothstep(wt("n6", 0.75), wt("n6", 0.75) + 0.25, t))
    K.label(d, "ILLUSTRATION")
    return cam(img, t, 6, 0.3, 1.0 + 0.05 * smoothstep(29.7, 36.5, t), cy=700)


def s_loop(t):
    if t < 40.0:  # beachfront property for sale... beach not included
        img = K.base()
        d = ImageDraw.Draw(img, "RGBA")
        beach(d, t, sand=0.0)
        d.rectangle([520, 780, 540, 1000], fill=(96, 70, 44, 255))
        d.rectangle([340, 640, 900, 800], fill=CREAM + (255,), outline=(96, 70, 44, 255), width=6)
        T(d, "BEACHFRONT", 690, 62, INKC, x=620)
        T(d, "FOR SALE", 760, 40, ORANGE, x=620, f="oswald")
        k = smoothstep(wt("n7", 0.6), wt("n7", 0.6) + 0.3, t)
        if k > 0:
            K.stamp(d, "BEACH NOT INCLUDED", W / 2, 400, 64, RED, k)
        K.label(d, "ILLUSTRATION")
        return cam(img, t, 7, 0.3)
    img = K.to_img(s_hook(t - 40.0 + 2.0, text=False)).convert("RGB")  # the beach is back: the loop
    d = ImageDraw.Draw(img, "RGBA")
    if t < 41.2:
        d.rectangle([0, 220, W, 500], fill=(16, 12, 10, int(215 * fade(t, 40.0))))
        T(d, "THEY STOLE A BEACH", 310, 104, CREAM, fade(t, 40.0), stroke=6)
        T(d, "JAMAICA, 2008", 430, 62, MUSTARD, fade(t, 40.2), stroke=4)
    K.wordmark(d, t, 41.2)
    return K.from_img(img)


SCENES = [(0.0, 5.5, s_hook), (5.5, 12.1, s_map), (12.1, 14.5, s_vanish), (14.5, 22.9, s_trucks),
          (22.9, 29.7, s_motive), (29.7, 36.5, s_case), (36.5, DURATION + 0.01, s_loop)]


def thumbnail(out):
    """Vertical thumbnail: the emptied beach, a loaded truck driving off, and THEY STOLE A BEACH?!"""
    from common import grade, to_img
    K._init()
    img = K.base()
    d = ImageDraw.Draw(img, "RGBA")
    beach(d, 1.0, sand=0.12, y0=760, y1=1920)
    truck(d, 700, 1500, 2.2)
    for i in range(10):  # sand spilling off the back
        d.ellipse([400 - i * 30, 1420 + i * 14, 430 - i * 30, 1450 + i * 14], fill=SAND + (255,))
    d.rectangle([0, 220, W, 700], fill=(16, 12, 10, 225))
    T(d, "THEY STOLE", 360, 170, CREAM, stroke=8)
    T(d, "A BEACH?!", 560, 190, MUSTARD, stroke=8)
    d.rectangle([120, 1070, W - 120, 1170], fill=(16, 12, 10, 220))
    T(d, "~500 TRUCKLOADS OF SAND", 1120, 60, MUSTARD, stroke=3)
    K.label(d, "ILLUSTRATION", y=170)
    g = grade(K.from_img(img), 0, 0.0, keep_color=0.6, grain=0.05, flicker=0.0, dust=True)
    to_img(g).convert("RGB").save(out)


if __name__ == "__main__":
    if sys.argv[1] == "thumb":
        thumbnail(sys.argv[2])
    else:
        K.main(SCENES, DURATION, s_hook)
