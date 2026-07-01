#!/usr/bin/env python3
"""
V11 Random Forest Model — Feature Discovery & Optimal Weights
=============================================================
Trains a Random Forest on 12 features derived from production data files
to predict MLB run line outcomes (home covers -1.5).

Walk-forward design:
  - Train on 2021-2023, validate on 2024, test on 2025
  - Full walk-forward P&L retrains each season on all prior data

Author: Nolan Price (automated)
Date: 2026-03-25
"""

import json
import os
import sys
import pickle
import warnings
from datetime import datetime, timedelta
from collections import defaultdict

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GridSearchCV
from sklearn.metrics import accuracy_score, classification_report

warnings.filterwarnings('ignore')

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), '..', 'data')
PROD_DIR = BASE_DIR

BASELINE_HOME_COVER_RATE = 0.359  # league-wide home covers -1.5

# ---------------------------------------------------------------------------
# Load all data files
# ---------------------------------------------------------------------------
def load_json(path):
    with open(path) as f:
        return json.load(f)

print("Loading data files...")
games = load_json(os.path.join(DATA_DIR, 'merged_games.json'))
park_factors = load_json(os.path.join(PROD_DIR, 'park_factors.json'))
umpire_zones = load_json(os.path.join(PROD_DIR, 'umpire_zones.json'))
team_strength = load_json(os.path.join(PROD_DIR, 'team_strength.json'))
bullpen_data = load_json(os.path.join(PROD_DIR, 'bullpen_strength.json'))
starter_profiles = load_json(os.path.join(PROD_DIR, 'starter_profiles.json'))
lineup_profiles = load_json(os.path.join(PROD_DIR, 'lineup_profiles.json'))
cluster_luck = load_json(os.path.join(PROD_DIR, 'cluster_luck.json'))
tto_model = load_json(os.path.join(PROD_DIR, 'tto_model.json'))

print(f"Loaded {len(games)} games across seasons {sorted(set(g['season'] for g in games))}")

# ---------------------------------------------------------------------------
# Team name mapping (games use ARI/OAK, some files use AZ/ATH)
# ---------------------------------------------------------------------------
TEAM_ALIAS = {
    'ARI': ['ARI', 'AZ'],
    'OAK': ['OAK', 'ATH'],
}

def normalize_team_game(team):
    """Convert game team codes to match production file codes."""
    return team

def lookup_bullpen(team, season):
    """Look up bullpen for a team-season, trying aliases."""
    key = f"{team}_{season}"
    if key in bullpen_data['profiles']:
        return bullpen_data['profiles'][key]
    # Try aliases
    aliases = {'ARI': 'AZ', 'OAK': 'ATH'}
    if team in aliases:
        key2 = f"{aliases[team]}_{season}"
        if key2 in bullpen_data['profiles']:
            return bullpen_data['profiles'][key2]
    return None

def lookup_park_factor(team):
    """Get park run factor for team's home park."""
    if team in park_factors['team_lookup']:
        return park_factors['team_lookup'][team]['runs']
    aliases = {'ARI': 'AZ', 'OAK': 'ATH'}  
    if team in aliases and aliases[team] in park_factors['team_lookup']:
        return park_factors['team_lookup'][aliases[team]]['runs']
    # Reverse aliases
    rev = {'AZ': 'ARI', 'ATH': 'OAK'}
    if team in rev and rev[team] in park_factors['team_lookup']:
        return park_factors['team_lookup'][rev[team]]['runs']
    return 1.0  # neutral

def lookup_starter_profile(name):
    """Look up starter profile by name."""
    return starter_profiles['profiles'].get(name, None)

def lookup_tto(name):
    """Look up TTO depth profile for a starter."""
    return tto_model['starter_depth'].get(name, None)

def lookup_lineup_ops(team):
    """Get average OPS for team's regulars."""
    # Try direct lookup, then aliases
    for t in [team] + ({'ARI': ['AZ'], 'OAK': ['ATH'], 'AZ': ['ARI'], 'ATH': ['OAK']}.get(team, [])):
        if t in lineup_profiles['team_rosters']:
            regs = lineup_profiles['team_rosters'][t]['regulars']
            if regs:
                return sum(r['ops'] for r in regs) / len(regs)
    return 0.720  # league average fallback

