# Production Model — V7 (Locked)

## Strategy
- **Run lines only**, filtered by quality gate
- All signal types (RL, totals, ML) compete for top 3 daily slots
- Only EXECUTE the run lines that win the competition
- Score = edge × confidence

## Performance (Backtested Sep 2022 – Aug 2025)
| Season | Bets | Win% | Profit | ROI |
|--------|------|------|--------|-----|
| 2022 | 4 | 50.0% | -$26 | -21.6% |
| 2023 | 38 | 68.4% | +$83 | +7.0% |
| 2024 | 42 | 69.0% | +$132 | +9.7% |
| 2025 | 19 | 78.9% | +$183 | +30.4% |
| **TOTAL** | **103** | **69.9%** | **+$372** | **+11.4%** |

## Config
- Confidence ≥ 0.65
- Edge ≥ 0.03
- Max 3 signals/day (all types compete)
- Execute run lines only
- 25% Kelly, 3% max per bet
- $1,000 per season

## Files
- `v7_model.py` — backtest script
- `v7_results.json` — full results + bet log

## Status: LOCKED ✅
Approved by Chris Hoover, 2026-03-25
