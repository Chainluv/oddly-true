"""Audio for the Monopoly fraud: narration from frame 0, an original sly, noir-ish heist score (walking
pizzicato bass, muted vibes, brushed hats), peel-off scratches, a lock click, a slide whistle for the stolen
pieces, network pings, a cash-register ding, an envelope, a camera beep, a cell-door clank, a stamp, and a
resolve into the NO WAY. wordmark."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import audiokit as AK  # noqa: E402
from monopoly import NARR, DURATION, wt  # noqa: E402

A, SR, N = AK.setup(DURATION)


def pluck(f, dur=0.35, a=0.2):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 9) * a


def hat(a=0.04):
    n = int(0.05 * SR)
    return A.filt(A.noise(n), "highpass", 7000) * np.exp(-np.arange(n) / SR * 80) * a


def build(out):
    music, sfx = AK.bufs()
    bass = [55.0, 65.41, 73.42, 77.78, 82.41, 77.78, 73.42, 65.41]                   # a sneaky walking line
    beat = 0.42
    for k in range(int(39.0 / beat)):
        A.place(music, pluck(bass[k % 8] * 2, 0.4, 0.22), 0.1 + k * beat)
        A.place(music, hat(0.035 if k % 2 else 0.05), 0.1 + k * beat + beat / 2)
        if k % 8 == 0:
            for j, f in enumerate([440.0, 523.25, 622.25]):
                A.place(music, AK.ping(f, 0.8) * 0.05, 0.1 + k * beat + j * 0.14)
    A.place(music, A.drone(39.0, DURATION, [55.0, 82.41, 110.0, 130.81], 700, 0.3, 0.6), 39.0)
    A.place(music, A.boom(1.4) * 0.3, 0.1)
    A.place(music, A.boom(1.8) * 0.4, 43.55)

    n = int(0.6 * SR)                                                                # peel-off
    A.place(sfx, A.filt(A.noise(n), "bandpass", [2000, 7000]) * 0.08 * np.linspace(1, 0.3, n), 0.2)
    A.place(sfx, A.clang(0.5) * 0.12, wt("n2", 0.12))                                # RIGGING stamp
    A.place(sfx, AK.tick(0.5), 4.5)                                                   # the lock
    for i in range(3):                                                                # slide whistle per stolen piece
        n = int(0.6 * SR)
        tt = np.arange(n) / SR
        A.place(sfx, np.sin(2 * np.pi * np.cumsum(900 - 500 * tt / 0.6) / SR) * np.hanning(n) * 0.05, 11.6 + i * 0.6)
    for i in range(9):
        A.place(sfx, AK.ping(1200 + 120 * i, 0.3) * 0.04, wt("n3", 0.55) + i * 0.22)  # the network
    A.place(sfx, AK.ping(2093.0, 0.8) * 0.12, 18.6)                                    # cash register ding
    for i in range(6):
        A.place(sfx, A.pop() * 0.08, wt("n4", 0.45) + i * 0.25)
    A.place(sfx, A.whoosh(0.5) * 0.25, 26.0)                                            # envelope
    for k in range(5):
        A.place(sfx, AK.ping(1760.0, 0.1) * 0.05, wt("n5", 0.3) + k * 1.0)              # camera beeps
    A.place(sfx, A.clang(1.2) * 0.25, wt("n6", 0.48))                                   # cell door
    A.place(sfx, A.boom(0.6, 140, 50) * 0.5, wt("n7", 0.3))                             # THE VICTIM stamp
    AK.transitions(sfx, (4.2, 11.4, 18.3, 25.9, 33.25, 39.0, 41.6))
    AK.mix(HERE, NARR, music, sfx, out)


if __name__ == "__main__":
    build(sys.argv[1])