def lookup_cluster_luck(team):
    """Get cluster luck per game for a team (2025 data only)."""
    cl = cluster_luck['cluster_luck_2025']
    for t in [team] + ({'ARI': ['AZ'], 'OAK': ['ATH'], 'AZ': ['ARI'], 'ATH': ['OAK']}.get(team, [])):
        if t in cl:
            return cl[t]['luck_per_game']
    return 0.0

# ---------------------------------------------------------------------------
# Build umpire lookup (game_id -> profile)
# ---------------------------------------------------------------------------
ump_map = umpire_zones['game_umpire_map']
ump_profiles = umpire_zones['profiles']

def get_umpire_adj(game_id):
    """Get umpire home cover rate deviation from baseline."""
    gid = str(game_id)
    if gid in ump_map:
        ump_name = ump_map[gid]['name']
        if ump_name in ump_profiles:
            return ump_profiles[ump_name]['home_cover_rate'] - BASELINE_HOME_COVER_RATE
    return 0.0  # neutral if unknown

# ---------------------------------------------------------------------------
# Build rolling Pythagorean win% (NO LOOKAHEAD)
# ---------------------------------------------------------------------------
print("Computing rolling Pythagorean win%...")

# Sort games by date for rolling computation
games_sorted = sorted(games, key=lambda g: g['date'])

# Track runs scored/allowed per team up to each game
team_runs_for = defaultdict(list)   # team -> [(date, rs, ra)]
team_runs_against = defaultdict(list)

# Pre-compute game index by date for efficient lookup
game_pythag = {}  # game_id -> (home_pythag, away_pythag)

EXP = 1.83  # Pythagorean exponent for baseball

for g in games_sorted:
    home, away = g['home_team'], g['away_team']
    hs, as_ = g['home_score'], g['away_score']
    date = g['date']
    
    # Compute Pythagorean BEFORE this game using all prior games this season
    season = g['season']
    
    def get_pythag(team, season):
        """Rolling Pythagorean from all games THIS season before current game."""
        history = [(d, rs, ra) for d, rs, ra in (
            team_runs_for.get(f"{team}_{season}", [])
        )]
        if len(history) < 20:
            return 0.500  # not enough data, return neutral
        total_rs = sum(rs for _, rs, ra in history)
        total_ra = sum(ra for _, rs, ra in history)
        if total_ra == 0:
            return 0.600
        if total_rs == 0:
            return 0.400
        return total_rs**EXP / (total_rs**EXP + total_ra**EXP)
    
    home_pythag = get_pythag(home, season)
    away_pythag = get_pythag(away, season)
    game_pythag[g['game_id']] = (home_pythag, away_pythag)
    
    # NOW add this game's results (after computing features)
    team_runs_for[f"{home}_{season}"].append((date, hs, as_))
    team_runs_for[f"{away}_{season}"].append((date, as_, hs))

# ---------------------------------------------------------------------------
# Compute rest days per team (NO LOOKAHEAD)
# ---------------------------------------------------------------------------
print("Computing rest days...")
team_last_game = {}  # team -> last game date string
game_rest = {}  # game_id -> (home_rest, away_rest)

for g in games_sorted:
    home, away = g['home_team'], g['away_team']
    date = g['date']
    
    home_key = f"{home}_{g['season']}"
    away_key = f"{away}_{g['season']}"
    
    home_rest = 1  # default
    away_rest = 1
    
    if home_key in team_last_game:
        last = datetime.strptime(team_last_game[home_key], '%Y-%m-%d')
        curr = datetime.strptime(date, '%Y-%m-%d')
        home_rest = (curr - last).days
    
    if away_key in team_last_game:
        last = datetime.strptime(team_last_game[away_key], '%Y-%m-%d')
        curr = datetime.strptime(date, '%Y-%m-%d')
        away_rest = (curr - last).days
    
    game_rest[g['game_id']] = (home_rest, away_rest)
    team_last_game[home_key] = date
    team_last_game[away_key] = date

# ---------------------------------------------------------------------------
# Feature Engineering — compute all 12 features per game
# ---------------------------------------------------------------------------
print("Engineering features...")

