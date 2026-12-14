"""Soundtrack for NO WAY. IMAGINE THIS, Episode 01: narration from timeline.json, an original synthesized score that
evolves by chapter, and restrained ambience. Opening: city ambience and a deep tone from silence. History: sparse piano
and plucks. Crisis: low, restrained tension. Transformation: a slow build. Generation Alpha and 2045: warm, hopeful.
Risks: darker. Ending: an understated resolution, a moment of silence, then the logo. No trailer hits."""
import json
import os
import sys

import numpy as np
import soundfile as sf
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ("eiffel-con", "zanzibar-war", "molasses-flood"):
    sys.path.insert(0, os.path.join(HERE, "..", sub))
import audio as A  # noqa: E402
import audio_eiffel as E  # noqa: E402  (pluck)

TL = json.load(open(os.path.join(HERE, "timeline.json")))
DUR = TL["duration"]
A.N = N = int(DUR * A.SR)
SR = A.SR
P = {p["id"]: p for p in TL["paragraphs"]}
SEC = TL["sections"]


def end(pid):
    return P[pid]["start"] + P[pid]["dur"]


def arp(buf, a, b, notes, step, level, pan=0.3):
    t, i = a, 0
    while t < b - 0.5:
        A.place(buf, E.pluck(notes[i % len(notes)], 0.4) * level, t, pan=pan * np.sin(i * 0.7))
        t += step
        i += 1


def pad(a, b, notes, cutoff, level, swell=3.0):
    return A.drone(a, b, notes, cutoff, level, swell)


def city(n):
    """Distant city ambience: filtered rumble with slow traffic swells."""
    t = np.arange(n) / SR
    x = A.filt(A.noise(n), "lowpass", 380) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * t) ** 2)
    return x + A.filt(A.noise(n), "bandpass", [900, 2200]) * 0.05


