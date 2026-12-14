# NO WAY. — Numbers That Shouldn't Be Real #2: This Bank's Vault Is Full of Cheese

`no-way-cheese-bank.mp4`: 44.6s, 1080×1920, 30 fps, H.264/AAC, −14 LUFS. It follows the `CLAUDE.md` structure: the hook on frame 0, three escalating beats, a looping ending, the series tag and safe-zone captions.

**Idea score: 22/25.** Hook 5 · Escalation 4 · Payoff 4 · Animatability 5 · Freshness 4.

Since 1953, Italy's Credem has lent money to cheesemakers using Parmigiano-Reggiano wheels as collateral. The wheels age in climate-controlled warehouses until the loan is repaid, and the bank sells them if it isn't. About 500,000 wheels, worth over €300 million, are held. The claims and their sources are in `sources.md`.

A longer on-camera version of the script (about 60s, with timed on-screen text and a caption) was written in the session. This coded Short is the version that fits the 30–50s rule.

Caption: "This bank's vault is full of cheese. Since 1953, Italy's Credem has lent money to cheesemakers using wheels of Parmigiano-Reggiano as collateral. Would you trust a bank full of cheese? #NoWay #StrangeButTrue #Parmesan #ParmigianoReggiano #Italy #Banking #CheeseBank #MoneyFacts #Shorts #Reels #TikTok"

## Shot list
- **0–3s:** "THIS BANK'S VAULT IS FULL OF CHEESE" over an open round vault stacked with wheels (on screen from frame 0).
- **3–5s:** GOLD and CASH struck through in red, then a wheel pops up as "CHEESE".
- **5–9s:** a generic bank facade with "CREDEM" set in the show's type, labeled "ITALY", with a wheel rolling up to the door.
- **9–13s:** "SINCE 1953" on a timeline filling with wheels, and "73 YEARS AND COUNTING".
- **13–17s:** a wheel aging with a month counter to 24: "AT LEAST 12".
- **17–20s:** a cheesemaker waiting, with the calendar flipping and the wallet at "€0".
- **20–25s:** "1. DEPOSIT THE WHEELS" as wheels roll into the bank warehouse, then "2. GET A LOAN" as coins fly back.
- **25–28s:** shelves of wheels darkening as they age, with a "CLIMATE CONTROLLED" readout.
- **28–31s:** "4. REPAY / GET THE CHEESE BACK": coins go one way and the wheel comes back.
- **31–34s:** "DON'T PAY?" with a "BANK SELLS IT" stamp.
- **34–39s:** a wheel grid filling while the counter climbs to about 500,000 wheels, then €300,000,000+.
- **39–44.6s:** "WOULD YOU BANK ON CHEESE?" with YES/NO buttons, then back to the vault with "No way.", dissolving into frame 0.

## Files
- `cheese.py`: the renderer
- `audio_cheese.py`: an original plucky score, a vault door, rolling wheels, coin clinks, counter ticks and a stamp
- `voices/`: narration (Kokoro TTS, `am_onyx`, speed 1.12)
- `sources.md`: each claim with its source, plus notes

```bash
OT_FONTS=/path/to/fonts python3 cheese.py video.mp4
python3 audio_cheese.py mix.wav
ffmpeg -i video.mp4 -i mix.wav -map 0:v -map 1:a -af loudnorm=I=-14:TP=-1.5 -ar 48000 -c:v libx264 -crf 25 -c:a aac -b:a 192k out.mp4
```