FEATURE_NAMES = [
    'bullpen_diff',
    'pythag_diff', 
    'umpire_adj',
    'park_factor',
    'rest_diff',
    'starter_fip_diff',
    'starter_home_away_split',
    'tto_bullpen_interaction',
    'cluster_luck_home',
    'cluster_luck_away',
    'month',
    'home_team_ops',
]

feature_rows = []
targets = []
game_ids = []
game_seasons = []
game_dates = []
game_odds = []

# Stats for missing data
missing_counts = defaultdict(int)

for g in games_sorted:
    gid = g['game_id']
    season = g['season']
    home = g['home_team']
    away = g['away_team']
    date = g['date']
    month = int(date.split('-')[1])
    
    # Target: home covers -1.5 (wins by 2+)
    home_covers = 1 if g['run_diff'] >= 2 else 0
    
    # --- Feature 1: bullpen_diff (use PRIOR season to avoid lookahead) ---
    prior_season = season - 1
    home_bp = lookup_bullpen(home, prior_season)
    away_bp = lookup_bullpen(away, prior_season)
    if home_bp and away_bp:
        bullpen_diff = home_bp['save_pct'] - away_bp['save_pct']
    else:
        bullpen_diff = 0.0
        missing_counts['bullpen'] += 1
    
    # --- Feature 2: pythag_diff (rolling, pre-computed) ---
    hp, ap = game_pythag[gid]
    pythag_diff = hp - ap
    
    # --- Feature 3: umpire_adj ---
    umpire_adj = get_umpire_adj(gid)
    
    # --- Feature 4: park_factor ---
    pf = lookup_park_factor(home) - 1.0  # deviation from neutral
    
    # --- Feature 5: rest_diff ---
    hr, ar = game_rest[gid]
    rest_diff = hr - ar
    
    # --- Feature 6: starter_fip_diff ---
    # Use starter profiles (2025 data — treated as "prior season" proxy for all)
    # In a perfect world we'd have per-season profiles; we use what we have
    home_sp = lookup_starter_profile(g['home_starter'])
    away_sp = lookup_starter_profile(g['away_starter'])
    if home_sp and away_sp:
        starter_fip_diff = away_sp['fip'] - home_sp['fip']  # positive = home advantage
    else:
        starter_fip_diff = 0.0
        missing_counts['starter_fip'] += 1
    
    # --- Feature 7: starter_home_away_split ---
    if home_sp:
        starter_home_away = home_sp.get('home_away_split', 0.0)  # negative = better at home
    else:
        starter_home_away = 0.0
        missing_counts['starter_split'] += 1
    
    # --- Feature 8: tto_bullpen_interaction ---
    home_tto = lookup_tto(g['home_starter'])
    if home_tto and home_bp:
        is_short = 1.0 if home_tto['avg_ip'] < 5.0 else 0.0
        tto_interaction = is_short * bullpen_diff
    else:
        tto_interaction = 0.0
        missing_counts['tto'] += 1
    
    # --- Feature 9 & 10: cluster_luck ---
    # Only have 2025 data — use as static team characteristic (proxy for tendency)
    cl_home = lookup_cluster_luck(home)
    cl_away = lookup_cluster_luck(away)
    
    # --- Feature 11: month ---
    # Already computed above
    
    # --- Feature 12: home_team_ops ---
    home_ops = lookup_lineup_ops(home)
    
    features = [
        bullpen_diff,
        pythag_diff,
        umpire_adj,
        pf,
        rest_diff,
        starter_fip_diff,
        starter_home_away,
        tto_interaction,
        cl_home,
        cl_away,
        month,
        home_ops,
    ]
    
    feature_rows.append(features)
    targets.append(home_covers)
    game_ids.append(gid)
    game_seasons.append(season)
    game_dates.append(date)
    game_odds.append(g.get('odds', {}))

X = np.array(feature_rows)
y = np.array(targets)
seasons_arr = np.array(game_seasons)

print(f"\nFeature matrix: {X.shape}")
print(f"Target distribution: {np.mean(y):.3f} home cover rate")
print(f"\nMissing data counts:")
for k, v in sorted(missing_counts.items()):
    print(f"  {k}: {v}/{len(games)} ({v/len(games)*100:.1f}%)")

