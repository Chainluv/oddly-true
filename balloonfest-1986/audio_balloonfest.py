"""Audio for Balloonfest '86: narration from frame 0, an original bright, bouncy score that sours, rubbery
balloon squeaks, a release whoosh, thunder and rain, an airport alarm, a sober drone and near-silence for the
search, paper slaps for the lawsuits, a deflating slide for the loss, and a resolve into the NO WAY. wordmark."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import audiokit as AK  # noqa: E402
from balloonfest import NARR, DURATION, wt  # noqa: E402

A, SR, N = AK.setup(DURATION)


def squeak(dur=0.18, f0=700):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    f = f0 + 500 * np.sin(2 * np.pi * 6 * tt)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.hanning(n)


def build(out):
    C3, G3, E3, A2, D3 = 130.81, 196.0, 164.81, 110.0, 146.83
    music, sfx = AK.bufs()
    A.place(music, A.drone(0.0, 14.6, [C3, E3, G3], 1200, 0.28, 0.2), 0.0)
    for i in range(16):                                                            # a bouncy, cheerful arp
        f = [523.25, 659.25, 783.99, 659.25][i % 4]
        A.place(music, AK.ping(f, 0.4) * 0.08, 0.2 + i * 0.36)
    for i in range(12):
        f = [587.33, 698.46, 880.0, 698.46][i % 4]
        A.place(music, AK.ping(f, 0.4) * 0.07, 8.0 + i * 0.32)
    A.place(music, A.drone(14.6, 24.5, [A2, E3, 155.56], 500, 0.34, 0.5), 14.6)     # it sours
    A.place(music, A.drone(24.5, 31.45, [A2, D3, E3], 280, 0.32, 1.2), 24.5)        # sober
    A.place(music, A.drone(31.45, 41.0, [A2, E3, G3], 420, 0.3, 0.5), 31.45)
    A.place(music, A.drone(41.0, DURATION, [C3, E3, G3], 900, 0.3, 0.5), 41.0)
    A.place(music, A.boom(1.4) * 0.3, 0.1)
    A.place(music, A.boom(1.8) * 0.4, 42.3)

    for k in range(14):
        A.place(sfx, squeak(0.15, A.rng.uniform(500, 1100)) * 0.05, A.rng.uniform(0.2, 5.0))
    for k in range(10):
        A.place(sfx, squeak(0.12, A.rng.uniform(600, 900)) * 0.04, 8.2 + k * 0.35)
    A.place(sfx, A.whoosh(1.6) * 0.5, 11.95)                                        # the net opens
    A.place(sfx, A.boom(3.0, 40, 6) * 0.6, wt("n3", 0.38))                         # thunder
    n = int(4.0 * SR)
    A.place(sfx, A.filt(A.noise(n), "bandpass", [1500, 7000]) * 0.12 * A.env_adsr(n, 0.5, 1.0), wt("n3", 0.4))
    n = int(1.4 * SR)                                                              # airport alarm
    tt = np.arange(n) / SR
    A.place(sfx, np.sign(np.sin(2 * np.pi * 880 * tt)) * (np.sin(2 * np.pi * 2 * tt) > 0) * 0.025, wt("n4", 0.27))
    A.place(sfx, A.wind(3.0) * 0.1, 24.6)
    for k in range(9):
        A.place(sfx, A.pop() * 0.12, 31.6 + k * 0.18)                               # papers stacking
    n = int(1.6 * SR)                                                              # the deflating slide
    tt = np.arange(n) / SR
    A.place(sfx, np.sin(2 * np.pi * np.cumsum(500 - 300 * tt / 1.6) / SR) * np.linspace(0.06, 0, n), wt("n7", 0.4))
    AK.transitions(sfx, (5.35, 11.95, 18.55, 31.45, 36.8, 41.0))
    AK.mix(HERE, NARR, music, sfx, out)


if __name__ == "__main__":
    build(sys.argv[1])
