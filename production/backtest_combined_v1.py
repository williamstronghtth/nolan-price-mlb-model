#!/usr/bin/env python3
"""
Combined Portfolio V1 — Best-of-Both Run Lines + Totals
========================================================
Take only the highest-confidence picks from each model.
Two independent edges in one portfolio.

Tetlock R248: Diverse, independent models beat any single model.
Poundstone R318: No edge = no bet. Only bet the cream.

Author: Nolan Price
Date: 2026-03-26
"""

import json
import os
import warnings
from collections import defaultdict, Counter
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier

warnings.filterwarnings('ignore')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), '..', 'data')
PROD_DIR = BASE_DIR

def load_json(path):
    with open(path) as f:
        return json.load(f)

print("=" * 70)
print("COMBINED PORTFOLIO V1 — RUN LINES + TOTALS")
print("=" * 70)

# ===== LOAD ALL DATA =====
games = load_json(os.path.join(DATA_DIR, 'merged_games.json'))
park_factors = load_json(os.path.join(PROD_DIR, 'park_factors.json'))
umpire_zones = load_json(os.path.join(PROD_DIR, 'umpire_zones.json'))
bullpen_data = load_json(os.path.join(PROD_DIR, 'bullpen_strength.json'))
starter_profiles = load_json(os.path.join(PROD_DIR, 'starter_profiles.json'))
lineup_profiles = load_json(os.path.join(PROD_DIR, 'lineup_profiles.json'))
tto_data = load_json(os.path.join(PROD_DIR, 'tto_model.json'))
lm_lookup_raw = load_json(os.path.join(PROD_DIR, 'lm_lookup.json'))

games_sorted = sorted(games, key=lambda g: (g['date'], g['game_id']))

# ===== COMMON LOOKUPS =====
BASELINE_HOME_COVER = 0.359

def lookup_bullpen(team, season):
    for t in [team] + {'ARI': ['AZ'], 'OAK': ['ATH']}.get(team, []):
        key = f"{t}_{season}"
        if key in bullpen_data['profiles']:
            return bullpen_data['profiles'][key]
    return None

def lookup_bullpen_era(team, season):
    for t in [team] + {'ARI': ['AZ'], 'OAK': ['ATH']}.get(team, []):
        key = f"{t}_{season}"
        if key in bullpen_data['profiles']:
            return bullpen_data['profiles'][key].get('team_era', 4.0)
    return 4.0

def lookup_park_runs(team):
    for t in [team] + {'ARI': ['AZ'], 'OAK': ['ATH'], 'AZ': ['ARI'], 'ATH': ['OAK']}.get(team, []):
        if t in park_factors['team_lookup']:
            return park_factors['team_lookup'][t]['runs']
    return 1.0

def lookup_starter(name):
    return starter_profiles['profiles'].get(name, None)

def lookup_lineup_ops(team):
    for t in [team] + {'ARI': ['AZ'], 'OAK': ['ATH'], 'AZ': ['ARI'], 'ATH': ['OAK']}.get(team, []):
        if t in lineup_profiles['team_rosters']:
            regs = lineup_profiles['team_rosters'][t]['regulars']
            if regs:
                return sum(r['ops'] for r in regs) / len(regs)
    return 0.720

ump_map = umpire_zones['game_umpire_map']
ump_profiles = umpire_zones['profiles']
tto_starters = tto_data.get('starter_depth', {})

def get_umpire_adj(game_id):
    gid = str(game_id)
    if gid in ump_map:
        ump_name = ump_map[gid]['name']
        if ump_name in ump_profiles:
            return ump_profiles[ump_name]['home_cover_rate'] - BASELINE_HOME_COVER
    return 0.0

def tto_score(name):
    if name in tto_starters:
        sp = tto_starters[name]
        return (sp.get('deep_pct', 0) - sp.get('short_pct', 0)) / 100.0
    return 0.0

def ml_to_prob(m):
    if m > 0: return 100 / (m + 100)
    else: return abs(m) / (abs(m) + 100)

