"""Audio for the Greenbrier bunker: narration from frame 0 over Cold War-inspired music (a low brass-like drone,
a slow snare-ish pulse, a two-note civil-defence motif). A switch hum as the bunker lights come on, concrete
thuds as it is built, counter ticks for 535, a heavy blast-door slide, TV static, a newspaper whoosh and stamp,
footsteps for the tour, then a swell into the NO WAY. wordmark."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import audiokit as AK  # noqa: E402
from greenbrier import NARR, DURATION, wt  # noqa: E402

A, SR, N = AK.setup(DURATION)


def snare(a=0.03):
    n = int(0.12 * SR)
    return A.filt(A.noise(n), "bandpass", [1500, 6000]) * np.exp(-np.arange(n) / SR * 35) * a


def brass(f, dur, a=0.05):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * h * tt) / h for h in (1, 2, 3, 4))
    env = np.minimum(1, tt / 0.15) * np.minimum(1, (dur - tt) / 0.4)
    return A.filt(x, "lowpass", 1800) * env * a


def build(out):
    music, sfx = AK.bufs()
    A.place(music, A.drone(0.0, NARR["n10"], [73.42, 110.0, 146.83], 800, 0.2, 0.4), 0.0)
    for k in range(int(NARR["n10"] / 0.75)):                                  # march-like pulse
        A.place(music, snare(0.03 if k % 4 else 0.05), 0.4 + k * 0.75)
    for k, (f, t0) in enumerate([(293.66, 0.5), (220.0, 2.0), (293.66, 10.4), (220.0, 11.9), (293.66, 19.9),
                                 (220.0, 21.4), (293.66, 30.3), (220.0, 31.8), (293.66, 38.9), (220.0, 40.4)]):
        A.place(music, brass(f, 1.4), t0)
    n = int(2.5 * SR)
    A.place(sfx, np.sin(2 * np.pi * 60 * np.arange(n) / SR) * np.linspace(0, 0.03, n), 0.0)   # lights hum
    tsw = wt("n2", 0.45)
    for k in range(5):
        A.place(sfx, A.boom(0.5, 90, 50) * 0.15, tsw + k * 0.45)               # concrete pours
    A.place(sfx, A.boom(0.8, 90, 40) * 0.28, tsw + 2.0)                       # 1962
    for k in range(int((wt("n3", 0.55) - 10.5) / 0.08)):
        A.place(sfx, AK.tick(0.12), 10.5 + k * 0.08)                          # 535 counter
    A.place(sfx, A.boom(0.8, 80, 40) * 0.3, wt("n3", 0.82))                   # NUCLEAR SHELTER
    for tt in (16.1, wt("n4", 0.2), wt("n4", 0.5)):
        A.place(sfx, A.whoosh(0.4) * 0.12, tt)
    tdoor = wt("n5", 0.7)
    A.place(sfx, A.creak(1.0, 70, 20, 40) * 0.12, tdoor)                      # the heavy slide
    A.place(sfx, A.boom(1.4, 50, 25) * 0.35, tdoor + 0.8)
    n = int(3.6 * SR)
    A.place(sfx, A.filt(A.noise(n), "bandpass", [2000, 7000]) * 0.012, 26.4)  # TV static
    A.place(sfx, A.boom(0.7, 100, 50) * 0.28, wt("n6", 0.75))                 # COVER STORY
    for k in range(int((wt("n7", 0.55) - 30.6) / 0.12)):
        A.place(sfx, AK.tick(0.15), 30.6 + k * 0.12)                          # years ticking
    A.place(sfx, A.whoosh(0.7) * 0.18, wt("n7", 0.55))
    A.place(sfx, A.boom(0.8, 90, 45) * 0.3, wt("n7", 0.9))                    # EXPOSED
    for k in range(8):
        A.place(sfx, A.filt(A.noise(int(0.06 * SR)), "bandpass", [300, 2000]) * 0.04, 36.5 + k * 0.3)
    n = int((NARR["n10"] - 41.0) * SR)
    A.place(sfx, A.filt(A.noise(n), "lowpass", 500) * np.linspace(0, 1, n) ** 2 * 0.1, 41.0)
    A.place(music, A.boom(1.8) * 0.35, NARR["n10"])
    A.place(music, A.drone(NARR["n10"], DURATION, [73.42, 146.83, 220.0], 900, 0.2, 0.6), NARR["n10"])
    AK.transitions(sfx, (4.45, 10.35, 16.05, 19.9, 26.25, 30.25, 36.45, 38.9))
    AK.mix(HERE, NARR, music, sfx, out)


if __name__ == "__main__":
    build(sys.argv[1])
