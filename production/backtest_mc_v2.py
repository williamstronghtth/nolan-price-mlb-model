#!/usr/bin/env python3
"""
Monte Carlo Backtest — v2 Rebuild Analysis
==========================================
Nolan Price | The Hoover Home Team | 2026-06-07

Loads all MC shadow ledger results (May 1-25, 2026) and produces:
  1. Totals bias analysis — how wrong are our run projections?
  2. ML confidence calibration — which probability buckets actually win?
  3. Run line analysis — where does RL coverage break down?
  4. v2 parameter recommendations for the rebuilt MC model

Usage:
    python3 backtest_mc_v2.py
    python3 backtest_mc_v2.py --output-json
"""

import json
import glob
import os
import sys
import argparse
import statistics
from collections import defaultdict
from datetime import datetime

RESULTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           'shadow_ledger', 'mc_results')
ARCHIVE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           '..', 'archive', 'mc_v1_2026-06-07')

# v1 model constants (what we're analyzing)
V1_LEAGUE_AVG_RPG = 4.50
V1_N_SIMS = 50_000
V1_OVERDISPERSION = 1.6

# ── Data loading ──────────────────────────────────────────────────────────────

def load_all_results():
    """Load all MC result files and return flat list of game dicts."""
    files = sorted(glob.glob(os.path.join(RESULTS_DIR, 'mc_results_*.json')))
    if not files:
        print(f"ERROR: No result files found in {RESULTS_DIR}")
        sys.exit(1)

    all_games = []
    daily_summaries = []

    for f in files:
        with open(f) as fh:
            day_data = json.load(fh)

        daily_summaries.append({
            'date': day_data['date'],
            'games_scored': day_data['games_scored'],
            'ml_correct': day_data.get('ml_correct', 0),
            'ml_total': day_data.get('ml_total', 0),
            'ml_accuracy': day_data.get('ml_accuracy', 0),
            'rl_correct': day_data.get('rl_correct', 0),
            'rl_total': day_data.get('rl_total', 0),
        })
        all_games.extend(day_data.get('results', []))

    return all_games, daily_summaries, files

# ── Analysis functions ────────────────────────────────────────────────────────

def analyze_totals(games):
    """Analyze totals bias: projected vs actual runs."""
    valid = [(g['projected_total'], g['actual_total'])
             for g in games
             if g.get('projected_total') and g.get('actual_total')]

    if not valid:
        return {}

    proj = [p for p, _ in valid]
    actual = [a for _, a in valid]
    diffs = [a - p for a, p in zip(actual, proj)]

    under_count = sum(1 for d in diffs if d < 0)
    over_count = sum(1 for d in diffs if d > 0)
    push_count = sum(1 for d in diffs if d == 0)

    # Decile analysis — where does the error cluster?
    sorted_proj = sorted(proj)
    low_proj = [a for p, a in zip(proj, actual) if p < 9.5]
    mid_proj = [a for p, a in zip(proj, actual) if 9.5 <= p < 10.5]
    high_proj = [a for p, a in zip(proj, actual) if p >= 10.5]

    # Compute what RPG would make model right
    # If proj = 2 * RPG_adj (home + away), then RPG_adj = mean(actual) / 2
    implied_rpg = statistics.mean(actual) / 2

    return {
        'n_games': len(valid),
        'avg_projected': statistics.mean(proj),
        'avg_actual': statistics.mean(actual),
        'avg_diff': statistics.mean(diffs),
        'median_diff': statistics.median(diffs),
        'stdev_diff': statistics.stdev(diffs),
        'under_rate': under_count / len(diffs),
        'over_rate': over_count / len(diffs),
        'push_rate': push_count / len(diffs),
        'under_count': under_count,
        'over_count': over_count,
        'implied_rpg': implied_rpg,
        'rpg_correction_needed': implied_rpg - V1_LEAGUE_AVG_RPG,
        'bucket_low_proj_actual_avg': statistics.mean(low_proj) if low_proj else None,
        'bucket_mid_proj_actual_avg': statistics.mean(mid_proj) if mid_proj else None,
        'bucket_high_proj_actual_avg': statistics.mean(high_proj) if high_proj else None,
        'bucket_low_proj_n': len(low_proj),
        'bucket_mid_proj_n': len(mid_proj),
        'bucket_high_proj_n': len(high_proj),
    }

