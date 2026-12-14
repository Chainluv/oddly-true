"""Shared kit for NO WAY. Shorts (1080x1920): everything the recent episodes repeated, in one place.
An episode supplies NARR/TEXT/SPOKEN/KEYWORDS and its scene functions; the kit handles captions, helpers, the
looping end (wordmark + dissolve into frame 0), the NO WAY. film grade, preview frames and the ffmpeg render.
Canvases are RGB, so ImageDraw(img, "RGBA") blends translucency properly.

    import kit as K
    K.setup(HERE, NARR, TEXT, SPOKEN, KEYWORDS)
    ... scenes use K.base(), K.T(), K.fade(), K.pop(), K.cam(), K.label(), K.wordmark() ...
    K.main(SCENES, DURATION, hook=s_hook)
"""
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

KIT = os.path.dirname(os.path.abspath(__file__))
for sub in ("bonus-army", "rap-grammy", "zanzibar-war", "molasses-flood"):
    sys.path.insert(0, os.path.join(KIT, "..", sub))
from common import W, H, FPS, font, to_img, from_img, cam2d, shake, grade, lerp, smoothstep, ease_in_out, ease_out, ease_out_back  # noqa: E402,F401
import render as mf   # noqa: E402  captions
import episode as zw  # noqa: E402  dark_bg, build_chunks
import bonus as ba    # noqa: E402  groups

AMBER, RED, CREAM = mf.AMBER, (215, 60, 45), (236, 226, 205)
PAPER, INKC = (232, 222, 196), (50, 40, 30)
NARR, DUR = {}, {}


def setup(here, narr, text, spoken, keywords):
    """Wire narration timing and captions. Voices are read from <here>/voices/<id>.wav."""
    NARR.update(narr)
    zw.LINES = [(k, ba.groups(text[k])) for k in narr]
    zw.NARR = narr
    zw.DUR = {k: sf.info(os.path.join(here, "voices", f"{k}.wav")).duration for k in narr}
    DUR.update(zw.DUR)
    zw.SPOKEN = spoken
    mf.CHUNKS = zw.build_chunks()
    mf.KEYWORDS = set(keywords)


def word_t(pid, frac):
    return NARR[pid] + DUR[pid] * frac


def base():
    return to_img(zw.DARK).convert("RGB")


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


def label(d, txt="ILLUSTRATION", x=W / 2, y=150, a=220):
    """A small honesty label (ILLUSTRATION, STYLIZED MAP, RECONSTRUCTION...) in the top safe area."""
    w = d.textlength(txt, font=font("oswald", 26)) / 2 + 20
    d.rounded_rectangle([x - w, y - 22, x + w, y + 22], 6, fill=(10, 10, 10, int(a * 0.7)), outline=CREAM + (int(a * 0.7),), width=2)
    T(d, txt, y, 26, CREAM, a, x=x, f="oswald")


def stamp(d, txt, x, y, size, col, k):
    if k <= 0:
        return
    s = 1.6 - 0.6 * k
    f = font("anton", int(size * s))
    w = d.textlength(txt, font=f)
    a = int(235 * min(1, k * 1.5))
    d.rectangle([x - w / 2 - 24, y - size * s * 0.75, x + w / 2 + 24, y + size * s * 0.75], outline=col + (a,), width=int(10 * s))
    d.text((x, y), txt, font=f, fill=col + (a,), anchor="mm")


def counter_box(d, txt, y, size=110, col=None, sub=None, a=255):
    col = col or AMBER
    d.rectangle([40, y - size * 0.8, W - 40, y + size * 0.8], fill=(12, 10, 10, int(a * 0.88)))
    T(d, txt, y, size, col, a)
    if sub:
        T(d, sub, y + size * 0.8 + 34, 40, CREAM, a, f="oswald")


def person(d, x, by, s=1.0, col=(170, 150, 130), a=255, child=False):
    s = s * (0.66 if child else 1.0)
    c = col + (int(a),)
    d.ellipse([x - 24 * s, by - 172 * s, x + 24 * s, by - 124 * s], fill=c)
    d.rounded_rectangle([x - 34 * s, by - 118 * s, x + 34 * s, by - 40 * s], int(16 * s), fill=c)
    d.rectangle([x - 26 * s, by - 50 * s, x - 6 * s, by], fill=c)
    d.rectangle([x + 6 * s, by - 50 * s, x + 26 * s, by], fill=c)


