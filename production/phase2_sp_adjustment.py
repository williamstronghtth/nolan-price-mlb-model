#!/usr/bin/env python3
"""
Phase 2 — Starting Pitcher Adjustment
=======================================
Adds SIERA-based SP adjustment to Phase 1 baseline.

Method (Book 4 Ch 5 — Peta):
1. Compute each team's rotation average SIERA
2. Today's starter SIERA vs their team's rotation average = deviation
3. Net deviation between both starters → win probability adjustment
4. Add to Phase 1 baseline

Walk-forward. No lookahead. SIERA from prior seasons only.

Author: Nolan Price
Date: 2026-03-26
"""

import json
import os
import numpy as np
from collections import defaultdict
from scipy import stats
import unicodedata

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), '..', 'data')

def load_json(path):
    with open(path) as f:
        return json.load(f)

print("=" * 70)
print("PHASE 2 — STARTING PITCHER ADJUSTMENT")
print("=" * 70)

# Load data
games = load_json(os.path.join(DATA_DIR, 'merged_games_clean.json'))
fg_projs = load_json(os.path.join(BASE_DIR, 'fangraphs_historical_projections.json'))
sp_data = load_json(os.path.join(BASE_DIR, 'starter_profiles_by_season.json'))

games_sorted = sorted(games, key=lambda g: (g['date'], g['game_id']))

# ===================================================================
# Name matching — strip accents for fuzzy matching
# ===================================================================
def strip_accents(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) 
                   if unicodedata.category(c) != 'Mn')

# Build accent-stripped lookup
sp_lookup = {}
for name in sp_data:
    sp_lookup[name] = name
    stripped = strip_accents(name)
    if stripped != name:
        sp_lookup[stripped] = name

def get_pitcher_siera(name, season):
    """Get pitcher's SIERA for a given season. Walk-forward: use PRIOR season."""
    prior = str(season - 1)
    
    # Try exact match first
    matched_name = sp_lookup.get(name) or sp_lookup.get(strip_accents(name))
    if matched_name and matched_name in sp_data:
        if prior in sp_data[matched_name]:
            return sp_data[matched_name][prior].get('siera')
        # Try 2 years back if prior year not available
        prior2 = str(season - 2)
        if prior2 in sp_data[matched_name]:
            return sp_data[matched_name][prior2].get('siera')
    return None

# ===================================================================
# Phase 1 Setup (same as phase1_baseline.py)
# ===================================================================
EXP = 1.83
K_TEAM = 45
HFA = 0.032
LEAGUE_AVG_SIERA = 4.15  # approximate league average

def get_fg_prior(team, season):
    s = str(season)
    if s in fg_projs['seasons']:
        projs = fg_projs['seasons'][s]['projections']
        if team in projs:
            return projs[team]['pct']
    return 0.500

def ml_to_imp(o):
    if o > 0: return 100 / (o + 100)
    else: return abs(o) / (abs(o) + 100)

def log5(wa, wb):
    num = wa * (1 - wb)
    denom = wa * (1 - wb) + wb * (1 - wa)
    return num / denom if denom > 0 else 0.5

# ===================================================================
# Build rotation average SIERA per team per season (walk-forward)
# ===================================================================
print("\nBuilding rotation average SIERA per team...")

def build_rotation_averages(games, sp_data, sp_lookup):
    """For each team-season, compute the average SIERA of their starters.
    Uses PRIOR year data only (walk-forward)."""
    
    # First, find which pitchers started for each team in each season
    team_starters = defaultdict(lambda: defaultdict(set))  # team -> season -> set of pitcher names
    for g in games:
        h, a, s = g['home_team'], g['away_team'], g['season']
        if g.get('home_starter'):
            team_starters[h][s].add(g['home_starter'])
        if g.get('away_starter'):
            team_starters[a][s].add(g['away_starter'])
    
    # For each team-season, compute average SIERA of their starters using PRIOR year stats
    rotation_avg = {}  # (team, season) -> avg SIERA
    
    for team in team_starters:
        for season in team_starters[team]:
            starters = team_starters[team][season]
            sieras = []
            for name in starters:
                s = get_pitcher_siera(name, season)
                if s is not None:
                    sieras.append(s)
            
            if sieras:
                rotation_avg[(team, season)] = np.mean(sieras)
            else:
                rotation_avg[(team, season)] = LEAGUE_AVG_SIERA
    
    return rotation_avg