def american_to_payout(odds, stake):
    if odds > 0:
        return stake * (odds / 100.0)
    else:
        return stake * (100.0 / abs(odds))

# ===== ROLLING PYTHAGOREAN =====
print("Computing rolling stats...")
EXP = 1.83
team_runs = defaultdict(list)
team_runs_history = defaultdict(list)
team_total_results = defaultdict(list)
game_pythag = {}
game_rolling = {}

for g in games_sorted:
    home, away, season = g['home_team'], g['away_team'], g['season']
    gid = g['game_id']
    
    def get_pythag(team, season):
        key = f"{team}_{season}"
        h = team_runs.get(key, [])
        if len(h) < 20: return 0.500
        rs = sum(x[0] for x in h)
        ra = sum(x[1] for x in h)
        if ra == 0: return 0.600
        if rs == 0: return 0.400
        return rs**EXP / (rs**EXP + ra**EXP)

    def get_rolling_rpg(team, season, window=40):
        key = f"{team}_{season}"
        h = team_runs_history.get(key, [])
        if len(h) < 15: return 4.5
        return np.mean(h[-window:])

    def get_rolling_over_rate(team, season, window=30):
        key = f"{team}_{season}"
        h = team_total_results.get(key, [])
        if len(h) < 10: return 0.50
        return np.mean(h[-window:])

    game_pythag[gid] = (get_pythag(home, season), get_pythag(away, season))
    game_rolling[gid] = {
        'home_rpg': get_rolling_rpg(home, season),
        'away_rpg': get_rolling_rpg(away, season),
        'home_over_rate': get_rolling_over_rate(home, season),
        'away_over_rate': get_rolling_over_rate(away, season),
    }

    team_runs[f"{home}_{season}"].append((g['home_score'], g['away_score']))
    team_runs[f"{away}_{season}"].append((g['away_score'], g['home_score']))
    team_runs_history[f"{home}_{season}"].append(g['home_score'])
    team_runs_history[f"{away}_{season}"].append(g['away_score'])
    
    odds = g.get('odds') or {}
    tot = odds.get('total') or {}
    if tot.get('line') and g['total_runs'] != tot['line']:
        went_over = 1 if g['total_runs'] > tot['line'] else 0
        team_total_results[f"{home}_{season}"].append(went_over)
        team_total_results[f"{away}_{season}"].append(went_over)

# ===================================================================
# RUN LINE MODEL — Features (same as V13/V14)
# ===================================================================
print("\nBuilding run line features...")

RL_FEATURES = [
    'bullpen_diff', 'pythag_diff', 'umpire_adj', 'park_factor', 'fip_diff',
    'tto_diff', 'lineup_ops_diff', 'ml_shift', 'rl_odds_shift', 'book_consensus',
    'bp_x_pythag', 'bp_x_ump', 'pythag_x_fip', 'ml_shift_x_bp', 'tto_x_bp',
    'month_norm', 'spread_size', 'home_is_fav', 'fav_ml_implied',
]

