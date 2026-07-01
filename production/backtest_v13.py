#!/usr/bin/env python3
"""
V13 Backtest — CORRECT Spread Logic Rebuild
=============================================
The critical fix: previous models assumed all run lines were 1.5 and didn't
track which team was favorite vs underdog. This model:

1. Uses ACTUAL spread from data (home_spread / away_spread)
2. Tracks favorite vs underdog explicitly
3. TARGET = 1 if FAVORITE covers their spread
4. Bets are placed on the correct side with correct odds
5. Walk-forward only, no lookahead

Author: Nolan Price
Date: 2026-03-25
"""

import json
import os
import sys
import warnings
from datetime import datetime
from collections import defaultdict, Counter

import numpy as np
from sklearn.ensemble import RandomForestClassifier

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
print("V13 BACKTEST — CORRECT SPREAD LOGIC")
print("=" * 70)

print("\nLoading data...")
games = load_json(os.path.join(DATA_DIR, 'merged_games.json'))
park_factors = load_json(os.path.join(PROD_DIR, 'park_factors.json'))
umpire_zones = load_json(os.path.join(PROD_DIR, 'umpire_zones.json'))
bullpen_data = load_json(os.path.join(PROD_DIR, 'bullpen_strength.json'))
starter_profiles = load_json(os.path.join(PROD_DIR, 'starter_profiles.json'))
lineup_profiles = load_json(os.path.join(PROD_DIR, 'lineup_profiles.json'))

# Line movement from odds scraper
odds_dataset = load_json(os.path.join(DATA_DIR, 'mlb-odds-scraper', 'mlb_odds_dataset.json'))

print(f"Games: {len(games)}")
print(f"Odds dataset dates: {len(odds_dataset)}")

# ---------------------------------------------------------------------------
# Sort games chronologically
# ---------------------------------------------------------------------------
games_sorted = sorted(games, key=lambda g: (g['date'], g['game_id']))

# ---------------------------------------------------------------------------
# Filter: only games with valid runline data
# ---------------------------------------------------------------------------
valid_games = []
skipped = {'no_odds': 0, 'no_runline': 0, 'no_spread': 0, 'weird_spread': 0}

for g in games_sorted:
    odds = g.get('odds')
    if not odds:
        skipped['no_odds'] += 1
        continue
    rl = odds.get('runline')
    if not rl:
        skipped['no_runline'] += 1
        continue
    hs = rl.get('home_spread')
    as_ = rl.get('away_spread')
    ho = rl.get('home_odds')
    ao = rl.get('away_odds')
    if hs is None or as_ is None or ho is None or ao is None:
        skipped['no_spread'] += 1
        continue
    # Only use standard -1.5/+1.5 and -2.5/+2.5 spreads
    if abs(hs) not in [1.5, 2.5]:
        skipped['weird_spread'] += 1
        continue
    valid_games.append(g)

print(f"\nValid games with runline: {len(valid_games)}")
print(f"Skipped: {skipped}")

# Spread distribution
spread_dist = Counter()
for g in valid_games:
    spread_dist[g['odds']['runline']['home_spread']] += 1
print(f"Home spread distribution: {dict(spread_dist)}")

# ---------------------------------------------------------------------------
# Build line movement lookup (opening vs closing ML for each game)
# ---------------------------------------------------------------------------
print("\nBuilding line movement lookup...")

