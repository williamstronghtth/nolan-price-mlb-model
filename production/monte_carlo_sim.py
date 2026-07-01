#!/usr/bin/env python3
"""
Monte Carlo Game Simulation — Nolan Price
==========================================
Simulates a single MLB game N times to produce:
  - Win probability for each team
  - Run line cover probabilities (+/-1.5)
  - Expected total runs + over/under probabilities
  - Score distribution / key thresholds

Usage:
    python monte_carlo_sim.py --home MIA --away STL [--n 50000]
    python monte_carlo_sim.py --home MIA --away STL --home_sp "Janson Junk" --away_sp "Kyle Leahy"
"""

import json, argparse, os
import numpy as np
from scipy.stats import nbinom

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
N_SIMS = 50_000
LEAGUE_AVG_FIP = 4.20
LEAGUE_AVG_RPG = 4.50   # MLB average runs/game 2024-2025
BASELINE_HCR   = 0.359  # umpire home cover rate baseline
HFA_RUNS       = 0.18   # home field advantage in runs/game (~8% win prob = ~0.18 R)
OVERDISPERSION = 1.6    # negative binomial variance = mean * OVERDISPERSION

# ── Data loaders ──────────────────────────────────────────────────────────────

def load_json(filename):
    path = os.path.join(SCRIPT_DIR, filename)
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        return json.load(f)

def get_team_baseline(team, fg_proj, team_strength):
    """
    Bayesian blend of FanGraphs 2026 pre-season + 2025 actual.
    Returns (rs_per_game, ra_per_game).
    """
    fg = fg_proj.get('projections', {}).get(team, {})
    ts = team_strength.get('profiles_2025', {}).get(team, {})

    # FanGraphs 2026 prior
    fg_rs = fg.get('rs_g', LEAGUE_AVG_RPG)
    fg_ra = fg.get('ra_g', LEAGUE_AVG_RPG)

    # 2025 actual (if available)
    ts_rs = ts.get('rs_per_game', fg_rs)
    ts_ra = ts.get('ra_per_game', fg_ra)

    # Bayesian blend — ~17 games into 2026 season (April 22), K=45
    n_games = 17
    K = 45
    w_current = n_games / (n_games + K)   # 0.274
    w_prior   = 1 - w_current              # 0.726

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
        return 1.0  # neutral
    profile = starters_db.get(sp_name, {})
    fip = profile.get('fip', None)
    if fip is None:
        return 1.0  # no data, neutral
    ratio = fip / LEAGUE_AVG_FIP
    return ratio

def get_umpire_adjustment(ump_name, ump_profiles):
    """
    Returns (run_adj_per_team, hcr_adj).
    run_adj: umpire's total runs deviation split evenly per team.
    hcr_adj: deviation of home_cover_rate from baseline.
    """
    if not ump_name or ump_name == 'TBD':
        return 0.0, 0.0
    p = ump_profiles.get(ump_name, {})
    if not p:
        return 0.0, 0.0
    runs_vs_avg = p.get('runs_vs_avg', 0.0)   # total game runs deviation
    hcr = p.get('home_cover_rate', BASELINE_HCR)
    run_adj_per_team = runs_vs_avg / 2.0       # split between both teams
    hcr_adj = hcr - BASELINE_HCR
    return run_adj_per_team, hcr_adj

def get_park_factor(home_team, park_factors):
    team_lookup = park_factors.get('team_lookup', {})
    pf = team_lookup.get(home_team, {}).get('runs', 1.0)
    return pf

# ── Core simulation ───────────────────────────────────────────────────────────

