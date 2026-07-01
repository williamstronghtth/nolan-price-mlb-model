#!/usr/bin/env python3
"""
Monte Carlo Game Simulation v3 — Nolan Price
=============================================
Updated 2026-06-27 based on 312-game backtest (June 1-26).

v3 changes vs v2:
  - LEAGUE_AVG_RPG 4.44 → 4.37: backtest showed model over-projects by +0.135 R/game.
  - SP innings coverage 0.60 → 0.50: starter covers ~50% of innings in v3.
  - Bayesian K 45 → 30: trust more of 2026 YTD data at this stage of season.
  - 53-55% bucket → SECONDARY bet tier: 63.2% June accuracy = real edge.
  - 55-60% bucket → TRAP (hard suspend): 49.8% accuracy = below coin flip.
  - Venue confidence discount: 4pp subtracted at 5 bad parks (PIT, CLE, NYY, HOU, KC).
  - Confidence calibration updated with June 2026 data (651 games, May 1 – Jun 26).

Usage:
    python monte_carlo_sim_v3.py --home MIA --away STL [--n 50000]
    python monte_carlo_sim_v3.py --home MIA --away STL --home_sp "Janson Junk" --away_sp "Kyle Leahy"
    python monte_carlo_sim_v3.py --home MIA --away STL --total_line 7.5

Backtest reference: model/production/backtest_mc_v3_results.json
"""

import json
import argparse
import os
import numpy as np
from scipy.stats import nbinom

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# ── v3 Calibrated Constants ───────────────────────────────────────────────────
# V3 update 2026-06-27: 312-game backtest showed model over-projects by +0.135 runs/game.
LEAGUE_AVG_RPG    = 4.37   # was 4.44
LEAGUE_AVG_FIP    = 4.20
BASELINE_HCR      = 0.359  # umpire home cover rate baseline (unchanged)
HFA_RUNS          = 0.18   # home field advantage in runs (~8% win prob)
OVERDISPERSION    = 1.6    # negative binomial variance factor (unchanged)
N_SIMS            = 50_000

# ── v3 Venue Risk Parks ───────────────────────────────────────────────────────
# Parks with <40% ML accuracy in the 312-game backtest (June 1-26).
# A 4pp confidence discount is applied when the home team plays here.
VENUE_RISK_PARKS = {
    'PIT': {'acc': 0.200, 'n': 10, 'park': 'PNC Park'},
    'CLE': {'acc': 0.286, 'n': 7,  'park': 'Progressive Field'},
    'NYY': {'acc': 0.300, 'n': 10, 'park': 'Yankee Stadium'},
    'HOU': {'acc': 0.364, 'n': 11, 'park': 'Daikin Park'},
    'KC':  {'acc': 0.375, 'n': 8,  'park': 'Kauffman Stadium'},
}
VENUE_RISK_DISCOUNT = 0.04  # subtract 4pp from confidence at risk parks

# ── v3 Betting Gates ──────────────────────────────────────────────────────────
# MIN_CONFIDENCE_ML: secondary tier now starts at 53% (was 60%).
#   53-55% bucket: 59.1% overall accuracy, 63.2% in June → SECONDARY tier.
#   55-60% bucket: 49.8% accuracy (42.6% last 14 days) → TRAP, never bet.
#   60-65% bucket: 67.6% accuracy → PRIMARY tier (full size).
#   65%+   bucket: 63.3% accuracy → PRIMARY tier.
MIN_CONFIDENCE_ML = 0.53   # was 0.60 — secondary tier starts at 53%
MIN_PRIMARY_ML    = 0.60   # full-size bets only at 60%+

# BET_RUN_LINES: 38.0% accuracy (38/100) vs 52.4% breakeven = -14pp EV
#   Suspend until a separate RL model is built and validated
BET_RUN_LINES     = False

# BET_OVERS_RAW: 70.2% of games went UNDER raw model projection (May 1-25)
#   Even with recalibrated RPG, avoid OVER bets from raw output until further validation
BET_OVERS_RAW     = False