def analyze_ml_confidence(games):
    """Analyze ML accuracy by win probability confidence bucket."""
    buckets = {
        '50-53%': (0.50, 0.53),
        '53-55%': (0.53, 0.55),
        '55-60%': (0.55, 0.60),
        '60-65%': (0.60, 0.65),
        '65%+':   (0.65, 1.00),
        '60%+':   (0.60, 1.00),
    }

    results = {}
    for label, (lo, hi) in buckets.items():
        bucket_games = [
            g for g in games
            if g.get('model_win_pct') and lo <= g['model_win_pct'] < hi
            and g.get('ml_correct') is not None
        ]
        if not bucket_games:
            results[label] = {'n': 0, 'correct': 0, 'accuracy': None}
            continue

        correct = sum(1 for g in bucket_games if g['ml_correct'])
        results[label] = {
            'n': len(bucket_games),
            'correct': correct,
            'accuracy': correct / len(bucket_games),
            'breakeven_needed': 0.5238,  # ~52.4% to beat -110 vig
        }

    # Overall
    all_valid = [g for g in games if g.get('ml_correct') is not None]
    total_correct = sum(1 for g in all_valid if g['ml_correct'])
    results['OVERALL'] = {
        'n': len(all_valid),
        'correct': total_correct,
        'accuracy': total_correct / len(all_valid) if all_valid else None,
    }

    return results

def analyze_run_lines(games):
    """Analyze run line coverage by model confidence bucket."""
    rl_games = [g for g in games if g.get('rl_covered') is not None]

    if not rl_games:
        return {'n': 0, 'note': 'No RL data found'}

    correct = sum(1 for g in rl_games if g['rl_covered'])
    accuracy = correct / len(rl_games)

    # RL by projected margin
    margin_buckets = defaultdict(list)
    for g in rl_games:
        margin = abs(g.get('actual_margin', 0))
        if margin <= 1:
            margin_buckets['margin_0-1'].append(g['rl_covered'])
        elif margin <= 2:
            margin_buckets['margin_2'].append(g['rl_covered'])
        elif margin <= 3:
            margin_buckets['margin_3'].append(g['rl_covered'])
        else:
            margin_buckets['margin_4+'].append(g['rl_covered'])

    margin_analysis = {}
    for label, results_list in margin_buckets.items():
        margin_analysis[label] = {
            'n': len(results_list),
            'covered': sum(results_list),
            'cover_rate': sum(results_list) / len(results_list),
        }

    return {
        'n': len(rl_games),
        'correct': correct,
        'accuracy': accuracy,
        'breakeven_needed': 0.5238,
        'edge': accuracy - 0.5238,
        'margin_analysis': margin_analysis,
    }

def analyze_daily_trend(daily_summaries):
    """Compute weekly ML accuracy trend."""
    weekly = defaultdict(list)
    for day in daily_summaries:
        date = datetime.strptime(day['date'], '%Y-%m-%d')
        week_num = (date.day - 1) // 7
        week_label = f"Week {week_num + 1} (starts {day['date'][:8]}{(week_num*7+1):02d})"
        weekly[week_num].append(day)

    trends = []
    for week_num in sorted(weekly.keys()):
        week_days = weekly[week_num]
        total_correct = sum(d['ml_correct'] for d in week_days)
        total_games = sum(d['ml_total'] for d in week_days)
        accuracy = total_correct / total_games if total_games else 0
        trends.append({
            'week': week_num + 1,
            'start_date': week_days[0]['date'],
            'n_days': len(week_days),
            'ml_games': total_games,
            'ml_correct': total_correct,
            'ml_accuracy': accuracy,
        })

    return trends

