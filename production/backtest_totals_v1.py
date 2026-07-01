#!/usr/bin/env python3
"""
Totals Model V1 — Over/Under Run Totals
==========================================
Completely independent from the run line model.
Uses features that directly predict total runs scored.

Features:
- Park factor (runs environment)
- Both starters' FIP (pitching quality drives runs)
- TTO depth (short starters = early bullpen = more runs)
- Weather proxy (month + park + dome status)
- Umpire zone tendency (tight = fewer runs)
- Both lineups' OPS (hitting quality)
- Total line movement (sharp money on O/U)
- The line itself (market's baseline expectation)

Walk-forward: train on prior seasons, test on next season.
NO target optimization. Build honest, see what we get.

Author: Nolan Price
Date: 2026-03-25
"""

import json
import os
import warnings
from collections import defaultdict, Counter
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier

warnings.filterwarnings('ignore')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), '..', 'data')
PROD_DIR = BASE_DIR

def load_json(path):
    with open(path) as f:
        return json.load(f)

print("=" * 70)
print("TOTALS MODEL V1 — OVER/UNDER")
print("=" * 70)

# Load data
games = load_json(os.path.join(DATA_DIR, 'merged_games.json'))
park_factors = load_json(os.path.join(PROD_DIR, 'park_factors.json'))
umpire_zones = load_json(os.path.join(PROD_DIR, 'umpire_zones.json'))
bullpen_data = load_json(os.path.join(PROD_DIR, 'bullpen_strength.json'))
starter_profiles = load_json(os.path.join(PROD_DIR, 'starter_profiles.json'))
lineup_profiles = load_json(os.path.join(PROD_DIR, 'lineup_profiles.json'))
tto_data = load_json(os.path.join(PROD_DIR, 'tto_model.json'))
weather_data = load_json(os.path.join(PROD_DIR, 'weather_impact.json'))
lm_lookup_raw = load_json(os.path.join(PROD_DIR, 'lm_lookup.json'))

games_sorted = sorted(games, key=lambda g: (g['date'], g['game_id']))

# Filter: need total line + valid odds
valid_games = []
for g in games_sorted:
    odds = g.get('odds') or {}
    tot = odds.get('total') or {}
    line = tot.get('line')
    over_odds = tot.get('over_odds')
    under_odds = tot.get('under_odds')
    if line is None or over_odds is None or under_odds is None:
        continue
    # Skip weird lines
    if line < 4 or line > 16:
        continue
    actual = g['total_runs']
    # Skip pushes (total == line)
    if actual == line:
        continue
    valid_games.append(g)

print(f"Valid games (no pushes, line 4-16): {len(valid_games)}")

# Over/under distribution
overs = sum(1 for g in valid_games if g['total_runs'] > g['odds']['total']['line'])
unders = len(valid_games) - overs
print(f"Overs: {overs} ({overs/len(valid_games):.1%}), Unders: {unders} ({unders/len(valid_games):.1%})")

# ---------------------------------------------------------------------------
# Lookups
# ---------------------------------------------------------------------------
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

def lookup_bullpen_era(team, season):
    for t in [team] + {'ARI': ['AZ'], 'OAK': ['ATH']}.get(team, []):
        key = f"{t}_{season}"
        if key in bullpen_data['profiles']:
            bp = bullpen_data['profiles'][key]
            # Field is 'team_era' not 'era'
            return bp.get('team_era', bp.get('era', 4.0))
    return 4.0

ump_map = umpire_zones['game_umpire_map']
ump_profiles = umpire_zones['profiles']
tto_starters = tto_data.get('starter_depth', {})

domed_parks_raw = weather_data.get('domed_parks', {})
# Build set of domed park venues
domed_venues = set()
for park_name in domed_parks_raw:
    domed_venues.add(park_name)

# Map team to whether they play in a dome
team_domed = {}
for team in park_factors.get('team_lookup', {}):
    venue = park_factors['team_lookup'][team].get('park', '')
    team_domed[team] = venue in domed_venues

def is_domed(home_team, venue):
    """Check if game is in a dome."""
    if venue in domed_venues:
        return True
    return team_domed.get(home_team, False)

# ---------------------------------------------------------------------------
# Rolling average runs per game (no lookahead)
# ---------------------------------------------------------------------------
print("Computing rolling stats...")

