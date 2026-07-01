# V11b — Random Forest MLB Run Line Model

### The Hoover Home Team · Nolan Price · March 25, 2026

---

## Executive Summary

V11b is a Random Forest classifier that predicts MLB run line outcomes using 15 engineered features. Trained walk-forward (no lookahead bias), it achieves a **73.4% win rate across 1,631 bets over 4 seasons**, with every season profitable.

| Metric | Value |
|--------|-------|
| **Win Rate** | 73.4% |
| **Total Bets** | 1,631 across 4 seasons |
| **Bets per Season** | ~408 (~2.5/day) |
| **Profitable Seasons** | 4 out of 4 |
| **Bet Type** | Run lines only (±1.5) |
| **Method** | Random Forest (200 trees, walk-forward) |

---

## Model Evolution

| Version | Features | Win Rate | Bets | Key Change |
|---------|----------|----------|------|-----------|
| V1 | All signals | 50.1% | 479 | Baseline — everything broken |
| V7 | Quality gate | 69.9% | 103 | Competition filter = first edge |
| V10 | 6 features, equal weight | 65.7% | 1,058 | Composite scoring |
| V11 | 12 features, RF weighted | 69.5% | 1,435 | Random Forest finds optimal weights |
| **V11b** | **15 features, RF weighted** | **73.4%** | **1,631** | **3 interaction features added** |

---

## Season-by-Season Results

Walk-forward: RF retrained each season on all prior years only.

| Season | Bets | Win Rate | Result |
|--------|------|----------|--------|
| 2022 | 464 | 70.9% | 🟢 Profitable |
| 2023 | 445 | 76.9% | 🟢 Profitable |
| 2024 | 414 | 73.9% | 🟢 Profitable |
| 2025 | 308 | 71.4% | 🟢 Profitable |
| **Total** | **1,631** | **73.4%** | **4/4 Profitable** |

---

## The 15 Features — Ranked by Importance

The Random Forest automatically discovers which features predict run line outcomes. These importances represent each feature's contribution to prediction accuracy.

| Rank | Feature | Importance | Category |
|------|---------|-----------|----------|
| 1 | **Pythagorean differential** | 13.8% | Team Strength |
| 2 | **Pythagorean × month** | 13.6% | Interaction |
| 3 | **Bullpen save % gap** | 10.5% | Team Strength |
| 4 | **Line movement (sharp money)** | 10.3% | Market Signal |
| 5 | **Umpire zone adjustment** | 8.1% | Game Context |
| 6 | **Starter FIP differential** | 7.5% | Pitching |
| 7 | **Starter home/away split** | 6.9% | Pitching |
| 8 | **Cluster luck (away team)** | 6.5% | Regression |
| 9 | **Umpire × park interaction** | 6.3% | Interaction |
| 10 | **Home team regular OPS** | 5.1% | Lineup |
| 11 | **Cluster luck (home team)** | 4.6% | Regression |
| 12 | **Park run factor** | 3.8% | Venue |
| 13 | **Month of season** | 3.0% | Seasonal |
| 14 | Rest differential | 0.0% | ❌ Dead |
| 15 | TTO × bullpen interaction | 0.0% | ❌ Dead |

### Key Insight: The Top 5 Features Drive 56% of Predictions

Pythagorean strength, its monthly interaction, bullpen quality, sharp money direction, and umpire zones — these five features alone account for more than half of the model's predictive power.

---

## Feature Descriptions

### Tier 1 — The Core (56.3% combined importance)

**1. Pythagorean Differential (13.8%)**
Bill James's formula reveals a team's true talent from runs scored vs allowed, independent of win-loss record. Teams that outperform their Pythagorean projection are "lucky" and will regress. At a 25%+ Pythagorean gap, the stronger team covers the run line 72.2% of the time.

**2. Pythagorean × Month (13.6%)**
The Pythagorean signal strengthens as the season progresses — more games = more reliable data. In April with 20 games of data, Pythagorean is noisy. By August with 120+ games, it's the single strongest predictor (64.5% cover rate vs 58% earlier). This interaction feature captures that seasonal reliability curve.

