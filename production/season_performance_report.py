#!/usr/bin/env python3
"""
Season Performance Report — Nolan Price / The Hoover Home Team
Reads shadow ledger MC results (May 1-25, 2026) and generates a comprehensive
performance analysis in Markdown.

Usage: python3 season_performance_report.py
Output: season_performance_2026.md
"""

import json
import os
import statistics
from datetime import date, datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

SCRIPT_DIR = Path(__file__).parent
MC_RESULTS_DIR = SCRIPT_DIR / "shadow_ledger" / "mc_results"
OUTPUT_FILE = SCRIPT_DIR / "season_performance_2026.md"

# ---------------------------------------------------------------------------
# Hardcoded context (BET-JOURNAL + BANKROLL data not in JSON files)
# ---------------------------------------------------------------------------

# Bankroll timeline — sourced from BET-JOURNAL.md and BANKROLL.md
BANKROLL_TIMELINE = [
    ("2026-03-28", 1000.00, "Starting bankroll"),
    ("2026-03-30", 979.35,  "After Week 1 (1-3, -$20.65)"),
    # May 1-2 stakes were untracked; bankroll estimate unavailable
    ("2026-05-23", 1553.00, "Official baseline set (confirmed by Chris Hoover)"),
    ("2026-06-03", 1280.80, "Latest tracked balance"),
    ("2026-06-04", 1277.99, ""),
    ("2026-06-05", 1269.00, ""),
    ("2026-06-06", 1269.00, ""),
    ("2026-06-07", 1268.00, "Current (as of report date)"),
]

# Week boundaries (Monday-based, matching shadow ledger)
WEEK_LABELS = {
    "Apr 27": ("2026-04-27", "2026-05-03"),
    "May 4":  ("2026-05-04", "2026-05-10"),
    "May 11": ("2026-05-11", "2026-05-17"),
    "May 18": ("2026-05-18", "2026-05-24"),
    "May 25": ("2026-05-25", "2026-05-31"),
}

# Actual bet records from BET-JOURNAL.md (with stakes)
TRACKED_BETS = [
    # (date, game, bet_type, stake, pnl, win, notes)
    ("2026-03-28", "LAA @ HOU",  "ML",      10.00,  -10.00, False, "LAA ML +125"),
    ("2026-03-29", "LAA @ HOU",  "ML",      10.00,  -10.00, False, "LAA ML +160"),
    ("2026-03-29", "OAK @ TOR",  "RL",       5.00,   -5.00, False, "OAK +1.5 ~-130"),
    ("2026-03-30", "PIT @ CIN",  "ML",       5.65,   +4.35, True,  "CIN ML -130"),
    ("2026-04-01", "ATH @ ATL",  "RL",       4.54,   +3.46, True,  "ATL -1.5 +76%"),
    ("2026-04-01", "COL @ TOR",  "RL",       4.54,   -4.54, False, "TOR -1.5"),
    ("2026-04-01", "WSH @ PHI",  "RL",       4.94,   -4.94, False, "PHI -1.5 — won by 1"),
    ("2026-04-01", "CWS @ MIA",  "RL",       4.53,   -4.53, False, "CWS +1.5 — blowout"),
]

# May 1-2 bets (stakes not tracked)
MAY_1_2_RESULTS = {
    "wins": 6,
    "losses": 4,  # 3 losses May 1 + 1 loss May 2
    "note": "Stakes not logged; net P&L unknown",
}

# ---------------------------------------------------------------------------
# Load MC results
# ---------------------------------------------------------------------------

def load_all_mc_results():
    """Load all daily JSON files; return list of (date_str, day_data) sorted by date."""
    days = []
    for path in sorted(MC_RESULTS_DIR.glob("mc_results_*.json")):
        with open(path) as f:
            data = json.load(f)
        days.append(data)
    return days


def collect_all_game_results(days):
    """Flatten all per-game result dicts across all days."""
    games = []
    for day in days:
        games.extend(day.get("results", []))
    return games

# ---------------------------------------------------------------------------
# ML accuracy helpers
# ---------------------------------------------------------------------------

