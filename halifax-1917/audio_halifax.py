"""Audio for the Halifax Explosion: narration from frame 0, an original restrained, cold score, harbour ambience and
ship horns, a collision crunch, fire crackle, a clock, a huge muffled blast followed by near-silence, a low bell under
the toll, a train, and a gentle music-box resolve with the Christmas tree. Serious tone, no trailer hits."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import audiokit as AK  # noqa: E402
from halifax import NARR, DURATION, wt, T_BOOM  # noqa: E402

A, SR, N = AK.setup(DURATION)


def horn(f=140, dur=1.6):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return A.filt(np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2 * t), "lowpass", 900) * A.env_adsr(n, 0.2, 0.5)


def build(out):
    D2, A2, D3, F3, Bb2 = 73.42, 110.0, 146.83, 174.61, 116.54
    music, sfx = AK.bufs()
    A.place(music, A.drone(0.0, T_BOOM, [D2, A2, D3], 420, 0.36, 0.2), 0.0)
    A.place(music, A.tremolo_strings(12.3, T_BOOM, [293.7, 311.1]) * 0.12, 12.3)
    A.place(music, A.drone(T_BOOM + 2.0, 35.1, [D2, Bb2, F3 / 2], 320, 0.38, 2.0), T_BOOM + 2.0)
    A.place(music, A.bell(146.83, 6.0) * 0.18, 26.8)
    A.place(music, A.drone(35.1, DURATION, [D2, A2, D3, F3], 700, 0.3, 1.0), 35.1)
    for i, f in enumerate([587.33, 698.46, 880.0, 783.99, 698.46, 587.33]):     # music-box resolve
        A.place(music, AK.ping(f * 2, 1.2) * 0.12, 35.4 + i * 0.9)
    A.place(music, A.boom(1.4) * 0.35, 0.1)
    A.place(music, A.boom(1.8) * 0.4, 42.3)
    music *= np.interp(A.T(N), [0, T_BOOM - 0.05, T_BOOM, T_BOOM + 2.5, T_BOOM + 4.0, DURATION], [1, 1, 0, 0, 1, 1])[:, None]

    A.place(sfx, A.wind(12.0) * 0.08, 0.0)                                       # harbour wind
    A.place(sfx, horn(120, 2.0) * 0.35, 0.6)
    for k in range(10):
        A.place(sfx, A.pop() * 0.05, wt("n2", 0.42) + k * 0.22)                   # crates
    A.place(sfx, A.clang(1.6) * 0.3, 14.9)                                        # collision
    A.place(sfx, A.creak(1.2, 280) * 0.25, 15.0)
    n = int(4.5 * SR)                                                             # fire crackle
    cr = np.zeros(n)
    cr[A.rng.integers(0, n, 400)] = A.rng.uniform(-1, 1, 400)
    A.place(sfx, A.filt(cr, "bandpass", [800, 5000]) * 0.4 + A.filt(A.noise(n), "lowpass", 300) * 0.15, wt("n3", 0.42))
    for k in range(4):
        A.place(sfx, AK.tick(0.45), 19.9 + k * 0.4)                               # the clock
    A.place(sfx, A.boom(5.0, 60, 18) * 1.0, T_BOOM)                               # the blast
    A.place(sfx, A.roar(3.0, 50, 800, 0.4) * 0.5, T_BOOM + 0.05)
    n = int(2.5 * SR)                                                             # ringing aftermath
    A.place(sfx, np.sin(2 * np.pi * 3800 * np.arange(n) / SR) * np.linspace(0.04, 0, n), T_BOOM + 0.3)
    n = int(3.6 * SR)                                                             # relief train
    tt = np.arange(n) / SR
    chug = A.filt(A.noise(n), "lowpass", 600) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 3.0 * tt))) * A.env_adsr(n, 0.5, 0.8)
    A.place(sfx, chug * 0.3, 31.2)
    A.place(sfx, horn(300, 0.8) * 0.15, 33.6)
    AK.transitions(sfx, (3.4, 12.0, 19.8, 31.0, 35.1))
    AK.mix(HERE, NARR, music, sfx, out)


if __name__ == "__main__":
    build(sys.argv[1])