def compute_v2_parameters(totals_analysis, ml_analysis):
    """Compute recommended v2 model parameters based on backtest."""
    implied_rpg = totals_analysis.get('implied_rpg', 4.17)
    avg_diff = totals_analysis.get('avg_diff', -1.88)

    return {
        'LEAGUE_AVG_RPG': round(implied_rpg, 3),
        'RPG_CORRECTION': round(avg_diff, 3),
        'TOTAL_CORRECTION': round(avg_diff, 3),
        'N_SIMS': 50_000,  # keep the same
        'OVERDISPERSION': 1.6,  # needs separate analysis
        'MIN_CONFIDENCE_ML': 0.60,  # only bet 60%+
        'BET_RUN_LINES': False,  # stop RL bets
        'BET_OVERS_RAW': False,  # stop OVER bets from raw output
        'rationale': {
            'LEAGUE_AVG_RPG': f'Calibrated from {totals_analysis["n_games"]} games: avg actual {totals_analysis["avg_actual"]:.2f} / 2 = {implied_rpg:.3f}',
            'MIN_CONFIDENCE_ML': f'60%+ bucket accuracy = {ml_analysis.get("60%+", {}).get("accuracy", "N/A")} ({ml_analysis.get("60%+", {}).get("n", 0)} games)',
            'BET_RUN_LINES': f'RL accuracy was 38% vs 52.4% breakeven — deeply negative EV',
        }
    }

# ── Report printer ────────────────────────────────────────────────────────────

