# NO WAY. — From Slavery to Founding a Town: Allen Allensworth (1842–1914)

`no-way-allensworth.mp4`: 49.2s, 1080×1920, 30 fps, H.264/AAC, −14 LUFS. It follows the `CLAUDE.md` structure (series tags are paused). Built on `shorts-kit/`, with two 3D shots from `kit3d/` (Dec 25 remake). The illustrations are respectful and flat, the portrait has no likeness, and it ends on "ALLENSWORTH, CALIFORNIA / EST. 1908". `thumbnail.png` is the matching vertical thumbnail ("THEY BUILT THEIR OWN TOWN").

**Idea score: 21/25.** Hook 5 · Escalation 4 · Payoff 4 · Animatability 4 · Freshness 4.

## Shot list
- **0–6.1s:** "BORN INTO SLAVERY. HE HELPED BUILD A TOWN." over a **3D** golden-hour 1908 town (`kit3d/town_1908.py`), with a slow push down the main street; on screen from frame 0, plus a 1842 → 1908 strip.
- **6.1–8.67s:** a framed, respectful uniform portrait (no likeness): "ALLEN ALLENSWORTH, 1842 – 1914".
- **8.67–17.27s:** a life timeline (1842 born enslaved, Louisville · 1862 escapes to Union lines · a hard-won education), then "LIEUTENANT COLONEL · U.S. ARMY · RETIRED 1906".
- **17.27–20.63s:** a stylized map with an arc from Kentucky to California.
- **20.63–27.25s:** "1908 · FIVE FOUNDERS" (silhouettes), then "A TOWN WHERE BLACK AMERICANS GOVERNED THEMSELVES".
- **27.25–30.46s:** a land grid filling to "~800 ACRES · ACCOUNTS VARY".
- **30.46–38.3s:** **3D** push toward the schoolhouse at golden hour, with people in the street (`school3d.py`). Labels tick in: SCHOOLS, BUSINESSES, HOMES, A LIBRARY. Then a heat haze and a draining water gauge for "WATER SHORTAGES", then "THE LEGACY SURVIVED".
- **38.3–42.17s:** the "COLONEL ALLENSWORTH STATE HISTORIC PARK" sign rises.
- **42.17–49.2s:** back to the 3D hook town, the camera pulling back to the opening frame, the end card "ALLENSWORTH, CALIFORNIA · EST. 1908", "No way." over the wordmark, and a dissolve into frame 0.

## Changes from the pasted prompt (standing rules win)
- **Length:** 49.2s, not 50–60s (the Shorts rule is 30–50s). A few lines were tightened to fit.
- **Ending:** "Now that's history worth remembering." is kept, followed by a short "No way." over the wordmark. The standing rule makes those the last spoken words.
- **Land:** "800 acres" became "about 800 acres", because accounts vary.

## 3D shots (kit3d)
- `renders/town` comes from `python3 ../kit3d/town_1908.py renders/town final`, and `renders/school` from `python3 school3d.py renders/school final`. Renders are git-ignored, so rebuild them before re-rendering the video.
- The whole video uses the kit3d grade, so the 3D light is kept. Every other scene stays 2D.

## Files
- `allensworth.py`, `school3d.py` and `audio_allensworth.py` (built on `../shorts-kit/` and `../kit3d/`), `voices/` (Kokoro `am_onyx`, 1.10), `sources.md`, `thumbnail.png`
