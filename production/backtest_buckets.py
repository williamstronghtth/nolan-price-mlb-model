#!/usr/bin/env python3
"""
Backtest confidence buckets across all MC results.

Buckets (Chris's spec):
  Bucket 1: 50.0 – 53.0%
  Bucket 2: 53.1 – 55.0%
  Bucket 3: 55.1 – 59.9%
  Bucket 4: 60.0%+

Evaluates ML direction accuracy AND run-line cover rate per bucket.
"""

import json
import os
from pathlib import Path
from collections import defaultdict

MC_DIR = Path("/root/agents/nolan-price/workspace/model/production/shadow_ledger/mc_results")

BUCKETS = [
    ("50–53%",   0.50,  0.530),
    ("53.1–55%", 0.531, 0.550),
    ("55.1–60%", 0.551, 0.599),
    ("60%+",     0.60,  1.00),
]


def get_bucket(pct):
    for label, lo, hi in BUCKETS:
        if lo <= pct <= hi:
            return label
    return None


def load_all_results():
    all_games = []
    files = sorted(MC_DIR.glob("mc_results_*.json"))
    for f in files:
        data = json.loads(f.read_text())
        date = data.get("date", f.stem.replace("mc_results_", ""))
        for r in data.get("results", []):
            r["_date"] = date
            all_games.append(r)
    return all_games, len(files)


def run_backtest():
    games, n_days = load_all_results()

    # ML buckets: keyed on model_win_pct
    ml_buckets  = defaultdict(lambda: {"n": 0, "correct": 0, "games": []})
    # RL buckets: keyed on rl_model_pct (only when rl_side is set)
    rl_buckets  = defaultdict(lambda: {"n": 0, "correct": 0, "games": []})

    for g in games:
        win_pct = g.get("model_win_pct")
        ml_ok   = g.get("ml_correct")
        if win_pct is not None and ml_ok is not None:
            bucket = get_bucket(win_pct)
            if bucket:
                ml_buckets[bucket]["n"] += 1
                if ml_ok:
                    ml_buckets[bucket]["correct"] += 1
                ml_buckets[bucket]["games"].append(g)

        rl_pct = g.get("rl_model_pct")
        rl_covered = g.get("rl_covered")
        if rl_pct is not None and rl_covered is not None:
            bucket = get_bucket(rl_pct)
            if bucket:
                rl_buckets[bucket]["n"] += 1
                if rl_covered:
                    rl_buckets[bucket]["correct"] += 1
                rl_buckets[bucket]["games"].append(g)

    return ml_buckets, rl_buckets, n_days, len(games)


def print_report(ml_buckets, rl_buckets, n_days, n_games):
    print("=" * 60)
    print("  BUCKET BACKTEST — MC PREGAME MODEL")
    print(f"  {n_days} days  |  {n_games} total game records")
    print("=" * 60)

    print("\n--- MONEYLINE (ML) — Direction Accuracy ---")
    print(f"{'Bucket':<14} {'N':>5} {'Correct':>8} {'Acc %':>8}  {'Edge?'}")
    print("-" * 55)
    ml_total_n, ml_total_c = 0, 0
    for label, lo, hi in BUCKETS:
        b = ml_buckets.get(label, {"n": 0, "correct": 0})
        n, c = b["n"], b["correct"]
        acc = (c / n * 100) if n > 0 else 0.0
        ml_total_n += n
        ml_total_c += c
        # Rough breakeven at ~52.4% for -110 lines
        edge = "✅ EDGE" if acc >= 52.4 and n >= 20 else ("⚠️  LOW N" if n < 20 else "❌ BELOW")
        print(f"{label:<14} {n:>5} {c:>8} {acc:>7.1f}%  {edge}")
    overall_ml = ml_total_c / ml_total_n * 100 if ml_total_n else 0
    print(f"{'OVERALL':<14} {ml_total_n:>5} {ml_total_c:>8} {overall_ml:>7.1f}%")

    print("\n--- RUN LINE (RL) — Cover Rate ---")
    print(f"{'Bucket':<14} {'N':>5} {'Covered':>8} {'Hit %':>8}  {'Edge?'}")
    print("-" * 55)
    rl_total_n, rl_total_c = 0, 0
    for label, lo, hi in BUCKETS:
        b = rl_buckets.get(label, {"n": 0, "correct": 0})
        n, c = b["n"], b["correct"]
        acc = (c / n * 100) if n > 0 else 0.0
        rl_total_n += n
        rl_total_c += c
        edge = "✅ EDGE" if acc >= 52.4 and n >= 10 else ("⚠️  LOW N" if n < 10 else "❌ BELOW")
        print(f"{label:<14} {n:>5} {c:>8} {acc:>7.1f}%  {edge}")
    overall_rl = rl_total_c / rl_total_n * 100 if rl_total_n else 0
    print(f"{'OVERALL':<14} {rl_total_n:>5} {rl_total_c:>8} {overall_rl:>7.1f}%")

    print("\n--- KEY TAKEAWAYS ---")
    print_takeaways(ml_buckets, rl_buckets)

    print("\n" + "=" * 60)


def print_takeaways(ml_buckets, rl_buckets):
    # Find best ML bucket
    best_ml = max(
        [(label, b) for label, b in ml_buckets.items() if b["n"] >= 10],
        key=lambda x: x[1]["correct"] / x[1]["n"],
        default=(None, None)
    )
    worst_ml = min(
        [(label, b) for label, b in ml_buckets.items() if b["n"] >= 10],
        key=lambda x: x[1]["correct"] / x[1]["n"],
        default=(None, None)
    )

    if best_ml[0]:
        b = best_ml[1]
        pct = b["correct"] / b["n"] * 100
        print(f"  Best ML bucket:  {best_ml[0]} → {pct:.1f}% ({b['correct']}/{b['n']})")
    if worst_ml[0]:
        b = worst_ml[1]
        pct = b["correct"] / b["n"] * 100
        print(f"  Worst ML bucket: {worst_ml[0]} → {pct:.1f}% ({b['correct']}/{b['n']})")

    # Bet threshold recommendation
    thresh_buckets = []
    for label, lo, hi in BUCKETS:
        b = ml_buckets.get(label, {"n": 0, "correct": 0})
        if b["n"] >= 10:
            acc = b["correct"] / b["n"] * 100
            if acc >= 52.4:
                thresh_buckets.append(label)
    if thresh_buckets:
        print(f"  Recommended min threshold: {thresh_buckets[0]} (first profitable bucket)")
    else:
        print("  ⚠️  No bucket reliably above breakeven with N≥10 — raise threshold review needed")


if __name__ == "__main__":
    ml_buckets, rl_buckets, n_days, n_games = run_backtest()
    print_report(ml_buckets, rl_buckets, n_days, n_games)