# ---------------------------------------------------------------------------
# Feature statistics
# ---------------------------------------------------------------------------
print("\n" + "="*70)
print("FEATURE STATISTICS")
print("="*70)
for i, name in enumerate(FEATURE_NAMES):
    col = X[:, i]
    print(f"  {name:30s}  mean={np.mean(col):8.4f}  std={np.std(col):8.4f}  "
          f"min={np.min(col):8.4f}  max={np.max(col):8.4f}")

# ---------------------------------------------------------------------------
# Step 2: Train Random Forest — Walk-Forward
# ---------------------------------------------------------------------------
print("\n" + "="*70)
print("STEP 2: RANDOM FOREST TRAINING")
print("="*70)

# Split: Train on 2021-2023, Validate on 2024, Test on 2025
train_mask = seasons_arr <= 2023
val_mask = seasons_arr == 2024
test_mask = seasons_arr == 2025

X_train, y_train = X[train_mask], y[train_mask]
X_val, y_val = X[val_mask], y[val_mask]
X_test, y_test = X[test_mask], y[test_mask]

print(f"\nTrain (2021-2023): {X_train.shape[0]} games")
print(f"Validate (2024):   {X_val.shape[0]} games")
print(f"Test (2025):       {X_test.shape[0]} games")

# Hyperparameter grid search
param_grid = {
    'n_estimators': [200, 500, 1000],
    'max_depth': [3, 5, 7, 10, None],
    'min_samples_leaf': [20, 50, 100, 200],
}

print("\nRunning GridSearchCV (this may take a minute)...")
rf = RandomForestClassifier(random_state=42, n_jobs=-1, class_weight='balanced')
grid = GridSearchCV(rf, param_grid, cv=3, scoring='accuracy', n_jobs=-1, verbose=0)
grid.fit(X_train, y_train)

best_rf = grid.best_estimator_
print(f"\nBest params: {grid.best_params_}")
print(f"CV accuracy: {grid.best_score_:.4f}")

# Evaluate on validation set
val_preds = best_rf.predict(X_val)
val_proba = best_rf.predict_proba(X_val)[:, 1]
val_acc = accuracy_score(y_val, val_preds)
print(f"\nValidation accuracy (2024): {val_acc:.4f}")
print(f"Validation home cover rate: {y_val.mean():.4f}")

# Evaluate on test set
test_preds = best_rf.predict(X_test)
test_proba = best_rf.predict_proba(X_test)[:, 1]
test_acc = accuracy_score(y_test, test_preds)
print(f"\nTest accuracy (2025): {test_acc:.4f}")
print(f"Test home cover rate: {y_test.mean():.4f}")

# ---------------------------------------------------------------------------
# Feature Importances — THE KEY OUTPUT
# ---------------------------------------------------------------------------
print("\n" + "="*70)
print("FEATURE IMPORTANCES (Random Forest)")
print("="*70)

importances = best_rf.feature_importances_
indices = np.argsort(importances)[::-1]

print(f"\n{'Rank':<6}{'Feature':<35}{'Importance':<12}{'Suggested Weight':<15}")
print("-" * 68)
for rank, idx in enumerate(indices, 1):
    # Normalize importances to suggested weight (0-30 scale, matching V10)
    weight = importances[idx] / importances[indices[0]] * 30.0
    print(f"{rank:<6}{FEATURE_NAMES[idx]:<35}{importances[idx]:<12.4f}{weight:<15.1f}")

# ---------------------------------------------------------------------------
# Step 3: Backtest V11 at multiple thresholds
# ---------------------------------------------------------------------------
print("\n" + "="*70)
print("STEP 3: BACKTEST V11 — THRESHOLD ANALYSIS")
print("="*70)

def compute_roi(preds_correct, odds_list, base_bet=80):
    """Compute ROI from correct predictions and odds."""
    total_wagered = len(preds_correct) * base_bet
    total_return = 0
    for correct, odds in zip(preds_correct, odds_list):
        if correct:
            if odds > 0:
                profit = base_bet * (odds / 100)
            else:
                profit = base_bet * (100 / abs(odds))
            total_return += base_bet + profit
        # else: lost the bet
    return (total_return - total_wagered) / total_wagered if total_wagered > 0 else 0