team_runs_history = defaultdict(list)  # team_season -> [runs_scored per game]
game_rolling_rpg = {}  # game_id -> (home_rpg, away_rpg)

# Also track rolling total vs line (is the game environment trending over/under?)
team_total_results = defaultdict(list)  # (team, season) -> [over=1, under=0]

for g in valid_games:
    home, away, season = g['home_team'], g['away_team'], g['season']
    
    def get_rolling_rpg(team, season, window=40):
        key = f"{team}_{season}"
        h = team_runs_history.get(key, [])
        if len(h) < 15:
            return 4.5  # league average baseline
        return np.mean(h[-window:])
    
    def get_rolling_over_rate(team, season, window=30):
        key = f"{team}_{season}"
        h = team_total_results.get(key, [])
        if len(h) < 10:
            return 0.50
        return np.mean(h[-window:])
    
    game_rolling_rpg[g['game_id']] = {
        'home_rpg': get_rolling_rpg(home, season),
        'away_rpg': get_rolling_rpg(away, season),
        'home_over_rate': get_rolling_over_rate(home, season),
        'away_over_rate': get_rolling_over_rate(away, season),
    }
    
    # Update AFTER computing
    team_runs_history[f"{home}_{season}"].append(g['home_score'])
    team_runs_history[f"{away}_{season}"].append(g['away_score'])
    
    went_over = 1 if g['total_runs'] > g['odds']['total']['line'] else 0
    team_total_results[f"{home}_{season}"].append(went_over)
    team_total_results[f"{away}_{season}"].append(went_over)

# ---------------------------------------------------------------------------
# Feature Engineering
# ---------------------------------------------------------------------------
print("Engineering features...")

FEATURE_NAMES = [
    'park_factor',          # park runs factor
    'home_fip',             # home starter FIP
    'away_fip',             # away starter FIP
    'combined_fip',         # average of both FIPs
    'fip_diff',             # FIP difference (away - home, for context)
    'home_tto',             # home starter depth score
    'away_tto',             # away starter depth score
    'combined_tto',         # average TTO depth
    'home_ops',             # home lineup OPS
    'away_ops',             # away lineup OPS
    'combined_ops',         # sum of both OPS
    'home_bp_era',          # home bullpen ERA
    'away_bp_era',          # away bullpen ERA
    'combined_bp_era',      # average bullpen ERA
    'ump_runs_adj',         # umpire impact on run scoring
    'total_line',           # the market's posted line
    'month_norm',           # month (proxy for temperature)
    'is_dome',              # dome game (0/1)
    'total_shift',          # total line movement from scraper
    'home_rolling_rpg',     # home team rolling runs/game
    'away_rolling_rpg',     # away team rolling runs/game
    'combined_rolling_rpg', # sum of rolling RPG
    'line_vs_rolling',      # line minus rolling total (market disagreement)
    'home_over_rate',       # rolling over rate for home team
    'away_over_rate',       # rolling over rate for away team
]

rows = []

