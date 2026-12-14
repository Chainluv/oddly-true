"""Audio for Black Sunday: narration from frame 0, an original sparse prairie score (open fifths, a lonely
ping melody on the clear morning), a thermometer creak, birds, a rising roar of wind as the dust wall arrives,
muffled near-silence in the dark, a typewriter, a pen scratch, and a low resolve into the NO WAY. wordmark."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import audiokit as AK  # noqa: E402
from blacksunday import NARR, DURATION, wt  # noqa: E402

A, SR, N = AK.setup(DURATION)


def build(out):
    E2, B2, E3, G3, A2 = 82.41, 123.47, 164.81, 196.0, 110.0
    music, sfx = AK.bufs()
    A.place(music, A.drone(0.0, 5.5, [E2, B2, E3], 380, 0.34, 0.2), 0.0)
    A.place(music, A.drone(5.5, 10.8, [A2, E3, 220.0], 900, 0.3, 0.6), 5.5)
    for i, f in enumerate([659.25, 783.99, 880.0, 783.99, 659.25, 587.33]):       # the clear morning
        A.place(music, AK.ping(f, 1.0) * 0.1, 6.0 + i * 0.75)
    A.place(music, A.drone(10.8, 18.1, [E2, B2, 174.61], 360, 0.36, 0.4), 10.8)
    A.place(music, A.tremolo_strings(14.0, 18.1, [329.6, 349.2]) * 0.12, 14.0)
    A.place(music, A.drone(18.1, 33.7, [E2, B2, G3], 300, 0.34, 1.0), 18.1)
    A.place(music, A.drone(33.7, DURATION, [E2, B2, E3, G3], 600, 0.3, 1.0), 33.7)
    A.place(music, A.boom(1.4) * 0.35, 0.1)
    A.place(music, A.boom(1.8) * 0.4, 37.2)

    A.place(sfx, A.wind(5.5) * 0.25, 0.0)                                          # dust wind under the hook
    A.place(sfx, A.wind(5.0) * 0.05, 5.6)                                          # a gentle breeze
    A.place(sfx, A.creak(1.6, 200) * 0.18, 10.9)                                   # thermometer
    n = int(2.2 * SR)                                                              # birds: chirps
    for k in range(18):
        m = int(0.08 * SR)
        tt = np.arange(m) / SR
        f0 = A.rng.uniform(2500, 4200)
        A.place(sfx, np.sin(2 * np.pi * (f0 + 3000 * tt) * tt) * np.hanning(m) * 0.08, wt("n3", 0.2) + A.rng.uniform(0, 2.0))
    A.place(sfx, A.roar(5.0, 40, 900, 0.5) * 0.6, wt("n3", 0.38))                   # the wall arrives
    A.place(sfx, A.wind(5.8) * 0.35, 18.1)
    for k in range(int(1.9 / 0.09)):                                                 # typewriter
        A.place(sfx, AK.tick(0.35), 24.1 + k * 0.09)
    A.place(sfx, A.clang(0.6) * 0.15, wt("n5", 0.72))                               # the stamp
    for k in range(13):
        A.place(sfx, AK.tick(0.25), 28.9 + k * 0.17)                                # the day counter
    n = int(1.2 * SR)                                                              # pen scratch
    A.place(sfx, A.filt(A.noise(n), "bandpass", [2000, 6000]) * 0.06 * A.env_adsr(n, 0.05, 0.2), wt("n6", 0.45))
    A.place(sfx, A.wind(3.0) * 0.2, 34.6)
    AK.transitions(sfx, (5.5, 10.8, 18.1, 23.95, 28.8, 33.7))
    AK.mix(HERE, NARR, music, sfx, out)


if __name__ == "__main__":
    build(sys.argv[1])
