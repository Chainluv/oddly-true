"""Audio for Project Azorian: narration from frame 0 over a low, atmospheric Cold War score (a dark minor drone,
slow sonar pings). Sonar under the map, pressure creaks on the dive, a cable winch for the claw, a metallic snap
and a deep boom when the claw fails, a typewriter-like clatter for the newspaper, a stamp thud on the memo,
then a swell into the NO WAY. wordmark."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import audiokit as AK  # noqa: E402
from azorian import NARR, DURATION, wt  # noqa: E402

A, SR, N = AK.setup(DURATION)


def winch(dur, a=0.05):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    hum = np.sin(2 * np.pi * 70 * tt) * 0.5 + A.filt(A.noise(n), "bandpass", [200, 900]) * 0.6
    return hum * (0.7 + 0.3 * np.sin(2 * np.pi * 6 * tt)) * a


def build(out):
    music, sfx = AK.bufs()
    A.place(music, A.drone(0.0, NARR["n10"], [55.0, 82.41, 110.0, 130.81], 700, 0.22, 0.5), 0.0)
    A.place(music, A.drone(12.2, 22.35, [164.81, 196.0], 1400, 0.06, 0.3), 12.2)
    for k in range(int(NARR["n10"] / 3.2)):                                   # slow sonar pings
        A.place(music, AK.ping(1046.5 if k % 2 else 880.0, 1.6) * 0.5, 0.6 + k * 3.2)
    A.place(sfx, A.boom(1.2, 70, 35) * 0.25, 2.5)                             # 1974 stamp
    A.place(sfx, A.boom(1.0, 80, 40) * 0.25, 5.9)                             # 1968
    for k in range(3):
        A.place(sfx, A.whoosh(0.4) * 0.12, wt("n2", 0.72) + k * 0.15)
    A.place(sfx, A.creak(2.0, 160) * 0.07, 13.5)                              # pressure on the dive
    A.place(sfx, A.creak(1.8, 120) * 0.07, 15.2)
    A.place(sfx, A.whoosh(0.8) * 0.15, 16.8)                                  # ship sails in
    A.place(sfx, A.boom(0.8, 90, 40) * 0.28, wt("n4", 0.52))                  # COVER STORY
    A.place(sfx, winch(wt("n5", 0.52) - 22.4), 22.4)                          # claw descends
    A.place(sfx, A.clang() * 0.25, wt("n5", 0.52))                            # grabbed
    A.place(sfx, winch(27.9 - wt("n5", 0.8), 0.07), wt("n5", 0.8))            # lifting
    tf = wt("n6", 0.12)
    A.place(sfx, A.clang() * 0.35, tf)                                        # the claw fails
    A.place(sfx, A.boom(2.0, 55, 25) * 0.4, tf + 0.1)
    A.place(sfx, A.creak(1.5, 300, 40, 90) * 0.1, tf + 0.2)
    for k in range(10):                                                       # press clatter
        A.place(sfx, AK.tick(0.3), 33.0 + k * 0.11)
    A.place(sfx, A.boom(0.7, 100, 50) * 0.3, wt("n7", 0.7))                   # EXPOSED
    for i in range(9):
        A.place(sfx, A.whoosh(0.15) * 0.05, 36.95 + i * 0.12)                 # redaction bars
    A.place(sfx, A.boom(0.9, 90, 40) * 0.32, wt("n8", 0.62))                  # neither confirm nor deny
    n = int((NARR["n10"] - 43.6) * SR)
    A.place(sfx, A.filt(A.noise(n), "lowpass", 500) * np.linspace(0, 1, n) ** 2 * 0.1, 43.6)
    A.place(music, A.boom(1.8) * 0.35, NARR["n10"])
    A.place(music, A.drone(NARR["n10"], DURATION, [55.0, 110.0, 164.81], 900, 0.2, 0.6), NARR["n10"])
    AK.transitions(sfx, (5.6, 12.2, 16.75, 22.35, 27.85, 32.75, 36.9, 42.05))
    AK.mix(HERE, NARR, music, sfx, out)


if __name__ == "__main__":
    build(sys.argv[1])
