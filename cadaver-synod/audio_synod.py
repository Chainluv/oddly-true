"""Audio for the Cadaver Synod: narration from frame 0, an original dark, medieval score (an organ-like drone,
a low choir pad, a tolling bell), torch crackle, a creaking coffin and spade, a gavel-like slam for GUILTY,
a tearing strike for VOID, a river splash, a crowd murmur, iron bars, flip-flop stamps for the verdicts,
and a resolve into the NO WAY. wordmark."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import audiokit as AK  # noqa: E402
from synod import NARR, DURATION, wt  # noqa: E402

A, SR, N = AK.setup(DURATION)


def crackle(dur, n=200, a=0.2):
    m = int(dur * SR)
    cr = np.zeros(m)
    cr[A.rng.integers(0, m, n)] = A.rng.uniform(-1, 1, n)
    return A.filt(cr, "bandpass", [800, 5000]) * a


def build(out):
    D2, A2, D3, F3, Bb2, C3 = 73.42, 110.0, 146.83, 174.61, 116.54, 130.81
    music, sfx = AK.bufs()
    A.place(music, A.drone(0.0, 18.4, [D2, A2, D3, F3], 520, 0.34, 0.2), 0.0)
    A.place(music, A.bell(146.83, 5.0) * 0.16, 0.2)
    A.place(music, A.drone(18.4, 26.3, [D2, Bb2, D3], 400, 0.36, 0.3), 18.4)
    A.place(music, A.tremolo_strings(21.0, 26.3, [293.7, 311.1]) * 0.1, 21.0)
    A.place(music, A.drone(26.3, 37.05, [D2, A2, C3 * 2], 360, 0.34, 0.5), 26.3)
    A.place(music, A.drone(37.05, DURATION, [D2, A2, D3, F3], 650, 0.3, 0.8), 37.05)
    A.place(music, A.bell(146.83, 5.0) * 0.14, 37.1)
    A.place(music, A.boom(1.4) * 0.3, 0.1)
    A.place(music, A.boom(1.8) * 0.4, 41.05)

    A.place(sfx, crackle(5.2), 0.0)
    A.place(sfx, A.creak(1.6, 220) * 0.25, 7.7)                                     # the coffin
    A.place(sfx, A.filt(A.noise(int(0.4 * SR)), "lowpass", 900) * 0.25, 7.6)        # the spade
    A.place(sfx, crackle(7.7, 260, 0.15), 10.7)
    A.place(sfx, A.boom(0.9, 120, 40) * 0.7, 18.55)                                  # GUILTY slam
    n = int(0.4 * SR)                                                                # VOID: a tearing strike
    A.place(sfx, A.filt(A.noise(n), "bandpass", [1500, 6000]) * 0.2 * np.linspace(1, 0, n), wt("n4", 0.2))
    A.place(sfx, A.clang(0.7) * 0.15, wt("n4", 0.2) + 0.3)
    A.place(sfx, A.whoosh(0.5) * 0.3, wt("n4", 0.38) + 1.0)                          # the fingers
    n = int(1.2 * SR)                                                                # the splash
    A.place(sfx, A.filt(A.noise(n), "bandpass", [400, 4000]) * 0.4 * A.env_adsr(n, 0.01, 0.8), wt("n4", 0.72) + 0.8)
    n = int(2.2 * SR)                                                                # the crowd
    A.place(sfx, A.filt(A.noise(n), "bandpass", [200, 900]) * 0.15 * A.env_adsr(n, 0.4, 0.6), 26.4)
    A.place(sfx, A.clang(1.2) * 0.25, wt("n5", 0.45))                                # iron bars
    for tt in (31.3, wt("n6", 0.45)):
        A.place(sfx, A.boom(0.6, 140, 50) * 0.5, tt)                                 # verdict stamps
    AK.transitions(sfx, (5.2, 10.7, 18.4, 26.3, 31.15, 37.05))
    AK.mix(HERE, NARR, music, sfx, out)


if __name__ == "__main__":
    build(sys.argv[1])