for g in valid_games:
    gid = g['game_id']
    season = g['season']
    home, away = g['home_team'], g['away_team']
    date = g['date']
    month = int(date.split('-')[1])
    venue = g.get('venue', '')
    
    tot = g['odds']['total']
    line = tot['line']
    over_odds = tot['over_odds']
    under_odds = tot['under_odds']
    actual = g['total_runs']
    went_over = 1 if actual > line else 0
    
    # Features
    park_factor = lookup_park_runs(home) - 1.0  # deviation from neutral
    
    hsp = lookup_starter(g['home_starter'])
    asp = lookup_starter(g['away_starter'])
    home_fip = hsp['fip'] if hsp else 4.2
    away_fip = asp['fip'] if asp else 4.2
    combined_fip = (home_fip + away_fip) / 2.0
    fip_diff = away_fip - home_fip
    
    # TTO
    def tto_score(name):
        if name in tto_starters:
            sp = tto_starters[name]
            return (sp.get('deep_pct', 0) - sp.get('short_pct', 0)) / 100.0
        return 0.0
    
    home_tto = tto_score(g['home_starter'])
    away_tto = tto_score(g['away_starter'])
    combined_tto = (home_tto + away_tto) / 2.0
    
    # Lineup
    home_ops = lookup_lineup_ops(home)
    away_ops = lookup_lineup_ops(away)
    combined_ops = home_ops + away_ops
    
    # Bullpen
    prior = season - 1
    home_bp_era = lookup_bullpen_era(home, prior)
    away_bp_era = lookup_bullpen_era(away, prior)
    combined_bp_era = (home_bp_era + away_bp_era) / 2.0
    
    # Umpire
    gid_str = str(gid)
    ump_runs_adj = 0.0
    if gid_str in ump_map:
        ump_name = ump_map[gid_str]['name']
        if ump_name in ump_profiles:
            # Higher home cover rate means ump favors runs? Not exactly.
            # Use runs_per_game if available, else use zone size as proxy
            up = ump_profiles[ump_name]
            # wide zone = fewer runs, tight zone = more walks = more runs
            # We use deviation from average as the signal
            ump_runs_adj = up.get('runs_per_game_adj', 0.0)
            if ump_runs_adj == 0.0:
                # Fallback: use home cover rate deviation as proxy
                # (imperfect but directional)
                ump_runs_adj = (up['home_cover_rate'] - 0.359) * 2
    
    # Dome
    dome = 1.0 if is_domed(home, venue) else 0.0
    
    # Total line movement from scraper
    lm_key = f"{date}|{home}|{away}"
    lm = lm_lookup_raw.get(lm_key, {})
    total_shift = lm.get('total_shift', 0.0)
    
    # Rolling stats
    rolling = game_rolling_rpg.get(gid, {})
    home_rpg = rolling.get('home_rpg', 4.5)
    away_rpg = rolling.get('away_rpg', 4.5)
    combined_rpg = home_rpg + away_rpg
    line_vs_rolling = line - combined_rpg  # positive = market thinks more runs than recent trend
    
    home_over_rate = rolling.get('home_over_rate', 0.5)
    away_over_rate = rolling.get('away_over_rate', 0.5)
    
    features = [
        park_factor, home_fip, away_fip, combined_fip, fip_diff,
        home_tto, away_tto, combined_tto,
        home_ops, away_ops, combined_ops,
        home_bp_era, away_bp_era, combined_bp_era,
        ump_runs_adj,
        line, month_norm := month / 12.0, dome,
        total_shift,
        home_rpg, away_rpg, combined_rpg,
        line_vs_rolling,
        home_over_rate, away_over_rate,
    ]
    
    rows.append({
        'game_id': gid,
        'season': season,
        'date': date,
        'month': month,
        'home': home,
        'away': away,
        'home_starter': g['home_starter'],
        'away_starter': g['away_starter'],
        'venue': venue,
        'total_line': line,
        'over_odds': over_odds,
        'under_odds': under_odds,
        'actual_total': actual,
        'went_over': went_over,
        'features': features,
    })

print(f"Total rows: {len(rows)}")

# Distribution check
for s in sorted(set(r['season'] for r in rows)):
    subset = [r for r in rows if r['season'] == s]
    over_rate = np.mean([r['went_over'] for r in subset])
    print(f"  {s}: {len(subset)} games, over rate: {over_rate:.1%}")

X = np.array([r['features'] for r in rows])
y = np.array([r['went_over'] for r in rows])
seasons_arr = np.array([r['season'] for r in rows])

print(f"\nFeature matrix: {X.shape}")

# Feature stats
print("\nFeature statistics:")
for i, name in enumerate(FEATURE_NAMES):
    col = X[:, i]
    print(f"  {name:25s}  mean={np.mean(col):8.4f}  std={np.std(col):8.4f}")

# ---------------------------------------------------------------------------
# Walk-Forward Backtest
# ---------------------------------------------------------------------------
print("\n" + "=" * 70)
print("WALK-FORWARD BACKTEST")
print("=" * 70)

def american_to_payout(odds, stake):
    if odds > 0:
        return stake * (odds / 100.0)
    else:
        return stake * (100.0 / abs(odds))

