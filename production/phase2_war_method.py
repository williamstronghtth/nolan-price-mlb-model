#!/usr/bin/env python3
"""
Phase 2 — Peta's WAR-Based SP Adjustment
==========================================
Book 4 Ch 5 exact method:
1. Extrapolate each starter's WAR to a full-season pace
2. Compare to team rotation total WAR
3. Difference → runs → wins → single-game win probability adjustment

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
print("PHASE 2 — PETA'S WAR METHOD")
print("=" * 70)

games = load_json(os.path.join(DATA_DIR, 'merged_games_clean.json'))
fg_projs = load_json(os.path.join(BASE_DIR, 'fangraphs_historical_projections.json'))
sp_data = load_json(os.path.join(BASE_DIR, 'starter_profiles_by_season.json'))

games_sorted = sorted(games, key=lambda g: (g['date'], g['game_id']))

# Name matching
def strip_accents(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')

sp_name_map = {}
for name in sp_data:
    sp_name_map[name] = name
    sp_name_map[strip_accents(name)] = name

def get_pitcher_war(name, season):
    """Get pitcher's WAR and GS from PRIOR season (walk-forward)."""
    prior = str(season - 1)
    matched = sp_name_map.get(name) or sp_name_map.get(strip_accents(name)) if name else None
    if matched and matched in sp_data:
        if prior in sp_data[matched]:
            d = sp_data[matched][prior]
            war = d.get('war')
            gs = d.get('gs', 0)
            if war is not None and gs > 0:
                return war, gs
        # Try 2 years back
        prior2 = str(season - 2)
        if prior2 in sp_data[matched]:
            d = sp_data[matched][prior2]
            war = d.get('war')
            gs = d.get('gs', 0)
            if war is not None and gs > 0:
                return war, gs
    return None, None

# ===================================================================
# Build rotation total WAR per team-season (walk-forward)
# ===================================================================
print("\nBuilding rotation WAR totals...")

# Find starters per team per season and sum their prior-year WAR
team_starters = defaultdict(lambda: defaultdict(set))
for g in games_sorted:
    s = g['season']
    if g.get('home_starter'):
        team_starters[g['home_team']][s].add(g['home_starter'])
    if g.get('away_starter'):
        team_starters[g['away_team']][s].add(g['away_starter'])

rotation_war = {}  # (team, season) -> total WAR from prior year
rotation_gs = {}   # (team, season) -> total GS from prior year

for team in team_starters:
    for season in team_starters[team]:
        total_war = 0
        total_gs = 0
        found = 0
        for name in team_starters[team][season]:
            war, gs = get_pitcher_war(name, season)
            if war is not None:
                total_war += war
                total_gs += gs
                found += 1
        
        if found >= 3:  # need at least 3 starters matched
            rotation_war[(team, season)] = total_war
            rotation_gs[(team, season)] = total_gs
        else:
            # Default: league average rotation (~8 WAR per rotation)
            rotation_war[(team, season)] = 8.0
            rotation_gs[(team, season)] = 150

# Samples
print("\nSample rotation WARs:")
for team in ['LAD', 'NYY', 'ATL', 'COL', 'CWS']:
    for season in [2022, 2023, 2024, 2025]:
        w = rotation_war.get((team, season))
        gs = rotation_gs.get((team, season))
        if w is not None:
            print(f"  {team} {season}: {w:.1f} WAR over {gs} GS")

# ===================================================================
# Phase 1 setup (same as before)
# ===================================================================
EXP = 1.83
K_TEAM = 45
HFA = 0.032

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

def payout(odds, stake):
    if odds > 0: return stake * (odds / 100.0)
    else: return stake * (100.0 / abs(odds))