# ── v3 Confidence Bucket Calibration (June 2026 — 651 games, May 1 – Jun 26) ─
# Updated from May 1-25 backtest (339 games) to full May 1 – Jun 26 dataset.
CONFIDENCE_BUCKETS = {
    '50-53%': {'lo': 0.50, 'hi': 0.53, 'accuracy': 0.477, 'bet': False,
               'note': 'Below coin flip — do not bet'},
    '53-55%': {'lo': 0.53, 'hi': 0.55, 'accuracy': 0.591, 'bet': True,
               'tier': 'secondary',
               'note': 'SECONDARY — 59.1% accuracy (63.2% in June) — smaller size'},
    '55-60%': {'lo': 0.55, 'hi': 0.60, 'accuracy': 0.498, 'bet': False,
               'note': 'TRAP — 49.8% accuracy (42.6% in last 14 days) — NEVER BET'},
    '60-65%': {'lo': 0.60, 'hi': 0.65, 'accuracy': 0.676, 'bet': True,
               'tier': 'primary',
               'note': 'PRIMARY — 67.6% accuracy — full size'},
    '65%+':   {'lo': 0.65, 'hi': 1.00, 'accuracy': 0.633, 'bet': True,
               'tier': 'primary',
               'note': 'PRIMARY — 63.3% accuracy (growing sample)'},
}


# ── Data Loaders ──────────────────────────────────────────────────────────────

def load_json(filename):
    path = os.path.join(SCRIPT_DIR, filename)
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        return json.load(f)


def get_team_baseline(team, fg_proj, team_strength):
    """
    Bayesian blend of FanGraphs 2026 pre-season prior + 2026 YTD actuals.
    Returns (rs_per_game, ra_per_game).

    Signal source: profiles_2026 (live MLB Stats API data, updated daily by
    update_team_strength_2026.py). Falls back to profiles_2025 if 2026 not available.

    v3: K=30 (was 45) — at 90+ games in, trust more of the 2026 YTD data.
    At 90 games:  w_current = 90/(90+30) = 0.75 (YTD gets ~75% weight)
    At 63 games:  w_current = 63/(63+30) = 0.677 (YTD gets ~68% weight)
    """
    fg = fg_proj.get('projections', {}).get(team, {})

    # Prefer 2026 YTD actuals; fall back to 2025 final if missing
    ts = team_strength.get('profiles_2026', {}).get(team, {})
    if not ts:
        ts = team_strength.get('profiles_2025', {}).get(team, {})

    # FanGraphs 2026 prior — falls back to calibrated league average
    fg_rs = fg.get('rs_g', LEAGUE_AVG_RPG)
    fg_ra = fg.get('ra_g', LEAGUE_AVG_RPG)

    # 2026 YTD actual (dominant signal at this point in the season)
    ts_rs = ts.get('rs_per_game', fg_rs)
    ts_ra = ts.get('ra_per_game', fg_ra)

    # Dynamic Bayesian blend — games played drives weight toward current data
    n_games = ts.get('games', 63)
    K = 30   # was 45 — trust more of 2026 YTD data at this stage of season
    w_current = n_games / (n_games + K)
    w_prior   = 1 - w_current

    blended_rs = w_prior * fg_rs + w_current * ts_rs
    blended_ra = w_prior * fg_ra + w_current * ts_ra
    return blended_rs, blended_ra


def get_sp_factor(sp_name, starters_db):
    """
    Returns a run suppression/inflation factor relative to league average.
    Ratio = pitcher_FIP / LEAGUE_AVG_FIP
    < 1.0 → suppresses runs, > 1.0 → hitter-friendly
    """
    if not sp_name or sp_name == 'TBD':
        return 1.0
    profile = starters_db.get(sp_name, {})
    fip = profile.get('fip', None)
    if fip is None:
        return 1.0
    return fip / LEAGUE_AVG_FIP


def get_umpire_adjustment(ump_name, ump_profiles):
    """
    Returns (run_adj_per_team, hcr_adj).
    run_adj: umpire's total runs deviation, split evenly per team.
    hcr_adj: deviation of home_cover_rate from baseline.
    """
    if not ump_name or ump_name == 'TBD':
        return 0.0, 0.0
    p = ump_profiles.get(ump_name, {})
    if not p:
        return 0.0, 0.0
    runs_vs_avg = p.get('runs_vs_avg', 0.0)
    hcr = p.get('home_cover_rate', BASELINE_HCR)
    run_adj_per_team = runs_vs_avg / 2.0
    hcr_adj = hcr - BASELINE_HCR
    return run_adj_per_team, hcr_adj


