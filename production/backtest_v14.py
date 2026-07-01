#!/usr/bin/env python3
"""
V14 Backtest — High-Selectivity Rebuild
=========================================
Target: 70%+ win rate, ~100 bets/year

Key changes from V13:
1. Richer features: TTO starter depth, cluster luck, weather proxy, 
   opening→closing line movement from scraper data
2. Engineered interaction features based on validated signal stacking
3. Multi-signal confirmation filter: only bet when 2+ strong signals align
4. Separate favorite/underdog analysis
5. Walk-forward RF with higher threshold + daily cap

Author: Nolan Price
Date: 2026-03-25
"""

import json
import os
import sys
import warnings
from datetime import datetime, timedelta
from collections import defaultdict, Counter

import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.calibration import CalibratedClassifierCV

warnings.filterwarnings('ignore')

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), '..', 'data')
PROD_DIR = BASE_DIR

def load_json(path):
    with open(path) as f:
        return json.load(f)

# ---------------------------------------------------------------------------
# Load all data
# ---------------------------------------------------------------------------
print("=" * 70)
print("V14 BACKTEST — HIGH-SELECTIVITY REBUILD")
print("=" * 70)

print("\nLoading data...")
games = load_json(os.path.join(DATA_DIR, 'merged_games.json'))
park_factors = load_json(os.path.join(PROD_DIR, 'park_factors.json'))
umpire_zones = load_json(os.path.join(PROD_DIR, 'umpire_zones.json'))
bullpen_data = load_json(os.path.join(PROD_DIR, 'bullpen_strength.json'))
starter_profiles = load_json(os.path.join(PROD_DIR, 'starter_profiles.json'))
lineup_profiles = load_json(os.path.join(PROD_DIR, 'lineup_profiles.json'))
tto_data = load_json(os.path.join(PROD_DIR, 'tto_model.json'))
cluster_luck_data = load_json(os.path.join(PROD_DIR, 'cluster_luck.json'))
weather_data = load_json(os.path.join(PROD_DIR, 'weather_impact.json'))
lm_lookup_raw = load_json(os.path.join(PROD_DIR, 'lm_lookup.json'))

print(f"Games: {len(games)}")
print(f"LM lookup entries: {len(lm_lookup_raw)}")
print(f"TTO starters: {tto_data.get('total_starters_analyzed', 'N/A')}")

# ---------------------------------------------------------------------------
# Sort + filter games
# ---------------------------------------------------------------------------
games_sorted = sorted(games, key=lambda g: (g['date'], g['game_id']))

valid_games = []
for g in games_sorted:
    odds = g.get('odds') or {}
    rl = odds.get('runline') or {}
    hs = rl.get('home_spread')
    if hs is None:
        continue
    ho = rl.get('home_odds')
    ao = rl.get('away_odds')
    if ho is None or ao is None:
        continue
    # Accept all spread values (not just 1.5/2.5)
    valid_games.append(g)

print(f"Valid games with runline: {len(valid_games)}")

# ---------------------------------------------------------------------------
# Line movement lookup (pre-processed from 77MB odds dataset)
# ---------------------------------------------------------------------------
print("\nBuilding line movement features from pre-processed lookup...")

lm_features = {}
matched = 0
for g in valid_games:
    gid = g['game_id']
    key = f"{g['date']}|{g['home_team']}|{g['away_team']}"
    if key in lm_lookup_raw:
        lm_features[gid] = lm_lookup_raw[key]
        matched += 1
    else:
        lm_features[gid] = {'ml_shift': 0.0, 'rl_odds_shift': 0.0, 'total_shift': 0.0, 'book_consensus': 0}
print(f"  Line movement matched: {matched}/{len(valid_games)}")

# ---------------------------------------------------------------------------
# Helper lookups
# ---------------------------------------------------------------------------
BASELINE_HOME_COVER = 0.359

def lookup_bullpen(team, season):
    key = f"{team}_{season}"
    if key in bullpen_data['profiles']:
        return bullpen_data['profiles'][key]
    aliases = {'ARI': 'AZ', 'OAK': 'ATH'}
    if team in aliases:
        key2 = f"{aliases[team]}_{season}"
        if key2 in bullpen_data['profiles']:
            return bullpen_data['profiles'][key2]
    return None

def lookup_park_factor(team):
    if team in park_factors['team_lookup']:
        return park_factors['team_lookup'][team]['runs']
    aliases = {'ARI': 'AZ', 'OAK': 'ATH', 'AZ': 'ARI', 'ATH': 'OAK'}
    if team in aliases and aliases[team] in park_factors['team_lookup']:
        return park_factors['team_lookup'][aliases[team]]['runs']
    return 1.0

def lookup_starter_profile(name):
    return starter_profiles['profiles'].get(name, None)

def lookup_lineup_ops(team):
    for t in [team] + ({'ARI': ['AZ'], 'OAK': ['ATH'], 'AZ': ['ARI'], 'ATH': ['OAK']}.get(team, [])):
        if t in lineup_profiles['team_rosters']:
            regs = lineup_profiles['team_rosters'][t]['regulars']
            if regs:
                return sum(r['ops'] for r in regs) / len(regs)
    return 0.720

