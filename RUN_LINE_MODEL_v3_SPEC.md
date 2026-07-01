# Run Line Model v3 — Built From 80 Rules Across 7 Books
## Date: 2026-03-31
## Status: SPEC — Not yet built

---

## The Core Question
The run line is -1.5/+1.5. FanDuel prices the odds on each side.
Our question: **when does the favorite WIN BY 2+ at a higher rate than FanDuel implies?**

This is NOT a win probability question — it's a margin question.
FanDuel can be right that a team wins 65% but wrong about HOW MUCH they win by.

---

## What the Books Say About Run Margins

### From Book 1 (Tango/Lichtman/Dolphin)

**R22 — Run environment context is mandatory**
Every scoring calculation must account for run environment. A -1.5 cover in a 3-run game is different from a 9-run game. High run environments (Coors, Wrigley) produce more lopsided scores. Low run environments (pitchers' parks, cold weather) produce more 1-run games — which kill run line bets.

**R54-R59 — Times Through Order (TTO) is a primary variable**
8-point wOBA degradation per trip through the lineup. By the 3rd time through, hitters have a significant advantage. **This creates blowout conditions when one starter is far better than the other** — the dominant starter suppresses runs while the weak starter gets hammered the 2nd/3rd time through. Run line edge lives here.

**R22 — Markov chains give exact scoring distributions**
We can calculate the exact probability of each score from known pitcher/lineup quality. This IS the Poisson distribution approach (R199). We don't need simulation for this — we can compute it analytically.

### From Book 2 (Baseball Prospectus)

**R85-R87 — Pitcher K/BB/GB% are the PRIMARY predictors**
ERA year-to-year correlation: .380. K rate: .726. BB rate: .807. 
**Implication for run lines:** A pitcher with a .380-correlated ERA tells us almost nothing. A pitcher with .726-correlated K rate tells us a lot. Use K/BB/GB% to project RUNS ALLOWED, not ERA.

**R88 — Leverage-based bullpen matters for margins**
Teams that use their best relievers in high-leverage spots (8th inning, 1-2 run game) prevent late-inning margin erosion. Traditional save-based teams leave ~1.6 wins/year on the table. **Implication:** Teams with leverage-smart bullpens are better at protecting leads and covering run lines.

**R103 — Team balance pitching/hitting**
Best teams: ~42% pitching / 58% hitting. Imbalanced teams are weaker than their total talent suggests. **Implication:** A team with elite pitching but weak offense may WIN but won't cover -1.5 often — they win 2-1 games. A team with elite offense and mediocre pitching may blow out opponents when they get the lead.

### From Book 3 (Marchi & Albert)

**R109-R111 — Pythagorean and run differential**
Pythagorean residuals are regression signals. Teams significantly overperforming their run differential will regress. **Implication:** A team outperforming their RS/RA differential is winning close games. Those teams DON'T cover run lines consistently — they win 1-run games. Fade them on the run line.

**R112-R114 — Run Expectancy matrix is the engine**
2B×1.08, HR×1.70 in wOBA weights. Ground balls rarely produce extra-base hits. **Implication:** Fly-ball heavy lineups vs ground-ball pitchers → low scoring. Power lineups vs ground-ball pitchers → small margin. Power lineups vs fly-ball pitchers → BIG margins potential.

**R126-R128 — Markov model produces run distributions**
Team-specific transitions must be smoothed toward league average. **Even average teams score 0 runs in 70% of innings from bases empty/no outs.** Elite pitchers push this to 78.5%. **Implication:** The difference between an elite pitcher (78.5%) and league average (70.2%) = 8.3% of innings go scoreless. Over 9 innings, that's ~0.75 fewer runs allowed. That creates consistent margin over time.

**R135-R137 — Park factors must be per event type**
Fenway's double factor ≠ HR factor. **Implication for run lines:**
- High HR parks (Coors, Chase, Globe Life) → explosive innings → higher margins possible
- High 2B parks (Fenway) → gaps, not HRs → slower run accumulation
- Pitcher's parks (Petco, AT&T) → low scoring → 1-run games → run lines hit less

### From Book 4 (Peta)

**R142-R145 — Cluster luck quantifies run scoring efficiency**
Expected runs from OBP/SLG/ISO regression vs actual runs = cluster luck.
Teams with NEGATIVE cluster luck (scoring LESS than their hitting stats justify) will regress upward.
Teams with POSITIVE cluster luck (scoring MORE) will regress downward.
**This is the run line model's most underused signal.** A team with positive cluster luck wins close games by manufacturing runs when hits cluster. When that luck reverses, they lose by 2-3 runs — covering the other team's run line.

**R146-R148 — Bullpen projects to league average**
Last year's elite bullpen ≠ this year's elite bullpen. Don't use prior-year bullpen performance. **Implication:** Every team's run line projection should use league-average bullpen going forward unless there's specific in-season data showing otherwise.

**R175-R178 — SIERA predicts runs allowed**
SIERA × 1.09 = projected total runs allowed (including unearned). SIERA is the correct pitcher input. The biggest margins come from MID-ROTATION starters — aces are already priced correctly. **This is why the run line edge isn't in Ohtani vs Bibee — it's in Game 3 of a series when each team sends their #3 starter.**

### From Book 5 (Stanford Wong)

**R198 — Correlated parlays: SP quality drives BOTH winner and under**
"In MLB: elite SP starts correlate team win + under; bad SP starts correlate opponent win + over."
**This is the key insight for run lines:**
- Elite SP → low run game → close score → harder to cover -1.5
- Bad SP → high run game → lopsided scoring → easier to cover -1.5

The run line edge might actually be ON THE UNDERDOG when the favorite has an elite starter who keeps scores close, and ON THE FAVORITE when the dog sends out a bad starter who gives up a crooked number early.

**R199-R200 — Poisson distribution for exact run line probability**
Given projected runs per team, Poisson gives exact P(home wins by 2+) and P(away wins by 2+).
**This replaces the broken legacy approach.** Instead of comparing expected margin to a fixed 1.5, compute P(team wins by 2+) and compare to FanDuel's implied probability.

### From Book 6 (Buchdahl)

**R202-R204 — Regression is a tendency, not a force**
Cluster luck regression TENDS to happen. Price it as probability, not certainty. Never bet on regression as if it's guaranteed.

**R191-R193 — Sportsbooks shade toward popular side**
Lines are shaded toward public money, not true probability. Public bets on favorites → run line for favorites is slightly shaded longer → underdog run line is slightly better value.

---

## The Run Line Model v3 Framework

### Step 1: Project Runs Per Team
Use SIERA + lineup wOBA + park factor + TTO penalty to estimate:
- Home team runs scored
- Away team runs scored

**Inputs needed:**
- Starter SIERA (we have this: `live_pitcher_stats.json` + `starter_profiles_by_season.json`)
- Lineup wOBA (we have: `batter_profiles_by_season.json` + `lineup_profiles.json`)
- Park factor (we have: `park_factors.json`)
- TTO penalty: starter goes 5 IP → 8 wOBA pts degradation in IP 4-5

### Step 2: Apply Poisson Distribution
Given projected runs, compute exact probability:
- P(home wins by 2+) = P(home -1.5 covers)
- P(away wins by 2+) = P(away -1.5 covers)

**Formula:**
For home team scoring H runs, away scoring A runs, each independently Poisson distributed:
P(H - A >= 2) = sum over all (h,a) where h-a >= 2 of P(H=h) × P(A=a)

### Step 3: Compare to FanDuel
FanDuel's run line price implies a probability.
If our P(team covers) > FanDuel's implied P by >5% → BET.

### Step 4: Apply Filters
Based on the rules:
- ❌ Skip: High-run parks (PF ≥ 1.05) — too much variance, margins unpredictable
- ❌ Skip: Starter SIERA < 3.0 for BOTH teams — pitcher's duel, margins will be tiny
- ✅ Target: One team has bad starter (SIERA > 4.5) AND good lineup (wOBA > .330)
- ✅ Target: Dog has positive cluster luck (regressing downward = more blowout losses coming)
- ✅ Target: Umpire has wide zone (run-scoring environment amplifies margins)

---

## Key Rules for Validation
Before deploying, must confirm:
- Backtest on 2022-2025 historical data using Poisson method (not margin method)
- Walk-forward validation (no lookahead)
- p < 0.001 significance
- At least 200 bets per year

---

## What This Model Does That v2 Didn't
v2: Expected margin vs fixed 1.5 → FanDuel already prices this → no edge
v3: Poisson probability vs FanDuel's implied probability → compares the RIGHT thing

v2: One-size-fits-all for all park environments
v3: Filters out high-run parks (too unpredictable), focuses on pitcher's parks and neutral parks

v2: No cluster luck
v3: Cluster luck as a signal (teams regressing downward → more blowout losses)

v2: TTO penalty ignored
v3: TTO built into run projections — weak starter goes deep into lineup 3rd time = blown margins

---

## Source Rules Specifically for Run Lines
| Rule | Source | Application |
|------|---------|-------------|
| R22 | Book 1 Ch 1 | Run environment context — adjust all projections by park/weather |
| R54-R59 | Book 1 Ch 7 | TTO penalty — starter degradation drives blowout conditions |
| R85-R87 | Book 2 Ch 2 | K/BB/GB% primary inputs — ERA is noise |
| R109-R111 | Book 3 Ch 4 | Pythagorean over-performers → fade their run lines |
| R112-R114 | Book 3 Ch 5 | Run Expectancy — power vs GB pitcher matchup |
| R126-R128 | Book 3 Ch 9 | Markov model → exact run distributions |
| R135-R137 | Book 3 Ch 11 | Park factors per event type |
| R142-R145 | Book 4 Ch 2-3 | Cluster luck — regression signal |
| R175-R178 | Book 4 Ch 21 | SIERA → runs allowed projection |
| R198 | Book 5 Ch 8 | Correlated parlays: bad SP → opponent covers run line |
| R199-R200 | Book 5 Ch 9 | Poisson distribution — exact cover probability |
| R191-R193 | Book 6 Ch 5 | Sportsbooks shade toward favorites |