def get_park_factor(home_team, park_factors):
    team_lookup = park_factors.get('team_lookup', {})
    return team_lookup.get(home_team, {}).get('runs', 1.0)


# ── Core Simulation ───────────────────────────────────────────────────────────

def expected_runs(offense_rs, opponent_ra, sp_factor, park_factor,
                  ump_run_adj, home_field=0.0):
    """
    Compute expected runs for one team in one game.

    Methodology:
      1. Blend offense rs/g with opponent ra/g (average)
      2. SP factor: starter covers ~50% of innings → partial adjustment (was 60%)
      3. Apply park factor (multiplicative)
      4. Apply umpire run adjustment (additive, in run units)
      5. Apply home field boost

    v3: SP coverage reduced from 60% to 50% — better reflects mid-rotation
    starters and bullpen-heavy modern game usage patterns.
    """
    base = (offense_rs + opponent_ra) / 2.0

    # SP covers ~50% of innings — partial adjustment per inning coverage (was 0.60)
    sp_adj = 1.0 + 0.50 * (sp_factor - 1.0)
    base_after_sp = base * sp_adj

    base_after_park = base_after_sp * park_factor
    base_after_ump  = base_after_park + ump_run_adj
    final           = base_after_ump + home_field

    # Floor: no game can project below 1.5 runs/team
    return max(1.5, final)


def simulate_game(mu_home, mu_away, n=N_SIMS, seed=42):
    """
    Simulate n games using Negative Binomial distribution.
    NB parameterization: variance = mu * OVERDISPERSION.
    """
    rng = np.random.default_rng(seed)

    def nb_params(mu):
        var = mu * OVERDISPERSION
        r = mu**2 / max(var - mu, 0.01)
        p = r / (r + mu)
        return r, p

    r_home, p_home = nb_params(mu_home)
    r_away, p_away = nb_params(mu_away)

    home_runs = rng.negative_binomial(r_home, p_home, size=n)
    away_runs  = rng.negative_binomial(r_away, p_away, size=n)

    return home_runs, away_runs


def analyze_results(home_runs, away_runs, home_team, away_team, total_line=None):
    """Compute all betting metrics from simulated outcomes."""
    n = len(home_runs)
    total_runs = home_runs + away_runs
    margin = home_runs - away_runs

    # Win probability — ties allocated proportionally (extra innings proxy)
    home_wins = np.sum(margin > 0)
    away_wins = np.sum(margin < 0)
    ties      = np.sum(margin == 0)
    home_wp   = (home_wins + ties * 0.5) / n
    away_wp   = 1 - home_wp

    # Run line (±1.5)
    home_covers_rl = np.sum(margin >= 2) / n
    away_covers_rl = np.sum(margin <= 1) / n  # away +1.5: lose by ≤1 OR win

    # Total distribution
    mean_total   = np.mean(total_runs)
    median_total = np.median(total_runs)
    std_total    = np.std(total_runs)

    # Over/Under probabilities at common lines
    lines = [6.5, 7.0, 7.5, 8.0, 8.5]
    ou_probs = {}
    for line in lines:
        over_pct = np.sum(total_runs > line) / n
        ou_probs[line] = {'over': over_pct, 'under': 1 - over_pct}

    # Score distribution
    from collections import Counter
    score_counts = Counter(zip(home_runs.tolist(), away_runs.tolist()))
    top_scores = score_counts.most_common(10)

    # Margin distribution
    margin_dist = {str(m): int(np.sum(margin == m)) for m in range(-10, 11)}

    return {
        'home_team': home_team,
        'away_team': away_team,
        'n_simulations': n,
        'win_probability': {
            'home': round(home_wp, 4),
            'away': round(away_wp, 4),
        },
        'run_line': {
            f'{home_team} -1.5': round(home_covers_rl, 4),
            f'{away_team} +1.5': round(away_covers_rl, 4),
        },
        'totals': {
            'mean': round(mean_total, 2),
            'median': float(median_total),
            'std_dev': round(std_total, 2),
            'over_under': {
                str(k): {
                    'over':  round(v['over'], 4),
                    'under': round(v['under'], 4),
                }
                for k, v in ou_probs.items()
            },
        },
        'top_scores': [
            (f'{h}-{a}', cnt, round(cnt / n * 100, 2))
            for (h, a), cnt in top_scores
        ],
        'margin_distribution': margin_dist,
        'expected_runs': {
            'home': round(np.mean(home_runs), 2),
            'away': round(np.mean(away_runs), 2),
        },
    }