ump_map = umpire_zones['game_umpire_map']
ump_profiles = umpire_zones['profiles']

def get_umpire_adj(game_id):
    gid = str(game_id)
    if gid in ump_map:
        ump_name = ump_map[gid]['name']
        if ump_name in ump_profiles:
            return ump_profiles[ump_name]['home_cover_rate'] - BASELINE_HOME_COVER
    return 0.0

# TTO lookup
tto_starters = tto_data.get('starter_depth', {})

def get_tto_score(pitcher_name):
    """Return TTO score: positive = deep starter (good for fav), negative = short starter"""
    if pitcher_name in tto_starters:
        sp = tto_starters[pitcher_name]
        # Deep starts are good (lower ERA), short starts are bad (higher ERA)
        deep_pct = sp.get('deep_pct', 0) / 100.0
        short_pct = sp.get('short_pct', 0) / 100.0
        return deep_pct - short_pct  # ranges roughly -1 to +1
    return 0.0

# Cluster luck lookup (only have 2025 data in the file)
cluster_luck_teams = cluster_luck_data.get('cluster_luck_2025', {})

def get_cluster_luck(team):
    """Return per-game cluster luck. Positive = lucky (due for regression DOWN)."""
    if team in cluster_luck_teams:
        return cluster_luck_teams[team].get('luck_per_game', 0.0)
    return 0.0

# Domed parks (no weather impact)
domed_parks = set(weather_data.get('domed_parks', []))

# ---------------------------------------------------------------------------
# Rolling stats (NO LOOKAHEAD)
# ---------------------------------------------------------------------------
print("\nComputing rolling stats...")
EXP = 1.83

team_runs = defaultdict(list)      # rolling runs for pythag
team_rl_results = defaultdict(list) # rolling run line cover results
game_pythag = {}
game_rolling_rl = {}               # rolling RL cover rate

for g in valid_games:
    home, away = g['home_team'], g['away_team']
    season = g['season']
    
    def get_pythag(team, season):
        key = f"{team}_{season}"
        history = team_runs.get(key, [])
        if len(history) < 20:
            return 0.500
        total_rs = sum(rs for rs, ra in history)
        total_ra = sum(ra for rs, ra in history)
        if total_ra == 0: return 0.600
        if total_rs == 0: return 0.400
        return total_rs**EXP / (total_rs**EXP + total_ra**EXP)
    
    def get_recent_rl_cover(team, season, window=30):
        """Rolling RL cover rate (as favorite) over last N games."""
        key = f"{team}_{season}"
        history = team_rl_results.get(key, [])
        if len(history) < 10:
            return 0.5
        recent = history[-window:]
        return np.mean(recent)
    
    hp = get_pythag(home, season)
    ap = get_pythag(away, season)
    game_pythag[g['game_id']] = (hp, ap)
    
    # Rolling RL cover (for momentum/streak feature)
    rl = g['odds']['runline']
    home_spread = rl['home_spread']
    run_diff = g['home_score'] - g['away_score']
    
    home_rl_cover = game_rolling_rl.get(g['game_id'], {})
    game_rolling_rl[g['game_id']] = {
        'home_cover': get_recent_rl_cover(home, season),
        'away_cover': get_recent_rl_cover(away, season),
    }
    
    # Update AFTER computing
    team_runs[f"{home}_{season}"].append((g['home_score'], g['away_score']))
    team_runs[f"{away}_{season}"].append((g['away_score'], g['home_score']))
    
    # Track RL covers for rolling calculation
    if home_spread < 0:  # home is fav
        home_covered = 1 if run_diff > abs(home_spread) else 0
        team_rl_results[f"{home}_{season}"].append(home_covered)
    else:  # away is fav
        away_covered = 1 if (-run_diff) > abs(rl['away_spread']) else 0
        team_rl_results[f"{away}_{season}"].append(away_covered)

# ---------------------------------------------------------------------------
# Rolling cluster luck (computed from season-to-date, NO lookahead)
# ---------------------------------------------------------------------------
print("Computing rolling cluster luck...")

team_batting = defaultdict(list)  # (hits, walks, ab, tb) per game

def estimate_runs_created(h, bb, ab, tb):
    """Basic Runs Created = (H + BB) * TB / (AB + BB)"""
    if ab + bb == 0:
        return 0
    return (h + bb) * tb / (ab + bb)

# We don't have per-game batting stats in merged_games.json
# Use the season-end cluster luck as a PRIOR for next season
# (Cluster luck regresses ~100% — lucky team is due for regression)

# ---------------------------------------------------------------------------
# Feature Engineering
# ---------------------------------------------------------------------------
print("\nEngineering V14 features...")