# ===================================================================
# Peta's WAR adjustment
# ===================================================================
def war_adjustment(pitcher_war, pitcher_gs, rotation_total_war):
    """
    Peta's method:
    1. Extrapolate pitcher's WAR to full 162-game pace
    2. Compare to rotation total
    3. Convert difference to per-game win probability
    
    1 WAR = 1 win over 162 games = 1/162 per game ≈ 0.00617
    """
    if pitcher_gs == 0:
        return 0.0
    
    # Extrapolate to full season
    extrapolated_war = pitcher_war * (162.0 / pitcher_gs)
    
    # Difference from rotation
    war_diff = extrapolated_war - rotation_total_war
    
    # Convert to per-game win probability
    # 1 WAR = 1 win over 162 games
    per_game_adj = war_diff / 162.0
    
    return per_game_adj

# ===================================================================
# Walk-Forward Backtest
# ===================================================================
print("\n" + "=" * 70)
print("WALK-FORWARD BACKTEST")
print("=" * 70)

def run_war_backtest(adj_scale=1.0):
    """adj_scale multiplies the WAR adjustment. 1.0 = Peta's raw conversion."""
    team_runs_local = defaultdict(lambda: {'rs': 0, 'ra': 0, 'g': 0})
    predictions = []
    
    for g in games_sorted:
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
        
        # Phase 1
        hp = get_fg_prior(h, s)
        ap = get_fg_prior(a, s)
        hd = team_runs_local[f'{h}_{s}']
        ad = team_runs_local[f'{a}_{s}']
        
        def cpyth(d):
            if d['g'] < 5 or d['ra'] == 0: return None
            return d['rs']**EXP / (d['rs']**EXP + d['ra']**EXP)
        
        def blend(prior, cur, n):
            if cur is None: return prior
            return (n / (n + K_TEAM)) * cur + (K_TEAM / (n + K_TEAM)) * prior
        
        hb = blend(hp, cpyth(hd), hd['g'])
        ab = blend(ap, cpyth(ad), ad['g'])
        
        denom = (hb * (1 - ab)) + (ab * (1 - hb))
        neutral = (hb * (1 - ab)) / denom if denom > 0 else 0.5
        phase1_prob = neutral + HFA
        
        # Phase 2: WAR adjustment
        home_war, home_gs = get_pitcher_war(g.get('home_starter'), s)
        away_war, away_gs = get_pitcher_war(g.get('away_starter'), s)
        
        home_rot_war = rotation_war.get((h, s), 8.0)
        away_rot_war = rotation_war.get((a, s), 8.0)
        
        sp_adj = 0.0
        has_sp = False
        
        if home_war is not None and away_war is not None:
            home_adj = war_adjustment(home_war, home_gs, home_rot_war)
            away_adj = war_adjustment(away_war, away_gs, away_rot_war)
            # Net: positive = home starter relatively better than usual
            sp_adj = (home_adj - away_adj) * adj_scale
            has_sp = True
        elif home_war is not None:
            home_adj = war_adjustment(home_war, home_gs, home_rot_war)
            sp_adj = home_adj * adj_scale * 0.5
            has_sp = True
        elif away_war is not None:
            away_adj = war_adjustment(away_war, away_gs, away_rot_war)
            sp_adj = -away_adj * adj_scale * 0.5
            has_sp = True
        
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
            'season': s, 'date': g['date'], 'month': int(g['date'].split('-')[1]),
            'home': h, 'away': a,
            'home_sp': g.get('home_starter'), 'away_sp': g.get('away_starter'),
            'home_war': home_war, 'away_war': away_war,
            'sp_adj': round(sp_adj, 4),
            'has_sp': has_sp,
            'phase1_prob': round(phase1_prob, 4),
            'model_prob': round(model_prob, 4),
            'market_prob': round(market_prob, 4),
            'home_won': hw,
            'ml_home': ml['home'], 'ml_away': ml['away'],
        })
        
        team_runs_local[f'{h}_{s}']['rs'] += g['home_score']
        team_runs_local[f'{h}_{s}']['ra'] += g['away_score']
        team_runs_local[f'{h}_{s}']['g'] += 1
        team_runs_local[f'{a}_{s}']['rs'] += g['away_score']
        team_runs_local[f'{a}_{s}']['ra'] += g['home_score']
        team_runs_local[f'{a}_{s}']['g'] += 1
    
    return predictions

