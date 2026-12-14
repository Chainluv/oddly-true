"""Audio for Hatshepsut: narration from frame 0, an original score in a Phrygian-flavoured mode (open drone,
plucked ping melody, frame-drum pulse), desert wind, chisel strikes, a stone shatter, scratching, a low
mystery pad for the culprit, a wooden box, a tooth click, a stamp, and a resolve into the NO WAY. wordmark."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import audiokit as AK  # noqa: E402
from hatshepsut import NARR, DURATION, wt  # noqa: E402

A, SR, N = AK.setup(DURATION)


def chisel(a=0.3):
    n = int(0.12 * SR)
    tt = np.arange(n) / SR
    return (A.filt(A.noise(n), "bandpass", [2000, 7000]) * np.exp(-tt * 40) + np.sin(2 * np.pi * 2400 * tt) * np.exp(-tt * 60) * 0.5) * a


def drum(a=0.3):
    n = int(0.3 * SR)
    tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (90 + 60 * np.exp(-tt * 20)) * tt) * np.exp(-tt * 12) * a


def build(out):
    E2, B2, E3, F3, A2 = 82.41, 123.47, 164.81, 174.61, 110.0
    music, sfx = AK.bufs()
    A.place(music, A.drone(0.0, 20.4, [E2, B2, E3], 500, 0.32, 0.2), 0.0)
    for i, f in enumerate([329.63, 349.23, 392.0, 440.0, 392.0, 349.23, 329.63, 293.66] * 2):   # plucked melody
        A.place(music, AK.ping(f, 0.7) * 0.07, 5.2 + i * 0.85)
    for k in range(int(15.0 / 0.6)):
        A.place(music, drum(0.12 if k % 2 else 0.2), 5.2 + k * 0.6)
    A.place(music, A.drone(20.4, 34.35, [E2, F3 / 2, B2], 360, 0.36, 0.5), 20.4)
    A.place(music, A.tremolo_strings(28.3, 34.3, [329.6, 349.2]) * 0.1, 28.3)
    A.place(music, A.drone(34.35, DURATION, [E2, B2, E3, 196.0], 650, 0.3, 0.8), 34.35)
    A.place(music, A.boom(1.4) * 0.3, 0.1)
    A.place(music, A.boom(1.8) * 0.4, 46.2)

    A.place(sfx, A.wind(5.0) * 0.1, 0.0)
    for k in range(6):
        A.place(sfx, chisel(0.25), 2.7 + k * 0.38)                                    # hook chisel strikes
    A.place(sfx, A.boom(1.2, 120, 40) * 0.5, wt("n4", 0.27) + 0.3)                   # the shatter
    n = int(1.0 * SR)
    A.place(sfx, A.filt(A.noise(n), "bandpass", [1000, 6000]) * 0.3 * np.exp(-np.arange(n) / SR * 4), wt("n4", 0.27) + 0.32)
    for k in range(8):
        A.place(sfx, chisel(0.22), wt("n4", 0.55) + k * 0.18)                          # name chiseled
    A.place(sfx, A.clang(0.6) * 0.1, wt("n4", 0.78))
    A.place(sfx, A.creak(1.0, 240) * 0.2, 34.5)                                       # the box
    n = int(0.06 * SR)
    A.place(sfx, np.sin(2 * np.pi * 3000 * np.arange(n) / SR) * np.hanning(n) * 0.2, wt("n6", 0.45) + 1.4)   # tooth click
    A.place(sfx, A.boom(0.6, 140, 50) * 0.5, wt("n6", 0.78))                         # DISPUTED stamp
    AK.transitions(sfx, (5.05, 12.1, 20.4, 28.3, 34.35, 42.35))
    AK.mix(HERE, NARR, music, sfx, out)


if __name__ == "__main__":
    build(sys.argv[1])