rl_rows = []
for g in games_sorted:
    odds = g.get('odds') or {}
    rl = odds.get('runline') or {}
    ml = odds.get('moneyline') or {}
    if rl.get('home_spread') is None or rl.get('home_odds') is None:
        continue

    gid = g['game_id']
    season = g['season']
    home, away = g['home_team'], g['away_team']
    date = g['date']
    month = int(date.split('-')[1])

    home_spread = rl['home_spread']
    away_spread = rl['away_spread']
    run_diff = g['home_score'] - g['away_score']

    if home_spread < 0:
        fav_team, dog_team = home, away
        fav_spread, dog_spread = home_spread, away_spread
        fav_odds, dog_odds = rl['home_odds'], rl['away_odds']
        fav_is_home = True
        fav_covers = 1 if run_diff > abs(fav_spread) else 0
    else:
        fav_team, dog_team = away, home
        fav_spread, dog_spread = away_spread, home_spread
        fav_odds, dog_odds = rl['away_odds'], rl['home_odds']
        fav_is_home = False
        fav_covers = 1 if (-run_diff) > abs(fav_spread) else 0

    fav_ml = ml.get('home' if fav_is_home else 'away', -150)
    fav_ml_implied = ml_to_prob(fav_ml)

    prior = season - 1
    hbp = lookup_bullpen(home, prior)
    abp = lookup_bullpen(away, prior)
    bullpen_diff = (hbp['save_pct'] - abp['save_pct']) if hbp and abp else 0.0

    hp, ap = game_pythag.get(gid, (0.5, 0.5))
    pythag_diff = hp - ap
    umpire_adj = get_umpire_adj(gid)
    park_factor = lookup_park_runs(home) - 1.0

    hsp = lookup_starter(g['home_starter'])
    asp = lookup_starter(g['away_starter'])
    fip_diff = (asp['fip'] - hsp['fip']) if hsp and asp else 0.0

    home_tto = tto_score(g['home_starter'])
    away_tto = tto_score(g['away_starter'])
    tto_diff = home_tto - away_tto

    home_ops = lookup_lineup_ops(home)
    away_ops = lookup_lineup_ops(away)
    lineup_ops_diff = home_ops - away_ops

    lm_key = f"{date}|{home}|{away}"
    lm = lm_lookup_raw.get(lm_key, {})
    ml_shift = lm.get('ml_shift', 0.0)
    rl_odds_shift = lm.get('rl_odds_shift', 0.0)
    book_consensus = lm.get('book_consensus', 0)

    features = [
        bullpen_diff, pythag_diff, umpire_adj, park_factor, fip_diff,
        tto_diff, lineup_ops_diff, ml_shift, rl_odds_shift, book_consensus,
        bullpen_diff * pythag_diff, bullpen_diff * umpire_adj,
        pythag_diff * fip_diff, ml_shift * bullpen_diff, tto_diff * bullpen_diff,
        month / 12.0, abs(home_spread), 1.0 if fav_is_home else 0.0, fav_ml_implied,
    ]

    rl_rows.append({
        'game_id': gid, 'season': season, 'date': date, 'month': month,
        'home': home, 'away': away,
        'home_starter': g['home_starter'], 'away_starter': g['away_starter'],
        'fav_team': fav_team, 'dog_team': dog_team,
        'fav_spread': fav_spread, 'dog_spread': dog_spread,
        'fav_odds': fav_odds, 'dog_odds': dog_odds,
        'fav_is_home': fav_is_home, 'fav_covers': fav_covers,
        'fav_ml_implied': fav_ml_implied,
        'features': features,
    })

print(f"  Run line rows: {len(rl_rows)}")

# ===================================================================
# TOTALS MODEL — Features
# ===================================================================
print("Building totals features...")

TOT_FEATURES = [
    'park_factor', 'home_fip', 'away_fip', 'combined_fip', 'fip_diff',
    'home_tto', 'away_tto', 'combined_tto',
    'home_ops', 'away_ops', 'combined_ops',
    'home_bp_era', 'away_bp_era', 'combined_bp_era',
    'ump_runs_adj', 'total_line', 'month_norm', 'is_dome', 'total_shift',
    'home_rolling_rpg', 'away_rolling_rpg', 'combined_rolling_rpg',
    'line_vs_rolling', 'home_over_rate', 'away_over_rate',
]