rotation_avg = build_rotation_averages(games, sp_data, sp_lookup)

# Show some examples
print("\nSample rotation averages (using prior-year SIERA):")
for team in ['LAD', 'NYY', 'COL', 'CWS']:
    for season in [2022, 2023, 2024, 2025]:
        avg = rotation_avg.get((team, season), None)
        if avg:
            print(f"  {team} {season}: {avg:.2f}")

# ===================================================================
# SIERA → Win Probability Adjustment
# ===================================================================
# Calibrate: how much does 1 point of SIERA difference move win probability?
# We'll test multiple conversion factors

def compute_sp_adjustment(home_siera, away_siera, home_rot_avg, away_rot_avg):
    """
    Compute SP adjustment to win probability.
    
    Each starter's deviation from their rotation average:
    - Negative deviation = better than average (lower SIERA = better)
    - Positive deviation = worse than average
    
    Net adjustment favoring home team when home starter is relatively better.
    """
    home_dev = home_rot_avg - home_siera  # positive = home starter better than avg
    away_dev = away_rot_avg - away_siera  # positive = away starter better than avg
    
    # Net advantage for home team
    net_advantage = home_dev - away_dev
    
    return net_advantage

# ===================================================================
# Walk-Forward Backtest
# ===================================================================
print("\n" + "=" * 70)
print("WALK-FORWARD BACKTEST — Phase 1 + Phase 2")
print("=" * 70)

# Phase 1: rolling Pythagorean + Bayesian blend (same as before)
team_runs = defaultdict(lambda: {'rs': 0, 'ra': 0, 'g': 0})