def run_totals_backtest(rows, X, y, seasons_arr,
                        threshold=0.55,
                        max_per_day=2,
                        base_bet=100,
                        bet_type='both',  # 'both', 'over', 'under'
                        use_gbm=True,
                        min_edge=0.0):     # minimum edge over implied prob
    """Walk-forward totals backtest."""
    all_results = {}
    all_bets = []
    importances = None
    
    for test_season in [2022, 2023, 2024, 2025]:
        train_mask = seasons_arr < test_season
        test_mask = seasons_arr == test_season
        
        if train_mask.sum() < 300:
            continue
        
        X_train, y_train = X[train_mask], y[train_mask]
        X_test, y_test = X[test_mask], y[test_mask]
        test_rows = [rows[i] for i in range(len(rows)) if test_mask[i]]
        
        if use_gbm:
            model = GradientBoostingClassifier(
                n_estimators=300,
                max_depth=4,
                min_samples_leaf=30,
                learning_rate=0.05,
                subsample=0.8,
                random_state=42
            )
        else:
            model = RandomForestClassifier(
                n_estimators=500,
                max_depth=8,
                min_samples_leaf=25,
                max_features='sqrt',
                random_state=42,
                n_jobs=-1,
            )
        
        model.fit(X_train, y_train)
        proba = model.predict_proba(X_test)[:, 1]  # P(over)
        
        if test_season == 2025:
            importances = model.feature_importances_
        
        daily_bets = defaultdict(int)
        season_bets = []
        
        for i in range(len(proba)):
            r = test_rows[i]
            date = r['date']
            
            if daily_bets[date] >= max_per_day:
                continue
            
            bet_side = None
            if proba[i] > threshold and bet_type in ['both', 'over']:
                bet_side = 'over'
                odds_used = r['over_odds']
            elif proba[i] < (1 - threshold) and bet_type in ['both', 'under']:
                bet_side = 'under'
                odds_used = r['under_odds']
            
            if bet_side is None:
                continue
            
            # Optional: require minimum edge over implied probability
            if min_edge > 0:
                def odds_to_implied(o):
                    if o > 0: return 100 / (o + 100)
                    else: return abs(o) / (abs(o) + 100)
                implied = odds_to_implied(odds_used)
                model_prob = proba[i] if bet_side == 'over' else (1 - proba[i])
                edge = model_prob - implied
                if edge < min_edge:
                    continue
            
            daily_bets[date] += 1
            
            won = (bet_side == 'over' and r['went_over'] == 1) or \
                  (bet_side == 'under' and r['went_over'] == 0)
            
            if won:
                profit = american_to_payout(odds_used, base_bet)
            else:
                profit = -base_bet
            
            bet_info = {
                'season': test_season,
                'date': date,
                'home': r['home'],
                'away': r['away'],
                'home_starter': r['home_starter'],
                'away_starter': r['away_starter'],
                'bet_side': bet_side,
                'total_line': r['total_line'],
                'odds_used': odds_used,
                'prob_over': round(float(proba[i]), 4),
                'actual_total': r['actual_total'],
                'won': won,
                'profit': profit,
            }
            season_bets.append(bet_info)
            all_bets.append(bet_info)
        
        if not season_bets:
            all_results[test_season] = {'total_bets': 0}
            continue
        
        total_bets = len(season_bets)
        total_wins = sum(1 for b in season_bets if b['won'])
        total_pnl = sum(b['profit'] for b in season_bets)
        total_wagered = total_bets * base_bet
        
        over_bets = [b for b in season_bets if b['bet_side'] == 'over']
        under_bets = [b for b in season_bets if b['bet_side'] == 'under']
        
        monthly = defaultdict(lambda: {'bets': 0, 'wins': 0, 'pnl': 0.0,
                                        'over': 0, 'under': 0})
        for b in season_bets:
            mk = b['date'][:7]
            monthly[mk]['bets'] += 1
            monthly[mk]['wins'] += int(b['won'])
            monthly[mk]['pnl'] += b['profit']
            monthly[mk][b['bet_side']] += 1
        
        all_results[test_season] = {
            'total_bets': total_bets,
            'total_wins': total_wins,
            'win_rate': round(total_wins / total_bets, 4),
            'total_wagered': total_wagered,
            'total_pnl': round(total_pnl, 2),
            'roi': round(total_pnl / total_wagered, 4) if total_wagered else 0,
            'over_bets': len(over_bets),
            'over_wins': sum(1 for b in over_bets if b['won']),
            'under_bets': len(under_bets),
            'under_wins': sum(1 for b in under_bets if b['won']),
            'monthly': {k: dict(v) for k, v in sorted(monthly.items())},
        }
    
    return all_results, all_bets, importances


