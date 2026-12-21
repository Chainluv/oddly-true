"""Audio for Allensworth: narration from frame 0, an original warm, soulful instrumental (electric-piano seventh
chords, a round upright-style bass, soft brushed backbeat, all synthesized), gentle chimes on the timeline,
hammer taps as the town assembles, a dry wind for the water shortage, and a resolve into the NO WAY. wordmark."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import audiokit as AK  # noqa: E402
from allensworth import NARR, DURATION, wt  # noqa: E402

A, SR, N = AK.setup(DURATION)


def ep(fs, dur=1.6, a=0.03):
    """Electric-piano-ish chord: sine + bell partial with tremolo and soft decay."""
    n = int(dur * SR)
    tt = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * f * 3.0 * tt) * np.exp(-tt * 6) for f in fs)
    return s * (1 + 0.15 * np.sin(2 * np.pi * 5 * tt)) * np.exp(-tt * 1.4) * a


def ubass(f, dur=0.5, a=0.16):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.2 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 5) * a


def brush(a=0.02):
    n = int(0.12 * SR)
    return A.filt(A.noise(n), "bandpass", [2000, 8000]) * np.exp(-np.arange(n) / SR * 25) * a


def tap(a=0.12):
    n = int(0.08 * SR)
    tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 900 * tt) * 0.5 + A.filt(A.noise(n), "bandpass", [600, 3000])) * np.exp(-tt * 60) * a


def build(out):
    music, sfx = AK.bufs()
    chords = [([130.81, 164.81, 196.0, 246.94], 65.41), ([110.0, 130.81, 164.81, 196.0], 55.0),
              ([87.31, 110.0, 130.81, 164.81], 43.65), ([98.0, 123.47, 146.83, 174.61], 49.0)]   # Cmaj7 Am7 Fmaj7 G7
    bar = 2.4
    for k in range(int(47.0 / bar)):
        ch, root = chords[k % 4]
        A.place(music, ep(ch, 2.3), 0.1 + k * bar)
        for b in range(4):
            A.place(music, ubass(root * (1.5 if b == 2 else 1.0)), 0.1 + k * bar + b * bar / 4)
            if b % 2 == 1:
                A.place(music, brush(), 0.1 + k * bar + b * bar / 4)
    A.place(music, ep([130.81, 164.81, 196.0, 246.94, 293.66], 3.0, 0.04), 47.0)
    A.place(music, A.drone(47.0, DURATION, [65.41, 98.0, 130.81, 164.81], 800, 0.25, 0.6), 47.0)
    A.place(music, A.boom(1.4) * 0.22, 0.1)
    A.place(music, A.boom(1.8) * 0.35, NARR["n11"])

    for t0 in (8.8, wt("n3", 0.22), wt("n3", 0.42)):
        A.place(sfx, AK.ping(784.0, 1.2) * 0.05, t0)                                     # timeline chimes
    A.place(sfx, AK.ping(1046.5, 1.5) * 0.06, wt("n3", 0.66))                            # the rank
    A.place(sfx, A.whoosh(0.8) * 0.15, 17.6)                                              # the journey west
    for i in range(5):
        A.place(sfx, AK.ping(523.25 + i * 65, 0.6) * 0.04, 21.0 + i * 0.3)               # founders
    for k in range(int(2.3 / 0.12)):
        A.place(sfx, AK.tick(0.2), 27.35 + k * 0.12)                                       # acres filling
    for _, _, dt in ((0, 0, 0.0), (0, 0, 0.5), (0, 0, 1.0), (0, 0, 1.5), (0, 0, 2.0)):
        for j in range(3):
            A.place(sfx, tap(), 30.5 + dt + j * 0.12)                                      # buildings go up
    n = int(3.0 * SR)
    A.place(sfx, A.filt(A.noise(n), "bandpass", [300, 1500]) * np.hanning(n) * 0.04, 34.3)  # dry wind
    A.place(sfx, A.boom(0.5, 120, 50) * 0.25, 38.4)                                       # park sign
    AK.transitions(sfx, (5.85, 8.42, 17.02, 20.38, 27.0, 30.21, 38.05, 41.92))
    AK.mix(HERE, NARR, music, sfx, out)


if __name__ == "__main__":
    build(sys.argv[1])