def timeline(d, x0, x1, y, years, marks, k=1.0, a=255):
    """marks = [(year, label, colour or None)]."""
    d.line([(x0, y), (x1, y)], fill=(90, 84, 74, int(a)), width=6)
    xe = lerp(x0, x1, k)
    d.line([(x0, y), (xe, y)], fill=AMBER + (int(a),), width=10)
    for yr, lab, c in marks:
        x = lerp(x0, x1, (yr - years[0]) / (years[1] - years[0]))
        if x <= xe + 1:
            c = c or CREAM
            d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=c + (int(a),))
            T(d, str(yr), y - 66, 56, c, a, x=min(max(x, 90), W - 160), stroke=3)
            for li, part in enumerate(lab.split("\n")):
                T(d, part, y + 56 + li * 36, 32, CREAM, a, x=min(max(x, 130), W - 190), f="oswald")


def wordmark(d, t, t0, cy=300):
    """The NO WAY. wordmark, slammed in at t0."""
    if t <= t0:
        return
    k2 = ease_out_back((t - t0) / 0.3, 2.5)
    f = font("anton", int(190 * k2) + 1)
    w = d.textlength("NO WAY.", font=f)
    d.rectangle([W / 2 - 360, cy - 10, W / 2 + 360, cy + 250], fill=(20, 16, 12, int(235 * min(1, k2))))
    d.text((W / 2 - w / 2, cy + 125 - 125 * k2), "NO WAY.", font=f, fill=(245, 236, 215, 255))
    d.rectangle([W / 2 - 240 * k2, cy + 225, W / 2 + 240 * k2, cy + 238], fill=RED + (255,))


# ---------------------------------------------------------------- frame loop + render
_CFG = {}
FIRST = None


def frame(idx):
    global FIRST
    scenes, duration, hook, grade_kw = _CFG["scenes"], _CFG["duration"], _CFG["hook"], _CFG["grade"]
    t = idx / FPS
    img = None
    for i, (t0, t1, fn) in enumerate(scenes):
        if t0 <= t < t1:
            img = fn(t)
            if i + 1 < len(scenes) and t > t1 - 0.25:
                k = smoothstep(t1 - 0.25, t1, t)
                img = img * (1 - k) + scenes[i + 1][2](t1) * k
            break
    if t > duration - 0.5:  # dissolve into frame 0 so a rewatch is seamless
        if FIRST is None:
            FIRST = hook(0.0)
        k = smoothstep(duration - 0.5, duration - 0.03, t)
        img = img * (1 - k) + FIRST * k
    out = grade(img, idx, t, **grade_kw)
    pil = to_img(out).convert("RGBA")
    cap = mf.caption_layer(t)
    if cap is not None:
        pil = Image.alpha_composite(pil, cap)
    return np.asarray(pil.convert("RGB")).tobytes()


def _init():
    zw.DARK = zw.dark_bg()


def main(scenes, duration, hook, grade_kw=None):
    """python3 ep.py out.mp4            -> full render
       python3 ep.py prefix f1 f2 ...   -> preview frames"""
    _CFG.update(scenes=scenes, duration=duration, hook=hook,
                grade=grade_kw or dict(keep_color=0.55, grain=0.05, flicker=0.02, dust=True))
    out = sys.argv[1]
    if len(sys.argv) > 2:
        _init()
        for fi_ in map(int, sys.argv[2:]):
            Image.frombytes("RGB", (W, H), frame(fi_)).save(f"{out}_{fi_:04d}.png")
        return
    nfr = int(duration * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
                           "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    with Pool(int(os.environ.get("JOBS", 4)), initializer=_init) as pool:
        for fb in pool.imap(frame, range(nfr), chunksize=4):
            ff.stdin.write(fb)
    ff.stdin.close()
    ff.wait()
