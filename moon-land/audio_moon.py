"""Audio for the moon-land episode: narration from frame 0, an original curious, slightly mysterious pizzicato score,
stamps, cash shuffles, map ticks, a rocket rumble, a record-scratch beat on "one problem", and a reveal for NO WAY."""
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

DUR = 44.0
A.N = N = int(DUR * A.SR)
SR = A.SR
NARR = {"n1": 0.1, "n2": 3.25, "n3": 5.95, "n4": 12.95, "n5": 17.8, "n6": 23.55, "n7": 25.95, "n8": 30.05, "n9": 34.65,
        "n10": 39.35, "n11": 42.4}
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
    D2, A2, D3, F3, E3, C3 = 73.42, 110.0, 146.83, 174.61, 164.81, 130.81
    music = np.zeros((N, 2))
    A.place(music, A.drone(0.0, 23.4, [D2, A2, D3], 600, 0.3, 0.2), 0.0)          # starts on frame 0
    arp(music, 0.2, 23.3, [293.66, 349.23, 440.0, 415.30, 349.23, 293.66, 261.63, 277.18], 60 / 100 / 2, 0.11)  # sneaky pizzicato walk
    A.place(music, A.drone(25.8, 38.9, [D2, F3 / 2, A2], 450, 0.34, 0.6), 25.8)   # after the problem: wry
    arp(music, 26.0, 38.8, [293.66, 261.63, 220.0, 207.65], 60 / 90 / 2, 0.09)
    A.place(music, A.drone(38.9, DUR, [D2, A2, D3, E3], 700, 0.32, 1.0), 38.9)
    A.place(music, A.boom(1.6) * 0.45, 0.1)
    A.place(music, A.braam(2.6) * 0.45, 42.4)                                   # NO WAY. reveal
    music = A.reverb(music, 2.6, 0.28)
    music *= np.interp(A.T(N), [0, 23.45, 23.55, 25.4, 25.8, DUR], [1, 1, 0.05, 0.05, 1, 1])[:, None]  # the pause

    sfx = np.zeros((N, 2))
    A.place(sfx, A.paper_slap() * 0.35, 1.4)                                    # FOR SALE sign
    A.place(sfx, A.paper_slap() * 0.5, wt("n2", 0.55))                          # NOT A VIDEO GAME stamp
    n = int(2.6 * SR)                                                           # rocket rumble
    A.place(sfx, A.filt(A.noise(n), "lowpass", 220) * A.env_adsr(n, 0.4, 1.0) * 0.6, 6.1)
    for k in range(6):
        A.place(sfx, A.pop() * 0.06, 8.9 + k * 0.25)                            # pens signing
    A.place(sfx, A.paper_slap() * 0.5, wt("n3", 0.55))                          # NO NATIONAL CLAIMS
    for k in range(16):
        A.place(sfx, Z.tick(0.25), 13.0 + k * 0.12)                             # map grid
    for k in range(18):
        A.place(sfx, A.pop() * 0.05, 14.5 + k * 0.14)                           # plots appear
    for k in range(4):                                                          # cash
        A.place(sfx, A.whoosh(0.25, 3000, 900) * 0.12, 18.0 + k * 0.2)
        A.place(sfx, clink(2600, 0.3) * 0.08, 18.3 + k * 0.2)
    A.place(sfx, A.glitch(0.35) * 0.4, 23.5)                                    # record scratch
    A.place(sfx, A.paper_slap() * 0.55, wt("n7", 0.55))                         # NO LEGAL OWNERSHIP
    for frac in (0.38, 0.58, 0.85):
        A.place(sfx, A.pop() * 0.25, wt("n8", frac) - 0.4)                      # the X marks
    for k in range(12):
        A.place(sfx, A.pop() * 0.04, wt("n9", 0.35) + k * 0.15)                 # buyers appearing
    for tw_ in (3.1, 5.8, 12.8, 17.6, 25.8, 30.0, 34.4, 38.9):
        A.place(sfx, A.whoosh(0.4, 500, 3500) * 0.07, tw_ - 0.15)
    sfx = A.reverb(sfx, 1.0, 0.12)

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
