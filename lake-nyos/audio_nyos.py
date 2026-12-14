"""Audio for Lake Nyos: narration from frame 0, an original quiet, eerie score (night insects, a low drone),
deep bubbling, a muffled rumbling burst, a cold airy hiss for the gas cloud, then near-silence and a low bell
for the toll, a slow drip for the red lake, a fountain hiss for the pipes, and a resolve into the wordmark.
Serious tone, no trailer hits."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import audiokit as AK  # noqa: E402
from nyos import NARR, DURATION, wt  # noqa: E402

A, SR, N = AK.setup(DURATION)


def crickets(dur, a=0.02):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    return np.sin(2 * np.pi * 4300 * tt) * (np.sin(2 * np.pi * 28 * tt) > 0.3) * (np.sin(2 * np.pi * 0.7 * tt) > 0) * a


def bubbles(dur, rate=8):
    out = np.zeros(int(dur * SR))
    for k in range(int(dur * rate)):
        m = int(0.06 * SR)
        tt = np.arange(m) / SR
        f = A.rng.uniform(200, 600)
        s = np.sin(2 * np.pi * (f + 2000 * tt) * tt) * np.exp(-tt * 60)
        i = int(A.rng.uniform(0, dur - 0.1) * SR)
        out[i:i + m] += s
    return out


def build(out):
    D2, A2, F2, E2, C3 = 73.42, 110.0, 87.31, 82.41, 130.81
    music, sfx = AK.bufs()
    A.place(music, A.drone(0.0, 12.5, [D2, A2, 146.83], 380, 0.34, 0.2), 0.0)
    A.place(music, A.tremolo_strings(8.0, 12.5, [293.7, 311.1]) * 0.1, 8.0)
    A.place(music, A.drone(12.5, 18.8, [D2, F2 * 2, 155.56], 300, 0.36, 0.4), 12.5)
    A.place(music, A.drone(20.0, 30.3, [D2, A2, F2 * 2], 260, 0.32, 1.5), 20.0)
    A.place(music, A.bell(146.83, 6.0) * 0.18, wt("n4", 0.55))
    A.place(music, A.drone(30.3, DURATION, [D2, A2, 146.83, 174.61], 600, 0.3, 1.0), 30.3)
    A.place(music, A.boom(1.4) * 0.3, 0.1)
    A.place(music, A.boom(1.8) * 0.4, 41.25)
    music *= np.interp(A.T(N), [0, 18.8, 19.2, 20.5, DURATION], [1, 1, 0.2, 1, 1])[:, None]

    A.place(sfx, crickets(5.2), 0.0)
    A.place(sfx, bubbles(4.8, 6) * 0.08, 7.7)
    A.place(sfx, A.boom(3.0, 50, 20) * 0.6, 12.6)                                   # the lake bursts
    A.place(sfx, A.roar(2.5, 80, 1200, 0.4) * 0.3, 12.7)
    n = int(4.0 * SR)                                                              # the gas hissing downhill
    A.place(sfx, A.filt(A.noise(n), "bandpass", [300, 2500]) * 0.1 * A.env_adsr(n, 1.0, 1.5), wt("n3", 0.4))
    A.place(sfx, crickets(2.5, 0.012), 18.8)                                        # then the insects stop
    for k in range(4):
        A.place(sfx, AK.ping(1400, 0.6) * 0.05, 27.0 + k * 0.8)                     # slow drips
    A.place(sfx, bubbles(2.5, 4) * 0.06, 30.4)
    n = int(4.2 * SR)                                                              # the fountain
    A.place(sfx, A.filt(A.noise(n), "bandpass", [1200, 6000]) * 0.07 * A.env_adsr(n, 0.4, 1.0), wt("n6", 0.32))
    A.place(sfx, crickets(6.0, 0.015), 37.1)
    AK.transitions(sfx, (5.2, 12.5, 18.8, 26.5, 30.3, 37.1))
    AK.mix(HERE, NARR, music, sfx, out)


if __name__ == "__main__":
    build(sys.argv[1])