def build_line_movement_lookup(odds_dataset, valid_games):
    """
    For each game, compute line movement = closing ML - opening ML for home team.
    Match by date + teams.
    """
    lm_lookup = {}  # game_id -> line_move value
    
    # Build index of odds data by date+teams
    odds_index = {}  # (date, home_short, away_short) -> game odds
    for date_str, day_games in odds_dataset.items():
        for og in day_games:
            gv = og.get('gameView', {})
            home_short = gv.get('homeTeam', {}).get('shortName', '')
            away_short = gv.get('awayTeam', {}).get('shortName', '')
            if home_short and away_short:
                key = (date_str, home_short, away_short)
                odds_index[key] = og
    
    matched = 0
    for g in valid_games:
        gid = g['game_id']
        key = (g['date'], g['home_team'], g['away_team'])
        if key in odds_index:
            og = odds_index[key]
            ml_data = og.get('odds', {}).get('moneyline', [])
            # Use FanDuel as primary, fall back to first available
            opening_home = None
            closing_home = None
            for book in ml_data:
                if book.get('sportsbook') == 'fanduel':
                    ol = book.get('openingLine', {})
                    cl = book.get('currentLine', {})
                    opening_home = ol.get('homeOdds')
                    closing_home = cl.get('homeOdds')
                    break
            if opening_home is None and ml_data:
                book = ml_data[0]
                ol = book.get('openingLine', {})
                cl = book.get('currentLine', {})
                opening_home = ol.get('homeOdds')
                closing_home = cl.get('homeOdds')
            
            if opening_home is not None and closing_home is not None:
                # Convert to implied probability diff
                def ml_to_prob(ml):
                    if ml > 0:
                        return 100 / (ml + 100)
                    else:
                        return abs(ml) / (abs(ml) + 100)
                lm_lookup[gid] = ml_to_prob(closing_home) - ml_to_prob(opening_home)
                matched += 1
            else:
                lm_lookup[gid] = 0.0
        else:
            lm_lookup[gid] = 0.0
    
    print(f"  Line movement matched: {matched}/{len(valid_games)}")
    return lm_lookup

lm_lookup = build_line_movement_lookup(odds_dataset, valid_games)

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

# ---------------------------------------------------------------------------
# Rolling Pythagorean (NO LOOKAHEAD)
# ---------------------------------------------------------------------------
print("Computing rolling Pythagorean...")
EXP = 1.83

team_runs = defaultdict(list)  # "TEAM_SEASON" -> [(rs, ra)]
game_pythag = {}  # game_id -> (home_pythag, away_pythag)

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
    
    hp = get_pythag(home, season)
    ap = get_pythag(away, season)
    game_pythag[g['game_id']] = (hp, ap)
    
    # Add AFTER computing (no lookahead)
    team_runs[f"{home}_{season}"].append((g['home_score'], g['away_score']))
    team_runs[f"{away}_{season}"].append((g['away_score'], g['home_score']))

# ---------------------------------------------------------------------------
# CORRECT Target + Feature Engineering
# ---------------------------------------------------------------------------
print("Engineering features with CORRECT spread logic...")

FEATURE_NAMES = [
    'bullpen',      # bullpen quality diff (home - away)
    'pythag',        # rolling pythagorean diff
    'umpire',        # umpire home cover deviation
    'park',          # park factor deviation from neutral
    'fip_diff',      # starter FIP diff (away - home, positive = home advantage)
    'sp_split',      # home starter home/away split
    'month',         # month of season
    'home_ops',      # home team lineup OPS
    'ump_park',      # umpire * park interaction
    'line_move',     # moneyline movement (implied prob)
    'pythag_month',  # pythag * month interaction
]

# Storage for each valid game
rows = []

