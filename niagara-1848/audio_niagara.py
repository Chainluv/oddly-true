"""Audio for Niagara 1848: narration from frame 0. The falls ROAR under the first line and cut to near-silence
at the word "nothing"; a sparse, cold score (a soft high drone, slow piano-like notes) carries the silence,
with wind, creaking lake ice, a ticking clock and footsteps on rock. When the ice dam breaks, a low swell builds
and the roar returns, restrained, then resolves into the NO WAY. wordmark."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shorts-kit"))
import audiokit as AK  # noqa: E402
from niagara import NARR, DURATION, wt, T_CUT, T_BACK  # noqa: E402

A, SR, N = AK.setup(DURATION)


def roar(dur, a=0.16):
    n = int(dur * SR)
    lo = A.filt(A.noise(n), "lowpass", 700)
    hi = A.filt(A.noise(n), "bandpass", [1500, 5000]) * 0.25
    return (lo + hi) * a


def note(f, dur=2.0, a=0.04):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 2.2) * a


def step(a=0.05):
    n = int(0.08 * SR)
    return A.filt(A.noise(n), "bandpass", [300, 2500]) * np.exp(-np.arange(n) / SR * 50) * a


def build(out):
    music, sfx = AK.bufs()
    # the roar: full under the hook, cut hard at T_CUT
    r = roar(T_CUT)
    r[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))
    A.place(sfx, r, 0.0)
    A.place(sfx, roar(T_CUT, 0.012), T_CUT)                                                   # the faint trickle
    A.place(sfx, roar(T_BACK - 2 * T_CUT, 0.01), 2 * T_CUT)
    # the silence score
    A.place(music, A.drone(T_CUT + 0.6, T_BACK, [220.0, 329.63, 440.0], 1200, 0.12, 0.4), T_CUT + 0.6)
    notes = [659.25, 587.33, 523.25, 493.88, 440.0, 493.88]
    for k in range(int((T_BACK - 6.0) / 2.6)):
        A.place(music, note(notes[k % 6]), 6.0 + k * 2.6)
    w = A.wind(T_BACK - T_CUT)
    A.place(sfx, w / (np.abs(w).max() + 1e-9) * 0.03, T_CUT)
    A.place(sfx, A.creak(2.5) * 0.08, 16.5)                                                  # lake ice
    A.place(sfx, A.creak(2.0, 300) * 0.08, 19.0)
    A.place(sfx, A.boom(0.8, 80, 35) * 0.3, 21.2)                                             # BLOCKED
    for k in range(int(5.5 / 0.5)):
        A.place(sfx, AK.tick(0.35), 25.3 + k * 0.5)                                          # clock
    for k in range(int(5.4 / 0.42)):
        A.place(sfx, step(), 31.0 + k * 0.42)                                                # footsteps on rock
    # the ice breaks and the roar returns (restrained)
    A.place(sfx, A.creak(1.2, 500, 40, 90) * 0.12, 36.8)
    n = int((T_BACK - 36.9) * SR)
    swell = A.filt(A.noise(n), "lowpass", 400) * np.linspace(0, 1, n) ** 2 * 0.12
    A.place(sfx, swell, 36.9)
    A.place(sfx, A.boom(1.6, 60, 30) * 0.35, T_BACK)
    rb = roar(DURATION - T_BACK, 0.12)
    rb[:int(1.0 * SR)] *= np.linspace(0, 1, int(1.0 * SR))
    A.place(sfx, rb, T_BACK)
    A.place(music, A.drone(T_BACK, DURATION, [110.0, 164.81, 220.0, 277.18], 900, 0.25, 0.6), T_BACK)
    A.place(music, A.boom(1.8) * 0.35, NARR["n10"])
    AK.transitions(sfx, (11.55, 14.95, 24.9, 30.7, 36.4, 40.9))
    AK.mix(HERE, NARR, music, sfx, out)


if __name__ == "__main__":
    build(sys.argv[1])