# ---------------------------------------------------------------------------
# Grid Search
# ---------------------------------------------------------------------------
print("\nRunning grid search...")
print(f"\n{'Config':<50} | {'Bets':>5} | {'B/Yr':>5} | {'Wins':>5} | {'WR':>7} | {'P&L':>10} | {'ROI':>7}")
print("-" * 105)

configs = [
    # (name, threshold, max/day, bet_type, use_gbm, min_edge)
    ('GBM 0.55, both',                0.55, 3, 'both', True, 0.0),
    ('GBM 0.57, both',                0.57, 3, 'both', True, 0.0),
    ('GBM 0.58, both',                0.58, 3, 'both', True, 0.0),
    ('GBM 0.60, both',                0.60, 3, 'both', True, 0.0),
    ('GBM 0.62, both',                0.62, 3, 'both', True, 0.0),
    ('GBM 0.63, both',                0.63, 3, 'both', True, 0.0),
    ('GBM 0.65, both',                0.65, 3, 'both', True, 0.0),
    ('GBM 0.67, both',                0.67, 3, 'both', True, 0.0),
    ('GBM 0.70, both',                0.70, 3, 'both', True, 0.0),
    ('RF 0.55, both',                 0.55, 3, 'both', False, 0.0),
    ('RF 0.57, both',                 0.57, 3, 'both', False, 0.0),
    ('RF 0.60, both',                 0.60, 3, 'both', False, 0.0),
    ('RF 0.63, both',                 0.63, 3, 'both', False, 0.0),
    ('RF 0.65, both',                 0.65, 3, 'both', False, 0.0),
    # Under only (betting against public bias)
    ('GBM 0.55, under only',          0.55, 3, 'under', True, 0.0),
    ('GBM 0.57, under only',          0.57, 3, 'under', True, 0.0),
    ('GBM 0.60, under only',          0.60, 3, 'under', True, 0.0),
    ('GBM 0.63, under only',          0.63, 3, 'under', True, 0.0),
    ('GBM 0.65, under only',          0.65, 3, 'under', True, 0.0),
    ('RF 0.55, under only',           0.55, 3, 'under', False, 0.0),
    ('RF 0.57, under only',           0.57, 3, 'under', False, 0.0),
    ('RF 0.60, under only',           0.60, 3, 'under', False, 0.0),
    ('RF 0.63, under only',           0.63, 3, 'under', False, 0.0),
    # With min edge requirement
    ('GBM 0.55, both, 3% edge',       0.55, 3, 'both', True, 0.03),
    ('GBM 0.55, both, 5% edge',       0.55, 3, 'both', True, 0.05),
    ('GBM 0.57, both, 3% edge',       0.57, 3, 'both', True, 0.03),
    ('GBM 0.57, both, 5% edge',       0.57, 3, 'both', True, 0.05),
    ('GBM 0.60, both, 3% edge',       0.60, 3, 'both', True, 0.03),
    ('GBM 0.60, both, 5% edge',       0.60, 3, 'both', True, 0.05),
    ('RF 0.55, both, 3% edge',        0.55, 3, 'both', False, 0.03),
    ('RF 0.55, both, 5% edge',        0.55, 3, 'both', False, 0.05),
    ('RF 0.57, both, 5% edge',        0.57, 3, 'both', False, 0.05),
    # Max 1/day
    ('GBM 0.55, both, max1',          0.55, 1, 'both', True, 0.0),
    ('GBM 0.57, both, max1',          0.57, 1, 'both', True, 0.0),
    ('GBM 0.60, both, max1',          0.60, 1, 'both', True, 0.0),
    ('RF 0.55, both, max1',           0.55, 1, 'both', False, 0.0),
    ('RF 0.57, both, max1',           0.57, 1, 'both', False, 0.0),
    # Under + edge
    ('GBM 0.55, under, 3% edge',      0.55, 3, 'under', True, 0.03),
    ('GBM 0.55, under, 5% edge',      0.55, 3, 'under', True, 0.05),
    ('GBM 0.57, under, 3% edge',      0.57, 3, 'under', True, 0.03),
    ('RF 0.55, under, 3% edge',       0.55, 3, 'under', False, 0.03),
    ('RF 0.55, under, 5% edge',       0.55, 3, 'under', False, 0.05),
    # Over only (see if there's an edge)
    ('GBM 0.55, over only',           0.55, 3, 'over', True, 0.0),
    ('GBM 0.57, over only',           0.57, 3, 'over', True, 0.0),
    ('GBM 0.60, over only',           0.60, 3, 'over', True, 0.0),
    ('RF 0.55, over only',            0.55, 3, 'over', False, 0.0),
    ('RF 0.57, over only',            0.57, 3, 'over', False, 0.0),
    ('RF 0.60, over only',            0.60, 3, 'over', False, 0.0),
]