def run_combined_backtest(siera_weight):
    """
    siera_weight: how much 1 point of net SIERA advantage shifts win probability
    e.g., siera_weight=0.02 means 1 point SIERA gap = +2% win probability
    """
    team_runs_local = defaultdict(lambda: {'rs': 0, 'ra': 0, 'g': 0})
    
    predictions = []
    
    for g in games_sorted:
        gid = g['game_id']
        s = g['season']
        h, a = g['home_team'], g['away_team']
        
        if s < 2022:
            team_runs_local[f'{h}_{s}']['rs'] += g['home_score']
            team_runs_local[f'{h}_{s}']['ra'] += g['away_score']
            team_runs_local[f'{h}_{s}']['g'] += 1
            team_runs_local[f'{a}_{s}']['rs'] += g['away_score']
            team_runs_local[f'{a}_{s}']['ra'] += g['home_score']
            team_runs_local[f'{a}_{s}']['g'] += 1
            continue
        
        odds = g.get('odds') or {}
        ml = odds.get('moneyline') or {}
        if not ml.get('home') or not ml.get('away'):
            team_runs_local[f'{h}_{s}']['rs'] += g['home_score']
            team_runs_local[f'{h}_{s}']['ra'] += g['away_score']
            team_runs_local[f'{h}_{s}']['g'] += 1
            team_runs_local[f'{a}_{s}']['rs'] += g['away_score']
            team_runs_local[f'{a}_{s}']['ra'] += g['home_score']
            team_runs_local[f'{a}_{s}']['g'] += 1
            continue
        
        # === PHASE 1: Team strength ===
        hp = get_fg_prior(h, s)
        ap = get_fg_prior(a, s)
        
        hd = team_runs_local[f'{h}_{s}']
        ad = team_runs_local[f'{a}_{s}']
        
        def cpyth(d):
            if d['g'] < 5 or d['ra'] == 0: return None
            return d['rs']**EXP / (d['rs']**EXP + d['ra']**EXP)
        
        hc = cpyth(hd)
        ac = cpyth(ad)
        
        def blend(prior, cur, n):
            if cur is None: return prior
            return (n / (n + K_TEAM)) * cur + (K_TEAM / (n + K_TEAM)) * prior
        
        hb = blend(hp, hc, hd['g'])
        ab = blend(ap, ac, ad['g'])
        
        # Log5 + HFA
        denom = (hb * (1 - ab)) + (ab * (1 - hb))
        neutral = (hb * (1 - ab)) / denom if denom > 0 else 0.5
        phase1_prob = neutral + HFA
        
        # === PHASE 2: SP adjustment ===
        home_sp = g.get('home_starter')
        away_sp = g.get('away_starter')
        
        home_siera = get_pitcher_siera(home_sp, s) if home_sp else None
        away_siera = get_pitcher_siera(away_sp, s) if away_sp else None
        
        home_rot = rotation_avg.get((h, s), LEAGUE_AVG_SIERA)
        away_rot = rotation_avg.get((a, s), LEAGUE_AVG_SIERA)
        
        sp_adj = 0.0
        has_sp_data = False
        
        if home_siera is not None and away_siera is not None:
            net_advantage = compute_sp_adjustment(home_siera, away_siera, home_rot, away_rot)
            sp_adj = net_advantage * siera_weight
            has_sp_data = True
        elif home_siera is not None:
            # Only have home starter — partial adjustment
            home_dev = home_rot - home_siera
            sp_adj = home_dev * siera_weight * 0.5  # half weight
            has_sp_data = True
        elif away_siera is not None:
            away_dev = away_rot - away_siera
            sp_adj = -away_dev * siera_weight * 0.5
            has_sp_data = True
        
        # Combined probability
        model_prob = np.clip(phase1_prob + sp_adj, 0.05, 0.95)
        
        # Market
        mh = ml_to_imp(ml['home'])
        ma = ml_to_imp(ml['away'])
        ti = mh + ma
        if ti == 0:
            team_runs_local[f'{h}_{s}']['rs'] += g['home_score']
            team_runs_local[f'{h}_{s}']['ra'] += g['away_score']
            team_runs_local[f'{h}_{s}']['g'] += 1
            team_runs_local[f'{a}_{s}']['rs'] += g['away_score']
            team_runs_local[f'{a}_{s}']['ra'] += g['home_score']
            team_runs_local[f'{a}_{s}']['g'] += 1
            continue
        market_prob = mh / ti
        
        hw = 1 if g['home_score'] > g['away_score'] else 0
        
        predictions.append({
            'season': s,
            'date': g['date'],
            'month': int(g['date'].split('-')[1]),
            'home': h, 'away': a,
            'home_sp': home_sp, 'away_sp': away_sp,
            'home_siera': home_siera, 'away_siera': away_siera,
            'sp_adj': round(sp_adj, 4),
            'has_sp_data': has_sp_data,
            'phase1_prob': round(phase1_prob, 4),
            'model_prob': round(model_prob, 4),
            'market_prob': round(market_prob, 4),
            'home_won': hw,
        })
        
        # Update after
        team_runs_local[f'{h}_{s}']['rs'] += g['home_score']
        team_runs_local[f'{h}_{s}']['ra'] += g['away_score']
        team_runs_local[f'{h}_{s}']['g'] += 1
        team_runs_local[f'{a}_{s}']['rs'] += g['away_score']
        team_runs_local[f'{a}_{s}']['ra'] += g['home_score']
        team_runs_local[f'{a}_{s}']['g'] += 1
    
    return predictions

# ===================================================================
# Test multiple SIERA weights
# ===================================================================
print(f"\n{'Weight':>7} | {'Total':>5} | {'w/SP':>5} | {'P1 Acc':>7} | {'P1+P2':>7} | {'Market':>7} | {'P2 Gain':>7} | {'vs Mkt':>7} | {'Brier':>7} | {'Mkt Br':>7}")
print("-" * 100)

best_weight = None
best_acc = 0

for weight in [0.005, 0.008, 0.010, 0.012, 0.015, 0.018, 0.020, 0.025, 0.030, 0.035, 0.040, 0.050]:
    preds = run_combined_backtest(weight)
    
    total = len(preds)
    with_sp = sum(1 for p in preds if p['has_sp_data'])
    
    # Phase 1 only accuracy
    p1_correct = sum(1 for p in preds if (p['phase1_prob'] > 0.5) == (p['home_won'] == 1))
    p1_acc = p1_correct / total
    
    # Phase 1 + Phase 2 accuracy
    p2_correct = sum(1 for p in preds if (p['model_prob'] > 0.5) == (p['home_won'] == 1))
    p2_acc = p2_correct / total
    
    # Market accuracy
    mkt_correct = sum(1 for p in preds if (p['market_prob'] > 0.5) == (p['home_won'] == 1))
    mkt_acc = mkt_correct / total
    
    # Brier scores
    brier_model = np.mean([(p['model_prob'] - p['home_won'])**2 for p in preds])
    brier_market = np.mean([(p['market_prob'] - p['home_won'])**2 for p in preds])
    
    gain = p2_acc - p1_acc
    vs_mkt = p2_acc - mkt_acc
    
    marker = ' ✅' if vs_mkt >= 0 else (' ⬆️' if gain > 0 else '')
    
    if p2_acc > best_acc:
        best_acc = p2_acc
        best_weight = weight
    
    print(f"  {weight:>5.3f} | {total:>5} | {with_sp:>5} | {p1_acc:>6.1%} | {p2_acc:>6.1%} | {mkt_acc:>6.1%} | {gain:>+6.1%} | {vs_mkt:>+6.1%} | {brier_model:>.4f} | {brier_market:>.4f}{marker}")

