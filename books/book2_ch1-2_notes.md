# Book 2: Baseball Between the Numbers
## Chapter 1-2: Is David Ortiz a Clutch Hitter?
### Author: Nate Silver

## Key Findings

### Win Expectancy (WinEx) — The Right Framework for Clutch
- WinEx measures actual wins contributed by comparing team win probability before/after each PA
- Dynamic: values different hits differently in different situations (unlike static stats like runs created)
- A HR leading off the 1st improves win% by ~9%. A "close and late" HR in a meaningless base/out state might only improve it by ~1%. The first one is more valuable but never called "clutch"
- WinEx naturally captures hidden-clutch situations (leading off innings, 1 out man on 3rd, etc.)

### Ortiz's 2005: Outlier, Not Skill
- 2005 WinEx: +7.31 (5th best season since 1972). LMLVW (predicted): +3.68. Clutch score: +3.63
- But his other seasons: clutch scores of +1.48, +0.81, -0.28, +0.21, -0.32
- Take away 2000 and 2005 and his lifetime clutch rating ≈ zero
- **Tony Gwynn never had a .240 batting average season. You'd expect similar consistency from a real "clutch skill"**

### The Definitive Clutch Hitting Test
- Split careers into even/odd year halves for 292 players with 5,000+ PA each half
- Correlation between even-year and odd-year clutch ratings: **.33** (R² = .10)
- **10% of clutch hitting is skill, 90% is luck**
- This is HIGHER than previous studies found — but still overwhelmingly random

### The Breakdown: What Produces Wins at the Plate
- **70%** overall hitting ability (LMLVW)
- **28%** luck
- **~2%** clutch/situational hitting skill
- Adding 3-year clutch history to the model improves WinEx prediction from 70% → 71-72%. Barely moves the needle.

### Plate Discipline = Best Predictor of Clutch Skill
- Walk rate and strikeout rate have statistically significant relationship with clutch rating
- "Batting eye" (2 × walk rate - K rate) correlates .29 with clutch rating
- Why: disciplined hitters can adjust their approach situationally (wait for the right pitch, slap a single when needed, drive a ball when power is needed)
- Undisciplined hitters are at the pitcher's mercy — can't adjust
- **This provides ANOTHER incentive to value plate discipline / OBP — it correlates with the tiny clutch skill that exists**

### Famous Clutch Hitters — Mostly Myth
- Reggie Jackson, Tony Perez, Derek Jeter: all NEGATIVE clutch ratings
- Joe Carter: barely positive (+0.17 per 650 PA)
- Mark Grace: best clutch hitter since 1972 (+13.68 career) — known for plate discipline
- Best clutch hitters list dominated by disciplined, high-walk, low-K players
- Worst clutch hitters: poor plate discipline, free swingers

### Leverage
- Leverage score measures how important each PA is (1.00 = average)
- Range among regulars: 0.92 to 1.21 — doesn't vary much
- Cleanup hitters and players on teams in close games get slightly more clutch opportunities
- Must account for leverage when comparing WinEx across players

## The Book Says (key passage):
> "Producing wins at the plate is about 70 percent overall hitting ability, 28 percent dumb luck, and perhaps 2 percent clutch- or situational-hitting skill."

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Clutch hitting analysis deepened: 10% skill / 90% luck (R² = .10), reinforcing R37 from Book 1 but with more precise quantification. The 2% clutch skill that exists correlates with plate discipline (walk rate, K rate) — another reason our model should heavily weight OBP. WinEx framework is the correct way to evaluate player contribution (not counting stats). Famous "clutch hitters" (Jeter, Jackson, Perez) are mostly myth — their clutch ratings are zero or negative. When the market prices a player's "clutch reputation" into lines, that's exploitable noise. Leverage varies only 0.92-1.21 among regulars — don't overweight batting-order-driven leverage differences. |
| NEW RULES | R83 |
