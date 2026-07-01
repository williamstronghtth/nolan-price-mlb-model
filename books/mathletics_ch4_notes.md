# Mathletics — Chapter 4: Evaluating Hitters by Monte Carlo Simulation
## Author: Wayne Winston

## Core Method

### How the Simulation Works
1. **Assign probabilities to every possible plate appearance outcome** from a player's actual stats:
   - Strikeout, Walk, HBP, Error
   - Long single (advance runners 2 bases), Medium single (score from 2nd), Short single (advance 1 base)
   - Short double (advance 2), Long double (score from 1st)
   - Triple, Home run
   - GIDP, Normal ground out, Line drive/infield fly, Long fly, Medium fly, Short fly

2. **Track base/out state through each at-bat** — the simulation knows who's on base and how many outs

3. **Each plate appearance:** generate random number → map to outcome based on player's probability distribution → update base/out state → record runs scored

4. **Play out thousands of innings** → average runs per inning → multiply by 8.91 (avg innings batted per game)

### Key Probability Breakdowns
From historical data (Cook's Percentage Baseball + Sagarin):
- **Singles:** 30% long, 50% medium, 20% short
- **Doubles:** 80% short, 20% long
- **Outs in play:** 53.8% ground balls, 15.3% infield fly/line drive, 30.9% fly balls
- **Ground outs:** 50% GIDP, 50% normal GO
- **Fly balls:** 20% long, 50% medium, 30% short
- **Errors:** 1.8% of (AB + SF + SB)

### Validation
Winston simulated 50,000 innings using composite 2006 MLB stats → **within 1% of actual runs per game**. This confirms the model is properly calibrated.

## Critical Insight: Why Monte Carlo > Linear Weights for Extreme Players

### The Joe Hardy Problem
A hypothetical player who gets a HR 50% of the time and makes an out 50%:
- **Runs Created formula says:** 54 runs per game (wrong — impossibly high)
- **Linear Weights says:** 36.77 runs per game (also wrong — too high)
- **Monte Carlo simulation says:** 27 runs per game (correct)

**Why Runs Created and Linear Weights fail:** They assume runs scale linearly with player quality. But baseball has a structural cap — you can only score as many runs as you have base/out states to work with. The simulation naturally respects this because it tracks the actual game mechanics.

**The implication for our model:** Simple formulas (like our Poisson projection) may overestimate or underestimate runs for extreme matchups. The simulation handles all cases correctly because it models the actual game.

## Application: Player Marginal Value

### Pujols 2006 Case Study
1. Simulate Cardinals WITHOUT Pujols (all batters = average Cardinal stats): 706 projected runs
2. Simulate Cardinals WITH Pujols (10.2% of PA use Pujols's stats, rest use team average): 853 projected runs
3. Difference: +147 runs → +6.38 wins via Pythagorean

**Key method:** Replace ONE player's probabilities with a specific player's stats while keeping the rest at team average. This isolates individual contribution.

### For Our Run Line Model
Same method applies to projecting TODAY'S lineup:
1. Get each batter's probability distribution (from 2025 stats + 2026 PA blended)
2. Simulate innings with those 9 specific batters in order
3. Get full run distribution — not just average, but P(0 runs), P(1 run), P(2 runs), etc.
4. Compare home team distribution vs away team distribution → P(home wins by 2+)

## Input Requirements
Per batter:
- PA, AB, BB, HBP, 1B, 2B, 3B, HR, SO, SF, SB (all available from MLB Stats API)
- Singles breakdown: long/medium/short (use 30/50/20 historical default or Statcast exit velo)
- Doubles breakdown: short/long (use 80/20 default)
- Out type breakdown: GB/LD+IF/FB (available from Statcast or approximated from GB%)

Per pitcher:
- Opponent batting stats against this pitcher type (or use pitcher's K%, BB%, HR%, GB%)
- TTO penalty: degrade opponent wOBA by +8 pts per trip through order

## Concrete Rules for Our Model

**R_MC1:** Monte Carlo simulation is more accurate than Poisson for extreme matchups (very good vs very bad teams). For average matchups, Poisson is sufficient.

**R_MC2:** Validate simulation by running on league-average stats — must produce within 1% of actual league runs/game.

**R_MC3:** 50,000 innings (5,555 games) is sufficient for convergence to within 1%.

**R_MC4:** Single-type breakdown (long/medium/short) affects base advancement and run scoring. Use 30/50/20 split as default. Can refine with Statcast sprint speed data.

**R_MC5:** GIDP rate (50% of ground outs) significantly affects run scoring for GB-heavy pitchers. This is where GB% pitcher advantage shows up in the simulation — more GIDP = fewer runs = smaller margins = harder to cover run lines.

**R_MC6:** To evaluate a lineup change, replace one batter's probability distribution and re-simulate. This is how we'd measure the impact of a star being scratched from the lineup.