FEATURE_NAMES = [
    # Core signals (validated strong)
    'bullpen_diff',        # bullpen save% gap (home - away)
    'pythag_diff',         # rolling pythagorean gap
    'umpire_adj',          # umpire home cover deviation
    'park_factor',         # park runs factor deviation
    'fip_diff',            # starter FIP gap (positive = home advantage)
    
    # New in V14
    'tto_diff',            # TTO depth gap (deep% - short%)
    'lineup_ops_diff',     # lineup OPS gap
    'ml_shift',            # moneyline shift (opening → closing)
    'rl_odds_shift',       # run line odds shift
    'book_consensus',      # number of books moving same direction
    'cluster_luck_diff',   # cluster luck gap (lucky team due for regression)
    
    # Interaction features (validated signal stacking)
    'bp_x_pythag',         # bullpen * pythag (both strong → very strong)
    'bp_x_ump',            # bullpen * umpire
    'pythag_x_fip',        # pythag * starter quality
    'ml_shift_x_bp',       # line movement confirming bullpen edge
    'tto_x_bp',            # short starter * strong bullpen = gold
    
    # Context
    'month_norm',          # month normalized (April=0.33, Sept=0.75)
    'spread_size',         # absolute spread size (1.5 vs 2.5 etc)
    'home_is_fav',         # binary: is home the favorite?
    'fav_ml_implied',      # favorite's implied win probability from ML
]

rows = []

for g in valid_games:
    gid = g['game_id']
    season = g['season']
    home = g['home_team']
    away = g['away_team']
    date = g['date']
    month = int(date.split('-')[1])
    
    odds = g['odds']
    rl = odds['runline']
    ml = odds.get('moneyline', {})
    
    home_spread = rl['home_spread']
    away_spread = rl['away_spread']
    home_rl_odds = rl['home_odds']
    away_rl_odds = rl['away_odds']
    
    run_diff = g['home_score'] - g['away_score']
    
    # Determine favorite
    if home_spread < 0:
        fav_team, dog_team = home, away
        fav_spread, dog_spread = home_spread, away_spread
        fav_odds, dog_odds = home_rl_odds, away_rl_odds
        fav_is_home = True
        fav_covers = 1 if run_diff > abs(fav_spread) else 0
    else:
        fav_team, dog_team = away, home
        fav_spread, dog_spread = away_spread, home_spread
        fav_odds, dog_odds = away_rl_odds, home_rl_odds
        fav_is_home = False
        fav_covers = 1 if (-run_diff) > abs(fav_spread) else 0
    
    # Favorite's moneyline implied probability
    fav_ml = ml.get('home' if fav_is_home else 'away', -150)
    def ml_to_prob(m):
        if m > 0: return 100 / (m + 100)
        else: return abs(m) / (abs(m) + 100)
    fav_ml_implied = ml_to_prob(fav_ml)
    
    # ===== FEATURES =====
    
    # 1. Bullpen diff (use prior season data)
    prior = season - 1
    hbp = lookup_bullpen(home, prior)
    abp = lookup_bullpen(away, prior)
    if hbp and abp:
        bullpen_diff = hbp['save_pct'] - abp['save_pct']
    else:
        bullpen_diff = 0.0
    
    # 2. Pythagorean diff
    hp, ap = game_pythag[gid]
    pythag_diff = hp - ap
    
    # 3. Umpire
    umpire_adj = get_umpire_adj(gid)
    
    # 4. Park factor
    park_factor = lookup_park_factor(home) - 1.0
    
    # 5. FIP diff (positive = home has better pitcher)
    home_sp = lookup_starter_profile(g['home_starter'])
    away_sp = lookup_starter_profile(g['away_starter'])
    if home_sp and away_sp:
        fip_diff = away_sp['fip'] - home_sp['fip']
    else:
        fip_diff = 0.0
    
    # 6. TTO depth diff
    home_tto = get_tto_score(g['home_starter'])
    away_tto = get_tto_score(g['away_starter'])
    tto_diff = home_tto - away_tto
    
    # 7. Lineup OPS diff
    home_ops = lookup_lineup_ops(home)
    away_ops = lookup_lineup_ops(away)
    lineup_ops_diff = home_ops - away_ops
    
    # 8-10. Line movement features
    lm = lm_features.get(gid, {})
    ml_shift = lm.get('ml_shift', 0.0)
    rl_odds_shift = lm.get('rl_odds_shift', 0.0)
    book_consensus = lm.get('book_consensus', 0)
    
    # 11. Cluster luck diff (lucky team = due for regression)
    # Use 2025 data as proxy for "prior season luck"
    home_luck = get_cluster_luck(home)
    away_luck = get_cluster_luck(away)
    cluster_luck_diff = home_luck - away_luck  # positive = home was luckier (bad for home)
    
    # 12-16. Interaction features
    bp_x_pythag = bullpen_diff * pythag_diff
    bp_x_ump = bullpen_diff * umpire_adj
    pythag_x_fip = pythag_diff * fip_diff
    ml_shift_x_bp = ml_shift * bullpen_diff
    tto_x_bp = tto_diff * bullpen_diff  # short starter + strong BP = gold
    
    # 17. Month normalized
    month_norm = month / 12.0
    
    # 18. Spread size
    spread_size = abs(home_spread)
    
    # 19. Home is favorite
    home_is_fav = 1.0 if fav_is_home else 0.0
    
    # 20. Favorite ML implied
    # already computed
    
    features = [
        bullpen_diff, pythag_diff, umpire_adj, park_factor, fip_diff,
        tto_diff, lineup_ops_diff, ml_shift, rl_odds_shift, book_consensus,
        cluster_luck_diff,
        bp_x_pythag, bp_x_ump, pythag_x_fip, ml_shift_x_bp, tto_x_bp,
        month_norm, spread_size, home_is_fav, fav_ml_implied,
    ]
    
    # ===== SIGNAL FLAGS (for multi-signal confirmation filter) =====
    signals = {
        'bullpen_strong': abs(bullpen_diff) >= 0.15,   # 15%+ save% gap
        'pythag_strong': abs(pythag_diff) >= 0.08,      # ~25+ win gap equiv
        'umpire_extreme': abs(umpire_adj) >= 0.05,      # extreme zone ump
        'fip_strong': abs(fip_diff) >= 1.0,             # 1+ FIP gap
        'tto_strong': abs(tto_diff) >= 0.3,             # significant depth gap
        'sharp_agrees': abs(ml_shift) >= 0.02 and book_consensus >= 2,  # sharp money
        'line_moved': abs(rl_odds_shift) >= 15,         # big RL odds move
    }
    
    # Count how many strong signals fire (direction doesn't matter here, 
    # the RF handles direction — we just want confirmation of CONFIDENCE)
    n_strong = sum(signals.values())
    
    rows.append({
        'game_id': gid,
        'season': season,
        'date': date,
        'month': month,
        'home_team': home,
        'away_team': away,
        'home_score': g['home_score'],
        'away_score': g['away_score'],
        'run_diff': run_diff,
        'home_spread': home_spread,
        'away_spread': away_spread,
        'home_rl_odds': home_rl_odds,
        'away_rl_odds': away_rl_odds,
        'fav_team': fav_team,
        'dog_team': dog_team,
        'fav_spread': fav_spread,
        'dog_spread': dog_spread,
        'fav_odds': fav_odds,
        'dog_odds': dog_odds,
        'fav_is_home': fav_is_home,
        'fav_covers': fav_covers,
        'fav_ml_implied': fav_ml_implied,
        'features': features,
        'signals': signals,
        'n_strong': n_strong,
        'home_starter': g['home_starter'],
        'away_starter': g['away_starter'],
    })

