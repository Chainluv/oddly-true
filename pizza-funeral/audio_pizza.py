"""Audio for the pizza funeral: narration from frame 0, an original deadpan funeral-march-meets-lounge score (a slow
organ-like drone, a solemn bell, a dry pizzicato line that winks), wind over a March field, a factory conveyor
hum, a can creak, a stamp, shovelfuls of dirt, a crowd murmur, a gavel, a ticking counter and a resolve into the
NO WAY. wordmark."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import audiokit as AK  # noqa: E402
from pizza import NARR, DURATION, wt  # noqa: E402

A, SR, N = AK.setup(DURATION)


def organ(fs, dur, a=0.025):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(4 * np.pi * f * tt) + 0.25 * np.sin(6 * np.pi * f * tt) for f in fs)
    env = np.minimum(1, tt / 0.15) * np.minimum(1, (dur - tt) / 0.3)
    return s * env * a


def pluck(f, a=0.12):
    n = int(0.3 * SR)
    tt = np.arange(n) / SR
    return np.sin(2 * np.pi * f * tt) * np.exp(-tt * 14) * a


def thud(a=0.2):
    n = int(0.25 * SR)
    return A.filt(A.noise(n), "lowpass", 400) * np.exp(-np.arange(n) / SR * 18) * a


def build(out):
    music, sfx = AK.bufs()
    prog = [[130.81, 155.56, 196.0], [116.54, 146.83, 174.61], [103.83, 130.81, 155.56], [98.0, 123.47, 146.83]]  # Cm Bb Ab G
    for k in range(int(46.5 / 2.0)):
        A.place(music, organ(prog[k % 4], 2.0), 0.1 + k * 2.0)
    walk = [130.81, 0, 155.56, 0, 196.0, 185.0, 174.61, 0]
    for k in range(int((46.5 - 8.8) / 0.25)):
        f = walk[k % 8]
        if f and 8.8 + k * 0.25 < 46.5:
            A.place(music, pluck(f * 2, 0.07), 8.8 + k * 0.25)                      # the wink
    A.place(music, organ([130.81, 155.56, 196.0, 261.63], DURATION - 46.5, 0.03), 46.5)
    A.place(music, A.bell(196, 3.0) * 0.15, 0.1)                                      # solemn bell
    A.place(music, A.boom(1.8) * 0.35, NARR["n12"])

    w = A.wind(DURATION)
    A.place(sfx, w / (np.abs(w).max() + 1e-9) * 0.025, 0.0)
    A.place(sfx, A.boom(0.6, 120, 50) * 0.3, 3.75)                                   # NOT FOR A PERSON
    A.place(sfx, A.whoosh(0.5) * 0.18, 5.6)                                            # pizza drops in
    A.place(sfx, AK.ping(880.0, 0.5) * 0.05, 9.0)                                      # map pin
    n = int(3.0 * SR)
    A.place(sfx, A.filt(A.noise(n), "lowpass", 300) * np.hanning(n) * 0.06, 11.3)     # conveyor hum
    A.place(sfx, A.creak(1.5) * 0.12, 15.0)                                           # swelling can
    A.place(sfx, A.boom(0.6, 140, 50) * 0.45, wt("n5", 0.72) + 0.7)                  # ALL OF THEM stamp
    for i in range(8):
        A.place(sfx, thud(0.15), 22.0 + i * 0.45)                                       # boxes going in
    n = int(3.5 * SR)
    A.place(sfx, A.filt(A.noise(n), "bandpass", [200, 900]) * np.hanning(n) * 0.05, 26.5)   # murmur
    A.place(sfx, A.clang(0.3) * 0.18, 30.85)                                            # gavel
    for k in range(int(2.2 / 0.1)):
        A.place(sfx, AK.tick(0.25), 34.8 + k * 0.1)                                     # counter
    A.place(sfx, A.boom(0.8, 100, 40) * 0.35, 37.0)
    for i in range(3):
        A.place(sfx, AK.ping(1318.5, 0.3) * 0.04, 38.3 + i * 0.25)                     # glassware
    AK.transitions(sfx, (5.2, 8.55, 14.05, 21.6, 30.25, 37.95, 42.85))
    AK.mix(HERE, NARR, music, sfx, out)


if __name__ == "__main__":
    build(sys.argv[1])
