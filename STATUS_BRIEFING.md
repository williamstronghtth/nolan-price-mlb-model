# MLB Betting Model — Full Status Briefing
## Date: March 26, 2026

---

## Who We Are
Nolan Price (AI betting analyst) building an MLB betting model for The Hoover Home Team. Chris Hoover directs. Ryan Chen handles data engineering. We bet on Kalshi and Hard Rock.

## What We're Building
A rules-based MLB betting model grounded in 326 rules extracted from 11 sports betting and sabermetrics books. The goal: find edges the market misprices and bet them profitably.

---

## THE JOURNEY TONIGHT (March 25-26)

### Where We Started
- Had V1-V12 models claiming 73% win rate, zero losing months
- Chris's friend tested them, found a **critical bug**: spread logic was wrong
- 763 phantom wins across the dataset. Every backtest result was inflated.
- V13 honest rebuild: actually 60.4% win rate, roughly breakeven after juice

### What We Did
1. **Tried to force 70% hit rate** → Chris caught me overfitting (Aronson Rule 324)
2. **Validated every signal with correct spread logic** → 6 of 8 signals were coin flips
3. **Found one real signal**: umpire tendencies (56-60% on underdog +1.5)
4. **Walk-forward tested it honestly** → edge shrank to breakeven after juice
5. **Chris called for ground zero restart** → rebuild from the books, one step at a time
6. **Audited the data** → found 5 problems (mismatches, dupes, extreme odds, missing data, opening vs closing line question)
7. **Ryan cleaned the data** → 12,118 games, confirmed closing lines, zero errors
8. **Built the model properly, phase by phase**

---

## CURRENT MODEL ARCHITECTURE

### Phase 1: Team Strength Foundation ✅ BUILT & TESTED

**Step 1: True Team Strength**
- Bayesian blend of FanGraphs pre-season projections + rolling Pythagorean (runs scored vs allowed)
- K=45: early season trusts projections, midseason trusts actual performance
- Source: Book 4 Ch 5 (Peta), Book 8 (McElreath)

**Step 2: Head-to-Head Win Probability**  
- Log5 formula: P(A wins) = (WA × (1-WB)) / ((WA × (1-WB)) + (WB × (1-WA)))
- Verified within 1.5-3.5% on 360 real games
- Source: Book 4 Ch 5

**Step 3: Home Field Advantage**
- Flat +3.2% for home team (verified on 12,118 games, 2021-2025)
- Book says 4.0% (54%), our data says 3.2% (53.2%). Using our data.

**Phase 1 Result: 56.8% accuracy picking winners**
- Market (closing line): 58.0%
- Gap: -1.2%
- Phase 1 is predictive (p < 0.001 vs coin flip) but doesn't beat the market

### Phase 2: Starting Pitcher Adjustment ✅ BUILT & TESTED

**Step 4: Pitcher Quality Metric**
- SIERA (Skill-Interactive ERA) — "the gold standard" per Book 4 Ch 21
- 850 pitchers, 2020-2025 season-level data
- 92.4% match rate to game data
- Live scraper running daily for 2026 season

**Step 5: Daily SP Adjustment (A/B Tested)**
- A: SIERA rotation-relative method → **57.0% accuracy (+0.2%)** ✅ WINNER
- B: Peta's WAR method → 56.6% accuracy (-0.2%) ❌
- Also tested 50/50 team:pitcher split → 56.6%, didn't help

**Phase 1+2 Result: 57.0% accuracy**
- Market: 58.0%
- Gap: -1.0%
- SP adjustment helped slightly but didn't close the gap

---

## KEY FINDINGS

### What Works
- Team strength (Pythagorean) correctly sorts good teams from bad (57% accuracy)
- The model is statistically significant vs coin flip (p < 0.001)
- Year-over-year gap with market is closing (2022: -2.1%, 2025: -0.7%)

### What Doesn't Work
- Prior-year pitcher quality (SIERA or WAR) barely moves the needle
- Signal stacking (combining multiple weak signals) makes things WORSE
- Every public stat we've tested is already priced into the closing line

### The Core Problem
**The closing line already knows everything we know.** Team strength, pitcher matchups, home field — it's all public information that the market prices correctly. Our model using public data can get to 57%, but the market is at 58%.

### Where The Edge Might Be
1. **In-season skill changes** — catching a pitcher's decline/improvement before the market adjusts (the Arroyo case from Book 4)
2. **Daily lineup/injury adjustments** — market may not fully price missing regulars (Phase 3)
3. **Umpire tendencies** — 56-60% on underdog +1.5 (validated but breakeven after juice)
4. **Totals market** — April unders showed 54.1% hit rate
5. **Reduced juice markets** — our 57% accuracy becomes profitable if we can find -105 or better lines

---

## DATA INFRASTRUCTURE

| Asset | Status |
|-------|--------|
| Clean game data (2021-2025) | ✅ 12,118 games, closing lines confirmed |
| FanGraphs projections (2022-2026) | ✅ All 30 teams, all years |
| Season-level pitcher stats | ✅ 850 pitchers, SIERA/FIP/xFIP/WAR |
| Daily SIERA scraper | ✅ Running, cron at 2am ET |
| MLB Stats API | ✅ Free, real-time K/BB/HR/IP |
| Kalshi API | ✅ Key configured, $1,500 balance |
| Odds API | ✅ 443 requests remaining |

---

## WHAT'S NEXT (Phases 3-6)

| Phase | What | Status |
|-------|------|--------|
| Phase 3 | Lineup changes + Bullpen quality | Not started |
| Phase 4 | Compare model to closing line, track CLV | Not started |
| Phase 5 | Park factors, umpires, weather | Not started |
| Phase 6 | Bet sizing + market selection + calibration | Not started |

---

## BANKROLL
- **Kalshi:** $1,500 (untouched — Chris deposited, we haven't bet)
- **Hard Rock:** Access available
- **Calibration Protocol:** First 50 bets at half size ($40), scale up only if 65%+ after 50 bets

---

## PHILOSOPHY (Three Non-Negotiables)
1. **Books first, code second.** Every feature traces to a specific rule and chapter.
2. **Statistical significance (p < 0.001)** on out-of-sample data before any signal goes in.
3. **Walk-forward everything.** No exceptions. No lookahead.

---

## FILES
- `model/V2_REBUILD_PLAN.md` — full phase-by-phase plan
- `model/production/phase1_baseline.py` — Phase 1 code
- `model/production/phase2_sp_adjustment.py` — Phase 2 SIERA method
- `model/production/phase2_war_method.py` — Phase 2 WAR method (A/B test loser)
- `model/STATUS_BRIEFING.md` — this file