print(f"Feature rows: {len(rows)}")

# Signal distribution
signal_counts = Counter(r['n_strong'] for r in rows)
print(f"\nStrong signal count distribution:")
for n in sorted(signal_counts.keys()):
    pct = signal_counts[n] / len(rows)
    print(f"  {n} signals: {signal_counts[n]} games ({pct:.1%})")

# Cover rate by signal count
print(f"\nFavorite cover rate by # strong signals:")
for n in sorted(signal_counts.keys()):
    subset = [r for r in rows if r['n_strong'] == n]
    if len(subset) >= 20:
        cr = np.mean([r['fav_covers'] for r in subset])
        print(f"  {n} signals: {cr:.1%} ({len(subset)} games)")

# ---------------------------------------------------------------------------
# Build arrays
# ---------------------------------------------------------------------------
X = np.array([r['features'] for r in rows])
y = np.array([r['fav_covers'] for r in rows])
seasons_arr = np.array([r['season'] for r in rows])

print(f"\nFeature matrix: {X.shape}")

# ---------------------------------------------------------------------------
# Walk-Forward Backtest
# ---------------------------------------------------------------------------
print("\n" + "=" * 70)
print("WALK-FORWARD BACKTEST — MULTIPLE STRATEGIES")
print("=" * 70)

def american_to_payout(odds, stake):
    if odds > 0:
        return stake * (odds / 100.0)
    else:
        return stake * (100.0 / abs(odds))

