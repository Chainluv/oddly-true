"""Audio for Tyson's tigers: narration from frame 0, an original low, swaggering boom-bap beat (kick, snare,
sub-bass and a muted horn stab, all synthesized), a ring bell, a crowd swell, a dial tone and ring, a car
door and engine purr, cub mews, a low growl for the 400 LB readout, camera flashes, a warning tone and a
clapperboard, then a resolve into the NO WAY. wordmark."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import audiokit as AK  # noqa: E402
from tyson import NARR, DURATION, wt  # noqa: E402

A, SR, N = AK.setup(DURATION)


def kick(a=0.35):
    n = int(0.3 * SR)
    tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (45 + 80 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9) * a


def snare(a=0.12):
    n = int(0.2 * SR)
    return A.filt(A.noise(n), "bandpass", [1200, 6000]) * np.exp(-np.arange(n) / SR * 22) * a


def horn(fs, dur=0.5, a=0.04):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    s = sum(np.sign(np.sin(2 * np.pi * f * tt)) * 0.3 + np.sin(2 * np.pi * f * tt) for f in fs)
    return A.filt(s, "lowpass", 1400) * np.exp(-tt * 4) * a


def mew(f0=900, a=0.04):
    n = int(0.25 * SR)
    tt = np.arange(n) / SR
    f = f0 + 300 * np.sin(np.pi * tt / 0.25)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.hanning(n) * a


def growl(dur=1.4, a=0.2):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    s = A.filt(A.noise(n), "lowpass", 300) * (1 + 0.8 * np.sin(2 * np.pi * 28 * tt))
    return s * np.hanning(n) * a


def bell_ring(a=0.12):
    n = int(1.2 * SR)
    tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1250 * tt) + 0.5 * np.sin(2 * np.pi * 3100 * tt)) * np.exp(-tt * 3) * a


def build(out):
    music, sfx = AK.bufs()
    beat = 60 / 88
    for k in range(int(41.5 / beat)):
        t0 = 0.1 + k * beat
        if k % 4 in (0, 2) or k % 8 == 7:
            A.place(music, kick(), t0)
        if k % 4 in (1, 3):
            A.place(music, snare(), t0)
        if k % 8 == 0:
            A.place(music, AK.ping(55.0, 1.0) * 0.18, t0)
            A.place(music, horn([220.0, 261.63, 329.63]), t0 + beat * 2.5)
    A.place(music, A.drone(41.5, DURATION, [55.0, 82.41, 110.0, 130.81], 700, 0.3, 0.6), 41.5)
    A.place(music, A.boom(1.6) * 0.35, 0.1)
    A.place(music, A.boom(1.8) * 0.4, NARR["n11"])

    A.place(sfx, bell_ring(), 0.15)                                                       # ring bell
    n = int(2.0 * SR)
    A.place(sfx, A.filt(A.noise(n), "bandpass", [300, 2000]) * np.hanning(n) * 0.05, 0.5)  # crowd
    A.place(sfx, A.boom(0.5, 120, 50) * 0.25, 2.3)                                          # belt drops
    for i in range(3):
        A.place(sfx, growl(0.6, 0.1), 4.4 + i * 0.5)
    tt = np.arange(int(1.2 * SR)) / SR
    A.place(sfx, (np.sin(2 * np.pi * 350 * tt) + np.sin(2 * np.pi * 440 * tt)) * 0.02, 7.4)   # dial tone
    for i in range(2):
        tt = np.arange(int(0.8 * SR)) / SR
        A.place(sfx, (np.sin(2 * np.pi * 440 * tt) + np.sin(2 * np.pi * 480 * tt)) * 0.02, 8.8 + i * 1.4)  # ringing
    A.place(sfx, A.pop() * 0.1, 12.9)
    A.place(sfx, A.pop() * 0.1, wt("n4", 0.72))
    for i in range(3):
        A.place(sfx, mew(850 + i * 120), 17.7 + i * 0.4)
    A.place(sfx, growl(1.6, 0.25), 24.1)
    for k in range(int(2.0 / 0.1)):
        A.place(sfx, AK.tick(0.25), 24.2 + k * 0.1)
    for i in range(6):
        A.place(sfx, A.pop() * 0.07, 28.4 + i * 0.5)                                        # flashbulbs
    n = int(2.5 * SR)
    tt = np.arange(n) / SR
    A.place(sfx, A.filt(A.noise(n), "lowpass", 200) * np.hanning(n) * 0.08 + np.sin(2 * np.pi * 60 * tt) * np.hanning(n) * 0.04, 28.3)  # engine
    tt = np.arange(int(0.6 * SR)) / SR
    A.place(sfx, np.sin(2 * np.pi * 660 * tt) * np.hanning(len(tt)) * 0.05, 33.0)           # warning tone
    A.place(sfx, A.clang(0.3) * 0.15, 38.5)                                                  # clapper
    A.place(sfx, A.boom(0.6, 140, 50) * 0.45, wt("n10", 0.45))                              # NOT HIS
    AK.transitions(sfx, (3.8, 6.95, 12.4, 17.0, 20.7, 28.0, 32.6, 38.15))
    AK.mix(HERE, NARR, music, sfx, out)


if __name__ == "__main__":
    build(sys.argv[1])