# ── Confidence Calibration ────────────────────────────────────────────────────

def classify_confidence(win_pct):
    """
    Map a win probability to the v3 confidence bucket.
    Returns (bucket_label, bucket_info).
    """
    for label, info in CONFIDENCE_BUCKETS.items():
        if info['lo'] <= win_pct < info['hi']:
            return label, info
    return '65%+', CONFIDENCE_BUCKETS['65%+']


def build_bet_recommendation(win_probability, home_team, away_team):
    """
    Apply v3 betting gates. Returns a dict with pick guidance.

    v3 rules:
    - Secondary tier: 53-55% confidence (59.1% acc, 63.2% June) → smaller size
    - Trap zone: 55-60% confidence (49.8% acc) → NEVER BET
    - Primary tier: 60%+ confidence (67.6% acc at 60-65%, 63.3% at 65%+)
    - Venue risk discount: -4pp from confidence at 5 bad parks
    - actionable: True only if adjusted_confidence >= 0.53 AND bucket != '55-60%'
    - Never recommend run lines (BET_RUN_LINES = False)
    - Never recommend OVER on raw projection (BET_OVERS_RAW = False)
    - UNDER bets allowed when market line exceeds projected total by ≥0.5R
    """
    home_wp = win_probability['home']
    away_wp = win_probability['away']
    fav_wp  = max(home_wp, away_wp)
    fav     = home_team if home_wp >= away_wp else away_team

    # Venue risk check — based on home team (game is played there)
    venue_info   = VENUE_RISK_PARKS.get(home_team)
    venue_risk   = venue_info is not None
    discount     = VENUE_RISK_DISCOUNT if venue_risk else 0.0
    adj_conf     = round(fav_wp - discount, 4)

    bucket_label, bucket_info = classify_confidence(fav_wp)
    is_trap      = (bucket_label == '55-60%')
    tier         = bucket_info.get('tier', None)

    # Actionable: adjusted confidence must clear 53% floor AND not be trap zone
    actionable   = (adj_conf >= MIN_CONFIDENCE_ML) and (not is_trap)

    # Downgrade tier to secondary if venue discount drops a primary below 60%
    if tier == 'primary' and adj_conf < MIN_PRIMARY_ML:
        tier = 'secondary'

    ml_pick = {
        'team':                fav,
        'confidence':          round(fav_wp, 4),
        'adjusted_confidence': adj_conf,
        'venue_risk':          venue_risk,
        'venue_discount':      discount,
        'bucket':              bucket_label,
        'tier':                tier if actionable else None,
        'historical_accuracy': bucket_info['accuracy'],
        'actionable':          actionable,
        'note':                _build_pick_note(bucket_info, actionable, venue_risk,
                                                venue_info, adj_conf, is_trap),
    }

    return {
        'ml_pick':        ml_pick,
        'run_lines':      'SUSPENDED — 38% accuracy in backtest (-14pp from breakeven)',
        'overs_raw':      'SUSPENDED — 70.2% UNDER rate on raw model projection',
        'unders':         'Evaluate vs market line — compare model total to posted line',
        'gates_applied':  {
            'MIN_CONFIDENCE_ML': MIN_CONFIDENCE_ML,
            'MIN_PRIMARY_ML':    MIN_PRIMARY_ML,
            'BET_RUN_LINES':     BET_RUN_LINES,
            'BET_OVERS_RAW':     BET_OVERS_RAW,
            'VENUE_RISK_DISCOUNT': VENUE_RISK_DISCOUNT,
        },
    }


def _build_pick_note(bucket_info, actionable, venue_risk, venue_info,
                     adj_conf, is_trap):
    """Build a human-readable note for the ml_pick dict."""
    if is_trap:
        return f"TRAP ZONE — {bucket_info['note']}"
    if not actionable:
        return f"BELOW MIN THRESHOLD ({MIN_CONFIDENCE_ML:.0%}) — {bucket_info['note']}"
    note = bucket_info['note']
    if venue_risk and venue_info:
        park = venue_info['park']
        acc  = venue_info['acc']
        note += (f" | VENUE RISK: {park} ({acc:.0%} ML acc) "
                 f"— adj conf {adj_conf:.1%}")
    return note