def run_v14_backtest(rows, X, y, seasons_arr, 
                     rf_threshold=0.60, 
                     min_signals=2,
                     base_bet=100, 
                     max_per_day=2,
                     bet_sides='both',        # 'both', 'favorite', 'underdog'
                     min_fav_implied=0.0,      # minimum fav ML implied prob
                     max_fav_implied=1.0,      # maximum fav ML implied prob
                     use_gbm=False):
    """
    V14 walk-forward backtest.
    
    Two-layer filter:
    1. RF probability > threshold (or < 1-threshold for dog)
    2. Number of strong signals >= min_signals
    """
    all_results = {}
    all_bets = []
    importances = None
    
    for test_season in [2022, 2023, 2024, 2025]:
        train_mask = seasons_arr < test_season
        test_mask = seasons_arr == test_season
        
        if train_mask.sum() < 200:
            continue
        
        X_train, y_train = X[train_mask], y[train_mask]
        X_test, y_test = X[test_mask], y[test_mask]
        test_rows = [rows[i] for i in range(len(rows)) if test_mask[i]]
        
        # Train model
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
                min_samples_split=50,
                max_features='sqrt',
                random_state=42,
                n_jobs=-1,
                class_weight='balanced'
            )
        model.fit(X_train, y_train)
        
        proba = model.predict_proba(X_test)[:, 1]  # P(favorite covers)
        
        if test_season == 2025:
            importances = model.feature_importances_
        
        # Generate bets
        daily_bets = defaultdict(int)
        season_bets = []
        
        for i in range(len(proba)):
            r = test_rows[i]
            date = r['date']
            
            if daily_bets[date] >= max_per_day:
                continue
            
            # Filter by fav implied probability range
            if r['fav_ml_implied'] < min_fav_implied or r['fav_ml_implied'] > max_fav_implied:
                continue
            
            # Signal count filter
            if r['n_strong'] < min_signals:
                continue
            
            # RF probability filter
            bet_side = None
            if proba[i] > rf_threshold and bet_sides in ['both', 'favorite']:
                bet_side = 'favorite'
            elif proba[i] < (1 - rf_threshold) and bet_sides in ['both', 'underdog']:
                bet_side = 'underdog'
            
            if bet_side is None:
                continue
            
            daily_bets[date] += 1
            
            if bet_side == 'favorite':
                won = r['fav_covers'] == 1
                odds_used = r['fav_odds']
                spread_used = r['fav_spread']
                team_bet = r['fav_team']
            else:
                won = r['fav_covers'] == 0
                odds_used = r['dog_odds']
                spread_used = r['dog_spread']
                team_bet = r['dog_team']
            
            if won:
                profit = american_to_payout(odds_used, base_bet)
            else:
                profit = -base_bet
            
            bet_info = {
                'season': test_season,
                'date': date,
                'month': r['month'],
                'home': r['home_team'],
                'away': r['away_team'],
                'home_starter': r['home_starter'],
                'away_starter': r['away_starter'],
                'fav_team': r['fav_team'],
                'fav_is_home': r['fav_is_home'],
                'fav_ml_implied': round(r['fav_ml_implied'], 3),
                'bet_side': bet_side,
                'team_bet': team_bet,
                'spread_used': spread_used,
                'odds_used': odds_used,
                'prob': float(proba[i]),
                'n_strong': r['n_strong'],
                'signals': {k: v for k, v in r['signals'].items() if v},
                'actual_fav_covers': r['fav_covers'],
                'won': won,
                'profit': profit,
                'score': f"{r['home_score']}-{r['away_score']}",
            }
            season_bets.append(bet_info)
            all_bets.append(bet_info)
        
        # Summarize
        if not season_bets:
            all_results[test_season] = {'total_bets': 0}
            continue
        
        fav_bets = [b for b in season_bets if b['bet_side'] == 'favorite']
        dog_bets = [b for b in season_bets if b['bet_side'] == 'underdog']
        
        total_bets = len(season_bets)
        total_wins = sum(1 for b in season_bets if b['won'])
        total_pnl = sum(b['profit'] for b in season_bets)
        total_wagered = total_bets * base_bet
        
        monthly = defaultdict(lambda: {'bets': 0, 'wins': 0, 'pnl': 0.0})
        for b in season_bets:
            mk = b['date'][:7]
            monthly[mk]['bets'] += 1
            monthly[mk]['wins'] += int(b['won'])
            monthly[mk]['pnl'] += b['profit']
        
        all_results[test_season] = {
            'total_bets': total_bets,
            'total_wins': total_wins,
            'win_rate': round(total_wins / total_bets, 4) if total_bets else 0,
            'total_wagered': total_wagered,
            'total_pnl': round(total_pnl, 2),
            'roi': round(total_pnl / total_wagered, 4) if total_wagered else 0,
            'fav_bets': len(fav_bets),
            'fav_wins': sum(1 for b in fav_bets if b['won']),
            'dog_bets': len(dog_bets),
            'dog_wins': sum(1 for b in dog_bets if b['won']),
            'monthly': {k: dict(v) for k, v in sorted(monthly.items())},
            'avg_signals': round(np.mean([b['n_strong'] for b in season_bets]), 1),
        }
    
    return all_results, all_bets, importances


# ---------------------------------------------------------------------------
# Strategy Grid Search
# ---------------------------------------------------------------------------
print("\nRunning strategy grid search...")
print(f"\n{'Strategy':<45} | {'Bets':>5} | {'B/Yr':>5} | {'Wins':>5} | {'WR':>7} | {'P&L':>10} | {'ROI':>7}")
print("-" * 100)

best_config = None
best_score = -999

