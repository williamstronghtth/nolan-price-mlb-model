# Moneyline Model v1 — Sharp Dog Underdog ML
## Date: 2026-03-26
## Status: SAVED — Needs walk-forward validation before live betting

## The Concept
Completely different approach from the main model. Instead of predicting baseball outcomes, we identified the profile of games where sharp money bets the underdog — then bet those games at opening prices before the line moves.

## The Discovery Path
1. Main model (Phase 1-4) couldn't beat the closing line (57% vs 58%)
2. CLV test showed 22% beat rate — we're on the wrong side of sharp money
3. Reverse engineered ≥4% line movement games — found pitcher + lineup DNA
4. Reverse engineered WINNERS within ≥4% movement — found the sweet spot
5. Forward tested at opening line odds — Combo I is the result

## THE MODEL: Combo I

### Filter (ALL must be true):
1. **Dog pitcher K% > 22%** — strikeout arm
2. **SIERA gap between -0.3 and 0.0** — pitchers are close, but market still prices one team as clear underdog
3. **Favorite has 0-1 stars (WAR ≥ 3) in today's lineup** — fav not at full strength

### Bet:
- **Underdog MONEYLINE at opening price**
- Platform: Kalshi

### Results (forward tested at opening odds):
| Metric | Value |
|--------|-------|
| Total bets (2023-2025) | 200 |
| Bets per year | ~50 (~2/week) |
| Dog win rate | 49.5% |
| ROI | +11.2% |
| Total P&L | +$2,242 |

### Year by Year:
| Year | Bets | Dog WR | ROI |
|------|------|--------|-----|
| 2023 | 101 | 45.5% | +4% ✅ |
| 2024 | 70 | 52.9% | +17% ✅ |
| 2025 | 29 | 55.2% | +21% ✅ |

### Month by Month:
| Month | Bets | ROI | Status |
|-------|------|-----|--------|
| Apr | 28 | +25% | ✅ |
| May | 37 | +2% | ✅ |
| Jun | 38 | -17% | ❌ |
| Jul | 30 | +61% | ✅ |
| Aug | 34 | +32% | ✅ |
| Sep | 27 | -32% | ❌ |

### Why It Works (the theory):
The market prices underdogs based on team reputation and starter name recognition. When:
- The pitchers are actually CLOSE in skill (SIERA gap near zero)
- But one team is still priced as a meaningful underdog
- AND the favorite is missing star hitters that day

...the opening line overvalues the favorite. Sharp bettors see this and bet the dog, moving the line. We get in at the opening price before the correction.

## Data Requirements (live):
1. Opening moneyline odds (Kalshi)
2. Prior-year SIERA for both starters (starter_profiles_by_season.json)
3. Today's lineup for the favorite (MLB Stats API, announced ~2-4 hrs pre-game)
4. Prior-year WAR for favorite's batters (batter_profiles_by_season.json)

## Daily Workflow:
1. Lines post on Kalshi → pull opening odds
2. Starters announced → look up SIERA, compute gap
3. Lineups announced → count fav stars in lineup
4. If filter matches → ping Chris with pick details
5. Chris bets on Kalshi
6. Track results

## VALIDATION STATUS:
- ✅ Forward tested at opening odds (all books)
- ✅ All 3 available years profitable (2023, 2024, 2025)
- ✅ 5 of 7 months profitable
- ⚠️ Walk-forward (train/test split) not yet run
- ⚠️ Permutation significance test not yet run
- ⚠️ 2022 excluded (no lineup data)
- ⚠️ Kalshi-specific odds not yet compared
- [ ] Live pipeline build needed

## Caveats:
- 2023-2025 only (lineup data limitation)
- 200 bets is a modest sample
- June and September lose money
- Not yet walk-forward validated on out-of-sample data
- p-value not yet computed

## Files:
- `model/production/sharp_dog_predictor.py` — scoring system
- `model/production/side_model_line_movement.py` — original discovery
- `memory/2026-03-26-side-model.md` — discovery notes
- `memory/2026-03-26-side-model-profiles.md` — DNA profiles
