"""Audio for Tambora / 1816: narration from frame 0, an original cold, wintry score (thin high strings, a
music-box chill), wind and snow hush, a huge eruption with distant cannon-like booms, a low ash-veil drone,
rain on a villa, a crackling candle, a quill scratch, a thunderclap for FRANKENSTEIN, and a resolve into the
NO WAY. wordmark."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import audiokit as AK  # noqa: E402
from tambora import NARR, DURATION, wt  # noqa: E402

A, SR, N = AK.setup(DURATION)


def build(out):
    A2, E3, C3, G3, D3 = 110.0, 164.81, 130.81, 196.0, 146.83
    music, sfx = AK.bufs()
    A.place(music, A.drone(0.0, 5.3, [A2, E3, 220.0], 800, 0.3, 0.2), 0.0)
    for i, f in enumerate([880.0, 783.99, 659.25, 587.33, 659.25]):                # a music-box chill
        A.place(music, AK.ping(f, 1.0) * 0.08, 0.4 + i * 0.9)
    A.place(music, A.drone(5.3, 15.0, [A2, 155.56, E3], 340, 0.36, 0.4), 5.3)
    A.place(music, A.drone(15.0, 28.65, [A2, C3, E3], 420, 0.34, 1.0), 15.0)
    A.place(music, A.tremolo_strings(23.4, 28.6, [659.3, 698.5]) * 0.08, 23.4)
    A.place(music, A.drone(28.65, 39.5, [D3 / 2, A2, D3], 360, 0.34, 0.6), 28.65)
    A.place(music, A.drone(39.5, DURATION, [A2, E3, 220.0, 261.63], 700, 0.3, 1.0), 39.5)
    A.place(music, A.boom(1.4) * 0.3, 0.1)
    A.place(music, A.boom(1.8) * 0.4, 44.5)

    A.place(sfx, A.wind(5.3) * 0.14, 0.0)                                           # winter wind
    A.place(sfx, A.boom(4.0, 60, 16) * 0.9, 8.1)                                     # the eruption
    A.place(sfx, A.roar(3.0, 60, 900, 0.5) * 0.4, 8.15)
    for k in range(4):                                                              # distant "cannon fire"
        A.place(sfx, A.filt(A.boom(1.0, 70, 30), "lowpass", 300) * 0.35, wt("n2", 0.45) + k * 0.9)
    n = int(5.0 * SR)                                                               # ash veil hiss
    A.place(sfx, A.filt(A.noise(n), "lowpass", 900) * 0.05 * A.env_adsr(n, 1.0, 1.5), wt("n3", 0.37))
    A.place(sfx, A.wind(5.0) * 0.16, 23.45)
    A.place(sfx, A.clang(0.6) * 0.12, wt("n4", 0.58))                                # CROPS FAILED stamp
    n = int(3.4 * SR)                                                               # rain on the villa
    A.place(sfx, A.filt(A.noise(n), "bandpass", [1500, 7000]) * 0.1 * A.env_adsr(n, 0.4, 0.6), 28.7)
    n = int(3.0 * SR)                                                               # candle crackle
    cr = np.zeros(n)
    cr[A.rng.integers(0, n, 80)] = A.rng.uniform(-1, 1, 80)
    A.place(sfx, A.filt(cr, "bandpass", [1000, 5000]) * 0.25, wt("n5", 0.55))
    n = int(2.5 * SR)                                                               # quill scratch
    A.place(sfx, A.filt(A.noise(n), "bandpass", [3000, 8000]) * 0.04 * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 5 * np.arange(n) / SR))), 35.0)
    A.place(sfx, A.boom(2.0, 80, 30) * 0.5, wt("n6", 0.72))                         # thunder for FRANKENSTEIN
    A.place(sfx, A.wind(3.3) * 0.12, 42.7)
    AK.transitions(sfx, (5.3, 15.0, 23.45, 28.65, 34.9, 39.5, 42.7))
    AK.mix(HERE, NARR, music, sfx, out)


if __name__ == "__main__":
    build(sys.argv[1])
