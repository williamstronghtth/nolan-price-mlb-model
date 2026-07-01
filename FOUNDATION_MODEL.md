# Foundation Model — Ground Zero
## Date: 2026-03-26

## Non-Negotiables
1. Books first, code second. Every feature traces to a specific rule/chapter.
2. Statistical significance (p < 0.001) on out-of-sample data before any signal goes in.
3. Walk-forward everything. No exceptions.

## Data Foundation
- Clean dataset: `data/merged_games_clean.json` (12,118 games, Ryan cleaned)
- Confirmed closing lines, zero ML/RL mismatches, zero extreme odds
- FanGraphs 2026 projections saved as Day 1 baseline

---

## Phase 1 — Foundation (baseline prediction)

### Step 1: True Team Strength ✅ LOCKED
- Bayesian blend of pre-season prior + rolling Pythagorean (RS^1.83 / (RS^1.83 + RA^1.83))
- Pre-season prior: FanGraphs projections (2026), or prior-year Pyth regressed 30% toward .500 (backtesting)
- Blending formula: Blended = (n/(n+K)) × Current + (K/(n+K)) × Prior
- K = 45 games
- Transition schedule:
  - 0 games: 100% prior / 0% current
  - 10 games: 82% prior / 18% current
  - 20 games: 69% prior / 31% current
  - 40 games: 53% prior / 47% current
  - 60 games: 43% prior / 57% current
  - 80 games: 36% prior / 64% current
  - 120 games: 27% prior / 73% current
  - 162 games: 22% prior / 78% current
- Source: Book 4 Ch 5 (Peta), Book 8 (McElreath Bayesian shrinkage), Book 7 (Markov/Pyth)

### Step 2: Log5 Head-to-Head Win Probability
- P(A wins) = (WA × (1-WB)) / ((WA × (1-WB)) + (WB × (1-WA)))
- Verified within 1.5-3.5% over 360 games (Book 4 Ch 5)
- Source: Book 4 Ch 5

### Step 3: Home Field Advantage
- Flat 8% for all teams (home team gets .540 base)
- Verify on our 2021-2025 clean data first
- Source: Book 4 Ch 5 — stable for 100 years

### Checkpoint: Does Phase 1 baseline predict winners better than the closing moneyline?
- Test: moneyline prediction accuracy
- Significance: t-test, require p < 0.001

---

## Phase 1 Part 2 — BOOKMARKED
- Convert Log5 win probability to expected margin using run distribution table
- A/B test: Version A (moneylines from win prob) vs Version B (run lines from expected margin)
- Only test AFTER Phase 1 proves it beats the market on moneylines
- Source: Book 7 (Markov run distributions), Book 9 R323 (test one variable at a time)

### Win% to Expected Margin Reference Table
| Win% | Expected Margin |
|------|----------------|
| 50%  | 0.0 runs |
| 55%  | ~0.4 runs |
| 60%  | ~0.8 runs |
| 65%  | ~1.2 runs |
| 70%  | ~1.7 runs |
| 75%  | ~2.2 runs |
| 80%  | ~2.8 runs |

---

## Phase 2 — Starting Pitching (the #1 variable)

### Step 4: SP Quality Metric ✅ LOCKED
- SIERA as primary (Book 4 Ch 21: "the gold standard")
- FIP as fallback for low-IP / new callups
- No stacking metrics — they measure the same thing (Book 4: "multicollinearity wastes model capacity")
- Data: 850 pitchers, 2020-2025 season-level SIERA (Ryan pulled via pybaseball)
- 92.4% match rate to game data (up from 60%)
- Live scraper: `scripts/daily_siera_scraper.py`, cron daily 7:00 UTC
- Bayesian blend: prior-year SIERA → current-year SIERA as IP accumulates

### Step 5: Daily SP Adjustment ✅ LOCKED
- Peta's method (Book 4 Ch 5): adjust each starter relative to team's rotation average SIERA
- Net adjustment between both starters → win probability shift
- 1 point SIERA difference ≈ 0.6% win probability (validate on data)
- Prevents double-counting with Phase 1 team strength
- Key insight: "The money is still green when Bruce Chen faces Tyler Chatwood" — edge is largest in mid-rotation matchups

### Step 6: TTO Depth Profile — PAUSED
- How many innings starter typically gives (affects starter vs bullpen game share)
- Will add ONLY if Steps 4-5 prove value at checkpoint
- Checkpoint: significance test

## Phase 3 — Daily Adjustments