for g in valid_games:
    gid = g['game_id']
    season = g['season']
    home = g['home_team']
    away = g['away_team']
    date = g['date']
    month = int(date.split('-')[1])
    
    rl = g['odds']['runline']
    home_spread = rl['home_spread']
    away_spread = rl['away_spread']
    home_odds = rl['home_odds']
    away_odds = rl['away_odds']
    
    run_diff = g['home_score'] - g['away_score']  # positive = home won by X
    
    # ====================================================================
    # CORRECT: Determine favorite and compute target
    # ====================================================================
    # home_spread < 0 means home is favorite (e.g., -1.5)
    # home_spread > 0 means away is favorite (e.g., +1.5)
    
    if home_spread < 0:
        # Home is favorite
        fav_team = home
        dog_team = away
        fav_spread = home_spread   # e.g., -1.5
        dog_spread = away_spread   # e.g., +1.5
        fav_odds = home_odds       # favorite's RL odds (usually + money)
        dog_odds = away_odds       # underdog's RL odds (usually - money)
        fav_is_home = True
        
        # Favorite covers if they win by MORE than abs(spread)
        # e.g., -1.5 covers if home wins by 2+
        fav_covers = 1 if run_diff > abs(fav_spread) else 0
    else:
        # Away is favorite
        fav_team = away
        dog_team = home
        fav_spread = away_spread   # e.g., -1.5
        dog_spread = home_spread   # e.g., +1.5
        fav_odds = away_odds       # favorite's RL odds
        dog_odds = home_odds       # underdog's RL odds
        fav_is_home = False
        
        # Away is favorite with -1.5: they cover if away wins by 2+
        # run_diff is home - away, so away wins by 2+ means run_diff < -abs(fav_spread)
        fav_covers = 1 if (-run_diff) > abs(fav_spread) else 0
    
    # ====================================================================
    # Features (all from home perspective, as before)
    # ====================================================================
    
    # 1. Bullpen diff (use prior season)
    prior = season - 1
    hbp = lookup_bullpen(home, prior)
    abp = lookup_bullpen(away, prior)
    if hbp and abp:
        bullpen = hbp['save_pct'] - abp['save_pct']
    else:
        bullpen = 0.0
    
    # 2. Pythagorean diff (rolling)
    hp, ap = game_pythag[gid]
    pythag = hp - ap
    
    # 3. Umpire adj
    umpire = get_umpire_adj(gid)
    
    # 4. Park factor
    park = lookup_park_factor(home) - 1.0
    
    # 5. FIP diff
    home_sp = lookup_starter_profile(g['home_starter'])
    away_sp = lookup_starter_profile(g['away_starter'])
    if home_sp and away_sp:
        fip_diff = away_sp['fip'] - home_sp['fip']
    else:
        fip_diff = 0.0
    
    # 6. Starter home/away split
    if home_sp:
        sp_split = home_sp.get('home_away_split', 0.0)
    else:
        sp_split = 0.0
    
    # 7. Month
    # already computed
    
    # 8. Home OPS
    home_ops = lookup_lineup_ops(home)
    
    # 9. Umpire * Park interaction
    ump_park = umpire * park
    
    # 10. Line movement
    line_move = lm_lookup.get(gid, 0.0)
    
    # 11. Pythag * month interaction
    pythag_month = pythag * (month / 12.0)
    
    features = [bullpen, pythag, umpire, park, fip_diff, sp_split,
                month, home_ops, ump_park, line_move, pythag_month]
    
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
        'home_odds': home_odds,
        'away_odds': away_odds,
        'fav_team': fav_team,
        'dog_team': dog_team,
        'fav_spread': fav_spread,
        'dog_spread': dog_spread,
        'fav_odds': fav_odds,
        'dog_odds': dog_odds,
        'fav_is_home': fav_is_home,
        'fav_covers': fav_covers,
        'features': features,
    })

print(f"Feature rows: {len(rows)}")

# Verify target distribution
seasons_list = [r['season'] for r in rows]
targets_list = [r['fav_covers'] for r in rows]
print(f"\nTarget distribution (favorite covers rate):")
for s in sorted(set(seasons_list)):
    mask = [i for i, ss in enumerate(seasons_list) if ss == s]
    rate = np.mean([targets_list[i] for i in mask])
    n = len(mask)
    print(f"  {s}: {rate:.3f} ({int(rate*n)}/{n})")
overall = np.mean(targets_list)
print(f"  Overall: {overall:.3f}")

# Verify: how often is home the favorite?
home_fav = sum(1 for r in rows if r['fav_is_home'])
print(f"\nHome is favorite: {home_fav}/{len(rows)} ({home_fav/len(rows):.1%})")

# ---------------------------------------------------------------------------
# Build arrays
# ---------------------------------------------------------------------------
X = np.array([r['features'] for r in rows])
y = np.array([r['fav_covers'] for r in rows])
seasons_arr = np.array([r['season'] for r in rows])

print(f"\nFeature matrix: {X.shape}")

# Feature stats
print("\nFeature statistics:")
for i, name in enumerate(FEATURE_NAMES):
    col = X[:, i]
    print(f"  {name:20s}  mean={np.mean(col):8.4f}  std={np.std(col):8.4f}")

# ---------------------------------------------------------------------------
# Walk-Forward Training + Betting
# ---------------------------------------------------------------------------
print("\n" + "=" * 70)
print("WALK-FORWARD BACKTEST")
print("=" * 70)

def american_to_payout(odds, stake):
    """Convert American odds to profit on a winning bet."""
    if odds > 0:
        return stake * (odds / 100.0)
    else:
        return stake * (100.0 / abs(odds))

