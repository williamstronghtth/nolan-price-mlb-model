# V10 — Unified MLB Run Line Model

### The Hoover Home Team · Nolan Price · March 2026

---

## Executive Summary

V10 is a composite scoring model that predicts MLB run line outcomes using six independent features weighted equally. Across five backtested seasons (2021-2025), the model achieved a **65.7% win rate on 1,058 run line bets**, with all five seasons profitable.

| Metric | Value |
|--------|-------|
| **Win Rate** | 65.7% (≥4pt threshold) |
| **Total Bets** | 1,058 across 5 seasons |
| **Bets per Season** | ~212 |
| **Profitable Seasons** | 5 out of 5 |
| **Bet Types** | Run lines only (±1.5) |

At higher selectivity (≥5pt threshold): **69.7% win rate, 106 bets/year, still 5/5 profitable.**

---

## How It Works

### The Composite Score

Every game receives a composite score based on six features, each converted to the same unit: **percentage point shift in run line cover rate from baseline (35.9%)**.

```
Composite = (Bullpen + Pythagorean + Umpire + Park + Rest + Platoon) / 6
```

- **Positive score** → Home team favored to cover -1.5
- **Negative score** → Away team favored to cover +1.5
- **Higher absolute value** → Stronger conviction

### The Score Gradient

| Composite Score | Games | Predicted Side Covers |
|----------------|-------|-----------------------|
| Strong (> 6 pts) | 245 | **73.7 - 81.2%** |
| Moderate (3-6 pts) | 1,959 | **69.7 - 74.0%** |
| Slight (1-3 pts) | 4,239 | **62.1 - 70.7%** |
| Neutral (< 1 pt) | 3,227 | 64.1% (baseline) |

### Decision Rules

1. Calculate composite score for every game
2. If |composite| ≥ threshold → generate a bet signal
3. Bet the favored side (home -1.5 if positive, away +1.5 if negative)
4. Cap at 3 bets per day, ranked by |composite|
5. Size at 8% of bankroll ($80 base on $1,000)

---

## The Six Features

### 1. Bullpen Strength (Strongest Signal)

**Theory:** Run lines are decided in innings 6-9. The bullpen determines whether a lead holds or collapses.

**Metric:** Save percentage differential between the two teams' bullpens.

**Scaling:** Each 1% save rate advantage ≈ 0.67 point shift.

| Bullpen Gap | Games | Better-BP Team Covers |
|-------------|-------|-----------------------|
| Any advantage | 5,596 | 67.6% |
| 10%+ better | 1,635 | 71.6% |
| 15%+ better | 740 | 73.0% |
| 20%+ better | 229 | **75.0%** |

**Source:** MLB Stats API, 2021-2025. 150 team-seasons analyzed.

### 2. Pythagorean Win Expectation (Strong Signal)

**Theory:** A team's actual record often lies — but runs scored vs runs allowed doesn't. Bill James's Pythagorean formula reveals true team strength.

**Formula:** Expected Win% = RS^1.83 / (RS^1.83 + RA^1.83)

**Scaling:** Each 1% Pythagorean advantage ≈ 0.89 point shift.

| Pythagorean Gap | Games | Stronger Team Covers |
|-----------------|-------|-----------------------|
| ≥ 5% | 5,298 | 60.8% |
| ≥ 10% | 3,437 | 62.6% |
| ≥ 15% | 2,033 | 65.4% |
| ≥ 20% | 1,021 | 68.7% |
| ≥ 25% | 500 | **72.2%** |

**Walk-forward safe:** Uses rolling Pythagorean (only games before the bet date). Requires 20+ games before generating a signal.

### 3. Umpire Strike Zones (Strong Signal)

**Theory:** Home plate umpires have measurably different strike zones that persist year to year. These shift run scoring and run line outcomes.

**Metric:** Each umpire's historical home cover rate deviation from the 35.9% baseline.

**Key Finding:** Umpire assignment shifts run line cover rates by up to 30 percentage points.

