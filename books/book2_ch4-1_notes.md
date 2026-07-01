# Book 2: Baseball Between the Numbers
## Chapter 4-1: What if Rickey Henderson Had Pete Incaviglia's Legs?
### Author: James Click

## Key Findings — Reinforces Book 1 Ch 5 & 11 with Deeper Analysis

### Stolen Bases: Massively Overrated
- Henderson's record 130-steal season (1982): only **+1.6 net runs** (22.2 gained - 20.6 lost from 42 CS)
- Incaviglia's 1986 rookie baserunning: cost about 0.5 runs
- Difference between the greatest basestealer EVER and a slug: **~2 runs** in that season
- **No player in all of MLB added even 1 win through base-stealing alone in 2004**
- Podsednik (70 SB, led MLB): +6.4 net runs. Beltran (42 SB in 45 attempts): +5.6 runs — nearly as much with 28 fewer steals
- Juan Pierre (45 SB, 24 CS): actually **cost the Marlins 1.7 runs**

### Break-Even Rates Have Risen with Run Scoring
- 1960s: ~63% break-even
- 2001 peak: ~78% break-even
- 2004: ~73% break-even
- As offense increases, SB value decreases and CS cost increases → break-even rises

### Extra Bases on Hits > Stolen Bases
- Taking first-to-third on a single (0 outs): worth 0.3871 runs → **1.5x more valuable than stealing 2nd** (0.2337 runs)
- Rod Carew's best baserunning season (1977): 9.3 EqBR — still less than 1 win
- McGwire's worst (1999): -9.7 EqBR
- Career leaders: Robin Yount > Rickey Henderson in extra-base running (Yount less caught)
- **Best baserunners generate ~1 extra win per year maximum**

### Henderson vs Incaviglia — Career Difference
- If Henderson had Incaviglia's legs for his entire career: ~5 fewer wins in 25 seasons
- Henderson's real value was his elite OBP (.401 career), not his legs

### Distraction Effect of Base Stealers — Small
- Top 20% most aggressive base stealers on 1st: batters behind them improved OPS by 24 pts
- Slowest 20%: batters improved by 13 pts
- **Difference: only ~11 OPS points** — inconsistent across years, marginal at best
- Reinforces Book 1 Ch 11: disruptive runners hurt the batter by 22 wOBA points, partially offsetting any defensive distraction

### Win Expectancy Framework for SB Decisions
- **SB value increases exponentially in late innings** — not linearly
- Roberts's steal in 2004 ALCS (9th inning, down 1): worth 4x a similar 1st-inning steal
- **Break-even rates by situation (tie game, runner on 1st, 0 outs):**
  - 1st inning: ~70% (home), ~73% (visitor)
  - 5th inning: ~68% (home), ~72% (visitor)
  - 9th inning: ~60% (home), ~68% (visitor)
- **Break-even drops as the game gets later** — late steals are higher reward per success
- Break-even by run differential: leading = lower threshold, trailing = higher threshold
- Team run-scoring environment has minimal effect on SB value (0.3% difference between 3.8 R/G and 5.2 R/G teams)

### GIDP Avoidance — Mostly Luck
- Year-to-year correlation of DP% per opportunity: extremely low
- Defenses adjust positioning to batter speed → cancels out speed advantage
- Very few players show consistent DP avoidance skill over careers
- Breaking up DPs at second: no consistent skill detected

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Baserunning value ceiling confirmed: ~1 win/year max between best and worst runners. The model should weight baserunning as a minor factor — far below pitching, hitting, and defense. SB value is game-state dependent (reinforces R75): late innings of close games = highest value, trailing by 2+ = worst time to steal. Extra bases on hits are more valuable than stolen bases — track team baserunning efficiency (EqBR) as a minor model input. GIDP avoidance is mostly luck — don't model individual DP rates. The "distraction effect" of speed is real but tiny (~11 OPS points) and inconsistent — don't overweight it. |
| NEW RULES | R94 |