def expected_runs(
    offense_rs,      # team's projected runs/game (offense)
    opponent_ra,     # opponent's projected runs allowed/game
    sp_factor,       # starter FIP / league_avg_FIP (< 1 = better)
    park_factor,     # park runs factor (e.g., 0.95 for pitcher park)
    ump_run_adj,     # per-team run adjustment from umpire (negative = fewer runs)
    home_field=0.0,  # +HFA_RUNS for home team, 0 for away
):
    """
    Compute expected runs for one team in one game.

    Methodology:
      1. Blend offense rs/g with opponent ra/g (geometric mean approach)
      2. SP factor: starter covers ~60% of innings → partial adjustment
      3. Apply park factor
      4. Apply umpire run adjustment
      5. Apply home field boost
    """
    # Offense-defense blend (average of what this team scores and what opponent allows)
    base = (offense_rs + opponent_ra) / 2.0

    # SP adjustment — starter pitches ~60% of innings
    # If sp_factor < 1 (good pitcher), reduces expected runs
    sp_coverage = 0.60
    sp_adj = 1.0 + sp_coverage * (sp_factor - 1.0)  # e.g., FIP ratio 0.76 → adj = 0.856
    base_after_sp = base * sp_adj

    # Park factor
    base_after_park = base_after_sp * park_factor

    # Umpire (additive adjustment, already in run units)
    base_after_ump = base_after_park + ump_run_adj

    # Home field advantage
    final = base_after_ump + home_field

    # Floor: runs can't go below 1.5 (very low floor for a 9-inning game)
    return max(1.5, final)

def simulate_game(mu_home, mu_away, n=N_SIMS, seed=42):
    """
    Simulate n games using Negative Binomial distribution.
    NB(r, p) where mean=mu, variance=mu*OVERDISPERSION.
    """
    rng = np.random.default_rng(seed)

    def nb_params(mu):
        # NB parameterization: variance = mu + mu^2/r → r = mu^2/(var-mu)
        var = mu * OVERDISPERSION
        r = mu**2 / max(var - mu, 0.01)
        p = r / (r + mu)
        return r, p

    r_home, p_home = nb_params(mu_home)
    r_away, p_away = nb_params(mu_away)

    home_runs = rng.negative_binomial(r_home, p_home, size=n)
    away_runs = rng.negative_binomial(r_away, p_away, size=n)

    return home_runs, away_runs

def analyze_results(home_runs, away_runs, home_team, away_team, total_line=None):
    """Compute all betting metrics from simulated outcomes."""
    n = len(home_runs)
    total_runs = home_runs + away_runs
    margin = home_runs - away_runs  # positive = home win

    # Win probability
    home_wins = np.sum(margin > 0)
    away_wins = np.sum(margin < 0)
    ties = np.sum(margin == 0)
    # Ties go to extra innings — allocate proportionally
    home_wp = (home_wins + ties * 0.5) / n
    away_wp = 1 - home_wp

    # Run line (±1.5)
    home_covers_rl = np.sum(margin >= 2) / n   # home -1.5 covers: win by 2+
    away_covers_rl = np.sum(margin <= 1) / n   # away +1.5 covers: lose by ≤1 or win

    # Total distribution
    mean_total = np.mean(total_runs)
    median_total = np.median(total_runs)
    std_total = np.std(total_runs)

    # Over/Under at various lines
    lines = [6.5, 7.0, 7.5, 8.0, 8.5]
    ou_probs = {}
    for line in lines:
        over_pct = np.sum(total_runs > line) / n
        ou_probs[line] = {'over': over_pct, 'under': 1 - over_pct}

    # Score distribution (most common outcomes)
    from collections import Counter
    score_counts = Counter(zip(home_runs.tolist(), away_runs.tolist()))
    top_scores = score_counts.most_common(10)

    # Margin distribution
    margin_dist = {}
    for m in range(-10, 11):
        margin_dist[m] = int(np.sum(margin == m))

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
            'over_under': {str(k): {'over': round(v['over'], 4), 'under': round(v['under'], 4)}
                          for k, v in ou_probs.items()},
        },
        'top_scores': [(f'{h}-{a}', cnt, round(cnt/n*100, 2))
                       for (h, a), cnt in top_scores],
        'margin_distribution': {str(k): v for k, v in margin_dist.items()},
        'expected_runs': {
            'home': round(np.mean(home_runs), 2),
            'away': round(np.mean(away_runs), 2),
        }
    }

# ── Main ──────────────────────────────────────────────────────────────────────