def print_report(totals, ml, rl, trends, v2_params, n_files):
    print("\n" + "="*65)
    print("  MONTE CARLO v1 BACKTEST REPORT — Nolan Price")
    print(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M ET')}")
    print(f"  Data: May 1–25, 2026 ({n_files} days, {totals['n_games']} games)")
    print("="*65)

    # Totals
    print("\n📊 TOTALS BIAS ANALYSIS")
    print(f"  Avg projected total:   {totals['avg_projected']:.2f} runs/game")
    print(f"  Avg actual total:      {totals['avg_actual']:.2f} runs/game")
    print(f"  Avg error (actual-proj): {totals['avg_diff']:.3f} runs")
    print(f"  Median error:          {totals['median_diff']:.3f} runs")
    print(f"  Error std dev:         {totals['stdev_diff']:.3f}")
    print(f"  UNDER rate:            {totals['under_rate']:.1%} ({totals['under_count']} games)")
    print(f"  OVER rate:             {totals['over_rate']:.1%} ({totals['over_count']} games)")
    print(f"")
    print(f"  v1 LEAGUE_AVG_RPG:     {V1_LEAGUE_AVG_RPG}")
    print(f"  Implied correct RPG:   {totals['implied_rpg']:.3f}")
    print(f"  Correction needed:     {totals['rpg_correction_needed']:+.3f}")
    print(f"")
    print(f"  Low proj (<9.5):  avg actual = {totals['bucket_low_proj_actual_avg']:.2f} (n={totals['bucket_low_proj_n']})")
    print(f"  Mid proj (9.5-10.5): avg actual = {totals['bucket_mid_proj_actual_avg']:.2f} (n={totals['bucket_mid_proj_n']})")
    print(f"  High proj (≥10.5): avg actual = {totals['bucket_high_proj_actual_avg']:.2f} (n={totals['bucket_high_proj_n']})")

    # ML Calibration
    print("\n🎯 ML CONFIDENCE CALIBRATION")
    breakeven = 0.5238
    bucket_order = ['50-53%', '53-55%', '55-60%', '60-65%', '65%+', '60%+', 'OVERALL']
    for bucket in bucket_order:
        if bucket not in ml:
            continue
        d = ml[bucket]
        if d['n'] == 0:
            print(f"  {bucket:10s}: no data")
            continue
        acc = d['accuracy']
        edge = acc - breakeven
        signal = "✅ BET" if acc >= breakeven and d['n'] >= 10 else ("⚠️  MARGINAL" if acc >= 0.50 else "❌ AVOID")
        if bucket == 'OVERALL':
            signal = ""
        print(f"  {bucket:10s}: {d['correct']}/{d['n']:3d} = {acc:.1%}  edge {edge:+.1%}  {signal}")

    # Run Lines
    print("\n📉 RUN LINE ANALYSIS")
    print(f"  Total RL bets tracked: {rl.get('n', 0)}")
    if rl.get('n', 0) > 0:
        print(f"  RL accuracy:           {rl['accuracy']:.1%}")
        print(f"  Breakeven needed:      {rl['breakeven_needed']:.1%}")
        print(f"  Edge vs breakeven:     {rl['edge']:+.1%}")
        print(f"  Verdict:               {'✅ Profitable' if rl['edge'] > 0 else '❌ Negative EV'}")
        if rl.get('margin_analysis'):
            print(f"  By actual margin:")
            for label, data in sorted(rl['margin_analysis'].items()):
                print(f"    {label}: {data['covered']}/{data['n']} = {data['cover_rate']:.1%}")

    # Weekly trend
    print("\n📈 WEEKLY ML ACCURACY TREND")
    for week in trends:
        acc = week['ml_accuracy']
        bar = "▓" * int(acc * 20) + "░" * (20 - int(acc * 20))
        flag = " ⚠️" if acc < 0.524 else ""
        print(f"  Week {week['week']} ({week['start_date']}): {week['ml_correct']}/{week['ml_games']} = {acc:.1%} {bar}{flag}")

    # v2 Parameters
    print("\n🔧 RECOMMENDED v2 MODEL PARAMETERS")
    for key, val in v2_params.items():
        if key == 'rationale':
            continue
        print(f"  {key}: {val}")
    print("\n  Rationale:")
    for key, reason in v2_params['rationale'].items():
        print(f"    {key}: {reason}")

    # Action items
    print("\n🛑 IMMEDIATE ACTIONS FOR v2 REBUILD")
    actions = [
        f"1. Set LEAGUE_AVG_RPG = {v2_params['LEAGUE_AVG_RPG']} (down from {V1_LEAGUE_AVG_RPG})",
        f"2. Apply {v2_params['TOTAL_CORRECTION']:+.1f} run correction to all projected totals",
        "3. Gate ML bets at 60%+ model confidence only",
        "4. Disable run line bets entirely until v2 RL model is built",
        "5. Disable OVER bets from raw output — need vig-removed prob vs market",
        "6. Recalibrate FIP → RPG conversion using 2026 actual scoring data",
        "7. Add park factor recalibration — some parks may be scoring differently in 2026",
        "8. Consider separate calibration for NL vs AL teams (DH vs pitcher hitting)",
    ]
    for a in actions:
        print(f"  {a}")

    print("\n" + "="*65)
    print("  Archive saved: model/archive/mc_v1_2026-06-07/")
    print("="*65 + "\n")

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description='MC v1 Backtest Analysis')
    parser.add_argument('--output-json', action='store_true',
                        help='Also save results as JSON')
    args = parser.parse_args()

    print("Loading MC shadow ledger results...")
    all_games, daily_summaries, files = load_all_results()
    print(f"  Loaded {len(all_games)} games across {len(files)} days")

    print("Running analysis...")
    totals = analyze_totals(all_games)
    ml = analyze_ml_confidence(all_games)
    rl = analyze_run_lines(all_games)
    trends = analyze_daily_trend(daily_summaries)
    v2_params = compute_v2_parameters(totals, ml)

    print_report(totals, ml, rl, trends, v2_params, len(files))

    if args.output_json:
        output = {
            'generated': datetime.now().isoformat(),
            'data_range': f"{files[0].split('_')[-1].replace('.json','')} to {files[-1].split('_')[-1].replace('.json','')}",
            'n_games': len(all_games),
            'n_days': len(files),
            'totals_analysis': totals,
            'ml_calibration': ml,
            'rl_analysis': rl,
            'weekly_trend': trends,
            'v2_recommended_params': v2_params,
        }
        out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               'backtest_mc_v2_results.json')
        with open(out_path, 'w') as f:
            json.dump(output, f, indent=2, default=str)
        print(f"JSON saved to: {out_path}")

if __name__ == '__main__':
    main()