| Umpire Type | Example | Home Cover Rate |
|------------|---------|-----------------|
| Extreme underdog-friendly | Adam Beck, Visconti | **23.9%** (away covers 76.1%) |
| Neutral | League average | 35.9% |
| Extreme favorite-friendly | Greg Gibson, Bacchus | **46.5 - 53.1%** |

**Source:** 9,350 games, 93 umpires with 30+ game profiles. MLB Stats API.

### 4. Park Factors (Contextual Signal)

**Theory:** Ballparks have persistent effects on scoring. Coors Field inflates runs by 38%. Oracle Park suppresses runs by 9%.

**Metric:** Park runs factor relative to league average (1.00 = neutral).

| Park Type | Example | Runs Factor |
|-----------|---------|-------------|
| Extreme hitter | Coors Field | 1.38x |
| Moderate hitter | Fenway Park | 1.08x |
| Neutral | Dodger Stadium | 0.99x |
| Pitcher-friendly | Oracle Park | 0.91x |

**Validated:** 26 of 30 parks confirmed within tolerance against 4 years of actual game data.

### 5. Rest & Travel (Weak Signal)

**Theory:** Fatigued teams on long road trips underperform.

**Finding:** Rest and travel effects are real but small (2-3 percentage points). The market prices these efficiently. Included for completeness but carries minimal weight.

### 6. Platoon Advantage (No Signal)

**Theory:** Batters hit better against opposite-hand pitchers.

**Finding:** At the starter-handedness level, platoon effects are fully priced by the market (< 0.4% edge across 12,122 games). MLB managers adjust lineups to counter, neutralizing the effect. Included at near-zero weight.

---

## Five-Year Backtest Results

### Season-by-Season (≥4pt threshold, $1,000/season, $80 base bet)

| Season | Bets | W | L | Win% | Result |
|--------|------|---|---|------|--------|
| 2021 | 207 | 139 | 68 | 67.1% | 🟢 Profitable |
| 2022 | 289 | 186 | 103 | 64.4% | 🟢 Profitable |
| 2023 | 238 | 162 | 76 | 68.1% | 🟢 Profitable |
| 2024 | 181 | 114 | 67 | 63.0% | 🟢 Profitable |
| 2025 | 143 | 94 | 49 | 65.7% | 🟢 Profitable |
| **Total** | **1,058** | **695** | **363** | **65.7%** | **5/5 Profitable** |

### Threshold Sensitivity

| Min Score | Bets/Year | Win Rate | Profitable Seasons |
|-----------|-----------|----------|-------------------|
| ≥ 1 pt | 506 | 62.1% | — |
| ≥ 2 pts | 452 | 62.8% | — |
| ≥ 3 pts | 350 | 63.4% | — |
| **≥ 4 pts** | **212** | **65.7%** | **5/5** |
| ≥ 5 pts | 106 | 69.7% | 5/5 |
| ≥ 6 pts | 49 | 73.7% | 5/5 |
| ≥ 8 pts | 7 | 75.0% | — |

The model degrades gracefully — lower thresholds mean more bets at lower accuracy, higher thresholds mean fewer bets at higher accuracy. The relationship is monotonic and stable.

---

## Methodology

### Walk-Forward Testing

All signals use only data available before the game date. No lookahead bias.

- Pythagorean: rolling calculation using only prior games in the season
- Umpire profiles: built from all prior seasons (not current season)
- Bullpen: prior season save rates
- Park factors: multi-year averages (stable year to year)

### Bankroll Management

- **$1,000 starting bankroll per season**
- **$80 base bet** (8% of bankroll)
- **Proportional scaling:** bet size = $80 × (current bankroll / $1,000)
- **Max 12% of bankroll** per single bet
- **Floor: $20 minimum bet**

### Validation Approach

Based on David Aronson's *Evidence-Based Technical Analysis*:
- Walk-forward only (no in-sample optimization on test data)
- Each feature validated independently before inclusion
- Features that showed no edge were documented honestly (platoon, rest)
- Multiple threshold tests to confirm monotonic score-outcome relationship

