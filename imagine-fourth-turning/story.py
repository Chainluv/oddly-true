"""Script for NO WAY. IMAGINE THIS, Episode 01: "The World After the Fourth Turning" (long form, 16:9).
(id, section, display text). Spoken text is derived with SAY (numbers spelled out for TTS); sentences match 1:1.

Accuracy notes (Dec 2026):
- Strauss–Howe generational theory: William Strauss and Neil Howe, "Generations" (1991) and "The Fourth Turning" (1997).
  It proposes a saeculum of roughly 80–100 years with four turnings: High, Awakening, Unraveling, Crisis. It is a
  debated theory, not an established law; critics call it vague and hard to test. The script says so.
- The three earlier American Crises in the theory: the American Revolution, the Civil War, and the Great Depression
  plus World War II.
- Neil Howe, "The Fourth Turning Is Here" (2023), treats the 2008 financial crisis as the catalyst of the current Crisis.
- Everything from the "Reset" chapter onward is an illustrative scenario, labelled on screen as one possible future,
  not a prediction. No statistics or quotations are invented.
"""

SECTIONS = ["open", "title", "seasons", "winter", "reset", "millennials", "genz", "alpha", "day", "risk", "end"]

P = [
    # ---------------- 1. imagine this (cold open)
    ("o1", "open", "Imagine waking up in the year 2045."),
    ("o2", "open", "Your children are growing up in a world almost unrecognizable to the one you inherited."),
    ("o3", "open", "Artificial intelligence has transformed the meaning of work. Entire industries that once employed millions of people have disappeared."),
    ("o4", "open", "Neighborhoods have become communities again. Education no longer revolves around memorizing information. Medicine focuses more on preventing disease than simply treating it."),
    ("o5", "open", "And for the first time in generations, millions of people are asking a different question. Not, how do I survive? But, what do I want to contribute to the world?"),
    ("o6", "open", "It sounds like science fiction. But what if the chaos we're experiencing today is actually the beginning of that transformation?"),
    ("o7", "open", "What if the world isn't ending? What if an era is?"),
    # ---------------- 2. history moves in seasons
    ("h1", "seasons", "In the early 1990s, two American writers, William Strauss and Neil Howe, proposed a bold idea about history."),
    ("h2", "seasons", "Their theory says that modern Anglo-American history moves in recurring cycles, each lasting roughly 80 to 100 years, about the length of a long human life."),
    ("h3", "seasons", "And each cycle, they argued, passes through four turnings, like the four seasons."),
    ("h4", "seasons", "The First Turning is spring. A High. Institutions are strong, and people feel collectively optimistic."),
    ("h5", "seasons", "The Second Turning is summer. An Awakening. A time of spiritual searching, individuality and cultural rebellion."),
    ("h6", "seasons", "The Third Turning is autumn. An Unraveling. Trust in institutions fades, and society fragments."),
    ("h7", "seasons", "And the Fourth Turning is winter. A Crisis. A period of upheaval that ends with the old order transformed."),
    ("h8", "seasons", "According to this theory, civilizations experience seasons, just as nature does."),
    ("h9", "seasons", "And crisis creates the conditions for something new."),
    ("h10", "seasons", "Strauss and Howe pointed to three great American crises. The American Revolution. The Civil War. The Great Depression and the Second World War."),
    ("h12", "seasons", "But historical patterns are not laws of nature. Many historians are skeptical of the theory, and critics say it's too loose to truly test."),
    ("h13", "seasons", "Still, it raises an interesting question. What if we are living through another great transition?"),
    # ---------------- 3. the winter of an era
    ("w1", "winter", "In a 2023 book, Neil Howe argued that America's current Fourth Turning began with the financial crisis of 2008."),
    ("w3", "winter", "Economic instability. Rising housing costs. Political polarization. Falling trust in institutions. A global pandemic. And artificial intelligence."),
    ("w4", "winter", "For an entire generation, adulthood has felt like a moving target."),
    ("w5", "winter", "The promise was simple. Go to school. Get a job. Work hard. Buy a home. Build a family. Retire comfortably."),
    ("w6", "winter", "But somewhere along the way, that promise became harder and harder to fulfill."),
    ("w7", "winter", "Technology connected billions of people, yet many felt more isolated than ever. Information became abundant, while trust became scarce."),
    ("w8", "winter", "And just as society was struggling to adapt, artificial intelligence arrived, with the potential to transform the economy itself."),
    ("w9", "winter", "Perhaps the greatest crisis of this era isn't simply economic or political. Perhaps it's a crisis of meaning."),
    # ---------------- 4. the reset (speculative from here)
    ("r1", "reset", "Now, imagine this. What follows is not a prediction. It's one possible future."),
    ("r2", "reset", "Imagine that sometime in the next decade, these pressures reach a breaking point. Not through a single catastrophe, but through a series of changes that make the old systems harder and harder to maintain."),
    ("r3", "reset", "Artificial intelligence automates more administrative, creative and technical tasks. Companies discover they can produce more with fewer employees. Millions of workers are forced to reconsider their careers."),
    ("r4", "reset", "Governments face growing pressure to rethink taxation, employment, education and the distribution of wealth. The old relationship between labor and survival begins to change."),
    ("r5", "reset", "Some communities experiment with guaranteed income. Others build cooperative businesses, shorter working weeks, public technology infrastructure and new forms of ownership."),
    ("r6", "reset", "The transition is uncomfortable. Some people benefit enormously. Others struggle to find their place."),
    ("r7", "reset", "But eventually, society has to confront a question it can no longer avoid. If machines can do more of the work that keeps civilization running, what should human beings be doing with their time?"),
    # ---------------- 5. the millennials who rebuilt the world
    ("m1", "millennials", "Imagine that the generation once criticized for struggling to reach traditional adulthood becomes the generation that rebuilds it."),
    ("m2", "millennials", "Millennials, now in middle age, carry the memories of financial crises, technological revolutions, political division and a global pandemic."),
    ("m3", "millennials", "They remember life before smartphones became extensions of the human body. They grew up analog and came of age digital."),
    ("m4", "millennials", "And perhaps those experiences become their greatest advantage. Instead of rebuilding the exact world they inherited, they ask which parts of it were worth keeping."),
    ("m5", "millennials", "Community becomes valuable again. Financial literacy becomes essential. Mental and physical well-being move to the center of education."),
    ("m6", "millennials", "Success starts to mean something more than accumulating wealth. The generation that spent its youth searching for stability now has the chance to create it."),
    # ---------------- 6. gen z and the cultural renaissance
    ("g1", "genz", "Meanwhile, another generation begins reshaping the culture of this emerging world. Generation Z."),
    ("g2", "genz", "Raised inside the internet, they've seen both its extraordinary possibilities and its psychological costs."),
    ("g3", "genz", "But in a world where artificial intelligence can generate nearly unlimited content, something unexpected becomes valuable again."),
    ("g4", "genz", "Authenticity. Human experiences. Original perspectives. Physical connection."),
    ("g5", "genz", "Art made not because it can be made, but because someone has something meaningful to say."),
    ("g6", "genz", "Imagine a cultural renaissance where technology becomes an instrument, not the center of human life. Music, film, storytelling, architecture and design enter a new era of experimentation."),
    ("g7", "genz", "Gen Z helps redefine what it means to be human in an increasingly artificial world."),
    # ---------------- 7. generation alpha: the architects of renewal
    ("a1", "alpha", "And then there is Generation Alpha. A generation that never knew a world without intelligent machines."),
    ("a2", "alpha", "To them, artificial intelligence may feel as ordinary as electricity feels to us."),
    ("a3", "alpha", "Imagine children learning history by walking through immersive recreations of ancient cities. Imagine education that adapts to each child, instead of forcing every child into the same system."),
    ("a4", "alpha", "Imagine healthcare that can spot certain diseases before symptoms appear. Imagine cities designed around clean energy, green space, walkability and human connection."),
    ("a6", "alpha", "Millennials teach them resilience. Generation Z teaches them imagination. And Generation Alpha inherits the responsibility of deciding what to build next."),
    ("a7", "alpha", "Perhaps they become the architects of renewal. Not because their generation is destined to save humanity, but because every generation inherits the consequences of the decisions made before it."),
    # ---------------- 8. a day in the year 2045
    ("d1", "day", "Imagine waking up on an ordinary Tuesday morning in 2045."),
    ("d2", "day", "Your home produces much of its own energy. Your AI assistant helps organize your responsibilities, keep an eye on your health and handle routine paperwork."),
    ("d3", "day", "Your child walks to a neighborhood learning center, where education blends technology, practical skills, creativity and human interaction."),
    ("d4", "day", "You still work. But perhaps you work fewer hours than your parents did. Some of your time goes to creating. Some to learning. Some to your community."),
    ("d5", "day", "Local businesses sit alongside highly automated global industries. Neighborhood gardens grow fresh produce."),
    ("d6", "day", "Technology is everywhere. But the most valuable experiences are the ones that can't be downloaded."),
    ("d7", "day", "A conversation with a friend. A meal with your family. Making something with your hands. Watching the sunset without feeling the need to film it."),
    ("d8", "day", "Humanity hasn't abandoned technology. It has simply started to reconsider what technology is for."),
    # ---------------- 9. the future is not guaranteed
    ("k1", "risk", "Of course, none of this is guaranteed."),
    ("k2", "risk", "The same artificial intelligence that could lighten the burden of work could also concentrate wealth and power."),
    ("k3", "risk", "The same technology that could improve healthcare could threaten privacy. The same systems that could connect communities could become tools of surveillance and control."),
    ("k4", "risk", "A crisis does not automatically produce a better civilization. History offers examples of renewal, but also of societies that failed to learn from their mistakes."),
    ("k5", "risk", "The Fourth Turning is a theory, not a prophecy. The future won't be decided by a generational cycle. It will be decided by the choices people make while living through it."),
    # ---------------- 10. the beginning of something new
    ("e1", "end", "Perhaps future generations will look back at the early twenty-first century the way we look back at the Great Depression, or the Industrial Revolution."),
    ("e2", "end", "A difficult, confusing, transformative period, when the old world was giving way to something new."),
    ("e4", "end", "And perhaps the greatest opportunity of our lifetime isn't to return to the world we once knew. But to build a world that has never existed before."),
    ("e5", "end", "A world where progress is measured not only by what machines can do, but by what human beings are finally free to become."),
    ("e6", "end", "We don't know what comes after this era. But imagine what it could be."),
    ("e7", "end", "No way."),
]