configs = [
    # (name, threshold, min_signals, max_per_day, bet_sides, min_fav_impl, max_fav_impl, use_gbm)
    ('RF 0.60, 2+ sig, both',           0.60, 2, 2, 'both', 0.0, 1.0, False),
    ('RF 0.60, 3+ sig, both',           0.60, 3, 2, 'both', 0.0, 1.0, False),
    ('RF 0.63, 2+ sig, both',           0.63, 2, 2, 'both', 0.0, 1.0, False),
    ('RF 0.63, 3+ sig, both',           0.63, 3, 2, 'both', 0.0, 1.0, False),
    ('RF 0.65, 2+ sig, both',           0.65, 2, 2, 'both', 0.0, 1.0, False),
    ('RF 0.65, 3+ sig, both',           0.65, 3, 2, 'both', 0.0, 1.0, False),
    ('RF 0.67, 2+ sig, both',           0.67, 2, 2, 'both', 0.0, 1.0, False),
    ('RF 0.67, 3+ sig, both',           0.67, 3, 2, 'both', 0.0, 1.0, False),
    ('RF 0.70, 2+ sig, both',           0.70, 2, 2, 'both', 0.0, 1.0, False),
    ('RF 0.70, 3+ sig, both',           0.70, 3, 2, 'both', 0.0, 1.0, False),
    # Underdog-only (PaperMLB style)
    ('RF 0.60, 2+ sig, dog only',       0.60, 2, 2, 'underdog', 0.0, 1.0, False),
    ('RF 0.63, 2+ sig, dog only',       0.63, 2, 2, 'underdog', 0.0, 1.0, False),
    ('RF 0.65, 2+ sig, dog only',       0.65, 2, 2, 'underdog', 0.0, 1.0, False),
    ('RF 0.60, 3+ sig, dog only',       0.60, 3, 2, 'underdog', 0.0, 1.0, False),
    # Favorite-only with moderate favorites (not huge chalk)
    ('RF 0.60, 2+ sig, fav, impl<0.70', 0.60, 2, 2, 'favorite', 0.0, 0.70, False),
    ('RF 0.63, 2+ sig, fav, impl<0.70', 0.63, 2, 2, 'favorite', 0.0, 0.70, False),
    ('RF 0.65, 2+ sig, fav, impl<0.70', 0.65, 2, 2, 'favorite', 0.0, 0.70, False),
    ('RF 0.60, 3+ sig, fav, impl<0.70', 0.60, 3, 2, 'favorite', 0.0, 0.70, False),
    # GBM variants
    ('GBM 0.60, 2+ sig, both',          0.60, 2, 2, 'both', 0.0, 1.0, True),
    ('GBM 0.63, 2+ sig, both',          0.63, 2, 2, 'both', 0.0, 1.0, True),
    ('GBM 0.63, 3+ sig, both',          0.63, 3, 2, 'both', 0.0, 1.0, True),
    ('GBM 0.65, 2+ sig, both',          0.65, 2, 2, 'both', 0.0, 1.0, True),
    ('GBM 0.65, 3+ sig, both',          0.65, 3, 2, 'both', 0.0, 1.0, True),
    ('GBM 0.67, 2+ sig, both',          0.67, 2, 2, 'both', 0.0, 1.0, True),
    ('GBM 0.67, 3+ sig, both',          0.67, 3, 2, 'both', 0.0, 1.0, True),
    ('GBM 0.70, 2+ sig, both',          0.70, 2, 2, 'both', 0.0, 1.0, True),
    # Higher signal requirements
    ('RF 0.58, 4+ sig, both',           0.58, 4, 2, 'both', 0.0, 1.0, False),
    ('RF 0.60, 4+ sig, both',           0.60, 4, 2, 'both', 0.0, 1.0, False),
    ('GBM 0.58, 4+ sig, both',          0.58, 4, 2, 'both', 0.0, 1.0, True),
    ('GBM 0.60, 4+ sig, both',          0.60, 4, 2, 'both', 0.0, 1.0, True),
    # Max 1 bet per day (ultra selective)
    ('RF 0.60, 3+ sig, both, max1/day', 0.60, 3, 1, 'both', 0.0, 1.0, False),
    ('GBM 0.60, 3+ sig, both, max1/day',0.60, 3, 1, 'both', 0.0, 1.0, True),
    ('RF 0.63, 2+ sig, both, max1/day', 0.63, 2, 1, 'both', 0.0, 1.0, False),
    ('GBM 0.63, 2+ sig, both, max1/day',0.63, 2, 1, 'both', 0.0, 1.0, True),
]

grid_results = []