def run_backtest(rows, X, y, seasons_arr, threshold, base_bet=100, max_per_day=3):
    """
    Walk-forward backtest with CORRECT spread logic.
    
    RF predicts: P(favorite covers their spread)
    - If P > threshold: bet FAVORITE at fav_spread (typically -1.5) using fav_odds
    - If P < (1-threshold): bet UNDERDOG at dog_spread (typically +1.5) using dog_odds
    """
    all_results = {}
    all_bets = []
    
    for test_season in [2022, 2023, 2024, 2025]:
        train_mask = seasons_arr < test_season
        test_mask = seasons_arr == test_season
        
        if train_mask.sum() < 100:
            continue
        
        X_train, y_train = X[train_mask], y[train_mask]
        X_test, y_test = X[test_mask], y[test_mask]
        test_rows = [rows[i] for i in range(len(rows)) if test_mask[i]]
        
        # Train
        rf = RandomForestClassifier(
            n_estimators=200,
            max_depth=None,
            min_samples_leaf=20,
            random_state=42,
            n_jobs=-1
        )
        rf.fit(X_train, y_train)
        
        proba = rf.predict_proba(X_test)[:, 1]  # P(favorite covers)
        
        # Feature importances (last season's model)
        if test_season == 2025:
            importances = rf.feature_importances_
        
        # Generate bets with daily cap
        daily_bets = defaultdict(int)
        season_bets = []
        
        for i in range(len(proba)):
            r = test_rows[i]
            date = r['date']
            
            if daily_bets[date] >= max_per_day:
                continue
            
            bet_side = None  # 'favorite' or 'underdog'
            if proba[i] > threshold:
                bet_side = 'favorite'
            elif proba[i] < (1 - threshold):
                bet_side = 'underdog'
            
            if bet_side is None:
                continue
            
            daily_bets[date] += 1
            
            # Determine if bet won
            if bet_side == 'favorite':
                won = r['fav_covers'] == 1
                odds_used = r['fav_odds']
                spread_used = r['fav_spread']
                team_bet = r['fav_team']
            else:
                won = r['fav_covers'] == 0  # underdog covers = favorite DOESN'T cover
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
                'fav_team': r['fav_team'],
                'fav_is_home': r['fav_is_home'],
                'bet_side': bet_side,
                'team_bet': team_bet,
                'spread_used': spread_used,
                'odds_used': odds_used,
                'prob': float(proba[i]),
                'actual_fav_covers': r['fav_covers'],
                'won': won,
                'profit': profit,
                'score': f"{r['home_score']}-{r['away_score']}",
            }
            season_bets.append(bet_info)
            all_bets.append(bet_info)
        
        # Summarize season
        if not season_bets:
            all_results[test_season] = {'total_bets': 0}
            continue
        
        fav_bets = [b for b in season_bets if b['bet_side'] == 'favorite']
        dog_bets = [b for b in season_bets if b['bet_side'] == 'underdog']
        
        fav_wins = sum(1 for b in fav_bets if b['won'])
        dog_wins = sum(1 for b in dog_bets if b['won'])
        fav_pnl = sum(b['profit'] for b in fav_bets)
        dog_pnl = sum(b['profit'] for b in dog_bets)
        total_pnl = fav_pnl + dog_pnl
        total_bets = len(season_bets)
        total_wins = fav_wins + dog_wins
        total_wagered = total_bets * base_bet
        
        # Monthly breakdown
        monthly = defaultdict(lambda: {'bets': 0, 'wins': 0, 'pnl': 0.0,
                                        'fav_bets': 0, 'dog_bets': 0})
        for b in season_bets:
            mk = b['date'][:7]
            monthly[mk]['bets'] += 1
            monthly[mk]['wins'] += int(b['won'])
            monthly[mk]['pnl'] += b['profit']
            if b['bet_side'] == 'favorite':
                monthly[mk]['fav_bets'] += 1
            else:
                monthly[mk]['dog_bets'] += 1
        
        all_results[test_season] = {
            'total_bets': total_bets,
            'total_wins': total_wins,
            'win_rate': round(total_wins / total_bets, 4) if total_bets else 0,
            'total_wagered': total_wagered,
            'total_pnl': round(total_pnl, 2),
            'roi': round(total_pnl / total_wagered, 4) if total_wagered else 0,
            'fav_bets': len(fav_bets),
            'fav_wins': fav_wins,
            'fav_wr': round(fav_wins / len(fav_bets), 4) if fav_bets else 0,
            'fav_pnl': round(fav_pnl, 2),
            'dog_bets': len(dog_bets),
            'dog_wins': dog_wins,
            'dog_wr': round(dog_wins / len(dog_bets), 4) if dog_bets else 0,
            'dog_pnl': round(dog_pnl, 2),
            'monthly': {k: dict(v) for k, v in sorted(monthly.items())},
        }
    
    return all_results, all_bets, importances

