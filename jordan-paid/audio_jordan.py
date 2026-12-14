"""Audio for the Jordan episode: narration from frame 0, an original laid-back hip-hop-ish pulse (synth kick/snare,
plucks), a slowly bouncing-free silence under the still ball, a crowd swell, a bat crack, cash register ticks, a stamp
and a fax screech, and a soft loop end."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import audiokit as AK  # noqa: E402
from jordan import NARR, DURATION, wt  # noqa: E402

A, SR, N = AK.setup(DURATION)


def build(out):
    D2, A2, D3, F3, G2, C3 = 73.42, 110.0, 146.83, 174.61, 98.0, 130.81
    music, sfx = AK.bufs()
    A.place(music, A.drone(0.0, DURATION, [D2, A2, D3], 650, 0.26, 0.2), 0.0)
    for tb in np.arange(0.1, 38.2, 60 / 88):                                  # a laid-back pulse
        A.place(music, A.thump() * 0.22, tb)
    for tb in np.arange(0.1 + 60 / 88, 38.2, 2 * 60 / 88):
        n = int(0.12 * SR)
        A.place(music, A.filt(A.noise(n), "bandpass", [1500, 5000]) * A.env_adsr(n, 0.002, 0.08) * 0.2, tb)
    AK.arp(music, 0.2, 38.0, [293.66, 349.23, 440.0, 392.0], 60 / 88, 0.09)
    A.place(music, A.boom(1.4) * 0.4, 0.1)
    A.place(music, A.braam(2.4) * 0.35, wt("n4", 0.1))                            # the twist
    A.place(music, A.boom(2.0) * 0.55, 38.3)

    for k in range(14):                                                         # the counter ticking
        A.place(sfx, AK.tick(0.25), 0.2 + k * 0.27)
    n = int(2.4 * SR)                                                           # crowd swell at the retirement
    A.place(sfx, A.filt(A.noise(n), "bandpass", [300, 2500]) * A.env_adsr(n, 0.8, 1.2) * 0.3, 4.4)
    A.place(sfx, A.paper_slap() * 0.5, wt("n2", 0.82))                          # RETIRES
    A.place(sfx, A.snap() * 0.5, 10.2)                                          # bat crack
    for k in range(8):                                                          # pay stub rows / counter
        A.place(sfx, AK.clink(2700, 0.3) * 0.08, wt("n5", 0.72) + k * 0.16)
    n = int(1.2 * SR)                                                           # fax screech
    tt = np.arange(n) / SR
    fax = np.sin(2 * np.pi * (1100 + 900 * np.sin(tt * 9)) * tt) * A.env_adsr(n, 0.05, 0.3)
    A.place(sfx, fax * 0.07, 32.8)
    A.place(sfx, A.paper_slap() * 0.4, wt("n7", 0.8))                           # I'M BACK.
    AK.transitions(sfx, (4.1, 9.2, 15.1, 20.4, 28.2, 32.6))
    AK.mix(HERE, NARR, music, sfx, out)


if __name__ == "__main__":
    build(sys.argv[1])