tot_rows = []
for g in games_sorted:
    odds = g.get('odds') or {}
    tot = odds.get('total') or {}
    line = tot.get('line')
    over_odds = tot.get('over_odds')
    under_odds = tot.get('under_odds')
    if line is None or over_odds is None or under_odds is None:
        continue
    if line < 4 or line > 16:
        continue
    if g['total_runs'] == line:  # push
        continue

    gid = g['game_id']
    season = g['season']
    home, away = g['home_team'], g['away_team']
    date = g['date']
    month = int(date.split('-')[1])
    went_over = 1 if g['total_runs'] > line else 0

    park_factor = lookup_park_runs(home) - 1.0
    hsp = lookup_starter(g['home_starter'])
    asp = lookup_starter(g['away_starter'])
    home_fip = hsp['fip'] if hsp else 4.2
    away_fip = asp['fip'] if asp else 4.2
    combined_fip = (home_fip + away_fip) / 2.0
    fip_diff = away_fip - home_fip

    h_tto = tto_score(g['home_starter'])
    a_tto = tto_score(g['away_starter'])

    home_ops = lookup_lineup_ops(home)
    away_ops = lookup_lineup_ops(away)

    prior = season - 1
    home_bp_era = lookup_bullpen_era(home, prior)
    away_bp_era = lookup_bullpen_era(away, prior)

    gid_str = str(gid)
    ump_runs_adj = 0.0
    if gid_str in ump_map:
        ump_name = ump_map[gid_str].get('name', '')
        if ump_name in ump_profiles:
            ump_runs_adj = (ump_profiles[ump_name]['home_cover_rate'] - 0.359) * 2

    dome_venues = {'Tropicana Field', 'loanDepot Park', 'Minute Maid Park',
                   'Globe Life Field', 'T-Mobile Park', 'Chase Field',
                   'American Family Field', 'Rogers Centre'}
    is_dome = 1.0 if g.get('venue', '') in dome_venues else 0.0

    lm_key = f"{date}|{home}|{away}"
    lm = lm_lookup_raw.get(lm_key, {})
    total_shift = lm.get('total_shift', 0.0)

    rolling = game_rolling.get(gid, {})
    h_rpg = rolling.get('home_rpg', 4.5)
    a_rpg = rolling.get('away_rpg', 4.5)
    combined_rpg = h_rpg + a_rpg
    line_vs_rolling = line - combined_rpg

    features = [
        park_factor, home_fip, away_fip, combined_fip, fip_diff,
        h_tto, a_tto, (h_tto + a_tto) / 2.0,
        home_ops, away_ops, home_ops + away_ops,
        home_bp_era, away_bp_era, (home_bp_era + away_bp_era) / 2.0,
        ump_runs_adj, line, month / 12.0, is_dome, total_shift,
        h_rpg, a_rpg, combined_rpg, line_vs_rolling,
        rolling.get('home_over_rate', 0.5), rolling.get('away_over_rate', 0.5),
    ]

    tot_rows.append({
        'game_id': gid, 'season': season, 'date': date, 'month': month,
        'home': home, 'away': away,
        'home_starter': g['home_starter'], 'away_starter': g['away_starter'],
        'total_line': line, 'over_odds': over_odds, 'under_odds': under_odds,
        'actual_total': g['total_runs'], 'went_over': went_over,
        'features': features,
    })

print(f"  Totals rows: {len(tot_rows)}")

# ===================================================================
# BUILD ARRAYS
# ===================================================================
X_rl = np.array([r['features'] for r in rl_rows])
y_rl = np.array([r['fav_covers'] for r in rl_rows])
s_rl = np.array([r['season'] for r in rl_rows])

X_tot = np.array([r['features'] for r in tot_rows])
y_tot = np.array([r['went_over'] for r in tot_rows])
s_tot = np.array([r['season'] for r in tot_rows])

print(f"\nRL features: {X_rl.shape}, Totals features: {X_tot.shape}")

# ===================================================================
# WALK-FORWARD COMBINED BACKTEST
# ===================================================================
print("\n" + "=" * 70)
print("WALK-FORWARD COMBINED PORTFOLIO")
print("=" * 70)