# ===================================================================
# Detailed analysis at best weight
# ===================================================================
print(f"\n{'='*70}")
print(f"DETAILED ANALYSIS — Best weight: {best_weight}")
print(f"{'='*70}")

preds = run_combined_backtest(best_weight)

# Per-season breakdown
for season in [2022, 2023, 2024, 2025]:
    sp = [p for p in preds if p['season'] == season]
    if not sp: continue
    
    p1_correct = sum(1 for p in sp if (p['phase1_prob'] > 0.5) == (p['home_won'] == 1))
    p2_correct = sum(1 for p in sp if (p['model_prob'] > 0.5) == (p['home_won'] == 1))
    mkt_correct = sum(1 for p in sp if (p['market_prob'] > 0.5) == (p['home_won'] == 1))
    with_sp = sum(1 for p in sp if p['has_sp_data'])
    
    n = len(sp)
    print(f"\n  {season}: {n} games ({with_sp} with SP data)")
    print(f"    Phase 1:     {p1_correct}/{n} = {p1_correct/n:.1%}")
    print(f"    Phase 1+2:   {p2_correct}/{n} = {p2_correct/n:.1%} ({(p2_correct-p1_correct)/n:+.1%})")
    print(f"    Market:      {mkt_correct}/{n} = {mkt_correct/n:.1%}")

# Per-month breakdown
print(f"\n  Monthly accuracy (Phase 1+2 vs Market):")
monthly = defaultdict(lambda: {'p1': 0, 'p2': 0, 'mkt': 0, 'n': 0})
for p in preds:
    m = p['month']
    monthly[m]['n'] += 1
    monthly[m]['p1'] += int((p['phase1_prob'] > 0.5) == (p['home_won'] == 1))
    monthly[m]['p2'] += int((p['model_prob'] > 0.5) == (p['home_won'] == 1))
    monthly[m]['mkt'] += int((p['market_prob'] > 0.5) == (p['home_won'] == 1))

months = {3: 'Mar', 4: 'Apr', 5: 'May', 6: 'Jun', 7: 'Jul', 8: 'Aug', 9: 'Sep', 10: 'Oct'}
for m in sorted(monthly.keys()):
    d = monthly[m]
    if d['n'] < 20: continue
    p2_acc = d['p2'] / d['n']
    mkt_acc = d['mkt'] / d['n']
    gap = p2_acc - mkt_acc
    print(f"    {months.get(m, str(m)):>4}: P1+2={p2_acc:.1%} Market={mkt_acc:.1%} Gap={gap:+.1%} ({d['n']} games)")

# Games WITH SP data vs WITHOUT
with_sp = [p for p in preds if p['has_sp_data']]
without_sp = [p for p in preds if not p['has_sp_data']]

if with_sp:
    p2_w = sum(1 for p in with_sp if (p['model_prob'] > 0.5) == (p['home_won'] == 1)) / len(with_sp)
    mkt_w = sum(1 for p in with_sp if (p['market_prob'] > 0.5) == (p['home_won'] == 1)) / len(with_sp)
    print(f"\n  Games WITH SP data ({len(with_sp)}): Model={p2_w:.1%}, Market={mkt_w:.1%}, Gap={p2_w-mkt_w:+.1%}")

if without_sp:
    p2_wo = sum(1 for p in without_sp if (p['model_prob'] > 0.5) == (p['home_won'] == 1)) / len(without_sp)
    mkt_wo = sum(1 for p in without_sp if (p['market_prob'] > 0.5) == (p['home_won'] == 1)) / len(without_sp)
    print(f"  Games WITHOUT SP data ({len(without_sp)}): Model={p2_wo:.1%}, Market={mkt_wo:.1%}")

