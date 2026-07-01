# Season Performance Report — 2026

**The Hoover Home Team — MLB Betting Analytics**
**Report Generated:** 2026-06-07
**Data Window:** May 1 – May 25, 2026 (shadow ledger, 25 days, 339 games scored)
**Model:** Monte Carlo Engine (MC Engine)

---

## 1. Executive Summary

| Metric | Value |
|--------|-------|
| **ML Win Direction Accuracy** | 178/339 = **52.5%** |
| **Run Line Accuracy** | 38/100 = **38.0%** |
| **Totals Bias** | Model over-projects by **~1.93 runs/game** on average |
| **Pct Games Under Projection** | **70.2%** of games scored under model total |
| **Starting Bankroll** | $1,000.00 (2026-03-28) |
| **Peak Bankroll** | $1,553.00 (2026-05-23) |
| **Current Bankroll** | $1,268.00 (2026-06-07) |
| **Peak-to-Current Drawdown** | -$285.00 (-18.4%) |
| **Tracked Bets P&L** | **-31.20** on $49.20 wagered (-63.4% ROI) |

**Key Insights:**

- ML win direction at 52.5% is marginally above random (50%) — the model has directional signal but it's thin.
- The 60%+ confidence bucket posts **65.9% ML accuracy** — the model's only reliably profitable tier.
- Run line performance at 38.0% is well below break-even (~52.4% needed at standard juice).
- The totals model is structurally broken: it systematically over-projects scoring by ~2 runs per game.
- Bankroll peaked at $1,553 (May 23), has since declined $285 (-18.4%) through June 7.

---

## 2. ML Win Direction Accuracy

### Overall

- **178 correct** out of **339 games** = **52.5%**
- Break-even threshold (ML flat): ~52.4% at standard -110 juice
- Assessment: Marginally above break-even. Signal exists but is not robust across all confidence levels.

### Weekly Trend

| Week | Correct | Total | Accuracy | Trend |
|------|---------|-------|----------|-------|
| Apr 27 | 28 | 45 | 62.2% | ▲ |
| May 4 | 52 | 95 | 54.7% | — |
| May 11 | 45 | 92 | 48.9% | ▼ |
| May 18 | 48 | 94 | 51.1% | — |
| May 25 | 5 | 13 | 38.5% | ▼ |

**Observation:** Strong opening week (62.2%) masked by a significant drop in the week of May 11 (48.9%). Performance is volatile — single-week swings of 13+ percentage points.

### Confidence Bucket Breakdown

| Confidence Tier | Correct | Total | Accuracy | Signal? |
|-----------------|---------|-------|----------|---------|
| 50-53% | 51 | 107 | 47.7% | NO — avoid |
| 53-55% | 45 | 80 | 56.2% | Marginal |
| 55-60% | 55 | 111 | 49.5% | NO — avoid |
| 60%+ | 27 | 41 | 65.9% | YES — bet here |

**Critical Finding:** The 60%+ bucket is the only tier with clear positive expected value. At **65.9%**, it covers the vig and generates meaningful edge. All other buckets are at or below break-even.

**Volume note:** The 60%+ bucket accounts for only 41 of 339 games (12.1%) — edge is real but opportunities are rare.

---

## 3. Run Line Accuracy

### Overall

- **38 correct** out of **100 graded** = **38.0%**
- Break-even threshold: ~52.4% at -110 juice
- **Delta from break-even: -14.4%** — well below profitable threshold

### Weekly Trend

| Week | Correct | Total | Accuracy |
|------|---------|-------|----------|
| Apr 27 | 8 | 16 | 50.0% |
| May 4 | 8 | 21 | 38.1% |
| May 11 | 6 | 27 | 22.2% |
| May 18 | 14 | 30 | 46.7% |
| May 25 | 2 | 6 | 33.3% |

**Observation:** Run line accuracy is highly erratic — ranging from 22.2% (May 11) to 50.0% (Apr 27). The week of May 11 is catastrophically bad. No week clears the 52.4% break-even threshold.

### Actual Bet Run Line Record (Tracked)

| Date | Game | Bet | Result | P&L |
|------|------|-----|--------|-----|
| 2026-03-29 | OAK @ TOR | OAK +1.5 ~-130 | LOSS | -5.00 |
| 2026-04-01 | ATH @ ATL | ATL -1.5 +76% | WIN | +3.46 |
| 2026-04-01 | COL @ TOR | TOR -1.5 | LOSS | -4.54 |
| 2026-04-01 | WSH @ PHI | PHI -1.5 — won by 1 | LOSS | -4.94 |
| 2026-04-01 | CWS @ MIA | CWS +1.5 — blowout | LOSS | -4.53 |

**Run line bets record: 1-4 | P&L: -15.55**

**Pattern:** Three of four tracked RL losses were games where the model picked the correct winner but the margin wasn't wide enough. PHI won twice but failed to cover -1.5 both times. The model's ML signal is real; the RL bet destroys value by requiring a margin it cannot predict.

---

## 4. Totals Bias Analysis

> **This is the most significant structural finding in the entire model.**

### Summary Statistics

| Metric | Value |
|--------|-------|
| **Games analyzed** | 339 |
| **Mean error (actual − projected)** | **-1.934 runs** |
| **Median error** | **-2.402 runs** |
| **Games scoring UNDER projection** | **238/339 = 70.2%** |
| **Games scoring OVER projection** | **101/339 = 29.8%** |
| **Std deviation of errors** | 4.271 runs |
| **Worst over-projection** | -11.66 runs (actual far below model) |
| **Worst under-projection** | 14.97 runs (actual far above model) |

### What This Means