def build(out):
    D2, F2, A2, C3, D3, E3, F3, G3, A3, Bb2 = 73.42, 87.31, 110.0, 130.81, 146.83, 164.81, 174.61, 196.0, 220.0, 116.54
    music = np.zeros((N, 2))
    sfx = np.zeros((N, 2))
    place = A.place

    a, b = 0.0, SEC["title"][1]                         # 1. imagine this: from silence
    n = int((b + 2) * SR)
    amb = city(n) * np.interp(np.arange(n) / SR, [0, 3, b - 2, b + 2], [0, 1, 0.6, 0])
    place(sfx, amb * 0.35, 0.0)
    place(music, pad(1.5, b, [D2, A2, D3], 320, 0.35, 6.0), 1.5)
    for i, f in enumerate([293.66, 349.23, 440.0, 392.0, 349.23]):
        place(music, A.piano(f, 5.0) * 0.14, 12 + i * 7.5)
    place(music, A.bell(146.83, 6.0) * 0.18, SEC["title"][0])
    for c0, _, _ in TL["chapters"]:                     # chapter cards: a soft swell, no hits
        place(sfx, A.whoosh(1.2, 200, 1800) * 0.05, c0 - 0.4)

    a, b = SEC["seasons"]                               # 2. history: documentary, sparse
    place(music, pad(a, b, [D2, A2, F3], 520, 0.28, 3.0), a)
    arp(music, a + 4, b - 2, [293.66, 440.0, 349.23, 523.25], 60 / 72, 0.06)
    for i, f in enumerate([261.63, 293.66, 329.63, 349.23, 392.0, 349.23, 293.66, 261.63] * 2):
        tt = a + 6 + i * 6.0
        if tt < b - 3:
            place(music, A.piano(f, 4.5) * 0.12, tt)

    a, b = SEC["winter"]                                # 3. the winter of an era: restrained tension
    place(music, pad(a, b, [D2, Bb2, F2 * 2], 300, 0.4, 4.0), a)
    place(music, A.tremolo_strings(P["w3"]["start"], end("w8"), [293.7, 311.1]) * 0.08, P["w3"]["start"])
    for tb in np.arange(P["w3"]["start"], end("w8"), 1.2):
        place(music, A.thump() * 0.08, tb)
    n = int(8 * SR)
    place(sfx, A.wind(8.0) * 0.05, P["w9"]["start"])

    a, b = SEC["reset"]                                 # 4. the reset: a slow build
    place(music, pad(a, b, [D2, A2, D3, E3], 500, 0.32, 4.0), a)
    arp(music, P["r2"]["start"], b - 1, [146.83, 220.0, 293.66, 329.63], 60 / 90 / 2, 0.05, 0.4)
    n = int((end("r3") - P["r3"]["start"]) * SR)        # the automated factory, far away
    tt_ = np.arange(n) / SR
    place(sfx, A.filt(np.sign(np.sin(2 * np.pi * 2.0 * tt_)), "lowpass", 300) * 0.02, P["r3"]["start"])

    for sec, notes, cut in (("millennials", [D2, A2, D3, F3], 700), ("genz", [F2, C3, F3, A3], 900)):
        a, b = SEC[sec]                                 # 5-6. the rebuild and the renaissance: building
        place(music, pad(a, b, notes, cut, 0.3, 3.0), a)
        arp(music, a + 2, b - 1, [n_ * 2 for n_ in notes], 60 / 96 / 2, 0.06, 0.45)
    a, b = SEC["genz"]
    for i in range(8):                                  # the canvas, the studio: soft plucked motifs
        place(music, E.pluck([523.25, 587.33, 659.25, 783.99][i % 4], 0.6) * 0.06, P["g5"]["start"] + i * 0.5)

    for sec in ("alpha", "day"):                        # 7-8. hopeful, warm
        a, b = SEC[sec]
        place(music, pad(a, b, [G3 / 2, D3, G3, 246.94], 1100, 0.28, 4.0), a)
        for i, f in enumerate([392.0, 493.88, 587.33, 493.88, 440.0, 392.0, 329.63, 392.0] * 2):
            tt = a + 2 + i * 3.6
            if tt < b - 2:
                place(music, A.piano(f, 4.5) * 0.13, tt)
    n = int((SEC["day"][1] - SEC["day"][0]) * SR)       # morning: birds and a quiet street
    birds = np.zeros(n)
    rng = np.random.default_rng(4)
    for tb in rng.uniform(0, n / SR - 1, 40):
        m = int(0.12 * SR)
        tt_ = np.arange(m) / SR
        chirp = np.sin(2 * np.pi * (3200 + 1800 * tt_ / 0.12) * tt_) * np.exp(-tt_ * 30)
        i0 = int(tb * SR)
        birds[i0:i0 + m] += chirp * rng.uniform(0.3, 1)
    place(sfx, birds * 0.03, SEC["day"][0])
    place(sfx, city(n) * 0.12, SEC["day"][0])

    a, b = SEC["risk"]                                  # 9. darker again
    place(music, pad(a, b, [D2, F2 * 2, Bb2], 360, 0.38, 2.0), a)
    place(music, A.tremolo_strings(P["k2"]["start"], end("k4"), [293.7, 311.1]) * 0.06, P["k2"]["start"])

    a, b = SEC["end"]                                   # 10. understated resolution, then silence, then the logo
    place(music, pad(a, end("e6") + 1.5, [D2, A2, D3, F3, A3], 900, 0.32, 5.0), a)
    for i, f in enumerate([293.66, 349.23, 440.0, 523.25, 440.0, 587.33]):
        place(music, A.piano(f, 6.0) * 0.15, a + 3 + i * 4.2)
    place(music, A.piano(293.66, 8.0) * 0.12, end("e6") + 2.0)       # under "THE FUTURE ISN'T WRITTEN"
    place(music, A.piano(440.0, 8.0) * 0.1, end("e6") + 4.0)
    place(music, A.bell(146.83, 7.0) * 0.2, P["e7"]["start"] - 0.2)  # the logo
    place(music, pad(P["e7"]["start"], DUR, [D2, A2, D3], 500, 0.22, 2.0), P["e7"]["start"])

    music = A.reverb(music, 3.4, 0.34)
    sfx = A.reverb(sfx, 1.2, 0.12)

    voice = np.zeros((N, 2))
    for pid, p in P.items():
        v, sr = sf.read(os.path.join(HERE, "voices", f"{pid}.wav"))
        v = signal.resample_poly(v, SR, sr)
        v = A.filt(v, "highpass", 70, 2)
        v = v + A.filt(v, "bandpass", [2500, 5000], 2) * 0.25
        place(voice, np.tanh(v * 1.8) / np.tanh(1.8), p["start"])
    voice = A.reverb(voice, 0.8, 0.05, 5000)
    ve = A.filt(np.abs(voice).max(1), "lowpass", 4, 1)
    ve = np.clip(ve / (ve.max() + 1e-9) * 3, 0, 1)
    bed = music / np.abs(music).max() * 0.3 + sfx / np.abs(sfx).max() * 0.16
    mixd = bed * (1 - 0.5 * ve)[:, None] + voice / np.abs(voice).max() * 0.95
    fade = int(2.0 * SR)
    mixd[-fade:] *= np.linspace(1, 0, fade)[:, None]
    sf.write(out, (np.tanh(mixd * 1.05) * 0.9).astype(np.float32), SR, subtype="FLOAT")


if __name__ == "__main__":
    build(sys.argv[1])
