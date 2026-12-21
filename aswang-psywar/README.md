# NO WAY. — The Cold War Vampire Operation (Philippines, early 1950s)

`no-way-aswang-psywar.mp4`: 48.6s, 1080×1920, 30 fps, H.264/AAC, −14 LUFS. It follows the `CLAUDE.md` structure (series tags are paused). Built on `shorts-kit/`. It's non-graphic and hedged to Lansdale's own memoir. `thumbnail.png` is the matching vertical thumbnail ("THE CIA USED VAMPIRES?").

**Idea score: 20/25.** Hook 5 · Escalation 4 · Payoff 4 (no vampires, but the fear was real) · Animatability 4 · Freshness 3 (a known internet story, with a new angle: folklore vs. the record).

## Shot list
- **0–7.35s:** "HE WEAPONIZED A VAMPIRE" over a moonlit stilt-house village (on screen from frame 0). A winged shadow crosses the moon, then a "COLD WAR PSYCHOLOGICAL WARFARE" tag appears.
- **7.35–14.7s:** a stylized Philippines map pulsing on Central Luzon, then a dossier (a generic silhouette: Air Force officer working with the CIA, 1950–53) with a timeline to 1954.
- **14.7–24.85s:** the abstract aswang rises over the village, then folklore cards: SHAPESHIFTS / SUPERNATURAL POWERS / PREYS ON HUMANS.
- **24.85–33.45s:** a rumor pulses village to village, a staged "attack" is shown as a red mark on a trail, and the rebel unit's dots leave the map ("REPORTEDLY", "PER LANSDALE'S MEMOIR").
- **33.45–38.2s:** an invented newspaper headline, "THE PSYWAR SPECIALIST", stamped REPUTATION.
- **38.2–40.5s:** a FOLKLORE vs. THE RECORD split: the vampire is crossed out ("VAMPIRES: 0"); the record reads rumors, a staged scene, a unit that left.
- **40.5–48.6s:** FEAR / FOLKLORE / MISINFORMATION over the village, then back to the hook; "No way." over the wordmark, then a dissolve into frame 0.

## Changes from the pasted prompt (standing rules win)
- **Length:** 48.6s, not 50–55s (the Shorts rule is 30–50s).
- **Ending:** "No way." instead of "No way, right?".
- **Sourcing:** "Historical accounts describe Lansdale's campaign…" became "In his own memoir, Lansdale describes spreading rumors of an aswang, then staging an attack to match. A rebel unit reportedly abandoned the area." The memoir is the actual source, and this line is the story's escalation beat (still non-graphic).
- **Smaller edits:** a few words were trimmed to fit 50s.
- **Pronunciation:** "aswang" is spelled "ahswahng" in the voice text so Kokoro says it as "ahs-wahng".

## Files
- `aswang.py` and `audio_aswang.py` (built on `../shorts-kit/`), `voices/` (Kokoro `am_onyx`, 1.12), `sources.md`, `thumbnail.png`
- Render: `python3 aswang.py out.mp4`; thumbnail: `python3 aswang.py thumb thumbnail.png`; mix: `python3 audio_aswang.py mix.wav`; then `python3 ../shorts-kit/tools.py mux . aswang-psywar out.mp4 mix.wav`