def run_combined(rl_rows, X_rl, y_rl, s_rl,
                 tot_rows, X_tot, y_tot, s_tot,
                 rl_threshold=0.60, tot_threshold=0.57,
                 max_rl_per_day=1, max_tot_per_day=1,
                 max_total_per_day=2,
                 base_bet=100,
                 rl_use_gbm=False, tot_use_rf=True):
    """Combined portfolio: run lines + totals, daily cap across both."""
    
    all_bets = []
    
    for test_season in [2022, 2023, 2024, 2025]:
        # Train run line model
        rl_train = s_rl < test_season
        rl_test = s_rl == test_season
        if rl_train.sum() < 200: continue
        
        if rl_use_gbm:
            rl_model = GradientBoostingClassifier(
                n_estimators=300, max_depth=4, min_samples_leaf=30,
                learning_rate=0.05, subsample=0.8, random_state=42)
        else:
            rl_model = RandomForestClassifier(
                n_estimators=500, max_depth=8, min_samples_leaf=25,
                max_features='sqrt', random_state=42, n_jobs=-1)
        rl_model.fit(X_rl[rl_train], y_rl[rl_train])
        rl_proba = rl_model.predict_proba(X_rl[rl_test])[:, 1]
        rl_test_rows = [rl_rows[i] for i in range(len(rl_rows)) if rl_test[i]]
        
        # Train totals model
        tot_train = s_tot < test_season
        tot_test = s_tot == test_season
        if tot_train.sum() < 200: continue
        
        if tot_use_rf:
            tot_model = RandomForestClassifier(
                n_estimators=500, max_depth=8, min_samples_leaf=25,
                max_features='sqrt', random_state=42, n_jobs=-1)
        else:
            tot_model = GradientBoostingClassifier(
                n_estimators=300, max_depth=4, min_samples_leaf=30,
                learning_rate=0.05, subsample=0.8, random_state=42)
        tot_model.fit(X_tot[tot_train], y_tot[tot_train])
        tot_proba = tot_model.predict_proba(X_tot[tot_test])[:, 1]
        tot_test_rows = [tot_rows[i] for i in range(len(tot_rows)) if tot_test[i]]
        
        # Generate candidates with confidence scores
        candidates = []
        
        # RL candidates
        for i in range(len(rl_proba)):
            r = rl_test_rows[i]
            p = rl_proba[i]
            
            if p > rl_threshold:
                bet_side = 'favorite'
                confidence = p
                odds_used = r['fav_odds']
                spread_used = r['fav_spread']
                team_bet = r['fav_team']
                won = r['fav_covers'] == 1
            elif p < (1 - rl_threshold):
                bet_side = 'underdog'
                confidence = 1 - p
                odds_used = r['dog_odds']
                spread_used = r['dog_spread']
                team_bet = r['dog_team']
                won = r['fav_covers'] == 0
            else:
                continue
            
            candidates.append({
                'type': 'runline',
                'season': test_season,
                'date': r['date'],
                'home': r['home'], 'away': r['away'],
                'home_starter': r['home_starter'], 'away_starter': r['away_starter'],
                'bet_side': bet_side,
                'team_bet': team_bet,
                'line': f"{spread_used:+.1f}",
                'odds_used': odds_used,
                'confidence': confidence,
                'won': won,
                'score': f"{r.get('home_score', '?')}" if 'home_score' in r else '?',
            })
        
        # Totals candidates
        for i in range(len(tot_proba)):
            r = tot_test_rows[i]
            p = tot_proba[i]
            
            if p > tot_threshold:
                bet_side = 'over'
                confidence = p
                odds_used = r['over_odds']
                won = r['went_over'] == 1
            elif p < (1 - tot_threshold):
                bet_side = 'under'
                confidence = 1 - p
                odds_used = r['under_odds']
                won = r['went_over'] == 0
            else:
                continue
            
            candidates.append({
                'type': 'total',
                'season': test_season,
                'date': r['date'],
                'home': r['home'], 'away': r['away'],
                'home_starter': r['home_starter'], 'away_starter': r['away_starter'],
                'bet_side': bet_side,
                'team_bet': f"{bet_side.upper()} {r['total_line']}",
                'line': str(r['total_line']),
                'odds_used': odds_used,
                'confidence': confidence,
                'won': won,
                'actual_total': r['actual_total'],
            })
        
        # Sort by confidence (highest first) and apply daily caps
        candidates.sort(key=lambda c: (c['date'], -c['confidence']))
        
        daily_rl = defaultdict(int)
        daily_tot = defaultdict(int)
        daily_total = defaultdict(int)
        
        for c in candidates:
            date = c['date']
            if daily_total[date] >= max_total_per_day:
                continue
            if c['type'] == 'runline' and daily_rl[date] >= max_rl_per_day:
                continue
            if c['type'] == 'total' and daily_tot[date] >= max_tot_per_day:
                continue
            
            daily_rl[date] += (1 if c['type'] == 'runline' else 0)
            daily_tot[date] += (1 if c['type'] == 'total' else 0)
            daily_total[date] += 1
            
            if c['won']:
                profit = american_to_payout(c['odds_used'], base_bet)
            else:
                profit = -base_bet
            
            c['profit'] = profit
            all_bets.append(c)
    
    return all_bets