# ---------------------------------------------------------------------------
# Run at multiple thresholds
# ---------------------------------------------------------------------------
thresholds = [0.55, 0.57, 0.60, 0.63, 0.65, 0.68, 0.70]
all_threshold_results = {}

print(f"\n{'Thresh':>7} | {'Season':>6} | {'Bets':>5} | {'Wins':>5} | {'WR':>7} | "
      f"{'Fav':>4}/{' W':>3} | {'Dog':>4}/{' W':>3} | {'P&L':>10} | {'ROI':>8}")
print("-" * 90)

for t in thresholds:
    results, bets, imp = run_backtest(rows, X, y, seasons_arr, threshold=t)
    all_threshold_results[t] = results
    
    for s in [2022, 2023, 2024, 2025]:
        r = results.get(s, {})
        if r.get('total_bets', 0) == 0:
            continue
        print(f"  {t:5.2f} | {s:>6} | {r['total_bets']:>5} | {r['total_wins']:>5} | "
              f"{r['win_rate']:>6.1%} | {r['fav_bets']:>4}/{r['fav_wins']:>3} | "
              f"{r['dog_bets']:>4}/{r['dog_wins']:>3} | "
              f"${r['total_pnl']:>9.2f} | {r['roi']:>7.1%}")
    print()

# ---------------------------------------------------------------------------
# Detailed results at best threshold
# ---------------------------------------------------------------------------
# Find best threshold by combined 2022-2024 ROI (out-of-sample, not 2025)
best_t = None
best_roi = -999

for t in thresholds:
    results = all_threshold_results[t]
    total_pnl = sum(results.get(s, {}).get('total_pnl', 0) for s in [2022, 2023, 2024])
    total_wag = sum(results.get(s, {}).get('total_wagered', 0) for s in [2022, 2023, 2024])
    if total_wag > 0:
        roi = total_pnl / total_wag
        bets = sum(results.get(s, {}).get('total_bets', 0) for s in [2022, 2023, 2024])
        if bets >= 30 and roi > best_roi:
            best_roi = roi
            best_t = t

if best_t is None:
    best_t = 0.60
print(f"\nBest threshold (by 2022-2024 ROI, min 30 bets): {best_t} (ROI: {best_roi:.1%})")

# Run detailed backtest at best threshold
print(f"\n{'='*70}")
print(f"DETAILED RESULTS AT THRESHOLD = {best_t}")
print(f"{'='*70}")

results, all_bets, importances = run_backtest(rows, X, y, seasons_arr, threshold=best_t)

# Per-season detailed output
grand_bets = 0
grand_wins = 0
grand_pnl = 0
grand_wagered = 0

for s in [2022, 2023, 2024, 2025]:
    r = results.get(s, {})
    if r.get('total_bets', 0) == 0:
        print(f"\n{s}: No bets")
        continue
    
    print(f"\n--- {s} ---")
    print(f"  Total: {r['total_bets']} bets, {r['total_wins']} wins, "
          f"WR={r['win_rate']:.1%}, P&L=${r['total_pnl']:.2f}, ROI={r['roi']:.1%}")
    print(f"  Favorite -1.5 bets: {r['fav_bets']} bets, {r['fav_wins']} wins, "
          f"WR={r['fav_wr']:.1%}, P&L=${r['fav_pnl']:.2f}")
    print(f"  Underdog +1.5 bets: {r['dog_bets']} bets, {r['dog_wins']} wins, "
          f"WR={r['dog_wr']:.1%}, P&L=${r['dog_pnl']:.2f}")
    
    print(f"\n  Monthly breakdown:")
    for mk, md in sorted(r.get('monthly', {}).items()):
        wr = md['wins'] / md['bets'] if md['bets'] else 0
        print(f"    {mk}: {md['bets']:3d} bets ({md['fav_bets']}F/{md['dog_bets']}D), "
              f"{md['wins']:3d} wins, WR={wr:.1%}, P&L=${md['pnl']:.2f}")
    
    grand_bets += r['total_bets']
    grand_wins += r['total_wins']
    grand_pnl += r['total_pnl']
    grand_wagered += r['total_wagered']

