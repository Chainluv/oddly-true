"""Audio for the 1904 marathon: narration from frame 0, an original jaunty-but-off-kilter ragtime-ish pluck score,
heat drone, a car horn and engine, a stamp, a clink of glass, a heartbeat at the collapse, and a soft loop end."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import audiokit as AK  # noqa: E402
from marathon import NARR, DURATION, wt  # noqa: E402

A, SR, N = AK.setup(DURATION)


def horn(f=400, dur=0.45):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return A.filt(np.sign(np.sin(2 * np.pi * f * t)) + np.sign(np.sin(2 * np.pi * f * 1.33 * t)), "lowpass", 2000) * A.env_adsr(n, 0.02, 0.1) * 0.5


def build(out):
    D2, A2, D3, F3, G2 = 73.42, 110.0, 146.83, 174.61, 98.0
    music, sfx = AK.bufs()
    A.place(music, A.drone(0.0, 18.4, [D2, A2, D3], 700, 0.28, 0.2), 0.0)
    AK.arp(music, 0.2, 18.3, [293.66, 369.99, 440.0, 493.88, 440.0, 369.99, 329.63, 277.18], 60 / 112 / 2, 0.1)
    A.place(music, A.drone(20.3, 33.6, [D2, F3 / 2, A2], 420, 0.36, 0.8), 20.3)
    A.place(music, A.tremolo_strings(20.4, 27.6, [293.7, 311.1]) * 0.1, 20.4)
    A.place(music, A.drone(33.6, DURATION, [G2, D3, 246.94], 900, 0.3, 0.8), 33.6)
    AK.arp(music, 33.7, 38.4, [392.0, 493.88, 587.33, 739.99], 60 / 120 / 2, 0.11)
    A.place(music, A.boom(1.6) * 0.45, 0.1)
    A.place(music, A.boom(2.0) * 0.55, 38.5)

    A.place(sfx, AK.clink(2400, 0.6) * 0.2, 0.15)                                   # bottle
    n = int(6.0 * SR)                                                               # heat haze / dusty wind
    A.place(sfx, A.wind(6.0) * 0.15, 5.6)
    n = int(2.6 * SR)                                                               # the car
    tt = np.arange(n) / SR
    eng = A.filt(np.sign(np.sin(2 * np.pi * (30 + 6 * np.sin(tt * 3)) * tt)), "lowpass", 400) * A.env_adsr(n, 0.3, 0.6)
    A.place(sfx, eng * 0.2, wt("n3", 0.45))
    A.place(sfx, horn() * 0.35, wt("n3", 0.75))
    A.place(sfx, A.paper_slap() * 0.6, 18.65)                                       # DISQUALIFIED
    A.place(sfx, AK.clink(1800, 0.8) * 0.2, wt("n5", 0.45))                         # bottle / glass
    for th in A.heartbeat(27.9, 29.8):
        A.place(sfx, A.thump() * 0.4, th)
    A.place(sfx, A.boom(0.8, 90, 40) * 0.4, 29.8)                                   # the collapse
    for k in range(12):
        A.place(sfx, AK.tick(0.3), 27.9 + k * 0.13)                                 # time counter
    A.place(sfx, A.paper_slap() * 0.5, wt("n7", 0.55))                              # WINNER
    AK.transitions(sfx, (5.6, 12.1, 18.4, 20.3, 27.7, 33.6))
    AK.mix(HERE, NARR, music, sfx, out)


if __name__ == "__main__":
    build(sys.argv[1])