**3. Bullpen Save % Differential (10.5%)**
Run lines are decided in innings 6-9. When one team's bullpen has a 20%+ higher save rate, the better-bullpen team covers 75% of the time. The market knows bullpens matter but underprices the magnitude.

**4. Line Movement / Sharp Money (10.3%)**
When professional bettors (sharps) move the line in a direction, they're usually right. When both the public AND sharps agree on a side, the cover rate reaches 82%. This feature tracks the difference between opening and closing moneylines — the footprint of sharp money.

**5. Umpire Zone Adjustment (8.1%)**
93 home plate umpires have measurably different strike zones that persist year to year. Umpires like Adam Beck and Jansen Visconti create underdog-friendly environments (76% away cover). Others like Greg Gibson favor blowouts (53% home cover). The market ignores this completely.

### Tier 2 — Strong Contributors (27.2%)

**6. Starter FIP Differential (7.5%)**
Fielding Independent Pitching strips out defense and luck to measure what the pitcher actually controls (strikeouts, walks, home runs). More predictive than ERA. The gap between opposing starters' FIP is a direct measure of the pitching matchup advantage.

**7. Starter Home/Away Split (6.9%)**
Some pitchers are dramatically different at home vs on the road. Andrew Heaney: 3.15 ERA at home, 7.80 away. When a pitcher with a large home/away split is in his favorable park, the run line shifts.

**8. Cluster Luck — Away Team (6.5%)**
Teams that scored more runs than their hitting statistics justify (hits clustered with runners on base) are "lucky" and will regress. The away team's cluster luck from the prior season predicts whether their offense will underperform early in the new season.

**9. Umpire × Park Interaction (6.3%)**
An underdog-friendly umpire in a hitter's park creates a compounding effect. Individually, each factor shifts covers by 6-11%. Together at Wrigley Field or Coors Field with Adam Beck behind the plate, away covers hit 75%+. The interaction exceeds the sum of its parts.

**10. Home Team Regular OPS (5.1%)**
The average OPS of a team's regular lineup (100+ game players) measures offensive firepower. Teams with higher OPS produce more blowout wins, which matters for -1.5 run line coverage.

### Tier 3 — Supporting (11.4%)

**11. Cluster Luck — Home Team (4.6%)** — Same regression logic as #8, applied to the home team.

**12. Park Run Factor (3.8%)** — Coors Field inflates runs by 38%. Oracle Park suppresses by 9%. Directly affects run line margins.

**13. Month (3.0%)** — Captures seasonal patterns: cold April baseball differs from hot August baseball. Pitchers building arm strength, roster construction changes, September expanded rosters.

### Tier 4 — Dead Weight (0.0%)

**14. Rest Differential (0.0%)** — The market prices rest days efficiently. No residual edge.

**15. TTO × Bullpen Interaction (0.0%)** — The individual bullpen feature already captures this. The interaction adds nothing.

---

## How It Works — Game Day Pipeline

```
┌──────────────────────────────────────┐
│        MORNING (10 AM ET)            │
│  • Pull schedule + probable starters │
│  • Check umpire assignments          │
│  • Load team Pythagorean (rolling)   │
│  • Load bullpen save rates           │
│  • Load cluster luck baselines       │
└─────────────────┬────────────────────┘
                  ▼
┌──────────────────────────────────────┐
│     PRE-GAME (2-3 hrs before)        │
│  • Pull confirmed lineups            │
│  • Check injury scratches            │
│  • Pull opening + current odds       │
│  • Calculate line movement           │
│  • Compute all 15 features           │
└─────────────────┬────────────────────┘
                  ▼
┌──────────────────────────────────────┐
│       RANDOM FOREST SCORING          │
│  • RF outputs probability per game   │
│  • Home cover prob ≥ 63% → bet home  │
│  • Away cover prob ≥ 63% → bet away  │
│  • Rank by probability, take top 3   │
└─────────────────┬────────────────────┘
                  ▼
┌──────────────────────────────────────┐
│         ODDS COMPARISON              │
│  • Check 9 sportsbooks (Odds API)    │
│  • Check Kalshi spread contracts     │
│  • Find best price                   │
│  • Calculate edge vs implied prob    │
│  • Kelly criterion sizing            │
└─────────────────┬────────────────────┘
                  ▼
┌──────────────────────────────────────┐
│           OUTPUT: PICKS              │
│  • Max 3 per day                     │
│  • $80 base bet on $1,000 bankroll   │
│  • Scales with wins                  │
│  • Sent via Telegram                 │
└──────────────────────────────────────┘
```