# ── Main Simulation Runner ────────────────────────────────────────────────────

def run_simulation(home, away, home_sp=None, away_sp=None,
                   ump=None, n=N_SIMS, total_line=None):
    """Full simulation pipeline. Returns results dict."""
    fg_proj      = load_json('fangraphs_2026_projections.json')
    team_str     = load_json('team_strength.json')
    starters_db  = load_json('starter_profiles.json').get('profiles', {})
    park_factors = load_json('park_factors.json')
    ump_data     = load_json('umpire_zones.json').get('profiles', {})

    # Team run baselines (Bayesian blend: FG 2026 prior + 2026 YTD; K=30 in v3)
    home_rs, home_ra = get_team_baseline(home, fg_proj, team_str)
    away_rs, away_ra = get_team_baseline(away, fg_proj, team_str)

    # SP factors (FIP ratio vs league average)
    home_sp_factor = get_sp_factor(home_sp, starters_db)
    away_sp_factor = get_sp_factor(away_sp, starters_db)

    park_factor          = get_park_factor(home, park_factors)
    ump_run_adj, hcr_adj = get_umpire_adjustment_safe(ump, ump_data)

    # Expected runs per team
    # Home bats face away SP; away bats face home SP; park applies to both
    mu_home = expected_runs(
        offense_rs  = home_rs,
        opponent_ra = away_ra,
        sp_factor   = away_sp_factor,  # away SP pitching against home bats
        park_factor = park_factor,
        ump_run_adj = ump_run_adj,
        home_field  = HFA_RUNS,
    )
    mu_away = expected_runs(
        offense_rs  = away_rs,
        opponent_ra = home_ra,
        sp_factor   = home_sp_factor,  # home SP pitching against away bats
        park_factor = park_factor,
        ump_run_adj = ump_run_adj,
        home_field  = 0.0,
    )

    home_runs, away_runs = simulate_game(mu_home, mu_away, n=n)
    results = analyze_results(home_runs, away_runs, home, away, total_line)

    # v3 betting recommendation block
    rec = build_bet_recommendation(results['win_probability'], home, away)
    results['v3_bet_recommendation'] = rec

    # Metadata
    results['inputs'] = {
        'model_version':         'v3',
        'league_avg_rpg':        LEAGUE_AVG_RPG,
        'home_sp':               home_sp or 'TBD',
        'away_sp':               away_sp or 'TBD',
        'home_sp_fip_factor':    round(home_sp_factor, 3),
        'away_sp_fip_factor':    round(away_sp_factor, 3),
        'park_factor':           park_factor,
        'umpire':                ump or 'TBD',
        'ump_run_adj_per_team':  round(ump_run_adj, 3),
        'ump_hcr_adj':           round(hcr_adj, 3),
        'mu_home':               round(mu_home, 3),
        'mu_away':               round(mu_away, 3),
        'home_rs_baseline':      round(home_rs, 3),
        'away_rs_baseline':      round(away_rs, 3),
        'total_line':            total_line,
    }

    return results


def get_umpire_adjustment_safe(ump, ump_data):
    """Wrapper to keep run_simulation readable. Calls get_umpire_adjustment."""
    return get_umpire_adjustment(ump, ump_data)


# ── Console Report ────────────────────────────────────────────────────────────

def print_report(results):
    home = results['home_team']
    away = results['away_team']
    inp  = results['inputs']
    wp   = results['win_probability']
    rec  = results['v3_bet_recommendation']

    print(f"\n{'═'*62}")
    print(f"  ⚾ MONTE CARLO v3 SIMULATION — {away} @ {home}")
    print(f"  {results['n_simulations']:,} simulations | LEAGUE_AVG_RPG={LEAGUE_AVG_RPG}")
    print(f"{'═'*62}")

    _print_game_info(inp, home, away)
    _print_expected_runs(inp)
    _print_win_probability(wp, home, away)
    _print_totals(results, inp)
    _print_confidence_calibration(rec)
    _print_betting_summary(results, home, away, rec)


def _print_game_info(inp, home, away):
    print(f"\n  GAME INFO")
    print(f"  {'─'*48}")
    print(f"  Away SP:  {inp['away_sp']} (FIP factor: {inp['away_sp_fip_factor']:.3f})")
    print(f"  Home SP:  {inp['home_sp']} (FIP factor: {inp['home_sp_fip_factor']:.3f})")
    print(f"  Park:     {home} park factor {inp['park_factor']:.2f}")
    print(f"  Umpire:   {inp['umpire']} "
          f"(run adj: {inp['ump_run_adj_per_team']:+.2f}/team, "
          f"HCR adj: {inp['ump_hcr_adj']:+.3f})")