# Test multiple scales
print(f"\n{'Scale':>6} | {'Total':>5} | {'w/SP':>5} | {'P1':>6} | {'P1+P2':>6} | {'Mkt':>6} | {'Gain':>6} | {'vs Mkt':>6} | {'Brier':>7} | {'Mkt Br':>7}")
print("-" * 95)

best_scale = None
best_acc = 0

for scale in [0.25, 0.50, 0.75, 1.00, 1.25, 1.50, 2.00, 2.50, 3.00, 4.00, 5.00]:
    preds = run_war_backtest(scale)
    n = len(preds)
    with_sp = sum(1 for p in preds if p['has_sp'])
    
    p1_c = sum(1 for p in preds if (p['phase1_prob'] > 0.5) == (p['home_won'] == 1))
    p2_c = sum(1 for p in preds if (p['model_prob'] > 0.5) == (p['home_won'] == 1))
    mkt_c = sum(1 for p in preds if (p['market_prob'] > 0.5) == (p['home_won'] == 1))
    
    brier = np.mean([(p['model_prob'] - p['home_won'])**2 for p in preds])
    brier_mkt = np.mean([(p['market_prob'] - p['home_won'])**2 for p in preds])
    
    p1_acc = p1_c/n; p2_acc = p2_c/n; mkt_acc = mkt_c/n
    gain = p2_acc - p1_acc; vs_mkt = p2_acc - mkt_acc
    
    if p2_acc > best_acc:
        best_acc = p2_acc
        best_scale = scale
    
    marker = ' ✅' if vs_mkt >= 0 else (' ⬆️' if gain > 0.001 else '')
    print(f"  {scale:>4.2f} | {n:>5} | {with_sp:>5} | {p1_acc:>5.1%} | {p2_acc:>5.1%} | {mkt_acc:>5.1%} | {gain:>+5.1%} | {vs_mkt:>+5.1%} | {brier:>.4f} | {brier_mkt:>.4f}{marker}")

# ===================================================================
# Detailed at best scale
# ===================================================================
print(f"\n{'='*70}")
print(f"DETAILED — Best scale: {best_scale}")
print(f"{'='*70}")

preds = run_war_backtest(best_scale)

# Per season
for season in [2022, 2023, 2024, 2025]:
    sp = [p for p in preds if p['season'] == season]
    if not sp: continue
    n = len(sp)
    p1_c = sum(1 for p in sp if (p['phase1_prob'] > 0.5) == (p['home_won'] == 1))
    p2_c = sum(1 for p in sp if (p['model_prob'] > 0.5) == (p['home_won'] == 1))
    mkt_c = sum(1 for p in sp if (p['market_prob'] > 0.5) == (p['home_won'] == 1))
    with_sp = sum(1 for p in sp if p['has_sp'])
    print(f"\n  {season}: {n} games ({with_sp} with SP)")
    print(f"    Phase 1:   {p1_c/n:.1%}")
    print(f"    Phase 1+2: {p2_c/n:.1%} ({(p2_c-p1_c)/n:+.1%})")
    print(f"    Market:    {mkt_c/n:.1%}")

# Monthly
print(f"\n  Monthly:")
monthly = defaultdict(lambda: {'p2': 0, 'mkt': 0, 'n': 0})
for p in preds:
    monthly[p['month']]['n'] += 1
    monthly[p['month']]['p2'] += int((p['model_prob'] > 0.5) == (p['home_won'] == 1))
    monthly[p['month']]['mkt'] += int((p['market_prob'] > 0.5) == (p['home_won'] == 1))