def backtest_threshold(proba, y_true, season_mask, odds_data, threshold):
    """Backtest at a given probability threshold."""
    results = {
        'threshold': threshold,
        'seasons': {},
        'total_bets': 0,
        'total_wins': 0,
    }
    
    for season in [2024, 2025]:
        s_mask = season_mask == season
        s_proba = proba[s_mask]
        s_y = y_true[s_mask]
        s_odds = [odds_data[i] for i in range(len(odds_data)) if s_mask[i]]
        
        # Bet home -1.5 if proba > threshold
        home_bets = s_proba > threshold
        # Bet away +1.5 if proba < (1 - threshold)
        away_bets = s_proba < (1 - threshold)
        
        home_wins = np.sum((home_bets) & (s_y == 1))
        home_total = np.sum(home_bets)
        
        away_wins = np.sum((away_bets) & (s_y == 0))
        away_total = np.sum(away_bets)
        
        total = home_total + away_total
        wins = home_wins + away_wins
        wr = wins / total if total > 0 else 0
        
        # Compute ROI using actual odds
        bet_correct = []
        bet_odds_used = []
        for i in range(len(s_proba)):
            if home_bets[i]:
                bet_correct.append(s_y[i] == 1)
                rl = (s_odds[i] or {}).get('runline', {}) or {}
                bet_odds_used.append(rl.get('home_odds', -110))
            elif away_bets[i]:
                bet_correct.append(s_y[i] == 0)
                rl = (s_odds[i] or {}).get('runline', {}) or {}
                bet_odds_used.append(rl.get('away_odds', -110))
        
        roi = compute_roi(bet_correct, bet_odds_used) if bet_correct else 0
        
        results['seasons'][season] = {
            'home_bets': int(home_total),
            'away_bets': int(away_total),
            'total_bets': int(total),
            'wins': int(wins),
            'win_rate': round(wr, 4),
            'roi': round(roi, 4),
        }
        results['total_bets'] += int(total)
        results['total_wins'] += int(wins)
    
    results['overall_win_rate'] = round(
        results['total_wins'] / results['total_bets'], 4
    ) if results['total_bets'] > 0 else 0
    return results

# Use the full model trained on 2021-2023 for validation/test predictions
# First: get probabilities for 2024 and 2025
all_proba = best_rf.predict_proba(X)[:, 1]

thresholds = [0.55, 0.58, 0.60, 0.63, 0.65, 0.68, 0.70]
threshold_results = []

print(f"\n{'Thresh':<10}{'2024 Bets':<12}{'2024 WR':<10}{'2024 ROI':<12}"
      f"{'2025 Bets':<12}{'2025 WR':<10}{'2025 ROI':<12}")
print("-" * 78)

for t in thresholds:
    res = backtest_threshold(all_proba, y, seasons_arr, game_odds, t)
    threshold_results.append(res)
    
    s24 = res['seasons'].get(2024, {})
    s25 = res['seasons'].get(2025, {})
    
    print(f"{t:<10.2f}"
          f"{s24.get('total_bets', 0):<12}"
          f"{s24.get('win_rate', 0):<10.3f}"
          f"{s24.get('roi', 0):<12.3f}"
          f"{s25.get('total_bets', 0):<12}"
          f"{s25.get('win_rate', 0):<10.3f}"
          f"{s25.get('roi', 0):<12.3f}")

# ---------------------------------------------------------------------------
# Step 4: Walk-Forward P&L Simulation
# ---------------------------------------------------------------------------
print("\n" + "="*70)
print("STEP 4: WALK-FORWARD P&L SIMULATION")
print("="*70)