def _print_expected_runs(inp):
    total = inp['mu_home'] + inp['mu_away']
    print(f"\n  MODEL INPUTS (v3 calibrated — LEAGUE_AVG_RPG={LEAGUE_AVG_RPG})")
    print(f"  {'─'*48}")
    print(f"  Home mu:  {inp['mu_home']:.2f} runs")
    print(f"  Away mu:  {inp['mu_away']:.2f} runs")
    print(f"  Expected total: {total:.2f} runs")
    if inp['total_line']:
        diff = total - inp['total_line']
        direction = "over" if diff > 0 else "under"
        print(f"  vs Market O/U {inp['total_line']}: model is {abs(diff):.2f}R {direction}")


def _print_win_probability(wp, home, away):
    print(f"\n  WIN PROBABILITY")
    print(f"  {'─'*48}")

    def implied_american(prob):
        if prob > 0.5:
            return round(-prob / (1 - prob) * 100)
        return round((1 - prob) / prob * 100)

    print(f"  {home} ML:  {wp['home']*100:.1f}%  "
          f"(fair odds: {implied_american(wp['home']):+d})")
    print(f"  {away} ML:  {wp['away']*100:.1f}%  "
          f"(fair odds: {implied_american(wp['away']):+d})")


def _print_totals(results, inp):
    totals = results['totals']
    ou     = totals['over_under']
    print(f"\n  SIMULATED TOTALS")
    print(f"  {'─'*48}")
    exp = results['expected_runs']
    print(f"  {results['home_team']}: {exp['home']:.2f} R  |  "
          f"{results['away_team']}: {exp['away']:.2f} R")
    print(f"  Mean total: {totals['mean']:.2f} ± {totals['std_dev']:.2f}")
    print(f"\n  O/U PROBABILITIES")
    for line, probs in sorted(ou.items(), key=lambda x: float(x[0])):
        bar_o = '█' * int(probs['over']  * 20)
        bar_u = '█' * int(probs['under'] * 20)
        print(f"  {line}:  O {probs['over']*100:.1f}%  {bar_o:<20}  "
              f"U {probs['under']*100:.1f}%  {bar_u}")


def _print_confidence_calibration(rec):
    """v3 confidence calibration with tier labels and venue risk."""
    ml = rec['ml_pick']
    print(f"\n{'═'*62}")
    print(f"  v3 CONFIDENCE CALIBRATION")
    print(f"{'═'*62}")
    print(f"\n  Calibration Reference (651 games, May 1 – Jun 26 2026):")
    print(f"  {'Bucket':<12} {'Accuracy':>10} {'Tier':>12} {'Bet?':>7}")
    print(f"  {'─'*46}")
    for label, info in CONFIDENCE_BUCKETS.items():
        tier_str = info.get('tier', '—').upper() if info.get('tier') else '—'
        bet_flag = 'YES' if info['bet'] else 'NO'
        marker   = ' ←' if label == ml['bucket'] else ''
        print(f"  {label:<12} {info['accuracy']*100:>9.1f}% {tier_str:>12} {bet_flag:>7}{marker}")

    print(f"\n  This pick: {ml['team']} at {ml['confidence']*100:.1f}% confidence "
          f"→ Bucket: {ml['bucket']}")

    if ml['venue_risk']:
        venue_info = VENUE_RISK_PARKS.get(rec['ml_pick']['team'].split()[0], {})
        print(f"  ⚠️  VENUE RISK: {ml['adjusted_confidence']*100:.1f}% adj confidence "
              f"(raw {ml['confidence']*100:.1f}% − {ml['venue_discount']*100:.0f}pp discount)")

    tier_display = ml['tier'].upper() if ml['tier'] else 'NONE'
    actionable_str = f"ACTIONABLE [{tier_display}]" if ml['actionable'] else 'NOT ACTIONABLE'
    print(f"  Status: {actionable_str}")
    print(f"  Note:   {ml['note']}")


