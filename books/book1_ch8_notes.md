# Book 1: The Book — Playing the Percentages in Baseball
## Chapter 8: LEVERAGING RELIEVERS
### Authors: Tom Tango, Mitchel Lichtman, Andrew Dolphin

## Key Findings

### The Save Situation Is Mismanaged — The Core Insight

**9th inning, 3-run lead, bases empty:**
- Ace reliever win rate: 97.5%. Average reliever: 95.5%. Difference: **0.02 wins**
- This happens ~8-9 times per season per team → total gain from using ace: 0.2 wins/season
- **Wasting your ace here is the norm, and it's wrong**

**Leverage scales by run lead:**
- 3-run lead, 9th: .02 win advantage for ace
- 2-run lead, 9th: .04 win advantage (2x)
- 1-run lead, 9th: .06 win advantage (3x)
- **For every 1 win gained pitching the ace with 3-run lead, you get 3 wins with a 1-run lead**

**8th inning is MORE leveraged than 9th with 3-run lead:**
- 1-run lead, entering 8th: .047 wins per inning (top) / .050 (bottom) for ace vs average
- 2-run lead, 8th: ~.034 wins per inning
- 3-run lead, 8th: ~.022 wins per inning
- **The 8th inning with a 1-2 run lead is MORE valuable than the 9th with 3-run lead**

### Leverage — The Key Concept
- Average leverage = 1.0 (random point in the game)
- Ace relievers should target leverage ≥ 1.50
- Ace relievers from 1999-2002: average leverage of only 1.9 (should be 2.3)
- **19% of ace reliever appearances were in games with leverage < 0.70** — complete waste
- Optimal scheduling: 45 high-leverage games (2.8), 10 normal (1.0), 5 low (0.2) = 2.3 leverage
- Gain from better scheduling: ~1 extra win per season

### When to Use Ace in 9th with 3-Run Lead
- Bases empty, no outs: leverage = .019 — basically random. **DON'T bring in ace**
- Runners on base, 0-1 outs: leverage ≥ .030 — bring in ace
- Two runners on, no outs: leverage ≥ .040 — definitely bring in ace
- Bases loaded, 2 outs: leverage = .021 per out, but only 1 out to go → 3x random → bring in ace

### Ace Relievers CAN Pitch 2 Innings
- Entering 8th to face 1-2 batters: wOBA of .245 (Pedro-level)
- Then in 9th: wOBA of .280 (their normal elite level)
- No performance degradation from pitching 8th + 9th
- Average 5.8 batters and 22 pitches when entering 8th — perfectly sustainable
- Relievers of the 1970s-80s averaged 25 pitches/game and had comparable career lengths

### Back-to-Back / Workload — No Effect Found
- Top 3% most "depleted" relievers (16-24 batters over 5 days): wOBA .323
- Their normal performance: .323. **No effect.**
- Top 10% most depleted: .319 depleted vs .321 normal. Still nothing.
- **Relievers can handle 30-40% more workload than current usage**
- The tank depletion point was never reached in 1999-2002 data

## The Book Says (key quotes):
> "The three-run lead is an almost sure thing, with a 2% difference. Be careful cashing in on that 2% today at the risk of losing more tomorrow."

> "For every 1 win with a 3-run lead, you get 2 wins with a 2-run lead, 3 wins with a 1-run lead."

> "The 8th inning with a 1-2 run lead provides a better opportunity for your ace than the 9th with a 3-run lead."

> "Relief pitchers should be brought in in the 8th inning of close games."

> "Current relief pitchers could handle a 30-40% increase in workload."

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Leverage is now a formal model input for bullpen evaluation. Teams that deploy their best reliever by save situations (9th, 3-run lead) instead of leverage situations (8th, 1-2 run lead) are leaving ~1 win/season on the table. The "closer" role as currently constructed is suboptimal — teams that use leverage-based bullpen management have a structural edge. For totals/spreads: evaluate how well a team deploys its bullpen in high-leverage spots, not just how good the closer's ERA is. Back-to-back reliever usage is NOT a red flag — no performance degradation found even in extreme cases. |
| NEW RULES | R60-R64 |