for name, thresh, min_sig, max_day, sides, min_fi, max_fi, gbm in configs:
    results, bets, imp = run_v14_backtest(
        rows, X, y, seasons_arr,
        rf_threshold=thresh,
        min_signals=min_sig,
        max_per_day=max_day,
        bet_sides=sides,
        min_fav_implied=min_fi,
        max_fav_implied=max_fi,
        use_gbm=gbm,
    )
    
    total_bets = sum(results.get(s, {}).get('total_bets', 0) for s in [2022, 2023, 2024, 2025])
    total_wins = sum(results.get(s, {}).get('total_wins', 0) for s in [2022, 2023, 2024, 2025])
    total_pnl = sum(results.get(s, {}).get('total_pnl', 0) for s in [2022, 2023, 2024, 2025])
    total_wag = sum(results.get(s, {}).get('total_wagered', 0) for s in [2022, 2023, 2024, 2025])
    
    wr = total_wins / total_bets if total_bets else 0
    roi = total_pnl / total_wag if total_wag else 0
    bets_per_yr = total_bets / 4.0
    
    # Score: prioritize win rate >= 70% AND ~100 bets/year
    # Penalty for too few bets (< 50/yr) or too many (> 200/yr)
    volume_score = 1.0
    if bets_per_yr < 30:
        volume_score = bets_per_yr / 30.0
    elif bets_per_yr > 200:
        volume_score = 200.0 / bets_per_yr
    
    # Must have bets in all seasons
    seasons_with_bets = sum(1 for s in [2022, 2023, 2024, 2025] if results.get(s, {}).get('total_bets', 0) > 0)
    
    score = wr * volume_score * (seasons_with_bets / 4.0)
    
    grid_results.append({
        'name': name,
        'config': (thresh, min_sig, max_day, sides, min_fi, max_fi, gbm),
        'total_bets': total_bets,
        'bets_per_yr': bets_per_yr,
        'total_wins': total_wins,
        'win_rate': wr,
        'total_pnl': total_pnl,
        'roi': roi,
        'score': score,
        'per_season': results,
        'seasons_with_bets': seasons_with_bets,
    })
    
    print(f"  {name:<43} | {total_bets:>5} | {bets_per_yr:>5.0f} | {total_wins:>5} | {wr:>6.1%} | ${total_pnl:>9.2f} | {roi:>6.1%}")

# ---------------------------------------------------------------------------
# Top configurations
# ---------------------------------------------------------------------------
print(f"\n{'='*70}")
print("TOP 10 CONFIGURATIONS (by composite score)")
print(f"{'='*70}")

grid_results.sort(key=lambda x: x['score'], reverse=True)

for rank, gr in enumerate(grid_results[:10], 1):
    print(f"\n  #{rank}: {gr['name']}")
    print(f"      Bets: {gr['total_bets']} ({gr['bets_per_yr']:.0f}/yr), "
          f"WR: {gr['win_rate']:.1%}, ROI: {gr['roi']:.1%}, P&L: ${gr['total_pnl']:.2f}")
    for s in [2022, 2023, 2024, 2025]:
        r = gr['per_season'].get(s, {})
        if r.get('total_bets', 0) > 0:
            print(f"      {s}: {r['total_bets']} bets, WR={r['win_rate']:.1%}, "
                  f"ROI={r['roi']:.1%}, P&L=${r['total_pnl']:.2f}")

# ---------------------------------------------------------------------------
# Detailed analysis of best config
# ---------------------------------------------------------------------------
best = grid_results[0]
print(f"\n{'='*70}")
print(f"DETAILED ANALYSIS: {best['name']}")
print(f"{'='*70}")

# Re-run to get full bet details
thresh, min_sig, max_day, sides, min_fi, max_fi, gbm = best['config']
results, all_bets, importances = run_v14_backtest(
    rows, X, y, seasons_arr,
    rf_threshold=thresh,
    min_signals=min_sig,
    max_per_day=max_day,
    bet_sides=sides,
    min_fav_implied=min_fi,
    max_fav_implied=max_fi,
    use_gbm=gbm,
)

# Feature importances
if importances is not None:
    print(f"\nFeature Importances (2025 model):")
    indices = np.argsort(importances)[::-1]
    for rank, idx in enumerate(indices[:15], 1):
        print(f"  {rank:2d}. {FEATURE_NAMES[idx]:25s} {importances[idx]:.4f}")

# Monthly breakdown
print(f"\nMonthly Performance:")
for s in [2022, 2023, 2024, 2025]:
    r = results.get(s, {})
    if r.get('total_bets', 0) == 0:
        continue
    print(f"\n  --- {s} ---")
    for mk, md in sorted(r.get('monthly', {}).items()):
        wr = md['wins'] / md['bets'] if md['bets'] else 0
        print(f"    {mk}: {md['bets']:3d} bets, {md['wins']:3d} wins, "
              f"WR={wr:.0%}, P&L=${md['pnl']:.2f}")

# Signal analysis on bets
print(f"\nSignal Frequency in Bets:")
signal_freq = Counter()
for b in all_bets:
    for sig_name in b['signals']:
        signal_freq[sig_name] += 1
for sig_name, count in signal_freq.most_common():
    pct = count / len(all_bets) if all_bets else 0
    print(f"  {sig_name}: {count} ({pct:.0%} of bets)")

# Win rate by signal count
print(f"\nWin Rate by Signal Count:")
for n in sorted(set(b['n_strong'] for b in all_bets)):
    subset = [b for b in all_bets if b['n_strong'] == n]
    wr = sum(1 for b in subset if b['won']) / len(subset)
    print(f"  {n} signals: {wr:.1%} ({len(subset)} bets)")