def _print_betting_summary(results, home, away, rec):
    ml         = rec['ml_pick']
    totals     = results['totals']
    ou         = totals['over_under']
    inp        = results['inputs']
    total_line = inp.get('total_line')

    print(f"\n{'═'*62}")
    print(f"  v3 BETTING SUMMARY")
    print(f"{'═'*62}")

    # ML recommendation with tier labels
    print(f"\n  ML PICK:")
    if ml['actionable']:
        tier = ml['tier'] or 'unknown'
        conf_display = ml['adjusted_confidence'] if ml['venue_risk'] else ml['confidence']
        if tier == 'primary':
            print(f"  ✅ BET (primary): {ml['team']} "
                  f"(conf {conf_display*100:.1f}% | "
                  f"hist acc {ml['historical_accuracy']*100:.1f}%)")
        else:
            print(f"  👀 WATCH (secondary size): {ml['team']} "
                  f"(conf {conf_display*100:.1f}% | "
                  f"hist acc {ml['historical_accuracy']*100:.1f}%)")
        if ml['venue_risk']:
            vi = VENUE_RISK_PARKS.get(home, {})
            park = vi.get('park', home)
            acc  = vi.get('acc', 0)
            print(f"  ⚠️  VENUE RISK: {park} "
                  f"(ML acc {acc:.0%}) — confidence discounted by "
                  f"{ml['venue_discount']*100:.0f}pp")
    elif '55-60%' in ml['bucket']:
        print(f"  ⛔ TRAP — SKIP: {ml['team']} at {ml['confidence']*100:.1f}% "
              f"is in the 55-60% trap zone (49.8% acc)")
    else:
        print(f"  — NO BET: {ml['team']} at {ml['confidence']*100:.1f}% is below "
              f"{MIN_CONFIDENCE_ML*100:.0f}% gate")
        print(f"     Bucket history: {ml['bucket']} = "
              f"{ml['historical_accuracy']*100:.1f}% accuracy")

    # Run line
    print(f"\n  RUN LINE:")
    print(f"  {rec['run_lines']}")

    # Totals
    print(f"\n  TOTALS:")
    print(f"  OVER:  {rec['overs_raw']}")
    if total_line:
        model_total = totals['mean']
        gap = total_line - model_total
        ou_at_line = _find_nearest_ou(ou, total_line)
        if gap >= 0.5:
            print(f"  UNDER: Model projects {model_total:.2f} vs market {total_line} "
                  f"→ gap {gap:.2f}R favors UNDER")
            if ou_at_line:
                print(f"         Model UNDER prob at {total_line}: "
                      f"{ou_at_line['under']*100:.1f}%")
        else:
            print(f"  UNDER: Model {model_total:.2f} vs market {total_line} "
                  f"— gap {gap:.2f}R too small to act")
    else:
        print(f"  UNDER: {rec['unders']} (no market line provided)")

    print(f"\n{'═'*62}\n")


def _find_nearest_ou(ou_probs, target_line):
    """Find the closest O/U line in the table to the target."""
    best_key  = None
    best_dist = float('inf')
    for key in ou_probs:
        dist = abs(float(key) - target_line)
        if dist < best_dist:
            best_dist = dist
            best_key  = key
    return ou_probs.get(best_key) if best_dist <= 0.5 else None


# ── Entry Point ───────────────────────────────────────────────────────────────

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Monte Carlo MLB Game Simulation v3')
    parser.add_argument('--home',       required=True, help='Home team abbr (e.g., MIA)')
    parser.add_argument('--away',       required=True, help='Away team abbr (e.g., STL)')
    parser.add_argument('--home_sp',    default=None,  help='Home starter full name')
    parser.add_argument('--away_sp',    default=None,  help='Away starter full name')
    parser.add_argument('--ump',        default=None,  help='HP Umpire full name')
    parser.add_argument('--n',          type=int,      default=N_SIMS,
                        help='Number of simulations')
    parser.add_argument('--total_line', type=float,    default=None,
                        help='Posted O/U line (enables UNDER analysis)')
    parser.add_argument('--json',       action='store_true',
                        help='Dump raw JSON results to stdout instead of report')
    args = parser.parse_args()

    results = run_simulation(
        home       = args.home,
        away       = args.away,
        home_sp    = args.home_sp,
        away_sp    = args.away_sp,
        ump        = args.ump,
        n          = args.n,
        total_line = args.total_line,
    )

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print_report(results)
