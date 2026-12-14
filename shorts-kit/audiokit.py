"""Shared audio kit for NO WAY. Shorts: the synths from molasses-flood/audio.py plus the helpers the recent episodes
repeated (pluck arpeggios, clinks, pings, ticks), the narration chain and the ducked mix.

    import audiokit as AK
    A, SR, N = AK.setup(DURATION)
    music, sfx = AK.bufs()
    ... place sounds with A.place(...) ...
    AK.mix(HERE, NARR, music, sfx, out)
"""
import os
import sys

import numpy as np
import soundfile as sf
from scipy import signal

KIT = os.path.dirname(os.path.abspath(__file__))
for sub in ("eiffel-con", "zanzibar-war", "molasses-flood"):
    sys.path.insert(0, os.path.join(KIT, "..", sub))
import audio as A  # noqa: E402
import audio_eiffel as E  # noqa: E402  (pluck)
import audio_ep as Z  # noqa: E402  (tick)

SR = A.SR
N = 0


def setup(duration):
    global N
    A.N = N = int(duration * SR)
    return A, SR, N


def bufs():
    return np.zeros((N, 2)), np.zeros((N, 2))


def arp(buf, a, b, notes, step, level, pan=0.35):
    t, i = a, 0
    while t < b - 0.3:
        A.place(buf, E.pluck(notes[i % len(notes)], 0.28) * level, t, pan=pan * np.sin(i * 1.3))
        t += step
        i += 1


def clink(f=2600, dur=0.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.6 * np.sin(2 * np.pi * f * 1.51 * t)) * np.exp(-t * 12)


def ping(f=3000, dur=0.25):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 30)


def tick(level=0.3):
    return Z.tick(level)


def transitions(sfx, times, level=0.07):
    for tw in times:
        A.place(sfx, A.whoosh(0.4, 500, 3500) * level, tw - 0.15)


def mix(here, narr, music, sfx, out, music_level=0.32, sfx_level=0.32):
    music = A.reverb(music, 2.8, 0.3)
    sfx = A.reverb(sfx, 1.0, 0.13)
    voice = np.zeros((N, 2))
    for k, t0 in narr.items():
        v, sr = sf.read(os.path.join(here, "voices", f"{k}.wav"))
        v = signal.resample_poly(v, SR, sr)
        v = A.filt(v, "highpass", 70, 2)
        v = v + A.filt(v, "bandpass", [2500, 5000], 2) * 0.3
        A.place(voice, np.tanh(v * 2.0) / np.tanh(2.0), t0)
    voice = A.reverb(voice, 0.8, 0.06, 5000)
    ve = A.filt(np.abs(voice).max(1), "lowpass", 4, 1)
    ve = np.clip(ve / (ve.max() + 1e-9) * 3, 0, 1)
    bed = music / (np.abs(music).max() + 1e-9) * music_level + sfx / (np.abs(sfx).max() + 1e-9) * sfx_level
    mixd = bed * (1 - 0.45 * ve)[:, None] + voice / np.abs(voice).max() * 0.95
    tail = int(0.6 * SR)
    mixd[-tail:] *= np.linspace(1, 0.3, tail)[:, None]  # short tail: the loop restarts on the opening
    sf.write(out, (np.tanh(mixd * 1.1) * 0.9).astype(np.float32), SR, subtype="FLOAT")