def run_simulation(home, away, home_sp=None, away_sp=None,
                   ump=None, n=N_SIMS, total_line=None):
    # Load data
    fg_proj     = load_json('fangraphs_2026_projections.json')
    team_str    = load_json('team_strength.json')
    starters_db = load_json('starter_profiles.json').get('profiles', {})
    park_factors= load_json('park_factors.json')
    ump_data    = load_json('umpire_zones.json').get('profiles', {})

    # Team baselines
    home_rs, home_ra = get_team_baseline(home, fg_proj, team_str)
    away_rs, away_ra = get_team_baseline(away, fg_proj, team_str)

    # SP factors (how well each pitcher does vs league avg)
    home_sp_factor = get_sp_factor(home_sp, starters_db)  # vs away bats
    away_sp_factor = get_sp_factor(away_sp, starters_db)  # vs home bats

    # Park factor
    park_factor = get_park_factor(home, park_factors)

    # Umpire
    ump_run_adj, hcr_adj = get_umpire_adjustment(ump, ump_data)

    # Expected runs per team
    # Home team runs: home offense vs away SP, at home park, with ump and HFA
    mu_home = expected_runs(
        offense_rs  = home_rs,
        opponent_ra = away_ra,
        sp_factor   = away_sp_factor,   # away SP pitching against home bats
        park_factor = park_factor,
        ump_run_adj = ump_run_adj,
        home_field  = HFA_RUNS,
    )

    # Away team runs: away offense vs home SP, at home park (still applies), with ump
    mu_away = expected_runs(
        offense_rs  = away_rs,
        opponent_ra = home_ra,
        sp_factor   = home_sp_factor,   # home SP pitching against away bats
        park_factor = park_factor,
        ump_run_adj = ump_run_adj,
        home_field  = 0.0,
    )

    # Run simulation
    home_runs, away_runs = simulate_game(mu_home, mu_away, n=n)
    results = analyze_results(home_runs, away_runs, home, away, total_line)

    # Attach metadata
    results['inputs'] = {
        'home_sp': home_sp or 'TBD',
        'away_sp': away_sp or 'TBD',
        'home_sp_fip_factor': round(home_sp_factor, 3),
        'away_sp_fip_factor': round(away_sp_factor, 3),
        'park_factor': park_factor,
        'umpire': ump or 'TBD',
        'ump_run_adj_per_team': round(ump_run_adj, 3),
        'ump_hcr_adj': round(hcr_adj, 3),
        'mu_home': round(mu_home, 3),
        'mu_away': round(mu_away, 3),
        'home_rs_baseline': round(home_rs, 3),
        'away_rs_baseline': round(away_rs, 3),
    }

    return results

