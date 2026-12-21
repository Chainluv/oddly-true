"""Audio for the Cold War vampire operation: narration from frame 0, an original restrained eerie score (a low
minor drone, slow detuned bell tones, a faint heartbeat pulse during the operation), night insects and wind,
wingbeats as the shadow crosses the moon, typewriter ticks on the dossier, radio-like pings as the rumor spreads,
a stamp, a newspaper rustle, and a resolve into the NO WAY. wordmark."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import audiokit as AK  # noqa: E402
from aswang import NARR, DURATION, wt  # noqa: E402

A, SR, N = AK.setup(DURATION)


def insects(t0, t1, a=0.012):
    n = int((t1 - t0) * SR)
    tt = np.arange(n) / SR
    chirp = np.sin(2 * np.pi * 4200 * tt) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 14 * tt))) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * tt))
    return chirp * a


def wing(a=0.12):
    n = int(0.22 * SR)
    return A.filt(A.noise(n), "lowpass", 500) * np.hanning(n) * a


def beat(a=0.25):
    n = int(0.35 * SR)
    tt = np.arange(n) / SR
    thump = np.sin(2 * np.pi * 52 * tt) * np.exp(-tt * 18)
    return (thump + 0.7 * np.roll(thump, int(0.16 * SR)) * (tt > 0.16)) * a


def bell(f, dur=2.5, a=0.05):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 2)
            + 0.3 * np.sin(2 * np.pi * f * 1.007 * tt)) * np.exp(-tt * 1.4) * a


def build(out):
    music, sfx = AK.bufs()
    A.place(music, A.drone(0.0, 46.4, [46.25, 55.0, 69.3, 92.5], 500, 0.3, 0.5), 0.0)     # low D-minor-ish bed
    notes = [293.66, 349.23, 277.18, 329.63, 293.66, 233.08, 261.63, 220.0]
    for k in range(int(45.0 / 2.4)):
        A.place(music, bell(notes[k % 8], 2.6, 0.045), 0.3 + k * 2.4)
    A.place(music, A.drone(46.4, DURATION, [46.25, 69.3, 92.5, 110.0], 650, 0.3, 0.6), 46.4)
    A.place(music, A.boom(1.6) * 0.3, 0.1)
    A.place(music, A.boom(1.8) * 0.4, NARR["n9"])

    A.place(sfx, insects(0.0, 7.4), 0.0)                                                # the village at night
    A.place(sfx, insects(14.7, 19.5, 0.01), 14.7)
    A.place(sfx, insects(40.5, DURATION, 0.01), 40.5)
    w = A.wind(DURATION)
    A.place(sfx, w / (np.abs(w).max() + 1e-9) * 0.03, 0.0)
    for i in range(5):                                                                    # wingbeats across the moon
        A.place(sfx, wing(0.1), 2.7 + i * 0.4)
    A.place(sfx, A.whoosh(0.5) * 0.15, 4.6)                                              # the tag
    for i in range(6):
        A.place(sfx, AK.tick(0.4), 7.5 + i * 0.25)                                       # map pulses / typewriter
    A.place(sfx, A.filt(A.noise(int(0.3 * SR)), "lowpass", 1800) * np.hanning(int(0.3 * SR)) * 0.2, wt("n2", 0.35))  # folder
    for i in range(5):
        A.place(sfx, AK.tick(0.5), wt("n2", 0.35) + 0.4 + i * 0.35)
    for i in range(6):                                                                    # the creature rises
        A.place(sfx, wing(0.14), 15.0 + i * 0.35)
    A.place(sfx, A.boom(1.2, 70, 35) * 0.3, 16.6)
    for i in range(3):
        A.place(sfx, A.whoosh(0.3) * 0.12, 19.7 + i * 1.3)                               # folklore cards
    for i in range(9):
        A.place(sfx, AK.ping(660 + 40 * i, 0.4) * 0.03, 24.9 + i * 0.35)                 # rumor spreading
    for k in range(int((33.3 - 25.0) / 0.9)):
        A.place(sfx, beat(0.22), 25.0 + k * 0.9)                                         # heartbeat under the op
    A.place(sfx, A.boom(0.6, 140, 50) * 0.4, wt("n5", 0.42))                            # staged-attack mark
    n = int(2.0 * SR)                                                                     # the unit leaving
    A.place(sfx, A.filt(A.noise(n), "bandpass", [300, 1200]) * np.hanning(n) * 0.05, wt("n5", 0.7))
    n = int(0.5 * SR)                                                                     # newspaper rustle
    A.place(sfx, A.filt(A.noise(n), "bandpass", [2000, 8000]) * np.hanning(n) * 0.08, 33.5)
    A.place(sfx, A.boom(0.6, 140, 50) * 0.45, wt("n6", 0.55))                           # REPUTATION stamp
    A.place(sfx, A.boom(0.5, 120, 50) * 0.35, wt("n7", 0.55))                           # vampires: crossed out
    for i, f in enumerate((293.66, 349.23, 440.0)):
        A.place(sfx, bell(f, 1.5, 0.05), wt("n8", 0.42 + i * 0.09))                      # fear / folklore / misinfo
    AK.transitions(sfx, (7.1, 14.45, 24.6, 33.2, 37.95, 40.25, 46.05))
    AK.mix(HERE, NARR, music, sfx, out)


if __name__ == "__main__":
    build(sys.argv[1])