# ===================================================================
# GRID SEARCH
# ===================================================================
print("\nRunning combined portfolio grid search...")
print(f"\n{'Config':<55} | {'Bets':>5} | {'B/Yr':>5} | {'RL':>3} | {'TOT':>3} | {'WR':>7} | {'P&L':>10} | {'ROI':>7}")
print("-" * 115)

configs = [
    # (name, rl_thresh, tot_thresh, max_rl/day, max_tot/day, max_total/day, rl_gbm, tot_rf)
    # Ultra selective: high thresholds, 1 each max
    ('RL.60+TOT.57, 1+1/day',     0.60, 0.57, 1, 1, 2, False, True),
    ('RL.60+TOT.58, 1+1/day',     0.60, 0.58, 1, 1, 2, False, True),
    ('RL.60+TOT.59, 1+1/day',     0.60, 0.59, 1, 1, 2, False, True),
    ('RL.60+TOT.60, 1+1/day',     0.60, 0.60, 1, 1, 2, False, True),
    ('RL.62+TOT.57, 1+1/day',     0.62, 0.57, 1, 1, 2, False, True),
    ('RL.62+TOT.58, 1+1/day',     0.62, 0.58, 1, 1, 2, False, True),
    ('RL.62+TOT.59, 1+1/day',     0.62, 0.59, 1, 1, 2, False, True),
    ('RL.63+TOT.57, 1+1/day',     0.63, 0.57, 1, 1, 2, False, True),
    ('RL.63+TOT.58, 1+1/day',     0.63, 0.58, 1, 1, 2, False, True),
    ('RL.63+TOT.59, 1+1/day',     0.63, 0.59, 1, 1, 2, False, True),
    ('RL.65+TOT.57, 1+1/day',     0.65, 0.57, 1, 1, 2, False, True),
    ('RL.65+TOT.58, 1+1/day',     0.65, 0.58, 1, 1, 2, False, True),
    ('RL.65+TOT.59, 1+1/day',     0.65, 0.59, 1, 1, 2, False, True),
    ('RL.65+TOT.60, 1+1/day',     0.65, 0.60, 1, 1, 2, False, True),
    # Max 1 total bet per day (pick the BEST across both models)
    ('RL.60+TOT.57, best 1/day',  0.60, 0.57, 1, 1, 1, False, True),
    ('RL.62+TOT.57, best 1/day',  0.62, 0.57, 1, 1, 1, False, True),
    ('RL.63+TOT.57, best 1/day',  0.63, 0.57, 1, 1, 1, False, True),
    ('RL.63+TOT.58, best 1/day',  0.63, 0.58, 1, 1, 1, False, True),
    ('RL.65+TOT.57, best 1/day',  0.65, 0.57, 1, 1, 1, False, True),
    ('RL.65+TOT.58, best 1/day',  0.65, 0.58, 1, 1, 1, False, True),
    ('RL.65+TOT.59, best 1/day',  0.65, 0.59, 1, 1, 1, False, True),
    # GBM for RL
    ('GBM_RL.60+TOT.57, 1+1/day', 0.60, 0.57, 1, 1, 2, True, True),
    ('GBM_RL.63+TOT.57, 1+1/day', 0.63, 0.57, 1, 1, 2, True, True),
    ('GBM_RL.63+TOT.58, 1+1/day', 0.63, 0.58, 1, 1, 2, True, True),
    ('GBM_RL.65+TOT.57, 1+1/day', 0.65, 0.57, 1, 1, 2, True, True),
    ('GBM_RL.65+TOT.58, 1+1/day', 0.65, 0.58, 1, 1, 2, True, True),
    # Higher RL thresholds
    ('RL.67+TOT.57, 1+1/day',     0.67, 0.57, 1, 1, 2, False, True),
    ('RL.67+TOT.58, 1+1/day',     0.67, 0.58, 1, 1, 2, False, True),
    ('RL.70+TOT.57, 1+1/day',     0.70, 0.57, 1, 1, 2, False, True),
    ('RL.70+TOT.58, 1+1/day',     0.70, 0.58, 1, 1, 2, False, True),
    ('RL.67+TOT.57, best 1/day',  0.67, 0.57, 1, 1, 1, False, True),
    ('RL.70+TOT.57, best 1/day',  0.70, 0.57, 1, 1, 1, False, True),
]