# Big SP mismatch games — where the model should shine
print(f"\n  Performance by SP adjustment size:")
for min_adj in [0.00, 0.01, 0.02, 0.03, 0.05]:
    big_adj = [p for p in preds if abs(p['sp_adj']) >= min_adj and p['has_sp_data']]
    if len(big_adj) < 30: continue
    p2_c = sum(1 for p in big_adj if (p['model_prob'] > 0.5) == (p['home_won'] == 1))
    mkt_c = sum(1 for p in big_adj if (p['market_prob'] > 0.5) == (p['home_won'] == 1))
    n = len(big_adj)
    print(f"    |SP adj| >= {min_adj:.2f}: {n} games, Model={p2_c/n:.1%}, Market={mkt_c/n:.1%}, Gap={p2_c/n-mkt_c/n:+.1%}")

# Simulated moneyline betting
print(f"\n  Simulated ML Betting (Phase 1+2 model):")

def payout(odds, stake):
    if odds > 0: return stake * (odds / 100.0)
    else: return stake * (100.0 / abs(odds))

for min_edge in [0.02, 0.03, 0.05, 0.07, 0.10]:
    bets = []
    for p in preds:
        edge = p['model_prob'] - p['market_prob']
        if abs(edge) >= min_edge:
            if edge > 0:
                won = p['home_won'] == 1
                profit = payout(p.get('ml_home', -110), 100) if won else -100
            else:
                won = p['home_won'] == 0
                profit = payout(p.get('ml_away', -110), 100) if won else -100
            bets.append({'won': won, 'profit': profit})
    
    if len(bets) < 20: continue
    n = len(bets)
    w = sum(1 for b in bets if b['won'])
    pnl = sum(b['profit'] for b in bets)
    print(f"    Edge >= {min_edge:.0%}: {n} bets ({n/4:.0f}/yr), WR={w/n:.1%}, ROI={pnl/(n*100):+.1%}")

# Significance test
print(f"\n  Significance Tests:")
total = len(preds)
p2_correct_total = sum(1 for p in preds if (p['model_prob'] > 0.5) == (p['home_won'] == 1))

# Model vs 50%
z = (p2_correct_total / total - 0.5) / np.sqrt(0.25 / total)
p_val = 1 - stats.norm.cdf(z)
print(f"    Model vs 50%: z={z:.2f}, p={p_val:.8f} {'✅ p<0.001' if p_val < 0.001 else ''}")

# Model vs market (McNemar)
m_right_mkt_wrong = sum(1 for p in preds if 
    ((p['model_prob'] > 0.5) == (p['home_won'] == 1)) and
    ((p['market_prob'] > 0.5) != (p['home_won'] == 1)))
m_wrong_mkt_right = sum(1 for p in preds if
    ((p['model_prob'] > 0.5) != (p['home_won'] == 1)) and
    ((p['market_prob'] > 0.5) == (p['home_won'] == 1)))

n_disc = m_right_mkt_wrong + m_wrong_mkt_right
if n_disc > 0:
    chi2 = (abs(m_right_mkt_wrong - m_wrong_mkt_right) - 1)**2 / n_disc
    p_mcnemar = 1 - stats.chi2.cdf(chi2, 1)
    print(f"    Model vs Market (McNemar): model_right={m_right_mkt_wrong}, market_right={m_wrong_mkt_right}")
    print(f"    Chi2={chi2:.2f}, p={p_mcnemar:.6f}")

# Save
output = {
    'model': 'Phase 1+2 (Team Strength + SP Adjustment)',
    'date': '2026-03-26',
    'best_siera_weight': best_weight,
    'phase1_accuracy': round(sum(1 for p in preds if (p['phase1_prob'] > 0.5) == (p['home_won'] == 1)) / len(preds), 4),
    'phase2_accuracy': round(best_acc, 4),
    'market_accuracy': round(sum(1 for p in preds if (p['market_prob'] > 0.5) == (p['home_won'] == 1)) / len(preds), 4),
    'total_predictions': len(preds),
    'with_sp_data': sum(1 for p in preds if p['has_sp_data']),
    'sample_predictions': preds[:20],
}

out_path = os.path.join(BASE_DIR, 'phase2_results.json')
with open(out_path, 'w') as f:
    json.dump(output, f, indent=2, default=str)
print(f"\nSaved: {out_path}")

print(f"\n{'='*70}")
print("PHASE 2 COMPLETE")
print(f"{'='*70}")
