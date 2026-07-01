# Book 3: Analyzing Baseball Data with R
## Chapter 10: Exploring Streaky Performances
### Authors: Max Marchi and Jim Albert

## Key Findings — Streaks Are Almost Always Random

### The Clumpiness Test — The Definitive Randomness Check
- Method: compare a player's actual streaky pattern to 1,000 random rearrangements of the same hits/outs
- Measure: sum of squares of gaps between hits (clumpiness statistic)
- If observed clumpiness falls in the middle of the simulated distribution → random (not truly streaky)
- If observed clumpiness falls in the right tail → genuinely streaky (non-random)

### Suzuki 2011: NOT Truly Streaky
- Longest hitless streak: 16 AB (seems bad, but...)
- Clumpiness statistic: 3047 → falls in the MIDDLE of the simulated distribution
- **Suzuki's streaky patterns are entirely consistent with random coin-flipping at his batting average**
- His moving average swings (from .100 to .500 over 30 AB windows) are NORMAL random variation

### Ibanez 2011: GENUINELY Streaky
- Longest hitless streak: 35 AB (longest in MLB that year)
- Clumpiness statistic: falls in the RIGHT TAIL of the simulated distribution
- **Ibanez displayed MORE streakiness than random chance would produce**
- This is rare — most players pass the randomness test. Ibanez didn't.

### Longest Slumps Are Normal for the League
- 2011 longest slumps: Ibanez (35), Aybar (30), McGehee (27), Olivo (27), Ruiz (26), Ellis (25)
- Suzuki's 16 AB slump is SHORT compared to the league
- **Every season, multiple players will have 25-35 AB hitless streaks purely from randomness**
- Don't bet on "slumps ending" or "streaks continuing" — they're almost always noise

### wOBA Streakiness — SD of 5-Game wOBA as a Measure
- Compute wOBA over rolling 5-game windows for every player
- SD of 5-game wOBAs measures consistency vs streakiness
- **Most consistent 2011: Ichiro Suzuki** (SD = 0.092) — his wOBA barely moved game to game
- **Most streaky 2011: Justin Upton** (SD = 0.16+) — massive swings in 5-game performance
- BUT: consistency measured this way doesn't predict future performance. Upton's high SD doesn't mean he'll continue to be streaky.

### DiMaggio's 56-Game Streak — The Context
- DiMaggio's 56-game streak: preceded by an 8-game streak, followed by a 16-game streak
- His moving average climbed past .500 during the streak
- Longest hitless streak that season: only 3 games — remarkably consistent
- **Even this legendary streak is LESS surprising than most people think** given DiMaggio's .357 batting average that year

### The Moving Average Window Size Matters
- The appearance of streakiness depends on window width
- Narrow window (10 games): shows lots of apparent streaks → more noise
- Wide window (50 games): smooths out most variation → fewer apparent patterns
- **For our model: don't use narrow windows to evaluate "hot" or "cold" — the noise dominates**

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Three rules: (1) Most hitting streaks and slumps are random — the clumpiness test proves it. Suzuki's "streaky" 2011 was entirely consistent with random coin-flipping. Don't bet on streaks continuing or slumps ending unless you have evidence of a REAL change (injury, mechanical change, etc.). (2) Every season, multiple players will have 25-35 AB hitless streaks from pure chance — this is mathematically guaranteed. When the market overreacts to a slump, that's a buy signal if the player's fundamentals haven't changed. (3) wOBA variation over short windows (SD of 5-game wOBA) measures consistency but does NOT predict future performance — the "streakiest" player this year won't necessarily be the streakiest next year. Reinforces R26 (batter streaks = noise) with computational proof. |
| NEW RULES | R132, R133, R134 |
