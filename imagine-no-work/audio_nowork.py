"""Audio for IMAGINE THIS · Short #1 (What If Nobody Had to Work?): narration from frame 0 and an original cinematic
ambient score that grows more emotional, with a light machine pulse, a dip at "But...", rain at the window, a cold
drone for the owners, and a warm resolve into the question and the loop."""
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

DUR = 50.0
A.N = N = int(DUR * A.SR)
SR = A.SR
NARR = {"n1": 0.1, "n2": 5.5, "n3": 11.95, "n4": 16.6, "n5": 19.25, "n6": 26.4, "n7": 33.3, "n8": 39.15, "n9": 44.8,
        "n10": 48.9}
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
    D2, A2, D3, F3, G2, C3, E3, Bb2 = 73.42, 110.0, 146.83, 174.61, 98.0, 130.81, 164.81, 116.54
    music = np.zeros((N, 2))
    A.place(music, A.drone(0.0, 16.5, [D2, A2, D3, E3], 900, 0.3, 0.2), 0.0)          # sunrise: open, hopeful
    arp(music, 0.2, 16.3, [293.66, 440.0, 587.33, 440.0], 60 / 96 / 2, 0.07)
    for tb in np.arange(5.5, 11.8, 0.5):
        A.place(music, A.thump() * 0.1, tb)                                         # the machines' pulse
    A.place(music, A.drone(16.5, 26.3, [D2, F3 / 2, A2], 420, 0.36, 1.2), 16.5)     # but...: the doubt
    for i, f in enumerate([293.66, 261.63, 220.0, 196.0]):
        A.place(music, A.piano(f, 5.0) * 0.16, 19.4 + i * 1.7)
    A.place(music, A.drone(26.3, 33.2, [G2, D3, 246.94], 800, 0.3, 1.0), 26.3)      # art, exploration, spirit
    arp(music, 26.4, 31.4, [392.0, 493.88, 587.33, 739.99], 60 / 84 / 2, 0.06)
    A.place(music, A.drone(33.2, 39.0, [D2, Bb2, F3 / 2], 340, 0.42, 1.0), 33.2)     # the owners: cold
    A.place(music, A.tremolo_strings(33.3, 38.9, [293.7, 311.1]) * 0.09, 33.3)
    A.place(music, A.drone(39.0, DUR, [D2, A2, D3, F3, 220.0], 1000, 0.34, 2.0), 39.0)  # purpose: warm, emotional
    for i, f in enumerate([293.66, 349.23, 440.0, 523.25, 587.33, 523.25, 440.0]):
        A.place(music, A.piano(f, 5.0) * 0.17, 39.4 + i * 1.45)
    A.place(music, A.bell(146.83, 4.0) * 0.16, 48.9)                                # NO WAY.
    music = A.reverb(music, 3.2, 0.34)

    sfx = np.zeros((N, 2))
    n = int(16.0 * SR)                                                              # city morning air
    A.place(sfx, A.filt(A.noise(n), "lowpass", 350) * A.env_adsr(n, 1.0, 2.0) * 0.25, 0.0)
    rng = np.random.default_rng(6)
    for i in range(10):                                                             # robot arm servos
        A.place(sfx, ping(rng.uniform(900, 1400), 0.3) * 0.05, wt("n2", 0.3) + i * 0.35)
    A.place(sfx, A.whoosh(0.8, 2400, 200) * 0.12, 16.45)                            # the turn
    n = int(2.2 * SR)                                                               # rain at the window
    A.place(sfx, A.filt(A.noise(n), "bandpass", [1500, 6000]) * A.env_adsr(n, 0.3, 0.5) * 0.12, wt("n6", 0.52))
    for tw_ in (5.4, 11.8, 19.15, 26.3, 33.2, 39.05, 44.7):
        A.place(sfx, A.whoosh(0.5, 400, 3000) * 0.06, tw_ - 0.2)
    sfx = A.reverb(sfx, 1.2, 0.14)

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