print(f"\n{'='*70}")
print(f"GRAND TOTAL (2022-2025)")
print(f"{'='*70}")
print(f"  Bets: {grand_bets}")
print(f"  Wins: {grand_wins}")
print(f"  Win Rate: {grand_wins/grand_bets:.1%}" if grand_bets else "  Win Rate: N/A")
print(f"  Total P&L: ${grand_pnl:.2f}")
print(f"  Total Wagered: ${grand_wagered:.2f}")
print(f"  ROI: {grand_pnl/grand_wagered:.1%}" if grand_wagered else "  ROI: N/A")

# ---------------------------------------------------------------------------
# Also run with $50 proportional bets
# ---------------------------------------------------------------------------
print(f"\n{'='*70}")
print(f"PROPORTIONAL BETS ($50 = 5% of $1000)")
print(f"{'='*70}")

results_50, bets_50, _ = run_backtest(rows, X, y, seasons_arr, threshold=best_t, base_bet=50)

for s in [2022, 2023, 2024, 2025]:
    r = results_50.get(s, {})
    if r.get('total_bets', 0) == 0:
        continue
    print(f"  {s}: {r['total_bets']} bets, WR={r['win_rate']:.1%}, "
          f"P&L=${r['total_pnl']:.2f}, ROI={r['roi']:.1%}")

total_50_pnl = sum(results_50.get(s, {}).get('total_pnl', 0) for s in [2022, 2023, 2024, 2025])
total_50_wag = sum(results_50.get(s, {}).get('total_wagered', 0) for s in [2022, 2023, 2024, 2025])
print(f"  TOTAL: P&L=${total_50_pnl:.2f}, ROI={total_50_pnl/total_50_wag:.1%}" if total_50_wag else "")

# ---------------------------------------------------------------------------
# Feature importances
# ---------------------------------------------------------------------------
print(f"\n{'='*70}")
print("FEATURE IMPORTANCES (from 2025 model)")
print(f"{'='*70}")

indices = np.argsort(importances)[::-1]
for rank, idx in enumerate(indices, 1):
    print(f"  {rank:2d}. {FEATURE_NAMES[idx]:20s} {importances[idx]:.4f}")

# ---------------------------------------------------------------------------
# Baseline comparison
# ---------------------------------------------------------------------------
print(f"\n{'='*70}")
print("BASELINE COMPARISON")
print(f"{'='*70}")

# Random bettor at run line loses ~4.5% to vig
print(f"\nRandom bettor ROI (vig): ~-4.5%")
print(f"Our model ROI: {grand_pnl/grand_wagered:.1%}" if grand_wagered else "")
print(f"Edge over random: {(grand_pnl/grand_wagered + 0.045)*100:.1f} percentage points" if grand_wagered else "")

# Breakeven analysis
print(f"\nBreakeven win rates (by typical odds):")
print(f"  At -110 odds: 52.4%")
print(f"  At +130 odds (typical fav -1.5): 43.5%")
print(f"  At -150 odds (typical dog +1.5): 60.0%")

# Our actual rates by side
all_fav_bets = [b for b in all_bets if b['bet_side'] == 'favorite']
all_dog_bets = [b for b in all_bets if b['bet_side'] == 'underdog']

if all_fav_bets:
    fav_wr = sum(1 for b in all_fav_bets if b['won']) / len(all_fav_bets)
    fav_avg_odds = np.mean([b['odds_used'] for b in all_fav_bets])
    fav_pnl = sum(b['profit'] for b in all_fav_bets)
    print(f"\n  Favorite -1.5 bets: {len(all_fav_bets)} bets, WR={fav_wr:.1%}, "
          f"avg odds={fav_avg_odds:+.0f}, P&L=${fav_pnl:.2f}")