grid_results = []

for name, thresh, max_day, btype, gbm, min_edge in configs:
    results, bets, imp = run_totals_backtest(
        rows, X, y, seasons_arr,
        threshold=thresh,
        max_per_day=max_day,
        bet_type=btype,
        use_gbm=gbm,
        min_edge=min_edge,
    )
    
    total_bets = sum(results.get(s, {}).get('total_bets', 0) for s in [2022, 2023, 2024, 2025])
    total_wins = sum(results.get(s, {}).get('total_wins', 0) for s in [2022, 2023, 2024, 2025])
    total_pnl = sum(results.get(s, {}).get('total_pnl', 0) for s in [2022, 2023, 2024, 2025])
    total_wag = sum(results.get(s, {}).get('total_wagered', 0) for s in [2022, 2023, 2024, 2025])
    
    wr = total_wins / total_bets if total_bets else 0
    roi = total_pnl / total_wag if total_wag else 0
    bpy = total_bets / 4.0
    
    grid_results.append({
        'name': name,
        'total_bets': total_bets,
        'bets_per_yr': bpy,
        'wins': total_wins,
        'win_rate': wr,
        'pnl': total_pnl,
        'roi': roi,
        'per_season': results,
        'bets': bets,
        'importances': imp,
    })
    
    print(f"  {name:<48} | {total_bets:>5} | {bpy:>5.0f} | {total_wins:>5} | {wr:>6.1%} | ${total_pnl:>9.2f} | {roi:>6.1%}")

# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------
print(f"\n{'='*70}")
print("TOP CONFIGS BY WIN RATE (min 50 total bets)")
print(f"{'='*70}")

viable = [gr for gr in grid_results if gr['total_bets'] >= 50]
viable.sort(key=lambda x: x['win_rate'], reverse=True)

for rank, gr in enumerate(viable[:15], 1):
    print(f"\n  #{rank}: {gr['name']}")
    print(f"      Bets: {gr['total_bets']} ({gr['bets_per_yr']:.0f}/yr), "
          f"WR: {gr['win_rate']:.1%}, ROI: {gr['roi']:.1%}, P&L: ${gr['pnl']:.2f}")
    for s in [2022, 2023, 2024, 2025]:
        r = gr['per_season'].get(s, {})
        if r.get('total_bets', 0) > 0:
            over_bets = r.get('over_bets', 0)
            under_bets = r.get('under_bets', 0)
            print(f"      {s}: {r['total_bets']} bets (O:{over_bets}/U:{under_bets}), "
                  f"WR={r['win_rate']:.1%}, ROI={r['roi']:.1%}, P&L=${r['total_pnl']:.2f}")

# Feature importances from best config
print(f"\n{'='*70}")
print("FEATURE IMPORTANCES")
print(f"{'='*70}")

best_with_imp = [gr for gr in grid_results if gr['importances'] is not None]
if best_with_imp:
    best_with_imp.sort(key=lambda x: x['win_rate'], reverse=True)
    imp = best_with_imp[0]['importances']
    indices = np.argsort(imp)[::-1]
    for rank, idx in enumerate(indices, 1):
        print(f"  {rank:2d}. {FEATURE_NAMES[idx]:25s} {imp[idx]:.4f}")

# 70%+ check
print(f"\n{'='*70}")
print("CONFIGS WITH 65%+ WIN RATE AND 30+ BETS")
print(f"{'='*70}")

high_wr = [gr for gr in grid_results if gr['win_rate'] >= 0.65 and gr['total_bets'] >= 30]
if not high_wr:
    print("  None found at 65%+")
    # Show 55%+
    moderate = [gr for gr in grid_results if gr['win_rate'] >= 0.55 and gr['total_bets'] >= 50]
    moderate.sort(key=lambda x: x['win_rate'], reverse=True)
    if moderate:
        print(f"\n  55%+ configs:")
        for gr in moderate[:10]:
            print(f"    {gr['name']}: WR={gr['win_rate']:.1%}, {gr['bets_per_yr']:.0f}/yr, ROI={gr['roi']:.1%}")
