"""Audio for the cheese-bank episode: narration from frame 0, an original light, plucky score, a heavy vault door,
strike-throughs, rolling wheels, coin clinks, a stamp, counter ticks and a soft loop back to the opening."""
import os
import sys

import numpy as np
import soundfile as sf
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ("eiffel-con", "zanzibar-war", "molasses-flood"):
    sys.path.insert(0, os.path.join(HERE, "..", sub))
import audio as A  # noqa: E402
import audio_ep as Z  # noqa: E402  (tick)
import audio_eiffel as E  # noqa: E402  (pluck)

DUR = 44.6
A.N = N = int(DUR * A.SR)
SR = A.SR
NARR = {"n1": 0.1, "n2": 2.9, "n3": 5.45, "n4": 13.1, "n5": 20.15, "n6": 25.6, "n7": 33.9, "n8": 39.65, "n9": 43.1}
VDUR = {k: sf.info(os.path.join(HERE, "voices", f"{k}.wav")).duration for k in NARR}


def wt(pid, frac):
    return NARR[pid] + VDUR[pid] * frac


def ping(f=3000, dur=0.25):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 30)


def clink(f=2600, dur=0.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.6 * np.sin(2 * np.pi * f * 1.51 * t)) * np.exp(-t * 12)


def arp(buf, a, b, notes, step, level):
    t, i = a, 0
    while t < b - 0.3:
        A.place(buf, E.pluck(notes[i % len(notes)], 0.25) * level, t, pan=0.35 * np.sin(i * 1.3))
        t += step
        i += 1


def build(out):
    D2, A2, D3, F3, G2, C3 = 73.42, 110.0, 146.83, 174.61, 98.0, 130.81
    music = np.zeros((N, 2))
    A.place(music, A.drone(0.0, 12.95, [D2, A2, D3, F3], 800, 0.3, 0.2), 0.0)       # starts on frame 0
    arp(music, 0.2, 12.9, [293.66, 349.23, 440.0, 349.23], 60 / 104 / 2, 0.1)
    A.place(music, A.drone(12.95, 33.75, [G2, D3, 246.94], 900, 0.3, 1.0), 12.95)   # how it works: playful
    arp(music, 13.0, 33.6, [392.0, 493.88, 587.33, 493.88], 60 / 112 / 2, 0.11)
    for tb in np.arange(20.0, 33.6, 0.535):
        A.place(music, A.thump() * 0.15, tb)
    A.place(music, A.drone(33.75, DUR, [D2, A2, D3, F3], 600, 0.35, 1.0), 33.75)
    A.place(music, A.braam(2.5) * 0.4, wt("n7", 0.62))                              # 300 million euros
    A.place(music, A.piano(293.66, 4.0) * 0.2, 39.7)
    A.place(music, A.piano(440.0, 4.0) * 0.18, 41.2)
    A.place(music, A.boom(1.6) * 0.5, 0.1)
    A.place(music, A.boom(2.0) * 0.6, 43.1)
    music = A.reverb(music, 2.6, 0.28)

    sfx = np.zeros((N, 2))
    A.place(sfx, A.clang(1.6) * 0.35, 0.1)                                          # vault door
    A.place(sfx, A.creak(1.2, 260) * 0.2, 0.2)
    for ts in (3.3, wt("n2", 0.3) + 0.35):                                          # strike-throughs
        A.place(sfx, A.whoosh(0.3, 3000, 800) * 0.2, ts)
    A.place(sfx, A.pop() * 0.3, wt("n2", 0.72))
    A.place(sfx, A.filt(A.noise(int(1.0 * SR)), "lowpass", 300) * 0.2, wt("n3", 0.55))  # wheel rolling
    for k in range(12):
        A.place(sfx, Z.tick(0.25), 9.6 + k * 0.22)                                  # years counter
    for k in range(12):
        A.place(sfx, Z.tick(0.3), 13.3 + k * 0.22)                                  # months counter
    for k in range(8):
        A.place(sfx, A.paper_slap() * 0.07, wt("n4", 0.5) + k * 0.4)               # calendar flips
    for i in range(4):
        A.place(sfx, A.filt(A.noise(int(0.8 * SR)), "lowpass", 260) * 0.15, 20.3 + i * 0.4)
    tl = wt("n5", 0.58)
    rng = np.random.default_rng(2)
    for i in range(6):
        A.place(sfx, clink(rng.uniform(2300, 3100)) * 0.18, tl + 0.6 + i * 0.12, pan=rng.uniform(-0.5, 0.5))
    for i in range(3):
        A.place(sfx, clink(2600) * 0.15, wt("n6", 0.35) + 0.6 + i * 0.1)
    A.place(sfx, A.paper_slap() * 0.45, wt("n6", 0.72) + 0.4)                     # BANK SELLS IT
    for k in range(16):
        A.place(sfx, A.pop() * 0.05, 34.0 + k * 0.15)                               # wheel grid
    for k in range(8):
        A.place(sfx, clink(2800, 0.3) * 0.08, wt("n7", 0.62) + k * 0.17)           # euro counter
    for tw_ in (2.8, 5.3, 12.95, 20.0, 25.45, 33.75, 39.5):
        A.place(sfx, A.whoosh(0.4, 500, 3500) * 0.08, tw_ - 0.15)
    sfx = A.reverb(sfx, 1.0, 0.14)

    voice = np.zeros((N, 2))
    for k, t0 in NARR.items():
        v, sr = sf.read(os.path.join(HERE, "voices", f"{k}.wav"))
        v = signal.resample_poly(v, SR, sr)
        v = A.filt(v, "highpass", 70, 2)
        v = v + A.filt(v, "bandpass", [2500, 5000], 2) * 0.3
        A.place(voice, np.tanh(v * 2.0) / np.tanh(2.0), t0)
    voice = A.reverb(voice, 0.8, 0.06, 5000)
    ve = A.filt(np.abs(voice).max(1), "lowpass", 4, 1)
    ve = np.clip(ve / (ve.max() + 1e-9) * 3, 0, 1)
    bed = music / np.abs(music).max() * 0.3 + sfx / np.abs(sfx).max() * 0.36
    mixd = bed * (1 - 0.45 * ve)[:, None] + voice / np.abs(voice).max() * 0.95
    tail = int(0.6 * SR)   # short tail: the loop restarts on the opening drone
    mixd[-tail:] *= np.linspace(1, 0.3, tail)[:, None]
    sf.write(out, (np.tanh(mixd * 1.1) * 0.9).astype(np.float32), SR, subtype="FLOAT")


if __name__ == "__main__":
    build(sys.argv[1])