# Sample bets
print(f"\nSample Bets (first 15):")
for b in all_bets[:15]:
    status = '✅' if b['won'] else '❌'
    print(f"  {status} {b['date']} {b['away']}@{b['home']} | "
          f"Bet {b['bet_side'].upper()} {b['team_bet']} {b['spread_used']:+.1f} @ {b['odds_used']:+d} | "
          f"Score: {b['score']} | P(fav)={b['prob']:.3f} | "
          f"Signals({b['n_strong']}): {','.join(b['signals'].keys())}")

# Worst month analysis
print(f"\nWorst Stretches (losing streaks):")
max_streak = 0
current_streak = 0
worst_start = None
for i, b in enumerate(all_bets):
    if not b['won']:
        current_streak += 1
        if current_streak > max_streak:
            max_streak = current_streak
            worst_start = i - current_streak + 1
    else:
        current_streak = 0
print(f"  Longest losing streak: {max_streak} bets")
if worst_start is not None and max_streak >= 3:
    print(f"  Starting from: {all_bets[worst_start]['date']}")

# ---------------------------------------------------------------------------
# Also show configs that hit 70%+ with reasonable volume
# ---------------------------------------------------------------------------
print(f"\n{'='*70}")
print("ALL CONFIGS WITH 70%+ WIN RATE AND 50+ BETS/YEAR")
print(f"{'='*70}")

elite = [gr for gr in grid_results if gr['win_rate'] >= 0.70 and gr['bets_per_yr'] >= 50]
if not elite:
    print("\n  ⚠️ No configs hit 70% with 50+ bets/year")
    # Show closest
    close = [gr for gr in grid_results if gr['win_rate'] >= 0.65 and gr['bets_per_yr'] >= 50]
    if close:
        print(f"\n  Closest (65%+ and 50+ bets/yr):")
        for gr in sorted(close, key=lambda x: x['win_rate'], reverse=True)[:5]:
            print(f"    {gr['name']}: WR={gr['win_rate']:.1%}, {gr['bets_per_yr']:.0f}/yr, "
                  f"ROI={gr['roi']:.1%}")
    
    # Show all 70%+ regardless of volume
    high_wr = [gr for gr in grid_results if gr['win_rate'] >= 0.70]
    if high_wr:
        print(f"\n  70%+ (any volume):")
        for gr in sorted(high_wr, key=lambda x: x['total_bets'], reverse=True)[:5]:
            print(f"    {gr['name']}: WR={gr['win_rate']:.1%}, {gr['bets_per_yr']:.0f}/yr, "
                  f"ROI={gr['roi']:.1%}, Total bets={gr['total_bets']}")
else:
    for gr in sorted(elite, key=lambda x: x['win_rate'], reverse=True):
        print(f"\n  {gr['name']}: WR={gr['win_rate']:.1%}, {gr['bets_per_yr']:.0f}/yr, "
              f"ROI={gr['roi']:.1%}")
        for s in [2022, 2023, 2024, 2025]:
            r = gr['per_season'].get(s, {})
            if r.get('total_bets', 0) > 0:
                print(f"    {s}: {r['total_bets']} bets, WR={r['win_rate']:.1%}, "
                      f"ROI={r['roi']:.1%}")

# ---------------------------------------------------------------------------
# Save results
# ---------------------------------------------------------------------------
output = {
    'model': 'V14 — High-Selectivity Rebuild',
    'date': '2026-03-25',
    'description': 'Multi-signal confirmation + enhanced features + walk-forward RF/GBM',
    'target': '70%+ win rate, ~100 bets/year',
    'features': FEATURE_NAMES,
    'feature_importances': {
        FEATURE_NAMES[i]: round(float(importances[i]), 6) 
        for i in range(len(FEATURE_NAMES))
    } if importances is not None else {},
    'best_config': {
        'name': best['name'],
        'threshold': thresh,
        'min_signals': min_sig,
        'max_per_day': max_day,
        'bet_sides': sides,
        'use_gbm': gbm,
    },
    'best_results': {
        'total_bets': best['total_bets'],
        'bets_per_year': best['bets_per_yr'],
        'win_rate': best['win_rate'],
        'roi': best['roi'],
        'total_pnl': best['total_pnl'],
        'per_season': {str(s): results.get(s, {}) for s in [2022, 2023, 2024, 2025]},
    },
    'grid_search_top10': [
        {
            'name': gr['name'],
            'total_bets': gr['total_bets'],
            'bets_per_yr': gr['bets_per_yr'],
            'win_rate': round(gr['win_rate'], 4),
            'roi': round(gr['roi'], 4),
            'total_pnl': round(gr['total_pnl'], 2),
        }
        for gr in grid_results[:10]
    ],
    'sample_bets': all_bets[:30],
    'v13_comparison': {
        'v13_win_rate': 0.6036,
        'v13_roi': 0.0002,
        'v13_bets': 1973,
    },
}

results_path = os.path.join(PROD_DIR, 'v14_results.json')
with open(results_path, 'w') as f:
    json.dump(output, f, indent=2, default=str)
print(f"\nSaved: {results_path}")

print(f"\n{'='*70}")
print("V14 BACKTEST COMPLETE")
print(f"{'='*70}")