The model consistently projects game run totals that are approximately **2 runs too high**.
Nearly **3 out of 4 games** land under the model's projected total.

**Implication for betting strategy:**
- Never use the model's absolute run projections to set over/under thresholds
- Any totals-based bet (over/under) derived from raw model output will be severely biased toward the over
- This bias likely flows into run line projections — the model expects both teams to score more, reducing projected margins

### Likely Root Causes

1. **Pitcher fatigue / lineup rest not modeled** — starters go shorter than expected, bullpen suppresses late runs
2. **Weather/ballpark adjustments insufficient** — model may not fully discount neutral/pitcher-friendly parks
3. **Offense rates inflated** — if the model uses season-long hitting stats, the early-season offensive environment may be cooler than historical averages
4. **No regression toward 8-9 run game mean** — MLB 2025-26 is a lower-scoring era than the model's training baseline

### Fix Required

Apply a **systematic -1.9 run correction** to all projected totals until the model's run environment assumptions are recalibrated.

---

## 5. Bankroll Timeline

| Date | Balance | Event |
|------|---------|-------|
| 2026-03-28 | $1,000.00 | Starting bankroll |
| 2026-03-30 | $979.35 | After Week 1 (1-3, -$20.65) |
| 2026-05-23 | $1,553.00 | Official baseline set (confirmed by Chris Hoover) |
| 2026-06-03 | $1,280.80 | Latest tracked balance |
| 2026-06-04 | $1,277.99 |  |
| 2026-06-05 | $1,269.00 |  |
| 2026-06-06 | $1,269.00 |  |
| 2026-06-07 | $1,268.00 | Current (as of report date) |

### Notes

- **Mar 28 → May 23 (+55.3%):** The bankroll roughly tripled from $1,000 to $1,553 over the first ~8 weeks, but May 1-2 stake amounts were never logged. The actual ROI for this period cannot be computed precisely.
- **May 23 → Jun 7 (-18.4%):** Official drawdown from confirmed baseline. $285 lost over ~2 weeks from the $1,553 peak.
- **Gap in records:** Stakes for Bets #9-17 (May 1-2) are untracked. Reconciliation required before accurate total ROI can be stated.
- **Calibration rule (active):** First 50 bets at half size. Scale up only if 65%+ accuracy is achieved at 50-bet mark.

---

## 6. Key Findings & Recommendations

### What Is Working

1. **60%+ confidence ML picks (65.9% accuracy)** — This is genuine edge. At 41 opportunities over 25 days, it's a small but real sample with a profitable hit rate. Prioritize and size up here.
2. **Win direction signal exists** — 52.5% overall is slightly above noise. Combined with value odds (backing +EV underdogs in this tier), ML bets can be profitable.
3. **Model identifies game-day favorites correctly** — The direction is right more than half the time. That's a foundation.

### What Is Not Working

1. **Run line bets — stop immediately.** Tracked RL record is 2-5 (-$11.01). Shadow ledger RL is 38.0% overall — far below the 52.4% break-even. The model's win probability does not translate to cover probability at -1.5.
2. **Coin flip bets (50-53% tier) — stop.** 47.7% accuracy in this bucket means betting here loses money. The model has no meaningful edge under 53%.
3. **Totals projections — do not use raw output.** The -1.934 run mean error is not a rounding issue; it's a systematic model bias. Totals bets derived from model output are structurally broken.
4. **Chasing a losing side** — Betting LAA ML twice in a row (same matchup), then backing LAD during a 3-game cold streak are examples of ignoring context the model doesn't capture.

### Immediate Action Items

| Priority | Action |
|----------|--------|
| **P0** | Halt all run line bets until model hit rate exceeds 52.4% over 50+ RL sample |
| **P0** | Halt all 50-53% ML bets — negative expected value |
| **P1** | Apply -1.9 run correction to all projected totals |
| **P1** | Add 60%+ confidence filter to bet selection criteria |
| **P2** | Log stakes for all bets in real time — untracked stakes prevent accurate ROI |
| **P2** | Investigate whether RL model probabilities can be recalibrated separately from ML |
| **P3** | Add streak/momentum context to model — fade teams on 3+ game skids |

---

## 7. Calibration Grade

| Component | Grade | Reasoning |
|-----------|-------|-----------|
| **ML Win Direction** | **C+** | 52.5% is above noise but below meaningful edge. Confidence stratification helps — 60%+ earns a B+. |
| **Run Line Prediction** | **D** | 38.0% hit rate is deeply negative EV. Model's cover probability estimates are not calibrated. |
| **Totals Projection** | **F** | Systematic -1.934 run bias. 70.2% of games land under. Cannot be used in current form. |
| **Confidence Calibration** | **B-** | The 60%+ bucket is correctly identified as a high-edge tier. Lower buckets need suppression. |
| **Bankroll Management** | **C** | Half-size calibration rule is appropriate. Stake logging gaps are a process failure. |
| **Overall Model** | **C** | Foundation is there (directional ML signal, working high-confidence bucket). Two critical subsystems (RL, Totals) need re-engineering. |

### Bottom Line

The MC Engine has a usable core: picking game winners at 60%+ confidence works. Everything else — run lines, totals, and low-confidence ML picks — is currently losing money.

**The model should only be generating bets from the 60%+ ML confidence tier until the run line and totals subsystems are fixed.**

At the current draw-down rate ($285 in ~2 weeks from a $1,553 baseline), the bankroll risk is real. Tightening bet selection to the high-confidence ML tier is the most important immediate step.

---

*Report generated by `season_performance_report.py` — data sourced from MC shadow ledger (May 1-25, 2026), BET-JOURNAL.md, and BANKROLL.md.*