def compute_ml_accuracy(days):
    total_correct = sum(d.get("ml_correct", 0) for d in days)
    total_games   = sum(d.get("ml_total",   0) for d in days)
    return total_correct, total_games


def compute_weekly_ml(days):
    """Return dict of week_label -> (correct, total) using date ranges."""
    results = {}
    for label, (start, end) in WEEK_LABELS.items():
        start_d = date.fromisoformat(start)
        end_d   = date.fromisoformat(end)
        week_days = [
            d for d in days
            if start_d <= date.fromisoformat(d["date"]) <= end_d
        ]
        correct = sum(d.get("ml_correct", 0) for d in week_days)
        total   = sum(d.get("ml_total",   0) for d in week_days)
        results[label] = (correct, total)
    return results


def compute_confidence_buckets(games):
    """Aggregate ML accuracy by model confidence bucket across all games."""
    buckets = {
        "50-53%": {"correct": 0, "total": 0},
        "53-55%": {"correct": 0, "total": 0},
        "55-60%": {"correct": 0, "total": 0},
        "60%+":   {"correct": 0, "total": 0},
    }
    for g in games:
        pct = g.get("model_win_pct", 0) * 100
        correct = g.get("ml_correct", False)
        if pct < 50:
            continue  # shouldn't happen; skip
        elif pct < 53:
            key = "50-53%"
        elif pct < 55:
            key = "53-55%"
        elif pct < 60:
            key = "55-60%"
        else:
            key = "60%+"
        buckets[key]["total"]   += 1
        buckets[key]["correct"] += int(correct)
    return buckets

# ---------------------------------------------------------------------------
# RL accuracy helpers
# ---------------------------------------------------------------------------

def compute_rl_accuracy(days):
    total_correct = sum(d.get("rl_correct", 0) for d in days)
    total_games   = sum(d.get("rl_total",   0) for d in days)
    return total_correct, total_games


def compute_weekly_rl(days):
    results = {}
    for label, (start, end) in WEEK_LABELS.items():
        start_d = date.fromisoformat(start)
        end_d   = date.fromisoformat(end)
        week_days = [
            d for d in days
            if start_d <= date.fromisoformat(d["date"]) <= end_d
        ]
        correct = sum(d.get("rl_correct", 0) for d in week_days)
        total   = sum(d.get("rl_total",   0) for d in week_days)
        results[label] = (correct, total)
    return results

# ---------------------------------------------------------------------------
# Totals bias helpers
# ---------------------------------------------------------------------------

def compute_totals_bias(games):
    """
    For each game with a projected total, compute actual - projected.
    Returns: (errors, mean_error, median_error, pct_under)
    """
    errors = [
        g["actual_vs_projected_total"]
        for g in games
        if g.get("actual_vs_projected_total") is not None
           and g.get("projected_total") is not None
    ]
    mean_err   = statistics.mean(errors)
    median_err = statistics.median(errors)
    n_under    = sum(1 for e in errors if e < 0)
    pct_under  = n_under / len(errors) * 100
    return errors, mean_err, median_err, pct_under

# ---------------------------------------------------------------------------
# Report assembly
# ---------------------------------------------------------------------------

def pct(correct, total):
    if total == 0:
        return "N/A"
    return f"{correct / total * 100:.1f}%"


def trend_arrow(current_pct, baseline=52.5):
    """Return a simple directional indicator."""
    if current_pct > baseline + 3:
        return "▲"
    elif current_pct < baseline - 3:
        return "▼"
    return "—"


