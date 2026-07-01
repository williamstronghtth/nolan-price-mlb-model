# Book 1: The Book — Playing the Percentages in Baseball
## Chapter 2: WHEN YOU'RE HOT, YOU'RE HOT
### Authors: Tom Tango, Mitchel Lichtman, Andrew Dolphin

## Key Findings

### Batter Streaks — Essentially Noise
- After a 5-game hot streak (wOBA .525+): hitters performed only **5 points better** in wOBA than their norm in the next game
- After a 5-game cold streak (wOBA .195-): hitters performed only **5 points worse** than their norm
- After a 7-game streak: hot hitters +4 pts, cold hitters -8 pts in next 3 games
- The 10 HOTTEST 7-game streak hitters in 2003: collectively hit **29 points BELOW** their expected wOBA in the next 3 games
- When adjusted for park, weather, and opponent: **zero difference** between expected and actual wOBA after streaks
- No difference in DL time between hot and cold hitters (both 12.7 days avg)
- **Verdict: Batter streaks have essentially NO predictive value once you control for context**

### Pitcher Streaks — Real Signal Exists (for hot starters)
- **Hot starters (4-game streak):** pitched 11 points better in opponent wOBA than expected in next start (~0.3 ERA runs). That's 3 standard deviations — statistically significant.
- **Cold starters (4-game streak):** only 6 points worse than expected (~0.22 ERA). 1.6 SD — marginally significant.
- Hot starters' edge PERSISTED for at least 4 more starts (12 points better than expected over 4 games)
- Still some residual signal even 6 starts later (6 points)
- After only 1 bad game, starters pitched at exactly their norms — one game is not a streak
- **Health is a factor:** Hot starters spent fewer days on DL (12.4 vs 15.9 for cold). Cold pitchers are more likely nursing something.
- **Cold pitchers who are healthy:** performed at their normal level after cold streaks. Cold streak + healthy = revert to mean.

### Relievers — Weaker Signal
- Hot relievers: 7-9 points better than norm after 4-game streaks (significant)
- Cold relievers: no continued coldness after streaks
- Effect disappears faster than starters — gone by 6 games out

### Critical Caveat: Survivorship Bias
- Pitchers who continue pitching after cold streaks are a selected sample — worst performers may have been demoted/sent down. This biases cold streak data toward "recovery."

## The Book Says (direct quotes):
> **Batters:** "Always assume that a player will hit at his projected norm, regardless of how he has performed in the very recent past."

> **Pitchers:** "If a pitcher has pitched exceptionally well for four consecutive appearances, we can expect him to continue to pitch better than his norm. If a pitcher has pitched poorly for several appearances, if he is otherwise physically and mentally fit, we can expect him to pitch at his usual level."

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Batter streak narratives are now confirmed noise — ignore them entirely in model. Pitcher hot streaks ARE real signal for starters (11 wOBA pts, ~0.3 ERA for 4+ starts). Cold pitcher streaks only matter if there's an injury/health concern; healthy cold pitchers revert to mean. Model now treats batter and pitcher streaks asymmetrically. New actionable edges: fade "hot lineups," back hot starters, and buy low on healthy cold pitchers. |
| NEW RULES | R26-R30 |
