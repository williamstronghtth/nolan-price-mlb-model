# Run Lines Model v1 — Foundation Model on Run Lines
## Date: 2026-03-26
## Status: LOCKED ✅

## The Model
Foundation Model (Phase 1-5) converts win probability to expected run margin.
Bet the run line when our expected margin disagrees with the spread by > 1.5 runs.

## Architecture
1. **Phase 1:** Bayesian team strength (FanGraphs prior + rolling Pythagorean, K=45)
2. **Phase 2:** SIERA pitcher adjustment (rotation-relative, weight 0.012)
3. **Phase 3:** Lineup adjustment (big mismatches only, |adj| ≥ 0.020)
4. **Calibration:** 0.85 shrink toward 50%
5. **Phase 5a:** Umpire (0.75 weight)
6. **Phase 5b:** Venue hybrid (outdoor = our model, dome = market)
7. **Margin conversion:** Win prob → expected margin (k=1.95 logistic)
8. **Bet when:** |expected margin - spread| > 1.5

## Results (opening RL odds, 2022-2025)
| Metric | Value |
|--------|-------|
| Total bets | 1,563 |
| Bets per year | 391 (~2.5/day) |
| Win rate | **65.3%** |
| Flat ROI | **+3.1%** |
| P&L (flat $100) | **+$4,820** |

## Year by Year (5% compounding, $1K/season)
| Year | Bets | W/L | WR | $1K → |
|------|------|-----|-----|-------|
| 2022 | 313 | 195/118 | 62% | $546 |
| 2023 | 405 | 259/146 | 64% | $1,127 |
| 2024 | 512 | 333/179 | 65% | $1,370 |
| 2025 | 333 | 233/100 | 70% | $4,247 |
| **4yr Total** | | | | **$4K → $7,290 (+82%)** |

## Sizing
- **5% of bankroll per bet**
- Starting bankroll: $1,000 per season
- Platform: Kalshi at opening RL odds

## Also Available at Higher Thresholds
| Edge | Bets/Yr | WR | Note |
|------|---------|-----|------|
| > 1.5 | 391 | 65.3% | ← LOCKED |
| > 2.0 | 70 | 70.3% | Higher confidence |
| > 2.5 | 10 | 73.8% | Ultra selective |

## Betting Rules
- Bet at opening run line odds on Kalshi
- 5% of current bankroll per bet
- Ping Chris with pick — NEVER place bets
- Track all bets for live calibration

## Calibration Protocol
- First 50 bets at $20 (2% of $1K)
- After 50: if WR ≥ 60% → scale to 5% ($50)
- After 50: if WR < 55% → pause, investigate
- Monthly review vs backtest expectations