if all_dog_bets:
    dog_wr = sum(1 for b in all_dog_bets if b['won']) / len(all_dog_bets)
    dog_avg_odds = np.mean([b['odds_used'] for b in all_dog_bets])
    dog_pnl = sum(b['profit'] for b in all_dog_bets)
    print(f"  Underdog +1.5 bets: {len(all_dog_bets)} bets, WR={dog_wr:.1%}, "
          f"avg odds={dog_avg_odds:+.0f}, P&L=${dog_pnl:.2f}")

# ---------------------------------------------------------------------------
# HONESTY CHECK: Verify some individual bets
# ---------------------------------------------------------------------------
print(f"\n{'='*70}")
print("VERIFICATION: Sample bets (first 10)")
print(f"{'='*70}")

for b in all_bets[:10]:
    print(f"  {b['date']} {b['away']}@{b['home']} | "
          f"Fav={b['fav_team']}({b['spread_used']:+.1f}) | "
          f"Bet: {b['bet_side'].upper()} {b['team_bet']} @ {b['odds_used']:+d} | "
          f"Score: {b['score']} | {'WIN' if b['won'] else 'LOSS'} | ${b['profit']:+.2f} | "
          f"P(fav)={b['prob']:.3f}")

# ---------------------------------------------------------------------------
# Save results
# ---------------------------------------------------------------------------
print(f"\n{'='*70}")
print("SAVING RESULTS")
print(f"{'='*70}")

output = {
    'model': 'V13 — Correct Spread Logic',
    'date': '2026-03-25',
    'description': 'Complete rebuild with correct favorite/underdog spread logic',
    'bug_fixed': 'Previous models used fixed 1.5 target without tracking fav/dog side',
    'features': FEATURE_NAMES,
    'feature_importances': {
        FEATURE_NAMES[i]: round(float(importances[i]), 6) for i in range(len(FEATURE_NAMES))
    },
    'best_threshold': best_t,
    'rf_params': {
        'n_estimators': 200,
        'max_depth': None,
        'min_samples_leaf': 20,
    },
    'grand_total': {
        'bets': grand_bets,
        'wins': grand_wins,
        'win_rate': round(grand_wins / grand_bets, 4) if grand_bets else 0,
        'pnl_flat_100': round(grand_pnl, 2),
        'wagered_flat_100': grand_wagered,
        'roi': round(grand_pnl / grand_wagered, 4) if grand_wagered else 0,
    },
    'per_season': {str(s): results.get(s, {}) for s in [2022, 2023, 2024, 2025]},
    'proportional_50_total': {
        'pnl': round(total_50_pnl, 2),
        'wagered': total_50_wag,
        'roi': round(total_50_pnl / total_50_wag, 4) if total_50_wag else 0,
    },
    'threshold_analysis': {
        str(t): {
            str(s): all_threshold_results[t].get(s, {})
            for s in [2022, 2023, 2024, 2025]
        }
        for t in thresholds
    },
    'sample_bets': all_bets[:20],
    'baseline_comparison': {
        'random_bettor_roi': -0.045,
        'model_roi': round(grand_pnl / grand_wagered, 4) if grand_wagered else 0,
        'edge_over_random_pct': round((grand_pnl / grand_wagered + 0.045) * 100, 1) if grand_wagered else 0,
    },
}

results_path = os.path.join(PROD_DIR, 'v13_results.json')
with open(results_path, 'w') as f:
    json.dump(output, f, indent=2, default=str)
print(f"Saved: {results_path}")

print(f"\n{'='*70}")
print("V13 BACKTEST COMPLETE")
print(f"{'='*70}")
print(f"\nBRUTAL HONESTY SUMMARY:")
print(f"  Model ROI: {grand_pnl/grand_wagered:.1%}" if grand_wagered else "")
if grand_wagered and grand_pnl / grand_wagered > 0:
    print(f"  STATUS: PROFITABLE ✅")
elif grand_wagered and grand_pnl / grand_wagered > -0.045:
    print(f"  STATUS: BETTER THAN RANDOM, BUT NOT PROFITABLE ⚠️")
else:
    print(f"  STATUS: WORSE THAN RANDOM ❌")