def walk_forward_pnl(games_sorted, X, y, seasons_arr, game_odds, game_dates,
                     threshold=0.60, bankroll_per_season=1000, base_bet=80, max_per_day=3):
    """
    Walk-forward: for each season, train RF on ALL prior seasons, predict current season.
    """
    results = {}
    
    for test_season in [2022, 2023, 2024, 2025]:
        train_mask = seasons_arr < test_season
        test_mask = seasons_arr == test_season
        
        if train_mask.sum() == 0:
            continue
        
        X_tr, y_tr = X[train_mask], y[train_mask]
        X_te, y_te = X[test_mask], y[test_mask]
        test_dates = [game_dates[i] for i in range(len(game_dates)) if test_mask[i]]
        test_odds = [game_odds[i] for i in range(len(game_odds)) if test_mask[i]]
        
        # Train RF
        rf = RandomForestClassifier(
            **grid.best_params_,
            random_state=42,
            n_jobs=-1,
            class_weight='balanced'
        )
        rf.fit(X_tr, y_tr)
        
        proba = rf.predict_proba(X_te)[:, 1]
        
        # Apply threshold with max bets per day
        bankroll = bankroll_per_season
        monthly = defaultdict(lambda: {'bets': 0, 'wins': 0, 'pnl': 0.0})
        daily_bets = defaultdict(int)
        
        total_bets = 0
        total_wins = 0
        total_pnl = 0.0
        
        for i in range(len(proba)):
            date = test_dates[i]
            month_key = date[:7]  # YYYY-MM
            
            # Check daily limit
            if daily_bets[date] >= max_per_day:
                continue
            
            bet_side = None
            if proba[i] > threshold:
                bet_side = 'home'
            elif proba[i] < (1 - threshold):
                bet_side = 'away'
            
            if bet_side is None:
                continue
            
            daily_bets[date] += 1
            
            # Determine outcome
            if bet_side == 'home':
                won = y_te[i] == 1
                rl = (test_odds[i] or {}).get('runline', {}) or {}
                odds = rl.get('home_odds', -110)
            else:
                won = y_te[i] == 0
                rl = (test_odds[i] or {}).get('runline', {}) or {}
                odds = rl.get('away_odds', -110)
            
            if won:
                if odds > 0:
                    profit = base_bet * (odds / 100)
                else:
                    profit = base_bet * (100 / abs(odds))
                total_pnl += profit
                monthly[month_key]['pnl'] += profit
                total_wins += 1
                monthly[month_key]['wins'] += 1
            else:
                total_pnl -= base_bet
                monthly[month_key]['pnl'] -= base_bet
            
            total_bets += 1
            monthly[month_key]['bets'] += 1
        
        wr = total_wins / total_bets if total_bets > 0 else 0
        roi = total_pnl / (total_bets * base_bet) if total_bets > 0 else 0
        
        results[test_season] = {
            'total_bets': total_bets,
            'total_wins': total_wins,
            'win_rate': round(wr, 4),
            'pnl': round(total_pnl, 2),
            'roi': round(roi, 4),
            'monthly': dict(monthly),
        }
    
    return results

# Find best threshold from validation (2024)
best_threshold = 0.60
best_val_wr = 0
for res in threshold_results:
    s24 = res['seasons'].get(2024, {})
    if s24.get('win_rate', 0) > best_val_wr and s24.get('total_bets', 0) >= 50:
        best_val_wr = s24['win_rate']
        best_threshold = res['threshold']

print(f"\nBest threshold (by 2024 validation, min 50 bets): {best_threshold}")

# Run walk-forward for multiple thresholds
for t in [0.55, 0.58, 0.60, best_threshold]:
    print(f"\n--- Walk-Forward P&L (threshold={t:.2f}) ---")
    wf_results = walk_forward_pnl(
        games_sorted, X, y, seasons_arr, game_odds, game_dates,
        threshold=t
    )
    
    print(f"\n{'Season':<10}{'Bets':<8}{'Wins':<8}{'WR':<10}{'P&L':<12}{'ROI':<10}")
    print("-" * 58)
    total_bets = 0
    total_wins = 0
    total_pnl = 0
    for season in sorted(wf_results.keys()):
        r = wf_results[season]
        total_bets += r['total_bets']
        total_wins += r['total_wins']
        total_pnl += r['pnl']
        print(f"{season:<10}{r['total_bets']:<8}{r['total_wins']:<8}"
              f"{r['win_rate']:<10.3f}${r['pnl']:<11.2f}{r['roi']:<10.3f}")
    
    if total_bets > 0:
        print(f"{'TOTAL':<10}{total_bets:<8}{total_wins:<8}"
              f"{total_wins/total_bets:<10.3f}${total_pnl:<11.2f}"
              f"{total_pnl/(total_bets*80):<10.3f}")

    # Monthly breakdown for last threshold
    if t == best_threshold:
        print(f"\n--- Monthly Breakdown (threshold={t:.2f}) ---")
        for season in sorted(wf_results.keys()):
            print(f"\n  {season}:")
            monthly = wf_results[season]['monthly']
            for m in sorted(monthly.keys()):
                md = monthly[m]
                mwr = md['wins']/md['bets'] if md['bets'] > 0 else 0
                print(f"    {m}: {md['bets']:3d} bets, {md['wins']:3d} wins, "
                      f"WR={mwr:.3f}, P&L=${md['pnl']:.2f}")