months = {3:'Mar',4:'Apr',5:'May',6:'Jun',7:'Jul',8:'Aug',9:'Sep',10:'Oct'}
for m in sorted(monthly.keys()):
    d = monthly[m]
    if d['n'] < 20: continue
    print(f"    {months.get(m,str(m)):>4}: Model={d['p2']/d['n']:.1%} Market={d['mkt']/d['n']:.1%} Gap={d['p2']/d['n']-d['mkt']/d['n']:+.1%}")

# SP adj size analysis
print(f"\n  By SP adjustment magnitude:")
for min_adj in [0.00, 0.01, 0.02, 0.03, 0.05, 0.08]:
    subset = [p for p in preds if abs(p['sp_adj']) >= min_adj and p['has_sp']]
    if len(subset) < 30: continue
    p2_c = sum(1 for p in subset if (p['model_prob'] > 0.5) == (p['home_won'] == 1))
    mkt_c = sum(1 for p in subset if (p['market_prob'] > 0.5) == (p['home_won'] == 1))
    n = len(subset)
    print(f"    |adj| >= {min_adj:.2f}: {n} games, Model={p2_c/n:.1%}, Market={mkt_c/n:.1%}, Gap={p2_c/n-mkt_c/n:+.1%}")

# ML betting simulation
print(f"\n  Moneyline Betting Sim:")
for min_edge in [0.02, 0.03, 0.05, 0.07, 0.10]:
    bets = []
    for p in preds:
        edge = p['model_prob'] - p['market_prob']
        if abs(edge) >= min_edge:
            if edge > 0:
                won = p['home_won'] == 1
                profit = payout(p['ml_home'], 100) if won else -100
            else:
                won = p['home_won'] == 0
                profit = payout(p['ml_away'], 100) if won else -100
            bets.append({'won': won, 'profit': profit})
    if len(bets) < 20: continue
    n = len(bets)
    w = sum(1 for b in bets if b['won'])
    pnl = sum(b['profit'] for b in bets)
    print(f"    Edge >= {min_edge:.0%}: {n} bets ({n/4:.0f}/yr), WR={w/n:.1%}, ROI={pnl/(n*100):+.1%}, P&L=${pnl:+.0f}")

# Significance
print(f"\n  Significance:")
n = len(preds)
p2_c = sum(1 for p in preds if (p['model_prob'] > 0.5) == (p['home_won'] == 1))
z = (p2_c/n - 0.5) / np.sqrt(0.25/n)
print(f"    Model vs 50%: z={z:.2f}, p={1-stats.norm.cdf(z):.8f}")

m_right = sum(1 for p in preds if ((p['model_prob']>0.5)==(p['home_won']==1)) and ((p['market_prob']>0.5)!=(p['home_won']==1)))
mkt_right = sum(1 for p in preds if ((p['model_prob']>0.5)!=(p['home_won']==1)) and ((p['market_prob']>0.5)==(p['home_won']==1)))
nd = m_right + mkt_right
if nd > 0:
    chi2 = (abs(m_right - mkt_right) - 1)**2 / nd
    p_mc = 1 - stats.chi2.cdf(chi2, 1)
    print(f"    McNemar: model_beats={m_right}, market_beats={mkt_right}, chi2={chi2:.2f}, p={p_mc:.4f}")

# Save
output = {
    'model': 'Phase 1+2 WAR Method',
    'best_scale': best_scale,
    'phase1_acc': round(sum(1 for p in preds if (p['phase1_prob']>0.5)==(p['home_won']==1))/len(preds), 4),
    'phase2_acc': round(best_acc, 4),
    'market_acc': round(sum(1 for p in preds if (p['market_prob']>0.5)==(p['home_won']==1))/len(preds), 4),
}
with open(os.path.join(BASE_DIR, 'phase2_war_results.json'), 'w') as f:
    json.dump(output, f, indent=2)
print(f"\nSaved phase2_war_results.json")
print(f"\n{'='*70}")
print("DONE")
print(f"{'='*70}")