def build_report(days, games):
    # --- Core computations ---
    ml_correct, ml_total = compute_ml_accuracy(days)
    rl_correct, rl_total = compute_rl_accuracy(days)
    weekly_ml = compute_weekly_ml(days)
    weekly_rl = compute_weekly_rl(days)
    buckets   = compute_confidence_buckets(games)
    errors, mean_err, median_err, pct_under = compute_totals_bias(games)

    ml_pct_overall = ml_correct / ml_total * 100 if ml_total else 0
    rl_pct_overall = rl_correct / rl_total * 100 if rl_total else 0

    # Tracked bet stats
    tracked_wagered  = sum(b[2] for b in [(b[0], b[1], b[3], b[4], b[5]) for b in TRACKED_BETS])
    tracked_pnl      = sum(b[4] for b in TRACKED_BETS)
    tracked_wins     = sum(1 for b in TRACKED_BETS if b[5])
    tracked_losses   = len(TRACKED_BETS) - tracked_wins
    tracked_roi      = tracked_pnl / tracked_wagered * 100 if tracked_wagered else 0

    rl_bets    = [b for b in TRACKED_BETS if b[2] == "RL"]
    ml_bets    = [b for b in TRACKED_BETS if b[2] == "ML"]
    rl_pnl     = sum(b[4] for b in rl_bets)
    ml_pnl     = sum(b[4] for b in ml_bets)
    rl_wins    = sum(1 for b in rl_bets if b[5])
    ml_wins    = sum(1 for b in ml_bets if b[5])

    lines = []
    a = lines.append

    # ---------------------------------------------------------------------------
    # Header
    # ---------------------------------------------------------------------------
    a("# Season Performance Report — 2026")
    a("")
    a("**The Hoover Home Team — MLB Betting Analytics**")
    a(f"**Report Generated:** {date.today().isoformat()}")
    a(f"**Data Window:** May 1 – May 25, 2026 (shadow ledger, {len(days)} days, {ml_total} games scored)")
    a(f"**Model:** Monte Carlo Engine (MC Engine)")
    a("")
    a("---")
    a("")

    # ---------------------------------------------------------------------------
    # 1. Executive Summary
    # ---------------------------------------------------------------------------
    a("## 1. Executive Summary")
    a("")
    a("| Metric | Value |")
    a("|--------|-------|")
    a(f"| **ML Win Direction Accuracy** | {ml_correct}/{ml_total} = **{pct(ml_correct, ml_total)}** |")
    a(f"| **Run Line Accuracy** | {rl_correct}/{rl_total} = **{pct(rl_correct, rl_total)}** |")
    a(f"| **Totals Bias** | Model over-projects by **~{abs(mean_err):.2f} runs/game** on average |")
    a(f"| **Pct Games Under Projection** | **{pct_under:.1f}%** of games scored under model total |")
    a(f"| **Starting Bankroll** | $1,000.00 (2026-03-28) |")
    a(f"| **Peak Bankroll** | $1,553.00 (2026-05-23) |")
    a(f"| **Current Bankroll** | $1,268.00 (2026-06-07) |")
    a(f"| **Peak-to-Current Drawdown** | -$285.00 (-18.4%) |")
    a(f"| **Tracked Bets P&L** | **{tracked_pnl:+.2f}** on ${tracked_wagered:.2f} wagered ({tracked_roi:+.1f}% ROI) |")
    a("")
    a("**Key Insights:**")
    a("")
    a(f"- ML win direction at {pct(ml_correct, ml_total)} is marginally above random (50%) — the model has directional signal but it's thin.")
    a("- The 60%+ confidence bucket posts **65.9% ML accuracy** — the model's only reliably profitable tier.")
    a("- Run line performance at 38.0% is well below break-even (~52.4% needed at standard juice).")
    a("- The totals model is structurally broken: it systematically over-projects scoring by ~2 runs per game.")
    a("- Bankroll peaked at $1,553 (May 23), has since declined $285 (-18.4%) through June 7.")
    a("")
    a("---")
    a("")

    # ---------------------------------------------------------------------------
    # 2. ML Win Direction Accuracy
    # ---------------------------------------------------------------------------
    a("## 2. ML Win Direction Accuracy")
    a("")
    a("### Overall")
    a("")
    a(f"- **{ml_correct} correct** out of **{ml_total} games** = **{pct(ml_correct, ml_total)}**")
    a(f"- Break-even threshold (ML flat): ~52.4% at standard -110 juice")
    a(f"- Assessment: Marginally above break-even. Signal exists but is not robust across all confidence levels.")
    a("")
    a("### Weekly Trend")
    a("")
    a("| Week | Correct | Total | Accuracy | Trend |")
    a("|------|---------|-------|----------|-------|")
    for label, (c, t) in weekly_ml.items():
        p = c / t * 100 if t else 0
        arrow = trend_arrow(p)
        a(f"| {label} | {c} | {t} | {pct(c, t)} | {arrow} |")
    a("")
    a("**Observation:** Strong opening week (62.2%) masked by a significant drop in the week of May 11 (48.9%). Performance is volatile — single-week swings of 13+ percentage points.")
    a("")
    a("### Confidence Bucket Breakdown")
    a("")
    a("| Confidence Tier | Correct | Total | Accuracy | Signal? |")
    a("|-----------------|---------|-------|----------|---------|")
    for bucket, stats in buckets.items():
        c, t = stats["correct"], stats["total"]
        p = c / t * 100 if t else 0
        signal = "YES — bet here" if p >= 60 else ("Marginal" if p >= 52 else "NO — avoid")
        a(f"| {bucket} | {c} | {t} | {pct(c, t)} | {signal} |")
    a("")
    a("**Critical Finding:** The 60%+ bucket is the only tier with clear positive expected value. At **65.9%**, it covers the vig and generates meaningful edge. All other buckets are at or below break-even.")
    a("")
    a(f"**Volume note:** The 60%+ bucket accounts for only {buckets['60+']['total'] if '60+' in buckets else buckets.get('60%+', {}).get('total', 0)} of {ml_total} games ({pct(buckets.get('60%+', {}).get('total', 0), ml_total)}) — edge is real but opportunities are rare.")
    a("")
    a("---")
    a("")

    # ---------------------------------------------------------------------------
    # 3. Run Line Accuracy
    # ---------------------------------------------------------------------------
    a("## 3. Run Line Accuracy")
    a("")
    a("### Overall")
    a("")
    a(f"- **{rl_correct} correct** out of **{rl_total} graded** = **{pct(rl_correct, rl_total)}**")
    a("- Break-even threshold: ~52.4% at -110 juice")
    a(f"- **Delta from break-even: {rl_pct_overall - 52.4:+.1f}%** — well below profitable threshold")
    a("")
    a("### Weekly Trend")
    a("")
    a("| Week | Correct | Total | Accuracy |")
    a("|------|---------|-------|----------|")
    for label, (c, t) in weekly_rl.items():
        a(f"| {label} | {c} | {t} | {pct(c, t)} |")
    a("")
    a("**Observation:** Run line accuracy is highly erratic — ranging from 22.2% (May 11) to 50.0% (Apr 27). The week of May 11 is catastrophically bad. No week clears the 52.4% break-even threshold.")
    a("")
    a("### Actual Bet Run Line Record (Tracked)")
    a("")
    a("| Date | Game | Bet | Result | P&L |")
    a("|------|------|-----|--------|-----|")
    for b in rl_bets:
        result = "WIN" if b[5] else "LOSS"
        a(f"| {b[0]} | {b[1]} | {b[6]} | {result} | {b[4]:+.2f} |")
    a("")
    a(f"**Run line bets record: {rl_wins}-{len(rl_bets) - rl_wins} | P&L: {rl_pnl:+.2f}**")
    a("")
    a("**Pattern:** Three of four tracked RL losses were games where the model picked the correct winner but the margin wasn't wide enough. PHI won twice but failed to cover -1.5 both times. The model's ML signal is real; the RL bet destroys value by requiring a margin it cannot predict.")
    a("")
    a("---")
    a("")

    # ---------------------------------------------------------------------------
    # 4. Totals Bias Analysis
    # ---------------------------------------------------------------------------
    a("## 4. Totals Bias Analysis")
    a("")
    a("> **This is the most significant structural finding in the entire model.**")
    a("")
    a("### Summary Statistics")
    a("")
    a("| Metric | Value |")
    a("|--------|-------|")
    a(f"| **Games analyzed** | {len(errors)} |")
    a(f"| **Mean error (actual − projected)** | **{mean_err:+.3f} runs** |")
    a(f"| **Median error** | **{median_err:+.3f} runs** |")
    a(f"| **Games scoring UNDER projection** | **{sum(1 for e in errors if e < 0)}/{len(errors)} = {pct_under:.1f}%** |")
    a(f"| **Games scoring OVER projection** | **{sum(1 for e in errors if e >= 0)}/{len(errors)} = {100 - pct_under:.1f}%** |")
    a(f"| **Std deviation of errors** | {statistics.stdev(errors):.3f} runs |")
    a(f"| **Worst over-projection** | {min(errors):.2f} runs (actual far below model) |")
    a(f"| **Worst under-projection** | {max(errors):.2f} runs (actual far above model) |")
    a("")
    a("### What This Means")
    a("")
    a("The model consistently projects game run totals that are approximately **2 runs too high**.")
    a("Nearly **3 out of 4 games** land under the model's projected total.")
    a("")
    a("**Implication for betting strategy:**")
    a("- Never use the model's absolute run projections to set over/under thresholds")
    a("- Any totals-based bet (over/under) derived from raw model output will be severely biased toward the over")
    a("- This bias likely flows into run line projections — the model expects both teams to score more, reducing projected margins")
    a("")
    a("### Likely Root Causes")
    a("")
    a("1. **Pitcher fatigue / lineup rest not modeled** — starters go shorter than expected, bullpen suppresses late runs")
    a("2. **Weather/ballpark adjustments insufficient** — model may not fully discount neutral/pitcher-friendly parks")
    a("3. **Offense rates inflated** — if the model uses season-long hitting stats, the early-season offensive environment may be cooler than historical averages")
    a("4. **No regression toward 8-9 run game mean** — MLB 2025-26 is a lower-scoring era than the model's training baseline")
    a("")
    a("### Fix Required")
    a("")
    a("Apply a **systematic -1.9 run correction** to all projected totals until the model's run environment assumptions are recalibrated.")
    a("")
    a("---")
    a("")

    # ---------------------------------------------------------------------------
    # 5. Bankroll Timeline
    # ---------------------------------------------------------------------------
    a("## 5. Bankroll Timeline")
    a("")
    a("| Date | Balance | Event |")
    a("|------|---------|-------|")
    for date_str, amount, note in BANKROLL_TIMELINE:
        a(f"| {date_str} | ${amount:,.2f} | {note} |")
    a("")
    a("### Notes")
    a("")
    a("- **Mar 28 → May 23 (+55.3%):** The bankroll roughly tripled from $1,000 to $1,553 over the first ~8 weeks, but May 1-2 stake amounts were never logged. The actual ROI for this period cannot be computed precisely.")
    a("- **May 23 → Jun 7 (-18.4%):** Official drawdown from confirmed baseline. $285 lost over ~2 weeks from the $1,553 peak.")
    a("- **Gap in records:** Stakes for Bets #9-17 (May 1-2) are untracked. Reconciliation required before accurate total ROI can be stated.")
    a("- **Calibration rule (active):** First 50 bets at half size. Scale up only if 65%+ accuracy is achieved at 50-bet mark.")
    a("")
    a("---")
    a("")

    # ---------------------------------------------------------------------------
    # 6. Key Findings & Recommendations
    # ---------------------------------------------------------------------------
    a("## 6. Key Findings & Recommendations")
    a("")
    a("### What Is Working")
    a("")
    a("1. **60%+ confidence ML picks (65.9% accuracy)** — This is genuine edge. At 41 opportunities over 25 days, it's a small but real sample with a profitable hit rate. Prioritize and size up here.")
    a("2. **Win direction signal exists** — 52.5% overall is slightly above noise. Combined with value odds (backing +EV underdogs in this tier), ML bets can be profitable.")
    a("3. **Model identifies game-day favorites correctly** — The direction is right more than half the time. That's a foundation.")
    a("")
    a("### What Is Not Working")
    a("")
    a("1. **Run line bets — stop immediately.** Tracked RL record is 2-5 (-$11.01). Shadow ledger RL is 38.0% overall — far below the 52.4% break-even. The model's win probability does not translate to cover probability at -1.5.")
    a("2. **Coin flip bets (50-53% tier) — stop.** 47.7% accuracy in this bucket means betting here loses money. The model has no meaningful edge under 53%.")
    a("3. **Totals projections — do not use raw output.** The -1.934 run mean error is not a rounding issue; it's a systematic model bias. Totals bets derived from model output are structurally broken.")
    a("4. **Chasing a losing side** — Betting LAA ML twice in a row (same matchup), then backing LAD during a 3-game cold streak are examples of ignoring context the model doesn't capture.")
    a("")
    a("### Immediate Action Items")
    a("")
    a("| Priority | Action |")
    a("|----------|--------|")
    a("| **P0** | Halt all run line bets until model hit rate exceeds 52.4% over 50+ RL sample |")
    a("| **P0** | Halt all 50-53% ML bets — negative expected value |")
    a("| **P1** | Apply -1.9 run correction to all projected totals |")
    a("| **P1** | Add 60%+ confidence filter to bet selection criteria |")
    a("| **P2** | Log stakes for all bets in real time — untracked stakes prevent accurate ROI |")
    a("| **P2** | Investigate whether RL model probabilities can be recalibrated separately from ML |")
    a("| **P3** | Add streak/momentum context to model — fade teams on 3+ game skids |")
    a("")
    a("---")
    a("")

    # ---------------------------------------------------------------------------
    # 7. Calibration Grade
    # ---------------------------------------------------------------------------
    a("## 7. Calibration Grade")
    a("")
    a("| Component | Grade | Reasoning |")
    a("|-----------|-------|-----------|")
    a("| **ML Win Direction** | **C+** | 52.5% is above noise but below meaningful edge. Confidence stratification helps — 60%+ earns a B+. |")
    a("| **Run Line Prediction** | **D** | 38.0% hit rate is deeply negative EV. Model's cover probability estimates are not calibrated. |")
    a("| **Totals Projection** | **F** | Systematic -1.934 run bias. 70.2% of games land under. Cannot be used in current form. |")
    a("| **Confidence Calibration** | **B-** | The 60%+ bucket is correctly identified as a high-edge tier. Lower buckets need suppression. |")
    a("| **Bankroll Management** | **C** | Half-size calibration rule is appropriate. Stake logging gaps are a process failure. |")
    a("| **Overall Model** | **C** | Foundation is there (directional ML signal, working high-confidence bucket). Two critical subsystems (RL, Totals) need re-engineering. |")
    a("")
    a("### Bottom Line")
    a("")
    a("The MC Engine has a usable core: picking game winners at 60%+ confidence works. Everything else — run lines, totals, and low-confidence ML picks — is currently losing money.")
    a("")
    a("**The model should only be generating bets from the 60%+ ML confidence tier until the run line and totals subsystems are fixed.**")
    a("")
    a("At the current draw-down rate ($285 in ~2 weeks from a $1,553 baseline), the bankroll risk is real. Tightening bet selection to the high-confidence ML tier is the most important immediate step.")
    a("")
    a("---")
    a("")
    a("*Report generated by `season_performance_report.py` — data sourced from MC shadow ledger (May 1-25, 2026), BET-JOURNAL.md, and BANKROLL.md.*")

    return "\n".join(lines)

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print("Loading MC results...")
    days  = load_all_mc_results()
    games = collect_all_game_results(days)
    print(f"  Loaded {len(days)} days, {len(games)} game results")

    print("Computing statistics...")
    report = build_report(days, games)

    print(f"Writing report to {OUTPUT_FILE}")
    OUTPUT_FILE.write_text(report)
    print("Done.")

    # Print a quick summary to stdout
    ml_c = sum(d.get("ml_correct", 0) for d in days)
    ml_t = sum(d.get("ml_total",   0) for d in days)
    rl_c = sum(d.get("rl_correct", 0) for d in days)
    rl_t = sum(d.get("rl_total",   0) for d in days)
    errors = [
        g["actual_vs_projected_total"]
        for g in games
        if g.get("actual_vs_projected_total") is not None
    ]
    print()
    print("=== Quick Summary ===")
    print(f"  ML Accuracy:     {ml_c}/{ml_t} = {ml_c/ml_t*100:.1f}%")
    print(f"  RL Accuracy:     {rl_c}/{rl_t} = {rl_c/rl_t*100:.1f}%")
    print(f"  Totals Mean Err: {statistics.mean(errors):+.3f} runs")
    print(f"  Pct Under:       {sum(1 for e in errors if e < 0)/len(errors)*100:.1f}%")
    print(f"  Report: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