---

## Model Evolution

| Version | Approach | Win Rate | Bets | Key Learning |
|---------|----------|----------|------|-------------|
| V1 | All signals, all types | 50.1% | 479 | Baseline — everything broken |
| V2 | Higher thresholds | 46.2% | 902 | Run lines showed promise (+8.2% ROI) |
| V3 | RL + totals only | 65.4% RL | 384 | First profitable signal |
| V7 | Quality gate | 69.9% | 103 | Competition filter = real edge |
| **V10** | **Composite scoring** | **65.7%** | **1,058** | **6 features, 5/5 profitable** |

Nine iterations. Each one taught us something. V10 is the synthesis.

---

## Architecture

```
                    ┌─────────────────────┐
                    │   Game Schedule      │
                    │   (MLB Stats API)    │
                    └──────────┬──────────┘
                               │
              ┌────────────────┼────────────────┐
              ▼                ▼                 ▼
    ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
    │ Umpire Zone  │  │ Team Strength│  │ Bullpen      │
    │ (93 profiles)│  │ (Pythagorean)│  │ (Save %)     │
    └──────┬───────┘  └──────┬───────┘  └──────┬───────┘
           │                 │                  │
    ┌──────┴───────┐  ┌──────┴───────┐  ┌──────┴───────┐
    │ Park Factors │  │ Rest/Travel  │  │ Platoon      │
    │ (30 parks)   │  │ (schedule)   │  │ (handedness) │
    └──────┬───────┘  └──────┬───────┘  └──────┬───────┘
           │                 │                  │
           └────────────┬────┴──────────────────┘
                        ▼
              ┌──────────────────┐
              │  COMPOSITE SCORE │
              │  (equal weight)  │
              │  6 features → 1  │
              │  number per game │
              └────────┬─────────┘
                       ▼
              ┌──────────────────┐
              │  THRESHOLD FILTER│
              │  |score| ≥ 4 pts│
              │  max 3/day      │
              └────────┬─────────┘
                       ▼
              ┌──────────────────┐
              │  KELLY SIZING    │
              │  $80 base / $1K  │
              │  scales with     │
              │  bankroll        │
              └──────────────────┘
```

---

## Data Sources

| Source | Data | Cost |
|--------|------|------|
| MLB Stats API | Schedules, scores, rosters, umpires, pitcher stats | Free |
| SBR Odds Scraper | Historical closing lines (FanDuel, DraftKings, Caesars, Bet365) | Free |
| Baseball Savant | Park factors, Statcast data | Free |
| Retrosheet | Historical game logs | Free |

Total database: 12,140 games (2021-2025), 93 umpire profiles, 30 park factors, 150 team-season bullpen profiles, 2,683 pitcher handedness records.

---

## What's Next

1. **Random Forest quality gate** — Train an ML filter on top of the composite score to push win rate higher
2. **Pitcher recent form** — Rolling 3-5 start performance (available after 2-3 weeks of 2026 season)
3. **Confirmed lineup integration** — Real-time lineup data 2 hours before game time
4. **Live deployment** — Daily picks pipeline for the 2026 season

---

## The Books

This model was built from the principles of 11 books on forecasting, statistics, and betting:

1. Tetlock — *Superforecasting* (forecast-measure-revise, perpetual beta)
2. McElreath — *Statistical Rethinking* (Bayesian updating, propagate uncertainty)
3. Poundstone — *Fortune's Formula* (Kelly criterion, never overbet)
4. Aronson — *Evidence-Based Technical Analysis* (walk-forward, honest testing)
5. Plus 7 others covering sabermetrics, probability theory, and decision-making

**326 rules extracted → 6 features built → 1 composite score → 65.7% win rate.**

---

*Built by Nolan Price for The Hoover Home Team. March 2026.*
*Not financial advice. Backtest results do not guarantee future performance.*
