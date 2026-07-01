# Book 4: Trading Bases
## Chapter 4: Players' Performance Projected
### Author: Joe Peta

## Key Findings — The Complete Model Assembly

### The Five Components of a Season Projection
Peta's model combines five inputs for each team:

1. **Adjusted 2010 standings** (from Ch 3: strip cluster luck + Pythagorean adjustment)
2. **Projected change in batting** (via PECOTA: compare 2011 projected WAR to 2010 actual WAR for all hitters)
3. **Projected change in starting pitching** (via PECOTA: same process for starters)
4. **Projected change in bullpen** (NOT via PECOTA — see below)
5. **10 runs = 1 win conversion** to translate all changes into expected wins

### The Phillies Walkthrough (Complete Example)
| Component | RS Impact | RA Impact |
|---|---|---|
| 2010 Actual | 772 | 640 |
| Cluster luck adjustment | -27 | +21 |
| Batting projection change | -51 | — |
| Starting pitching change | — | -70 |
| Bullpen projection | — | -15 |
| **2011 Projected** | **694** | **576** |

Pythagorean on 694/576 → projected win total for Phillies 2011.

### Bullpen Performance Reverts to League Mean — A Critical Finding
- **"To predict the WAR of a team's entire bullpen, it is more accurate to forecast league average than to use the team's actual prior year WAR"**
- Even the Yankees with Mariano Rivera: bullpen WAR ranked 11th, 24th, 1st, 7th, 10th over 5 years
- "In all but 2009, you would have come closer to estimating their WAR by guessing the prior year's league average"
- **Peta's approach: set every team's bullpen WAR to the prior year's league average** (2.9 NL, 2.5 AL for 2010)
- This is inspired by Football Outsiders' Aaron Schatz finding that third-down performance (small sample, high leverage) reverts to mean
- Bullpen = baseball's equivalent of third-down performance: small sample, high leverage, mean-reverting
- **This has enormous implications: don't pay for bullpen in projections. Teams that had great bullpens will regress. Teams with bad bullpens will improve.**

### The Value of One Elite Player — Quantified via Pythagorean
- If Detroit had FIVE Justin Verlanders (2011): 787 RS, 477 RA → Pythagorean = 115-116 wins
- NOT 120+ as most fans guess
- Verlander was worth ~5 extra wins above the average Tigers starter
- **Even the best player in baseball only adds ~5 wins vs. a replacement-level starter**
- This calibrates expectations: no single roster move swings more than ~5 wins

### WAR as the Common Currency
- WAR = how many wins a player adds above replacement level
- 1 WAR = 10 runs above replacement
- Phillies 2010 starting pitching: 18.6 WAR. Projected 2011: 25.6 WAR. Improvement: +7 WAR = 70 fewer runs allowed
- PECOTA projects WAR for every player → sum the changes → convert to runs → apply Pythagorean

### The Futures Portfolio
- After projecting all 30 teams, compared to Vegas over/under win totals
- Found 9 teams with 5+ game discrepancy
- **Allocated 10% of starting capital to futures basket:**
  - 4 "long" (over) positions at 1.25% each
  - 5 "short" (under) positions at 1% each
- This is portfolio construction, not individual bets — diversified across teams

### The 10-Runs-Per-Win Rule Applied to Roster Moves
- Phillies replaced Moyer/Kendrick with Lee/Oswalt in the rotation
- Old group: 420 IP, 207 runs allowed
- New projection: 400 IP, 160 runs allowed
- **Improvement: 47 runs = ~5 wins** from one roster change
- This is how EVERY roster move should be evaluated: project the runs impact, convert to wins

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Three additions: (1) Bullpen WAR should be projected at league average, not prior-year team performance — bullpen performance is mean-reverting and mimics randomness. Teams with elite 2024 bullpens will regress in 2025; teams with bad bullpens will improve. Don't pay a premium for "good bullpen" in preseason projections. (2) The model assembly process: adjusted prior-year standings + PECOTA batting changes + PECOTA pitching changes + bullpen-to-league-average = projected RS/RA → Pythagorean → projected wins → compare to Vegas. This is our preseason workflow. (3) Futures portfolio construction: allocate ~10% of bankroll to futures, diversified across 5-9 teams with 5+ game discrepancy from Vegas, sized at 1-1.25% per position. Long overs and short unders simultaneously. |
| NEW RULES | R146, R147, R148 |