def print_report(results):
    home = results['home_team']
    away = results['away_team']
    inp  = results['inputs']

    print(f"\n{'═'*60}")
    print(f"  ⚾ MONTE CARLO SIMULATION — {away} @ {home}")
    print(f"  {results['n_simulations']:,} simulations")
    print(f"{'═'*60}")

    print(f"\n  GAME INFO")
    print(f"  {'─'*45}")
    print(f"  Away SP:    {inp['away_sp']} (FIP factor: {inp['away_sp_fip_factor']:.3f})")
    print(f"  Home SP:    {inp['home_sp']} (FIP factor: {inp['home_sp_fip_factor']:.3f})")
    print(f"  Park:       {home} park factor {inp['park_factor']:.2f}")
    print(f"  Umpire:     {inp['umpire']} (run adj: {inp['ump_run_adj_per_team']:+.2f}/team, HCR adj: {inp['ump_hcr_adj']:+.3f})")

    print(f"\n  EXPECTED RUNS (model inputs)")
    print(f"  {'─'*45}")
    print(f"  {home} (home):  {inp['mu_home']:.2f} runs/game")
    print(f"  {away} (away):  {inp['mu_away']:.2f} runs/game")
    print(f"  Expected total: {inp['mu_home'] + inp['mu_away']:.2f}")

    print(f"\n  SIMULATED AVERAGES")
    print(f"  {'─'*45}")
    exp = results['expected_runs']
    print(f"  {home}: {exp['home']:.2f} runs  |  {away}: {exp['away']:.2f} runs")
    print(f"  Expected total: {results['totals']['mean']:.2f} ± {results['totals']['std_dev']:.2f}")

    print(f"\n  WIN PROBABILITY")
    print(f"  {'─'*45}")
    wp = results['win_probability']
    print(f"  {home} ML:  {wp['home']*100:.1f}%  (implied odds: {round(-wp['home']/(1-wp['home'])*100) if wp['home'] > 0.5 else round((1-wp['home'])/wp['home']*100):+d})")
    print(f"  {away} ML:  {wp['away']*100:.1f}%  (implied odds: {round(-wp['away']/(1-wp['away'])*100) if wp['away'] > 0.5 else round((1-wp['away'])/wp['away']*100):+d})")

    print(f"\n  RUN LINE (±1.5)")
    print(f"  {'─'*45}")
    rl = results['run_line']
    for side, prob in rl.items():
        implied_american = round(-prob/(1-prob)*100) if prob > 0.5 else round((1-prob)/prob*100)
        print(f"  {side:<15} {prob*100:.1f}%   (fair odds: {implied_american:+d})")

    print(f"\n  OVER/UNDER PROBABILITIES")
    print(f"  {'─'*45}")
    ou = results['totals']['over_under']
    for line, probs in sorted(ou.items(), key=lambda x: float(x[0])):
        bar_over  = '█' * int(probs['over'] * 20)
        bar_under = '█' * int(probs['under'] * 20)
        print(f"  {line}:  O {probs['over']*100:.1f}%  {bar_over:<20}  U {probs['under']*100:.1f}%")

    print(f"\n  TOP 10 MOST LIKELY SCORES  ({home} - {away})")
    print(f"  {'─'*45}")
    for score, cnt, pct in results['top_scores']:
        bar = '█' * min(int(pct * 2), 20)
        print(f"  {score:<8} {pct:.2f}%  {bar}")

    print(f"\n  MARGIN DISTRIBUTION  (positive = {home} wins)")
    print(f"  {'─'*45}")
    total = results['n_simulations']
    margin_dist = results['margin_distribution']
    for m in range(-8, 9):
        cnt = margin_dist.get(str(m), 0)
        pct = cnt / total * 100
        bar = '█' * int(pct)
        label = f"{m:+d}" if m != 0 else " 0"
        print(f"  {label:>3}:  {pct:5.1f}%  {bar}")

    print(f"\n{'═'*60}")
    print(f"  BETTING SUMMARY")
    print(f"{'═'*60}")
    rl_home = rl.get(f'{home} -1.5', 0)
    rl_away = rl.get(f'{away} +1.5', 0)
    best_total_line = 7.5  # typical for these teams
    ou_75 = ou.get('7.5', {})
    print(f"  ML edge (home {home}): model {wp['home']*100:.1f}%")
    print(f"  RL edge ({home} -1.5): model {rl_home*100:.1f}%")
    print(f"  RL edge ({away} +1.5): model {rl_away*100:.1f}%")
    print(f"  O/U 7.5: Over {ou_75.get('over',0)*100:.1f}% | Under {ou_75.get('under',0)*100:.1f}%")
    print(f"  Note: Umpire Metz is TIGHT (HCR {BASELINE_HCR+results['inputs']['ump_hcr_adj']:.3f} vs {BASELINE_HCR:.3f} baseline)")
    print(f"        Metz suppresses home team covering — consider UNDER and {away} +1.5")
    print(f"{'═'*60}\n")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Monte Carlo MLB Game Simulation')
    parser.add_argument('--home', required=True, help='Home team abbr (e.g., MIA)')
    parser.add_argument('--away', required=True, help='Away team abbr (e.g., STL)')
    parser.add_argument('--home_sp', default=None, help='Home starter full name')
    parser.add_argument('--away_sp', default=None, help='Away starter full name')
    parser.add_argument('--ump', default=None, help='HP Umpire full name')
    parser.add_argument('--n', type=int, default=N_SIMS, help='Number of simulations')
    parser.add_argument('--total_line', type=float, default=None, help='Posted O/U line')
    args = parser.parse_args()

    results = run_simulation(
        home=args.home,
        away=args.away,
        home_sp=args.home_sp,
        away_sp=args.away_sp,
        ump=args.ump,
        n=args.n,
        total_line=args.total_line,
    )
    print_report(results)
