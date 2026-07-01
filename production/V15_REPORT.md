# V15 — Umpire-Core Honest Model
## Date: 2026-03-26

## Philosophy
Built from the ground up on ONE principle: only use signals that survived validation with correct spread logic. Everything else gets zero weight.

## The Bug That Changed Everything
V1-V12 had a critical spread logic error that inflated win rates by ~13%. When fixed, 6 of 8 signals dropped to coin-flip accuracy. Only umpire survived.

## Validated Signal Truth Table

| Signal | Post-Fix Hit Rate | Verdict |
|--------|------------------|---------|
| **Umpire zone** | **56-60%** all thresholds | ✅ ONLY confirmed signal |
| Bullpen gap | 52% at ≥20% gap | ⚠️ Marginal boost only |
| Sharp money | 52.7% at extreme | ⚠️ Marginal boost only |
| Pythagorean | 46% — **WRONG direction** | ❌ REMOVED |
| Starter FIP | 48-49% | ❌ REMOVED |
| TTO depth | 47-48% | ❌ REMOVED |
| Lineup OPS | 48-49% | ❌ REMOVED |
| Park factor | 49-51% | ❌ REMOVED |

## Model Architecture
- **Primary signal:** Umpire zone deviation from baseline (0.359 home cover rate)
- **Boost 1:** Bullpen save% gap ≥ 18% aligning with umpire direction
- **Boost 2:** Sharp money shift ≥ 0.05 aligning with umpire direction
- **Bet only when umpire fires.** Boosters add confidence, never trigger alone.

## Key Insight: Underdog Bets Are Where The Money Is
- Favorite bets: 46-48% WR (losing money)
- **Underdog bets: 67-72% WR (highly profitable)**
- Umpire creates variance → underdogs benefit from variance on +1.5

## Production Config Options

### Conservative: Ump ≥ 0.10, max 2/day
- 59.9% WR, 78 bets/yr, +13.1% ROI, +$4,110 (4yr)
- 2022: 54.2% | 2023: 66.3% | 2024: 61.3% | 2025: 57.4%

### Balanced: Ump ≥ 0.08, max 3/day
- 57.9% WR, 142 bets/yr, +9.7% ROI, +$5,501 (4yr)
- All 4 seasons profitable

### Volume: Ump ≥ 0.06, max 3/day
- 57.5% WR, 272 bets/yr, +9.2% ROI, +$9,978 (4yr)
- All 4 seasons profitable

## Totals Add-On
- April unders: 54.1% WR, 302/yr over 4 years, +3.2% ROI
- Combined Ump ≥ 0.10 + April unders: 55.8% WR, 129/yr, +6.1% ROI

## Results: ALL 36 configs tested were profitable.

## Principles Honored
- #1 TEST BEFORE TRUST: Every signal re-validated with correct spread logic
- #2 WEIGHT BY EVIDENCE: Umpire gets all weight; dead signals get zero
- #3 COMPLEXITY MUST EARN ITS PLACE: 1 signal + 2 boosts beats 11 features
- #7 INDEPENDENT VALIDATION: Walk-forward 2022-2025, no lookahead
- #8 FEWER BETS, HIGHER QUALITY: 78-142/yr beats 500/yr at lower WR

## Files
- `v15_results.json` — full grid search results
- `backtest_combined_v1.py` — combined portfolio backtester
- `backtest_totals_v1.py` — totals model (with bullpen ERA fix)