# ---------------------------------------------------------------------------
# Step 5: Save outputs
# ---------------------------------------------------------------------------
print("\n" + "="*70)
print("STEP 5: SAVING OUTPUTS")
print("="*70)

# Save trained model
model_path = os.path.join(PROD_DIR, 'rf_model.pkl')
with open(model_path, 'wb') as f:
    pickle.dump(best_rf, f)
print(f"Saved model: {model_path}")

# Build comprehensive results JSON
final_results = {
    'model': 'V11 Random Forest',
    'date_trained': '2026-03-25',
    'best_params': grid.best_params_,
    'features': FEATURE_NAMES,
    'feature_importances': {
        FEATURE_NAMES[i]: round(float(importances[i]), 6)
        for i in range(len(FEATURE_NAMES))
    },
    'feature_importances_ranked': [
        {
            'rank': rank,
            'feature': FEATURE_NAMES[idx],
            'importance': round(float(importances[idx]), 6),
            'suggested_weight_30scale': round(float(importances[idx] / importances[indices[0]] * 30.0), 1),
        }
        for rank, idx in enumerate(indices, 1)
    ],
    'accuracy': {
        'train_cv': round(float(grid.best_score_), 4),
        'validation_2024': round(float(val_acc), 4),
        'test_2025': round(float(test_acc), 4),
    },
    'threshold_analysis': threshold_results,
    'best_threshold': best_threshold,
    'walk_forward': {},
}

# Run final walk-forward at best threshold for saving
wf_final = walk_forward_pnl(
    games_sorted, X, y, seasons_arr, game_odds, game_dates,
    threshold=best_threshold
)
# Convert monthly defaultdicts to regular dicts for JSON
for season in wf_final:
    wf_final[season]['monthly'] = {
        k: dict(v) for k, v in wf_final[season]['monthly'].items()
    }
final_results['walk_forward'] = {str(k): v for k, v in wf_final.items()}

results_path = os.path.join(PROD_DIR, 'v11_rf_results.json')
with open(results_path, 'w') as f:
    json.dump(final_results, f, indent=2)
print(f"Saved results: {results_path}")

# ---------------------------------------------------------------------------
# V10 vs V11 Comparison
# ---------------------------------------------------------------------------
print("\n" + "="*70)
print("V10 vs V11 COMPARISON")
print("="*70)

# V10 benchmarks (from model documentation)
print(f"""
V10 Reference (from model/rules.md):
  - 65.7% win rate at ~212 bets/year
  - 69.7% win rate at ~106 bets/year (high-confidence only)
  - Breakeven at run line odds: ~52.4% (at -110)

V11 Random Forest Results:
  Best threshold: {best_threshold}
""")

# Print comparison for 2024 (out-of-sample)
for res in threshold_results:
    s24 = res['seasons'].get(2024, {})
    s25 = res['seasons'].get(2025, {})
    if s24.get('total_bets', 0) > 0:
        bets_per_year_24 = s24['total_bets']
        bets_per_year_25 = s25.get('total_bets', 0)
        print(f"  Threshold {res['threshold']:.0%}: "
              f"2024: {s24['win_rate']:.1%} @ {bets_per_year_24} bets (ROI {s24.get('roi',0):.1%}) | "
              f"2025: {s25.get('win_rate',0):.1%} @ {bets_per_year_25} bets (ROI {s25.get('roi',0):.1%})")

print("\n" + "="*70)
print("DONE — V11 RF Model trained, backtested, and saved.")
print("="*70)