grid_results = []

for name, rl_t, tot_t, max_rl, max_tot, max_all, rl_gbm, tot_rf in configs:
    bets = run_combined(
        rl_rows, X_rl, y_rl, s_rl,
        tot_rows, X_tot, y_tot, s_tot,
        rl_threshold=rl_t, tot_threshold=tot_t,
        max_rl_per_day=max_rl, max_tot_per_day=max_tot,
        max_total_per_day=max_all,
        rl_use_gbm=rl_gbm, tot_use_rf=tot_rf,
    )
    
    total = len(bets)
    wins = sum(1 for b in bets if b['won'])
    pnl = sum(b['profit'] for b in bets)
    wag = total * 100
    wr = wins / total if total else 0
    roi = pnl / wag if wag else 0
    bpy = total / 4.0
    
    rl_bets = [b for b in bets if b['type'] == 'runline']
    tot_bets = [b for b in bets if b['type'] == 'total']
    rl_count = len(rl_bets)
    tot_count = len(tot_bets)
    
    # Per season
    season_stats = {}
    for s in [2022, 2023, 2024, 2025]:
        sb = [b for b in bets if b['season'] == s]
        sw = sum(1 for b in sb if b['won'])
        sp = sum(b['profit'] for b in sb)
        sr = [b for b in sb if b['type'] == 'runline']
        st = [b for b in sb if b['type'] == 'total']
        season_stats[s] = {
            'bets': len(sb), 'wins': sw,
            'wr': round(sw/len(sb), 4) if sb else 0,
            'pnl': round(sp, 2),
            'roi': round(sp/(len(sb)*100), 4) if sb else 0,
            'rl_bets': len(sr), 'rl_wins': sum(1 for b in sr if b['won']),
            'tot_bets': len(st), 'tot_wins': sum(1 for b in st if b['won']),
        }
    
    grid_results.append({
        'name': name,
        'total_bets': total, 'bets_per_yr': bpy,
        'rl_count': rl_count, 'tot_count': tot_count,
        'wins': wins, 'win_rate': wr,
        'pnl': pnl, 'roi': roi,
        'season_stats': season_stats,
        'bets': bets,
    })
    
    print(f"  {name:<53} | {total:>5} | {bpy:>5.0f} | {rl_count:>3} | {tot_count:>3} | {wr:>6.1%} | ${pnl:>9.2f} | {roi:>6.1%}")

# ===================================================================
# ANALYSIS
# ===================================================================
print(f"\n{'='*70}")
print("TOP CONFIGS — SORTED BY WIN RATE (min 40 total bets)")
print(f"{'='*70}")

viable = [gr for gr in grid_results if gr['total_bets'] >= 40]
viable.sort(key=lambda x: x['win_rate'], reverse=True)

for rank, gr in enumerate(viable[:15], 1):
    print(f"\n  #{rank}: {gr['name']}")
    print(f"      Bets: {gr['total_bets']} ({gr['bets_per_yr']:.0f}/yr) "
          f"[RL:{gr['rl_count']}, TOT:{gr['tot_count']}], "
          f"WR: {gr['win_rate']:.1%}, ROI: {gr['roi']:.1%}, P&L: ${gr['pnl']:.2f}")
    for s in [2022, 2023, 2024, 2025]:
        ss = gr['season_stats'][s]
        if ss['bets'] > 0:
            print(f"      {s}: {ss['bets']} bets (RL:{ss['rl_bets']}/{ss['rl_wins']}W, "
                  f"TOT:{ss['tot_bets']}/{ss['tot_wins']}W), "
                  f"WR={ss['wr']:.1%}, ROI={ss['roi']:.1%}, P&L=${ss['pnl']:.2f}")

