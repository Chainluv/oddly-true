"""Audio for the stolen beach: narration from frame 0, an original laid-back island-noir bed (soft steel-pan-like
bell tones over a low drone), surf and gulls, a crime-tape snap, sand trickling away, truck engines rolling past,
a ticking counter, a cash-register ding, a folder slap and a stamp, then a resolve into the NO WAY. wordmark."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import audiokit as AK  # noqa: E402
from beach import NARR, DURATION, wt  # noqa: E402

A, SR, N = AK.setup(DURATION)


def pan(f, dur=0.9, a=0.06):
    """A soft steel-pan-ish tone: fundamental plus a slightly sharp octave, quick decay."""
    n = int(dur * SR)
    tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.45 * np.sin(2 * np.pi * f * 2.01 * tt)
            + 0.15 * np.sin(2 * np.pi * f * 3.0 * tt)) * np.exp(-tt * 4.5) * a


def surf(t0, t1, a=0.05):
    n = int((t1 - t0) * SR)
    tt = np.arange(n) / SR
    swell = 0.55 + 0.45 * np.sin(2 * np.pi * tt / 5.0) ** 2
    return A.filt(A.noise(n), "lowpass", 900) * swell * a


def gull(a=0.03):
    n = int(0.45 * SR)
    tt = np.arange(n) / SR
    f = 1500 + 500 * np.sin(np.pi * tt / 0.45)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.hanning(n) * a


def engine(dur, a=0.06):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    rumble = np.sin(2 * np.pi * 38 * tt + 0.8 * np.sin(2 * np.pi * 9 * tt))
    return (A.filt(A.noise(n), "lowpass", 260) * 0.7 + rumble * 0.5) * np.hanning(n) * a


def build(out):
    music, sfx = AK.bufs()
    A.place(music, A.drone(0.0, 40.0, [55.0, 82.41, 110.0], 600, 0.25, 0.5), 0.0)
    melody = [392.0, 440.0, 523.25, 440.0, 392.0, 329.63, 293.66, 329.63]           # a lazy island figure
    beat = 0.5
    for k in range(int(39.5 / beat)):
        if k % 2 == 0 or k % 8 == 5:
            A.place(music, pan(melody[(k // 2) % 8], 0.9, 0.05), 0.1 + k * beat)
        if k % 4 == 0:
            A.place(music, pan(98.0 if (k // 8) % 2 == 0 else 87.31, 1.2, 0.07), 0.1 + k * beat)
    A.place(music, A.drone(40.0, DURATION, [55.0, 82.41, 110.0, 130.81], 700, 0.3, 0.6), 40.0)
    A.place(music, A.boom(1.4) * 0.3, 0.1)
    A.place(music, A.boom(1.8) * 0.4, wt("n8", 0.0))

    A.place(sfx, surf(0.0, 12.0), 0.0)                                                 # the beach
    A.place(sfx, surf(36.5, DURATION, 0.04), 36.5)
    for t0 in (1.2, 3.9, 8.6, 37.4):
        A.place(sfx, gull(), t0)
    A.place(sfx, A.whoosh(0.35) * 0.18, 2.7)                                            # crime tape
    A.place(sfx, AK.tick(0.6), 3.05)
    A.place(sfx, AK.ping(880.0, 0.5) * 0.05, 5.7)                                        # map pin
    n = int(2.2 * SR)                                                                    # sand trickling away
    A.place(sfx, A.filt(A.noise(n), "bandpass", [1500, 6000]) * 0.07 * np.linspace(1, 0.2, n), 12.3)
    A.place(sfx, A.boom(0.8, 90, 40) * 0.3, 14.3)
    A.place(sfx, engine(5.0, 0.08), 14.5)                                                # trucks rolling by
    for k in range(int((wt("n4", 0.62) - 14.6) / 0.12)):
        A.place(sfx, AK.tick(0.25), 14.6 + k * 0.12)                                    # counter
    A.place(sfx, A.whoosh(0.5) * 0.2, wt("n4", 0.62))                                    # before/after split
    A.place(sfx, AK.ping(2093.0, 0.8) * 0.12, 23.4)                                     # $$$ tag ding
    A.place(sfx, A.pop() * 0.1, wt("n5", 0.5) + 0.6)
    A.place(sfx, A.pop() * 0.1, wt("n5", 0.5) + 1.2)
    n = int(0.25 * SR)
    A.place(sfx, A.filt(A.noise(n), "lowpass", 1500) * np.exp(-np.arange(n) / SR * 25) * 0.3, 30.1)  # folder slap
    for i in range(6):
        A.place(sfx, AK.tick(0.35), 30.2 + i * 0.6)                                     # rows typed in
    A.place(sfx, A.boom(0.6, 140, 50) * 0.5, wt("n6", 0.75))                            # UNRESOLVED stamp
    A.place(sfx, A.boom(0.6, 140, 50) * 0.4, wt("n7", 0.6))                             # BEACH NOT INCLUDED
    AK.transitions(sfx, (5.3, 11.9, 14.3, 22.7, 29.5, 36.3, 39.8))
    AK.mix(HERE, NARR, music, sfx, out)


if __name__ == "__main__":
    build(sys.argv[1])
