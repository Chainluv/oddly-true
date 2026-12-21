# NO WAY. — They Stole a Beach (Coral Spring, Jamaica, 2008)

`no-way-stolen-beach.mp4`: 43s, 1080×1920, 30 fps, H.264/AAC, −14 LUFS. It follows the `CLAUDE.md` structure (series tags are paused). Built on `shorts-kit/`. Every scene is a flat illustration, and the map is stylized (both labelled on screen). `thumbnail.png` is the matching vertical thumbnail ("THEY STOLE A BEACH?!").

**Idea score: 22/25.** Hook 5 · Escalation 4 · Payoff 4 (you pay for beachfront and the beach is gone) · Animatability 5 · Freshness 4.

## Shot list
- **0–5.5s:** "THEY STOLE A BEACH / JAMAICA, 2008" over a palm beach (on screen from frame 0), then crime tape snaps across the sand.
- **5.5–12.1s:** a stylized Jamaica map pulsing on Coral Spring, Trelawny, then a resort blueprint drawn over the white sand ("A LUXURY RESORT PLANNED ON THE SAND").
- **12.1–14.5s:** "THEN THE SAND DISAPPEARED": the sand drains grain by grain down to dirt and rock.
- **14.5–22.9s:** a convoy of trucks and a counter to "~500 TRUCKLOADS OF SAND (EARLY ESTIMATE)", then a before/after split ("THE BEST FEATURE: GONE").
- **22.9–29.7s:** a sand pile with a $$$ tag ("THE MOTIVE? SAND IS WORTH MONEY"), then lines to construction and tourism.
- **29.7–36.5s:** a crime-file folder (location, when, missing, suspected, arrests reported, status), stamped UNRESOLVED.
- **36.5–43s:** "BEACHFRONT FOR SALE" on bare dirt, stamped "BEACH NOT INCLUDED"; then the beach returns with the hook title, "No way." over the wordmark, and a dissolve into frame 0.

## Changes from the pasted prompt (standing rules win)
- **Length:** 43s, not 50–55s (the Shorts rule is 30–50s).
- **Hook:** it leads with "someone stole a beach" instead of a set-up line.
- **Ending:** "No way." instead of "No way, right?".
- **Outcome line:** "unresolved in contemporary reports" became "Arrests were reported, but the case was never clearly solved", to match the sources.

## Files
- `beach.py` and `audio_beach.py` (built on `../shorts-kit/`), `voices/` (Kokoro `am_onyx`, 1.10), `sources.md`, `thumbnail.png`
- Render: `python3 beach.py out.mp4`; thumbnail: `python3 beach.py thumb thumbnail.png`; mix: `python3 audio_beach.py mix.wav`; then `python3 ../shorts-kit/tools.py mux . stolen-beach out.mp4 mix.wav`
