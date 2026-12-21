"""Audio for James Edward West: narration from frame 0 over warm music (a major-key pad, gentle plucked
electric-piano-like notes, a soft pulse). A mic-tap thump on the hook, a map whoosh, lab hum, sound-wave
shimmer on the cross-section, ticks for the counters, device pops, then a warm swell into the NO WAY. wordmark."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import audiokit as AK  # noqa: E402
from west import NARR, DURATION, wt  # noqa: E402

A, SR, N = AK.setup(DURATION)


def ep(f, dur=1.4, a=0.035):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 6)
    return x * np.exp(-tt * 2.6) * a


def build(out):
    music, sfx = AK.bufs()
    chords = [[130.81, 164.81, 196.0], [110.0, 130.81, 164.81], [87.31, 110.0, 130.81], [98.0, 123.47, 146.83]]
    bar = 2.4
    for k in range(int(NARR["n10"] / bar) + 1):
        c = chords[k % 4]
        t0 = k * bar
        A.place(music, A.drone(t0, t0 + bar + 0.3, c, 1100, 0.12, 0.3), t0)
        for j, f in enumerate([c[0] * 2, c[2] * 2, c[1] * 2, c[2] * 2]):
            A.place(music, ep(f), t0 + j * 0.6)
    A.place(sfx, A.boom(0.5, 120, 60) * 0.15, 0.05)                          # a mic tap
    A.place(sfx, A.whoosh(0.6) * 0.12, 9.5)
    n = int((13.55 - wt("n3", 0.55)) * SR)
    A.place(sfx, np.sin(2 * np.pi * 120 * np.arange(n) / SR) * 0.012, wt("n3", 0.55))    # lab hum
    A.place(sfx, A.boom(0.8, 90, 45) * 0.25, 13.65)                           # 1962
    for k in range(10):
        A.place(sfx, AK.ping(1318.5 + 40 * k, 0.6) * 0.08, 14.2 + k * 0.5)    # sound-wave shimmer
    for frac in (0.55, 0.62, 0.7):
        A.place(sfx, A.pop() * 0.2, wt("n4", frac))
    for k in range(int((wt("n5", 0.35) - 21.4) / 0.07)):
        A.place(sfx, AK.tick(0.12), 21.4 + k * 0.07)                          # 90% counter
    for frac in (0.0, 0.28, 0.55, 0.75):
        A.place(sfx, A.pop() * 0.22, wt("n6", frac) - 0.1)
    for k in range(int((wt("n7", 0.6) - 31.4) / 0.05)):
        A.place(sfx, AK.tick(0.1), 31.4 + k * 0.05)                           # billions
    A.place(sfx, A.boom(0.8, 90, 45) * 0.22, wt("n7", 0.6))
    n = int((NARR["n10"] - 37.6) * SR)
    A.place(sfx, A.filt(A.noise(n), "lowpass", 700) * np.linspace(0, 1, n) ** 2 * 0.07, 37.6)
    A.place(music, A.boom(1.8) * 0.3, NARR["n10"])
    A.place(music, A.drone(NARR["n10"], DURATION, [130.81, 196.0, 261.63, 329.63], 1200, 0.22, 0.6), NARR["n10"])
    AK.transitions(sfx, (4.3, 9.35, 13.55, 21.25, 27.7, 31.35, 34.45, 37.5))
    AK.mix(HERE, NARR, music, sfx, out)


if __name__ == "__main__":
    build(sys.argv[1])
