"""Cut three vertical Shorts (1080x1920) from the rendered long form, per the CLAUDE.md long-form tie-in rule.
Each Short: the 16:9 frame (cropped above the long-form subtitle band) centered over a blurred fill, a series title at
the top, big captions in the Shorts safe zone, and a closing card "FULL STORY ON THE CHANNEL" before the wordmark.
Usage: python3 cut_shorts.py long_video.mp4 long_mix.wav"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import imagine as I  # noqa: E402  (timeline, SUBS, palette, font)

SW, SH, FPS = 1080, 1920, 30
END_CARD = 3.0
CUTS = [("short-1-imagine-2045", "IMAGINE WAKING UP", "IN 2045", "o1", "o7"),
        ("short-2-the-promise", "THE PROMISE", "THAT BROKE", "w4", "w9"),
        ("short-3-a-tuesday-in-2045", "A TUESDAY", "IN 2045", "d1", "d7")]


def span(a, b):
    return I.PARA[a]["start"] - 0.3, I.PARA[b]["start"] + I.PARA[b]["dur"] + 0.6


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=f) > maxw and cur:
            lines.append(cur)
            cur = w
        else:
            cur = test
    return lines + [cur] if cur else lines


def compose(frame, t_abs, title, sub, t_rel, total):
    src = Image.fromarray(frame)
    top = src.crop((0, 0, 1920, 950))                         # drop the long-form subtitle band
    bg = src.resize((3413, 1920)).crop((1166, 0, 1166 + SW, SH))  # fill: the same frame, scaled up
    bg = bg.filter(ImageFilter.GaussianBlur(30))
    bg = Image.blend(bg, Image.new("RGB", (SW, SH), I.INK), 0.55)
    fg = top.resize((SW, int(950 * SW / 1920)))
    bg.paste(fg, (0, 560))
    d = ImageDraw.Draw(bg, "RGBA")
    d.text((SW / 2, 300), title, font=I.font("play", 82), fill=I.WHITE + (255,), anchor="mm")
    d.text((SW / 2, 400), sub, font=I.font("play", 82), fill=I.GREEN + (255,), anchor="mm")
    d.text((SW / 2, 150), "NO WAY. · IMAGINE THIS", font=I.font("oswald", 34), fill=I.GREEN + (230,), anchor="mm")
    for s0, s1, text in I.SUBS:                                # big captions, safe zone y < 1536, clear of the right edge
        if s0 <= t_abs < s1:
            f = I.font("anton", 66)
            lines = wrap(d, text.upper(), f, SW - 300)
            for i, ln in enumerate(lines[:3]):
                d.text((SW / 2, 1220 + i * 84), ln, font=f, fill=(255, 255, 255, 255), anchor="mm",
                       stroke_width=7, stroke_fill=(0, 0, 0, 255))
            break
    if t_rel > total:                                         # closing card
        k = min(1.0, (t_rel - total) / 0.4)
        d.rectangle([0, 0, SW, SH], fill=I.INK + (int(235 * k),))
        a = int(255 * k)
        d.text((SW / 2, 780), "FULL STORY", font=I.font("anton", 120), fill=I.WHITE + (a,), anchor="mm")
        d.text((SW / 2, 920), "ON THE CHANNEL", font=I.font("anton", 120), fill=I.GREEN + (a,), anchor="mm")
        if t_rel > total + 1.4:
            k2 = min(1.0, (t_rel - total - 1.4) / 0.3)
            d.text((SW / 2, 1150), "NO WAY.", font=I.font("anton", 110), fill=I.WHITE + (int(255 * k2),), anchor="mm")
            d.rectangle([SW / 2 - 150 * k2, 1220, SW / 2 + 150 * k2, 1228], fill=I.RED + (int(255 * k2),))
    return np.asarray(bg.convert("RGB"))


def main(video, mix):
    I._init()
    for name, title, sub, a, b in CUTS:
        s, e = span(a, b)
        total = e - s
        dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", f"{s:.3f}", "-t", f"{total:.3f}", "-i", video,
                                "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        tmp = os.path.join(HERE, f"_{name}.mp4")
        enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{SW}x{SH}",
                                "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                                "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        n, last = 0, None
        while True:
            buf = dec.stdout.read(1920 * 1080 * 3)
            if len(buf) < 1920 * 1080 * 3:
                break
            last = np.frombuffer(buf, np.uint8).reshape(1080, 1920, 3)
            enc.stdin.write(compose(last, s + n / FPS, title, sub, n / FPS, total).tobytes())
            n += 1
        for k in range(int(END_CARD * FPS)):                  # hold the last frame under the closing card
            enc.stdin.write(compose(last, 1e9, title, sub, total + k / FPS, total).tobytes())
        enc.stdin.close()
        enc.wait()
        out = os.path.join(HERE, f"no-way-imagine-{name}.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-ss", f"{s:.3f}", "-t", f"{total:.3f}", "-i", mix,
                        "-map", "0:v", "-map", "1:a", "-af",
                        f"apad,afade=t=out:st={total - 0.4:.2f}:d=1.2,atrim=0:{total + END_CARD:.2f},loudnorm=I=-14:TP=-1.5",
                        "-ar", "48000", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
        os.remove(tmp)
        print(name, round(total + END_CARD, 1), "s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