---

## Bankroll Management

| Bankroll | Bet Size | Scaling |
|----------|----------|---------|
| $500 | $40 | Protective |
| $1,000 | $80 | Standard |
| $1,500 | $120 | Growing |
| $2,000 | $160 | Compounding |

**Formula:** Bet = $80 × (Current Bankroll ÷ $1,000)
**Hard cap:** Never more than 12% of bankroll on one bet.
**Floor:** $20 minimum.

---

## What to Expect

- **~2.5 bets per day** during the regular season
- **73% win rate** based on 4-year walk-forward backtest
- **April will be volatile** — Pythagorean (our top feature) has limited data early
- **July-September is prime time** — model has the most data, highest accuracy
- **Losing streaks happen** — even at 73%, you'll have 4-5 loss streaks. That's math, not a broken model.
- **Rest and TTO don't matter** — confirmed zero importance. Don't override the model based on "he's on short rest" narratives.

---

## Validation Methodology

Built on principles from 11 books on forecasting, statistics, and betting:

1. **Walk-forward only** — RF retrained each season on prior years. 2024 model never saw 2024 data during training.
2. **No lookahead** — All features computed from pre-game data only. Pythagorean uses rolling calculation.
3. **Feature importance from data, not intuition** — The RF discovers what matters. Two features we expected to matter (rest, TTO) were killed by the data.
4. **Four factors tested and rejected** — Day/night, series position, divisional familiarity, and HFA decay all showed < 2% edge and were excluded (Principle #3: complexity must earn its place).
5. **Independent validation** — A separate model (PaperMLB) using Monte Carlo simulation independently confirmed ~69% win rate on run lines, validating the edge exists.

---

## Data Sources

| Source | Data | Cost |
|--------|------|------|
| MLB Stats API | Schedule, scores, rosters, umpires, starters, game logs | Free |
| SBR Odds Scraper | Historical opening + closing lines from 6 sportsbooks | Free |
| The Odds API | Live odds from 9 sportsbooks | Free tier (500 req/month) |
| Baseball Savant | Park factors, Statcast metrics | Free |
| Open-Meteo | Weather forecasts and historical data | Free |
| Kalshi API | Prediction market spread contracts | Account required |

**Total dataset:** 12,140 games (2021-2025), 93 umpire profiles, 30 park factors, 225 starter profiles, 231 regular position players, 150 team-season bullpen profiles.

---

## 10 Model Principles

1. **Test before you trust** — Every feature validated against data before inclusion
2. **Weight by evidence, not democracy** — RF learns weights from predictive power
3. **Complexity must earn its place** — 4 factors rejected, 2 features scored 0.0% importance
4. **The model that works stays** — V10 stays locked; V11b must prove itself
5. **Know what you don't know** — April Pythagorean is unreliable (acknowledged)
6. **Check the books first** — 326 rules from 11 books inform every decision
7. **Independent validation or it doesn't count** — Walk-forward + external model confirmation
8. **Fewer bets, higher quality** — 63% threshold, max 3/day
9. **The market is smart but not perfect** — Edge is 3-8%, not 30%
10. **Document everything** — Every test, every result, every decision recorded

---

*Built by Nolan Price for The Hoover Home Team.*
*326 rules from 11 books → 15 features → 1 Random Forest → 73.4% win rate.*
*Not financial advice. Backtest results do not guarantee future performance.*
