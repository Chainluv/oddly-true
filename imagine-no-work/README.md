# NO WAY. IMAGINE THIS · Short #1: What If Nobody Had to Work?

`no-way-imagine-no-work.mp4`: 50.0s, 1080×1920, 30 fps, H.264/AAC, −14 LUFS. It follows the `CLAUDE.md` structure: the hook on frame 0, a new visual every 2–4 seconds, a looping ending, the series tag and safe-zone captions. It uses the IMAGINE THIS look from Episode 01 (charcoal, muted white and electric green, with no sepia).

**Idea score: 20/25.** Hook 4 · Escalation 4 · Payoff 4 (an open question that loops) · Animatability 5 · Freshness 3.

A hypothetical 2045 in which machines can do nearly every job, and the harder question that follows: purpose. The claims (there are none) and background reading are in `sources.md`.

## Shot list
- **0–5s:** "IMAGINE THIS" title tracking open over "WHAT IF NOBODY HAD TO WORK?" against a 2045 city at sunrise (roof gardens, a monorail, gliding pods), then "2045". The hook is on screen from frame 0.
- **5–12s:** an automated farm with a drone sweeping the rows, robotic construction stacking a home, and server racks with an AI core: "INDUSTRIES · RUN BY AI".
- **12–16s:** an empty office, then "WORK TO SURVIVE" struck through, becoming "OPTIONAL".
- **16–19s:** "BUT…" as the sunrise cools to dusk.
- **19–26s:** job titles peeling away from one person ("WHO AM I?"), then CAREER, PROMOTION and SALARY struck out: "SUCCESS?".
- **26–33s:** art, exploration and spirituality, then "OTHERS": a person alone at a rainy apartment window.
- **33–39s:** three towers with control lines into all the machines ("A HANDFUL OF OWNERS"), and small figures: "DEPENDENT".
- **39–45s:** "SURVIVING" struck through, then "PURPOSE" over a family table.
- **45–50s:** a solitary person overlooking the city at sunset, "WHAT WOULD YOU DO WITH YOUR LIFE?", subtle NO WAY. / IMAGINE THIS branding, then a dissolve into frame 0.

## Files
- `nowork.py`: the renderer (reuses the Episode 01 drawing kit and the shared captions, highlighted in green)
- `audio_nowork.py`: an original ambient score that grows more emotional, plus machine pulse, rain and whooshes
- `voices/`: narration (Kokoro TTS, `am_onyx`, speed 1.18)
- `sources.md`: notes on the scenario, with background reading

```bash
OT_FONTS=/path/to/fonts python3 nowork.py video.mp4
python3 audio_nowork.py mix.wav
ffmpeg -i video.mp4 -i mix.wav -map 0:v -map 1:a -af loudnorm=I=-14:TP=-1.5 -ar 48000 -c:v libx264 -crf 25 -c:a aac -b:a 192k out.mp4
```