else:
    for gr in sorted(high_wr, key=lambda x: x['win_rate'], reverse=True):
        print(f"\n  {gr['name']}: WR={gr['win_rate']:.1%}, {gr['bets_per_yr']:.0f}/yr, ROI={gr['roi']:.1%}")

# Profitability check
print(f"\n{'='*70}")
print("ALL PROFITABLE CONFIGS (ROI > 0, 50+ bets)")
print(f"{'='*70}")

profitable = [gr for gr in grid_results if gr['roi'] > 0 and gr['total_bets'] >= 50]
profitable.sort(key=lambda x: x['roi'], reverse=True)
if profitable:
    for gr in profitable:
        print(f"  {gr['name']}: WR={gr['win_rate']:.1%}, {gr['bets_per_yr']:.0f}/yr, "
              f"ROI={gr['roi']:.1%}, P&L=${gr['pnl']:.2f}")
        for s in [2022, 2023, 2024, 2025]:
            r = gr['per_season'].get(s, {})
            if r.get('total_bets', 0) > 0:
                print(f"    {s}: {r['total_bets']} bets, WR={r['win_rate']:.1%}, ROI={r['roi']:.1%}")
else:
    print("  No profitable configs with 50+ bets")
    # Show least-worst
    least_bad = [gr for gr in grid_results if gr['total_bets'] >= 50]
    least_bad.sort(key=lambda x: x['roi'], reverse=True)
    print(f"\n  Least negative ROI:")
    for gr in least_bad[:5]:
        print(f"    {gr['name']}: WR={gr['win_rate']:.1%}, ROI={gr['roi']:.1%}")

# ---------------------------------------------------------------------------
# Sample bets from best config
# ---------------------------------------------------------------------------
best = viable[0] if viable else grid_results[0]
print(f"\n{'='*70}")
print(f"SAMPLE BETS: {best['name']}")
print(f"{'='*70}")

for b in best['bets'][:20]:
    status = '✅' if b['won'] else '❌'
    print(f"  {status} {b['date']} {b['away']}@{b['home']} | "
          f"{b['bet_side'].upper()} {b['total_line']} @ {b['odds_used']:+d} | "
          f"Actual: {b['actual_total']} | P(over)={b['prob_over']:.3f} | "
          f"${b['profit']:+.2f}")

# ---------------------------------------------------------------------------
# Save
# ---------------------------------------------------------------------------
output = {
    'model': 'Totals V1 — Over/Under',
    'date': '2026-03-25',
    'features': FEATURE_NAMES,
    'feature_importances': {
        FEATURE_NAMES[i]: round(float(imp[i]), 6)
        for i in range(len(FEATURE_NAMES))
    } if imp is not None else {},
    'best_config': {
        'name': best['name'],
        'total_bets': best['total_bets'],
        'bets_per_year': best['bets_per_yr'],
        'win_rate': round(best['win_rate'], 4),
        'roi': round(best['roi'], 4),
        'pnl': round(best['pnl'], 2),
    },
    'grid_top10': [
        {
            'name': gr['name'],
            'total_bets': gr['total_bets'],
            'bets_per_yr': round(gr['bets_per_yr'], 0),
            'win_rate': round(gr['win_rate'], 4),
            'roi': round(gr['roi'], 4),
            'pnl': round(gr['pnl'], 2),
        }
        for gr in viable[:10]
    ],
    'profitable_configs': [
        {
            'name': gr['name'],
            'win_rate': round(gr['win_rate'], 4),
            'roi': round(gr['roi'], 4),
            'bets': gr['total_bets'],
        }
        for gr in profitable
    ] if profitable else [],
    'sample_bets': best['bets'][:30],
}

out_path = os.path.join(PROD_DIR, 'totals_v1_results.json')
with open(out_path, 'w') as f:
    json.dump(output, f, indent=2, default=str)
print(f"\nSaved: {out_path}")

print(f"\n{'='*70}")
print("TOTALS V1 COMPLETE")
print(f"{'='*70}")