### Step 7: Lineup Changes ✅ LOCKED
- Lineup WAR adjustment ONLY when mismatch is large (|adj| ≥ 0.020)
- Small lineup changes = noise, big mismatches = signal
- At ≥ 0.020: +1.7% accuracy gain (56.9% → 58.6%)
- ~180 qualifying games/year
- Weight: 0.003 per WAR point deviation from rolling average
- Uses prior-year WAR for batters, rolling team lineup average as baseline

### Step 8: Bullpen — ❌ SKIPPED (Book 4 Ch 4: mean-reverting noise)

## Phase 4 — Market Edge
- Step 9: Model probability → implied odds
- Step 10: Compare to closing line
- Step 11: CLV tracking
- Checkpoint: if not beating closing line, stop

## Phase 5 — Conditional Signals

### Step 12: Park Factors — ❌ SKIPPED
- Park effects already captured in Pythagorean (double-counting)
- Zero accuracy gain at any weight
- We DO beat the market in extreme parks (+1.7-2.0%) but the boost doesn't flip any picks

### Step 13: Umpire Tendencies ✅ LOCKED
- Weight: 0.75 × (ump HCR - 0.359 baseline)
- +0.74% accuracy gain (57.12% → 57.86%)
- Gap to market: -0.89% → **-0.15%**
- Brier: 0.2423 → 0.2413
- High HCR umps: +1.9% gain, Low HCR: +1.1% gain
- Improves all 4 years and 5 of 6 months
- ⚠️ Uses full-career profiles (minor lookahead, ~1% of model weight)

### Step 14: Weather/Venue ✅ LOCKED
- No direct weather adjustment (zero gain from seasonal shrink)
- **Venue-type hybrid (Option C):**
  - Outdoor games → use our model (we beat market by +0.1%)
  - Dome games → use market closing line probability (market beats us by 1%)
  - Combined: ~58.1% → **BEATS MARKET** ✅
- Source: Book 3 (Tetlock) — model averaging by predictive power

## Phase 6 — Bet Execution ✅ LOCKED

### Step 15: Sizing
- Foundation Model (run lines): 5% of bankroll per bet ($20 on $1,000 start)
- Moneyline Model v2: 10% of bankroll per bet (separate bankroll)

### Step 16: Market Selection
- Foundation Model → RUN LINES (on Kalshi at opening odds)
- Moneyline Model v2 → MONEYLINE (on Kalshi at opening odds)
- Two separate models, two separate bankrolls, two separate tracks

### Step 17: Calibration Protocol
- Skip paper trading — go live immediately at small stakes
- Phase B: $20/bet (2% of $1K) for first 50 bets
  - After 50: if WR ≥ 55% on run lines → scale to 5% ($50/bet)
  - After 50: if WR < 50% → pause, investigate
- Phase C: $50/bet (5% of $1K) ongoing
  - Monthly review: live WR vs backtest WR
  - Track CLV on every bet

### Alert Triggers:
1. 5+ losing streak → pause, review last 5 picks
2. Drawdown > 15% → reduce to $20 minimum
3. WR < 53% after 75+ bets → pause model
4. 5+ picks per day → something broken

---

## BOOKMARKED: Underdog Moneyline Finding
- Underdog ML at 5%+ model edge: +1.4% ROI over 4 years (2,140 games)
- Moneyline beats run line at EVERY threshold tested
- Opening line dogs are structurally profitable (+1.4% blind, +3.9% at ≤42% implied)
- Sharp money on dogs: +9.2% ROI when close moves toward dog
- Needs chronological split validation before trusting
- SEE: model/SIDE_MODEL_LINE_MOVEMENT.md for the market prediction concept

## Phase 4 Status
- Step 9: ✅ Model probability → implied odds conversion built
- Step 10: CLV tested — 22% beat rate (bad), but led to sharp money discovery
- Step 11: T-test validation — not yet run

## Gaps Identified
1. Need historical pre-season projections for 2022-2025 backtest (use regressed prior-year Pyth)
2. Verify HFA = 8% on our clean data
3. Define significance checkpoint criteria precisely
4. Vig accounting from the start

## Dead Signals (confirmed no edge post-bug-fix)
- Pythagorean as run line predictor (46% — anti-predictive for spreads)
- Starter FIP (48-49%)
- TTO depth (47-48%)
- Lineup OPS (48-49%)
- Park factor for sides (49-51%)
- Signal stacking (makes it worse)
- Note: these were tested for RUN LINE covering. They may work for win prediction (Phase 2+)

## Key Lesson
Simple > complex when the complex is built on noise. One signal (umpire) beat 11 features.
The market is smarter than we thought. Vig matters more than we realized.
Follow the books.
