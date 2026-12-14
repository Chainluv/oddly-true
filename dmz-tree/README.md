# NO WAY. — America's Forgotten Attacks #2: The Tree That Nearly Started a War

`no-way-dmz-tree.mp4`: 45.5s, 1080×1920, 30 fps, H.264/AAC, −14 LUFS. It follows the `CLAUDE.md` structure: the hook on frame 0, three escalating beats, a looping ending, the series tag and safe-zone captions. The tone is serious, because two U.S. officers were killed.

**Idea score: 23/25.** Hook 5 · Escalation 5 · Payoff 4 · Animatability 5 · Freshness 4.

On August 18, 1976, a work party trimming a poplar tree in the Korean DMZ's Joint Security Area was attacked, and two U.S. Army officers were killed. Three days later, Operation Paul Bunyan cut the tree down in 42 minutes, with 27 helicopters, B-52s and F-111s overhead and U.S. forces at DEFCON 3. North Korea didn't fight back, and Kim Il-sung called the incident regrettable. The claims and their sources are in `sources.md`.

## Shot list
- **0–4s:** "NEARLY WENT TO WAR / OVER A TREE" over a lone poplar on a red line (on screen from frame 0).
- **4–8s:** "AUGUST 18, 1976" on a stylized peninsula map, with the DMZ line and a pulse on the Joint Security Area.
- **8–12s:** a JSA schematic: the sight line between two UNC posts and the tree, "VIEW BLOCKED".
- **12–18s:** the work crew with a ladder; North Korean soldiers arrive and "ORDERED TO STOP" appears, then "THEY KEPT WORKING".
- **18–22s:** a plain black memorial card: "TWO U.S. ARMY OFFICERS KILLED", Capt. Arthur Bonifas and 1st Lt. Mark Barrett. The music drops under it.
- **22–25s:** a calendar running 18 → 21 and "3 DAYS LATER".
- **25–27s:** an "OPERATION PAUL BUNYAN" stamp and "CUT IT DOWN".
- **27–34s:** helicopters counting to 27, B-52s passing, F-111s passing, and the DEFCON readout dropping to 3.
- **34–38s:** "42 MIN" as the tree falls to a stump, and "NORTH KOREA DIDN'T FIGHT BACK".
- **38–41s:** a message card: "KIM IL-SUNG… CALLED IT REGRETTABLE".
- **41–45.5s:** the stump with "ALL THAT FIREPOWER / FOR ONE TREE", then back to the tree with "No way.", dissolving into frame 0.

## Files
- `tree.py`: the renderer (poplar and stump, stylized peninsula map, JSA schematic, memorial card, helicopters, B-52s, F-111s, DEFCON readout, loop)
- `audio_tree.py`: an original restrained score, wind, a bell on the memorial card, rotors, jet passes, a stamp, a saw and the fall. No gunfire.
- `voices/`: narration (Kokoro TTS, `am_onyx`, speed 1.10)
- `sources.md`: each claim with its source, plus notes

```bash
OT_FONTS=/path/to/fonts python3 tree.py video.mp4
python3 audio_tree.py mix.wav
ffmpeg -i video.mp4 -i mix.wav -map 0:v -map 1:a -af loudnorm=I=-14:TP=-1.5 -ar 48000 -c:v libx264 -crf 25 -c:a aac -b:a 192k out.mp4
```