SAY = [("2045", "twenty forty-five"), ("1990s", "nineteen nineties"), ("80 to 100", "eighty to a hundred"),
       ("2023", "twenty twenty-three"), ("2008", "two thousand eight"), ("Anglo-American", "Anglo American"),
       ("AI ", "A I ")]


def spoken(text):
    for a, b in SAY:
        text = text.replace(a, b)
    return text


P = [(pid, sec, spoken(disp), disp) for pid, sec, disp in P]

SPEED = 1.0            # long-form narrator pace: natural, a little brisker than the 0.88 histories, to land near 10 min
PAUSE_DEFAULT = 0.6
PAUSE_SECTION = 1.2
PAUSE_AFTER = {"o1": 1.6, "o2": 1.0, "o5": 1.4, "o7": 1.2, "h9": 1.4, "h13": 1.2, "w9": 2.0, "r1": 1.2, "r7": 1.6,
               "g4": 1.2, "g7": 1.2, "a7": 1.4, "d1": 1.2, "d7": 2.2, "k1": 1.2, "k5": 1.6, "e4": 1.2,
               "e6": 7.0, "e7": 1.0}
TITLE_CARD = 5.0        # NO WAY. / IMAGINE THIS / THE WORLD AFTER THE FOURTH TURNING
CHAPTER_CARD = 2.8      # elegant chapter titles
CHAPTERS = {"seasons": "HISTORY MOVES IN SEASONS", "winter": "THE WINTER OF AN ERA", "reset": "THE RESET",
            "millennials": "THE MILLENNIALS WHO REBUILT THE WORLD", "genz": "GEN Z AND THE CULTURAL RENAISSANCE",
            "alpha": "GENERATION ALPHA", "day": "A DAY IN THE YEAR 2045", "risk": "THE FUTURE IS NOT GUARANTEED",
            "end": "THE BEGINNING OF SOMETHING NEW"}
START_PAD = 4.0         # black screen, ambience and a low tone before the first line
END_PAD = 12.0          # end-screen hold with the question