# Profitable configs
print(f"\n{'='*70}")
print("ALL PROFITABLE CONFIGS (ROI > 0, 40+ bets)")
print(f"{'='*70}")

profitable = [gr for gr in grid_results if gr['roi'] > 0 and gr['total_bets'] >= 40]
profitable.sort(key=lambda x: x['win_rate'], reverse=True)

if profitable:
    for gr in profitable:
        print(f"\n  {gr['name']}: WR={gr['win_rate']:.1%}, {gr['bets_per_yr']:.0f}/yr "
              f"[RL:{gr['rl_count']}/TOT:{gr['tot_count']}], "
              f"ROI={gr['roi']:.1%}, P&L=${gr['pnl']:.2f}")
        for s in [2022, 2023, 2024, 2025]:
            ss = gr['season_stats'][s]
            if ss['bets'] > 0:
                print(f"    {s}: {ss['bets']}b, WR={ss['wr']:.1%}, ROI={ss['roi']:.1%}")
else:
    print("  No profitable configs")

# Best overall sample bets
if viable:
    best = viable[0]
    print(f"\n{'='*70}")
    print(f"SAMPLE BETS: {best['name']}")
    print(f"{'='*70}")
    for b in best['bets'][:25]:
        status = '✅' if b['won'] else '❌'
        if b['type'] == 'runline':
            print(f"  {status} {b['date']} {b['away']}@{b['home']} | "
                  f"RL: {b['bet_side'].upper()} {b['team_bet']} {b['line']} @ {b['odds_used']:+d} | "
                  f"Conf={b['confidence']:.3f} | ${b['profit']:+.2f}")
        else:
            print(f"  {status} {b['date']} {b['away']}@{b['home']} | "
                  f"TOT: {b['bet_side'].upper()} {b['line']} @ {b['odds_used']:+d} | "
                  f"Actual={b.get('actual_total','?')} | Conf={b['confidence']:.3f} | ${b['profit']:+.2f}")

# ===================================================================
# SAVE
# ===================================================================
best = viable[0] if viable else grid_results[0]
output = {
    'model': 'Combined Portfolio V1 — Run Lines + Totals',
    'date': '2026-03-26',
    'approach': 'Highest-confidence picks from both models, daily cap',
    'best_config': {
        'name': best['name'],
        'total_bets': best['total_bets'],
        'bets_per_year': best['bets_per_yr'],
        'rl_bets': best['rl_count'],
        'tot_bets': best['tot_count'],
        'win_rate': round(best['win_rate'], 4),
        'roi': round(best['roi'], 4),
        'pnl': round(best['pnl'], 2),
        'season_stats': best['season_stats'],
    },
    'profitable_configs': [
        {'name': gr['name'], 'win_rate': round(gr['win_rate'], 4),
         'roi': round(gr['roi'], 4), 'bets': gr['total_bets'],
         'rl': gr['rl_count'], 'tot': gr['tot_count']}
        for gr in profitable
    ] if profitable else [],
    'grid_top10': [
        {'name': gr['name'], 'bets': gr['total_bets'],
         'bpy': round(gr['bets_per_yr']), 'rl': gr['rl_count'],
         'tot': gr['tot_count'], 'wr': round(gr['win_rate'], 4),
         'roi': round(gr['roi'], 4), 'pnl': round(gr['pnl'], 2)}
        for gr in viable[:10]
    ],
    'sample_bets': best['bets'][:40],
}

out_path = os.path.join(PROD_DIR, 'combined_v1_results.json')
with open(out_path, 'w') as f:
    json.dump(output, f, indent=2, default=str)
print(f"\nSaved: {out_path}")

print(f"\n{'='*70}")
print("COMBINED PORTFOLIO V1 COMPLETE")
print(f"{'='*70}")
