"""Audio for MJ wanting to buy Marvel: narration from frame 0, an original retro groove (muted funk bass, finger
snaps, a soft electric-piano chord stab, all synthesized), page flips, a typewriter, a headline thud, a web
'thwip' whoosh, a clapperboard clack, a stamp, a cash-register ding as the $4B counter lands, and a resolve into
the NO WAY. wordmark."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import audiokit as AK  # noqa: E402
from marvel import NARR, DURATION, wt  # noqa: E402

A, SR, N = AK.setup(DURATION)


def bass(f, dur=0.22, a=0.2):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    return np.tanh(2.2 * np.sin(2 * np.pi * f * tt)) * np.exp(-tt * 10) * a


def snap(a=0.05):
    n = int(0.06 * SR)
    return A.filt(A.noise(n), "bandpass", [1500, 5000]) * np.exp(-np.arange(n) / SR * 70) * a


def keys(fs, dur=0.5, a=0.035):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt) for f in fs) * np.exp(-tt * 5) * a


def flip(a=0.12):
    n = int(0.18 * SR)
    return A.filt(A.noise(n), "bandpass", [1200, 6000]) * np.hanning(n) * a


def build(out):
    music, sfx = AK.bufs()
    line = [73.42, 0, 73.42, 87.31, 0, 98.0, 87.31, 65.41]          # D minor funk figure
    beat = 0.25
    for k in range(int(43.4 / beat)):
        f = line[k % 8]
        if f:
            A.place(music, bass(f), 0.1 + k * beat)
        if k % 4 == 2:
            A.place(music, snap(), 0.1 + k * beat)
        if k % 16 == 0:
            A.place(music, keys([293.66, 349.23, 440.0, 523.25]), 0.1 + k * beat)
    A.place(music, A.drone(43.4, DURATION, [73.42, 110.0, 146.83, 174.61], 800, 0.3, 0.6), 43.4)
    A.place(music, A.boom(1.4) * 0.3, 0.1)
    A.place(music, A.boom(1.8) * 0.4, NARR["n10"])

    for i in range(2):
        A.place(sfx, flip(), 1.9 + i * 0.4)
    for j in range(3):
        A.place(sfx, flip(0.15), 4.25 + j * 0.6)
    A.place(sfx, A.pop() * 0.1, 6.3)                                                   # speech bubble
    A.place(sfx, A.boom(0.6, 90, 40) * 0.35, wt("n3", 0.62))                           # headline thud
    A.place(sfx, A.whoosh(0.6) * 0.22, 14.75)                                           # web
    A.place(sfx, A.clang(0.3) * 0.15, wt("n4", 0.5) + 0.35)                             # clapper clack
    A.place(sfx, A.pop() * 0.1, 20.6)
    A.place(sfx, A.pop() * 0.1, 22.0)
    for i in range(10):
        A.place(sfx, AK.tick(0.4), 25.0 + i * 0.3)                                      # typewriter
    A.place(sfx, A.boom(0.6, 140, 50) * 0.5, wt("n7", 0.55))                           # NO DEAL stamp
    for k in range(18):
        A.place(sfx, AK.tick(0.25), wt("n8", 0.45) + k * 0.12)                          # counter
    A.place(sfx, AK.ping(2093.0, 0.8) * 0.12, wt("n8", 0.95))                           # ding
    A.place(sfx, A.whoosh(0.5) * 0.18, 39.3)                                             # branches
    AK.transitions(sfx, (3.95, 7.75, 14.45, 18.9, 24.65, 30.15, 33.45, 38.05, 41.1))
    AK.mix(HERE, NARR, music, sfx, out)


if __name__ == "__main__":
    build(sys.argv[1])
