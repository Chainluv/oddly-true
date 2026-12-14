"""Audio for the DMZ tree episode: narration from frame 0, an original restrained score, wind in the poplar, a hard
silence and a low bell on the memorial card, rotor drone for the helicopters, jet passes, a stamp, a saw, the fall,
and a soft return to the opening for the loop. No gunfire or violence sounds."""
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

DUR = 45.5
A.N = N = int(DUR * A.SR)
SR = A.SR
NARR = {"n1": 0.1, "n2": 4.3, "n3": 12.25, "n4": 18.0, "n5": 22.5, "n6": 27.4, "n7": 34.7, "n8": 41.0, "n9": 44.0}
VDUR = {k: sf.info(os.path.join(HERE, "voices", f"{k}.wav")).duration for k in NARR}


def wt(pid, frac):
    return NARR[pid] + VDUR[pid] * frac


def ping(f=3000, dur=0.25):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 30)


def build(out):
    D2, A2, D3, F3, Bb2, C3 = 73.42, 110.0, 146.83, 174.61, 116.54, 130.81
    music = np.zeros((N, 2))
    A.place(music, A.drone(0.0, 17.9, [D2, A2, D3], 450, 0.35, 0.2), 0.0)       # starts on frame 0
    A.place(music, A.tremolo_strings(12.3, 17.9, [293.7, 311.1]) * 0.15, 12.3)
    A.place(music, A.bell(146.83, 5.0) * 0.25, 18.3)                            # memorial card
    A.place(music, A.drone(22.2, 34.5, [D2, Bb2, F3 / 2], 420, 0.4, 1.0), 22.2)  # the show of force
    for tb in np.arange(27.2, 34.4, 0.5):
        A.place(music, A.thump() * 0.24, tb)
    A.place(music, A.drone(34.5, DUR, [D2, A2, D3, F3], 480, 0.35, 1.0), 34.5)
    A.place(music, A.piano(293.66, 4.0) * 0.18, 38.8)
    A.place(music, A.piano(220.0, 4.0) * 0.18, 41.1)
    A.place(music, A.boom(1.6) * 0.45, 0.1)
    A.place(music, A.braam(3.0) * 0.45, wt("n5", 0.5))                          # Operation Paul Bunyan
    A.place(music, A.boom(2.0) * 0.55, 44.0)
    music = A.reverb(music, 2.8, 0.3)
    music *= np.interp(A.T(N), [0, 17.8, 18.1, 21.9, 22.4, DUR], [1, 1, 0.25, 0.25, 1, 1])[:, None]

    sfx = np.zeros((N, 2))
    A.place(sfx, A.wind(12.0) * 0.06, 0.0)                                       # wind in the poplar
    rng = np.random.default_rng(3)
    for k in range(4):
        A.place(sfx, A.paper_slap() * 0.06, 12.4 + k * 0.5)                    # ladder / trimming taps
    for k in range(3):
        A.place(sfx, Z.tick(0.4), 22.7 + k * 0.47)                              # calendar 18 -> 21
    A.place(sfx, A.paper_slap() * 0.45, wt("n5", 0.5))                          # stamp
    n = int(7.0 * SR)                                                           # rotors
    tt = np.arange(n) / SR
    rot = A.filt(A.noise(n), "lowpass", 400) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 11 * tt))) * A.env_adsr(n, 1.0, 1.0)
    A.place(sfx, rot * 0.45, 27.4)
    A.place(sfx, A.roar(2.0, 80, 900, 0.3) * 0.35, wt("n6", 0.36))             # bombers
    for k in range(3):
        A.place(sfx, A.whoosh(0.7, 3000, 300) * 0.25, wt("n6", 0.56) + k * 0.25)  # jets
    A.place(sfx, A.glitch(0.25) * 0.2, wt("n6", 0.74) + 0.5)                     # DEFCON 3
    n = int(1.2 * SR)                                                           # saw
    A.place(sfx, A.filt(A.noise(n), "bandpass", [600, 3000]) * (0.6 + 0.4 * np.sin(2 * np.pi * 6 * np.arange(n) / SR)) * 0.18, 34.8)
    A.place(sfx, A.creak(1.2, 300) * 0.3, 35.6)                                 # the fall
    A.place(sfx, A.boom(1.5, 90, 35) * 0.5, 37.0)
    for k in range(10):
        A.place(sfx, Z.tick(0.25), 34.8 + k * 0.15)                             # 42-minute counter
    A.place(sfx, A.whoosh(0.6, 300, 3000) * 0.14, 43.7)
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
