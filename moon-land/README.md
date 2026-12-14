# NO WAY. — Black Markets for Normal Things #1: People Are Literally Selling Land on the Moon

`no-way-moon-land.mp4`: 44.0s, 1080×1920, 30 fps, H.264/AAC, −14 LUFS. It follows the `CLAUDE.md` structure: the hook on frame 0, a new visual every 2–4 seconds, a looping ending, the series tag, safe-zone captions and the NO WAY. film grade. `description.txt` is the post caption with source links, and `sources.md` maps each claim to its source.

**Idea score: 21/25.** Hook 5 · Escalation 4 · Payoff 4 · Animatability 5 · Freshness 3.

**Series note:** none of the six series fits exactly. This is filed as Black Markets for Normal Things (real estate sold in a market no government recognizes).

## Shot list
- **0–3s:** a dramatic lunar close-up with "PEOPLE ARE SELLING LAND ON THE MOON" (on screen from frame 0), and a FOR SALE sign pops onto the surface.
- **3–6s:** a recreated "LUNAR ESTATES" ad (labeled "ILLUSTRATION · NOT A REAL AD"), stamped "NOT A VIDEO GAME".
- **6–9s:** a 1960s launch in period style ("THE SPACE RACE · 1960s", labeled "ILLUSTRATION").
- **9–13s:** the Outer Space Treaty page (1967, Article II text), pens signing, and a "NO NATIONAL CLAIMS" stamp.
- **13–18s:** the Moon with property boundaries spreading over it and plots lighting up: "PRIVATE SELLERS".
- **18–23s:** cash sliding onto a novelty deed (labeled "ILLUSTRATION"), with "COORDINATES · CERTIFICATE · MAP" called out.
- **23–26s:** "ONE PROBLEM", with the music cut out and a record-scratch beat.
- **26–30s:** a "NO LEGAL OWNERSHIP" stamp on the deed, and "SOLD AS A NOVELTY".
- **30–34s:** an imaginary house alone on the Moon (Earth in the sky), with CAN'T VISIT / CAN'T BUILD / DON'T OWN crossed off.
- **34–39s:** a growing crowd of buyers: "MILLIONS", labeled "PER ONE SELLER'S OWN CLAIM".
- **39–44s:** a wide shot of the Moon in space, "OVERPRICED REAL ESTATE", then a dramatic "NO WAY." and a dissolve back into frame 0.

## Files
- `moon.py`: the renderer
- `audio_moon.py`: an original pizzicato score, stamps, cash, map ticks, a rocket rumble, a record scratch and the reveal
- `voices/`: narration (Kokoro TTS, `am_onyx`, speed 1.12)
- `sources.md` and `description.txt`

```bash
OT_FONTS=/path/to/fonts python3 moon.py video.mp4
python3 audio_moon.py mix.wav
ffmpeg -i video.mp4 -i mix.wav -map 0:v -map 1:a -af loudnorm=I=-14:TP=-1.5 -ar 48000 -c:v libx264 -crf 25 -c:a aac -b:a 192k out.mp4
```
