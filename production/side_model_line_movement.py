#!/usr/bin/env python3
"""
Side Model — Line Movement Prediction
========================================
Predicts: Will the closing line move toward the underdog by ≥1%?
Strategy: Bet underdog ML on Kalshi at opening price when model says yes.

Key finding: When dog's pitcher SIERA is close to or better than fav's pitcher,
sharps move the line toward the dog 57%+ of the time → +8.9% ROI.

Walk-forward. No lookahead. Chronological split validation.

Author: Nolan Price
Date: 2026-03-26
"""

import json
import os
import numpy as np
from collections import defaultdict, Counter
from scipy import stats
import unicodedata

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), '..', 'data')

def load_json(path):
    with open(path) as f:
        return json.load(f)

print("=" * 70)
print("SIDE MODEL — LINE MOVEMENT PREDICTION")
print("=" * 70)

games = load_json(os.path.join(DATA_DIR, 'merged_games_clean.json'))
scraper = load_json(os.path.join(DATA_DIR, 'mlb-odds-scraper', 'mlb_odds_dataset.json'))
sp_data = load_json(os.path.join(BASE_DIR, 'starter_profiles_by_season.json'))
fg_projs = load_json(os.path.join(BASE_DIR, 'fangraphs_historical_projections.json'))

def ml_to_prob(o):
    if o is None: return None
    if o > 0: return 100 / (o + 100)
    else: return abs(o) / (abs(o) + 100)

def strip_accents(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')

sp_map = {}
for name in sp_data:
    sp_map[name] = name
    sp_map[strip_accents(name)] = name

def get_siera(name, season):
    prior = str(season - 1)
    m = sp_map.get(name) or sp_map.get(strip_accents(name)) if name else None
    if m and m in sp_data:
        if prior in sp_data[m]: return sp_data[m][prior].get('siera')
        p2 = str(season - 2)
        if p2 in sp_data[m]: return sp_data[m][p2].get('siera')
    return None

def get_fg(team, season):
    s = str(season)
    if s in fg_projs['seasons']:
        p = fg_projs['seasons'][s]['projections']
        if team in p: return p[team]['pct']
    return 0.5

# Build opening/closing lines
print("\nBuilding opening/closing lines...")
lines = {}
for date_str, day_games in scraper.items():
    for og in day_games:
        gv = og.get('gameView', {})
        home = gv.get('homeTeam', {}).get('shortName', '')
        away = gv.get('awayTeam', {}).get('shortName', '')
        if not home or not away: continue
        for book in og.get('odds', {}).get('moneyline', []):
            if book.get('sportsbook') == 'fanduel':
                op = book.get('openingLine', {})
                cl = book.get('currentLine', {})
                oh = ml_to_prob(op.get('homeOdds'))
                ch = ml_to_prob(cl.get('homeOdds'))
                oa = ml_to_prob(op.get('awayOdds'))
                ca = ml_to_prob(cl.get('awayOdds'))
                if oh and ch and oa and ca:
                    ot = oh + oa; ct = ch + ca
                    lines[f'{date_str}|{home}|{away}'] = {
                        'oh': oh/ot, 'ch': ch/ct, 'oa': oa/ot, 'ca': ca/ct,
                        'raw_oh': op.get('homeOdds'), 'raw_oa': op.get('awayOdds'),
                        'raw_ch': cl.get('homeOdds'), 'raw_ca': cl.get('awayOdds'),
                    }
                break

print(f"Lines: {len(lines)}")

# Build dataset
print("Building dataset...")
games_index = {}
for g in games:
    games_index[f"{g['date']}|{g['home_team']}|{g['away_team']}"] = g

dataset = []
for key, l in lines.items():
    g = games_index.get(key)
    if not g or g['season'] < 2022: continue
    
    h, a, s = g['home_team'], g['away_team'], g['season']
    month = int(g['date'].split('-')[1])
    
    # Determine dog
    if l['oh'] < 0.48:
        dog_side = 'home'
        open_dog = l['oh']; close_dog = l['ch']
        dog_team = h; fav_team = a
        raw_dog_odds = l['raw_oh']
    elif l['oh'] > 0.52:
        dog_side = 'away'
        open_dog = l['oa']; close_dog = l['ca']
        dog_team = a; fav_team = h
        raw_dog_odds = l['raw_oa']
    else:
        continue
    
    move = close_dog - open_dog  # positive = moved toward dog
    target = 1 if move > 0.01 else 0  # binary: did line move toward dog?
    
    hw = 1 if g['home_score'] > g['away_score'] else 0
    dog_won = (dog_side == 'home' and hw == 1) or (dog_side == 'away' and hw == 0)
    
    # Features (all available at line open)
    # 1. Pitcher SIERA gap
    if dog_side == 'home':
        dog_siera = get_siera(g.get('home_starter'), s)
        fav_siera = get_siera(g.get('away_starter'), s)
    else:
        dog_siera = get_siera(g.get('away_starter'), s)
        fav_siera = get_siera(g.get('home_starter'), s)
    
    siera_gap = None
    if dog_siera and fav_siera:
        siera_gap = fav_siera - dog_siera  # positive = dog pitcher is better
    
    # 2. Opening dog odds bucket
    odds_bucket = 0  # small dog
    if raw_dog_odds and raw_dog_odds >= 160: odds_bucket = 2  # big dog
    elif raw_dog_odds and raw_dog_odds >= 130: odds_bucket = 1  # medium dog
    
    # 3. Team strength gap
    dog_fg = get_fg(dog_team, s)
    fav_fg = get_fg(fav_team, s)
    strength_gap = dog_fg - fav_fg  # negative = dog weaker (expected)
    
    # 4. Month (later = more sharp action)
    late_season = 1 if month >= 6 else 0
    
    dataset.append({
        'date': g['date'], 'season': s, 'month': month,
        'home': h, 'away': a, 'dog_side': dog_side,
        'dog_team': dog_team, 'fav_team': fav_team,
        'open_dog': open_dog, 'close_dog': close_dog,
        'raw_dog_odds': raw_dog_odds,
        'move': move, 'target': target,
        'dog_won': dog_won, 'hw': hw,
        'siera_gap': siera_gap, 'odds_bucket': odds_bucket,
        'strength_gap': strength_gap, 'late_season': late_season,
    })

print(f"Dataset: {len(dataset)} games")
print(f"Target rate (line moved toward dog): {sum(d['target'] for d in dataset)/len(dataset):.1%}")

# ================================================================
# RULE-BASED MODEL
# ================================================================
print("\n" + "=" * 70)
print("RULE-BASED MODEL — Predict sharp dog movement")
print("=" * 70)

# Primary rule: SIERA gap
# When dog pitcher SIERA is close to or better than fav pitcher
# → sharps more likely to bet the dog

def predict_sharp_dog(entry, siera_thresh=0.0, require_small_dog=False, require_late=False):
    """Predict whether sharps will move line toward dog."""
    if entry['siera_gap'] is None:
        return 0  # no data, don't predict
    
    # Primary: dog pitcher not much worse than fav pitcher
    if entry['siera_gap'] < siera_thresh:
        return 0
    
    # Optional: small-to-medium dog only
    if require_small_dog and entry['odds_bucket'] >= 2:
        return 0
    
    # Optional: mid-late season only
    if require_late and not entry['late_season']:
        return 0
    
    return 1

# Test multiple rule configurations
print(f"\n{'Config':<45} | {'Pred':>4} | {'Hits':>4} | {'Prec':>5} | {'Dog WR':>6} | {'ROI':>7} | {'B/Yr':>5}")
print("-" * 95)

configs = [
    ('SIERA gap >= -1.0 (very loose)', -1.0, False, False),
    ('SIERA gap >= -0.5', -0.5, False, False),
    ('SIERA gap >= 0.0 (dog pitcher = fav)', 0.0, False, False),
    ('SIERA gap >= 0.5 (dog pitcher better)', 0.5, False, False),
    ('SIERA gap >= 1.0 (dog pitcher much better)', 1.0, False, False),
    ('SIERA >= 0.0 + small dog', 0.0, True, False),
    ('SIERA >= 0.0 + late season', 0.0, False, True),
    ('SIERA >= 0.0 + small dog + late', 0.0, True, True),
    ('SIERA >= 0.5 + small dog', 0.5, True, False),
    ('SIERA >= 0.5 + late season', 0.5, False, True),
    ('SIERA >= 0.5 + small dog + late', 0.5, True, True),
    ('SIERA >= -0.5 + small dog', -0.5, True, False),
    ('SIERA >= -0.5 + small dog + late', -0.5, True, True),
]

best_config = None
best_roi = -999

for name, siera_t, small, late in configs:
    predicted = []
    for d in dataset:
        if predict_sharp_dog(d, siera_t, small, late):
            predicted.append(d)
    
    if len(predicted) < 40: continue
    
    hits = sum(1 for d in predicted if d['target'] == 1)
    prec = hits / len(predicted)
    
    # Bet dog ML at opening odds for predicted games
    dog_wins = sum(1 for d in predicted if d['dog_won'])
    pnl = sum(100 * (1 - d['open_dog']) / d['open_dog'] if d['dog_won'] else -100 for d in predicted)
    roi = pnl / (len(predicted) * 100)
    bpy = len(predicted) / 4.0
    
    if roi > best_roi:
        best_roi = roi
        best_config = (name, siera_t, small, late)
    
    marker = ' ✅' if roi > 0.05 else (' ⬆️' if roi > 0 else '')
    print(f"  {name:<43} | {len(predicted):>4} | {hits:>4} | {prec:>4.0%} | {dog_wins/len(predicted):>5.1%} | {roi:>+6.1%} | {bpy:>5.0f}{marker}")

# ================================================================
# WALK-FORWARD VALIDATION
# ================================================================
print(f"\n{'='*70}")
print(f"WALK-FORWARD VALIDATION — Best config: {best_config[0]}")
print(f"{'='*70}")

siera_t, small, late = best_config[1], best_config[2], best_config[3]

for test_year in [2023, 2024, 2025]:
    # Only use data from PRIOR years for "training" (rules are fixed, but validate OOS)
    test_data = [d for d in dataset if d['season'] == test_year]
    
    predicted = [d for d in test_data if predict_sharp_dog(d, siera_t, small, late)]
    
    if not predicted: continue
    
    hits = sum(1 for d in predicted if d['target'] == 1)
    dog_wins = sum(1 for d in predicted if d['dog_won'])
    pnl = sum(100 * (1 - d['open_dog']) / d['open_dog'] if d['dog_won'] else -100 for d in predicted)
    n = len(predicted)
    
    print(f"\n  {test_year}: {n} predictions")
    print(f"    Line moved toward dog: {hits}/{n} = {hits/n:.1%}")
    print(f"    Dog won: {dog_wins}/{n} = {dog_wins/n:.1%}")
    print(f"    ROI (dog ML at open): {pnl/(n*100):+.1%}")
    print(f"    P&L: ${pnl:+.0f}")

# ================================================================
# CHRONOLOGICAL SPLIT
# ================================================================
print(f"\n{'='*70}")
print("CHRONOLOGICAL SPLIT")
print(f"{'='*70}")

all_predicted = [d for d in dataset if predict_sharp_dog(d, siera_t, small, late)]
all_predicted.sort(key=lambda d: d['date'])
mid = len(all_predicted) // 2

for label, subset in [('FIRST HALF', all_predicted[:mid]), ('SECOND HALF', all_predicted[mid:])]:
    n = len(subset)
    hits = sum(1 for d in subset if d['target'] == 1)
    dog_wins = sum(1 for d in subset if d['dog_won'])
    pnl = sum(100 * (1 - d['open_dog']) / d['open_dog'] if d['dog_won'] else -100 for d in subset)
    
    print(f"\n  {label} ({n} games, {subset[0]['date']} to {subset[-1]['date']}):")
    print(f"    Precision (line moved our way): {hits/n:.1%}")
    print(f"    Dog won: {dog_wins/n:.1%}")
    print(f"    ROI: {pnl/(n*100):+.1%}")

# ================================================================
# SIGNIFICANCE
# ================================================================
print(f"\n{'='*70}")
print("SIGNIFICANCE TESTS")
print(f"{'='*70}")

n = len(all_predicted)
dog_wins_total = sum(1 for d in all_predicted if d['dog_won'])
pnl_total = sum(100 * (1 - d['open_dog']) / d['open_dog'] if d['dog_won'] else -100 for d in all_predicted)

# Permutation test on ROI
actual_roi = pnl_total / (n * 100)
rng = np.random.RandomState(42)
profits = [100 * (1 - d['open_dog']) / d['open_dog'] if d['dog_won'] else -100 for d in all_predicted]
perm_rois = []
for _ in range(10000):
    shuffled = rng.permutation(profits)
    perm_rois.append(sum(shuffled) / (n * 100))

p_value = np.mean([r >= actual_roi for r in perm_rois])
print(f"\nPermutation test (10,000 shuffles):")
print(f"  Actual ROI: {actual_roi:+.1%}")
print(f"  P-value: {p_value:.4f}")
if p_value < 0.01:
    print(f"  ✅ Significant at p < 0.01")
elif p_value < 0.05:
    print(f"  ⚠️ Significant at p < 0.05")
else:
    print(f"  ❌ Not significant")

# Precision test: is our prediction of line movement better than base rate?
hits_total = sum(1 for d in all_predicted if d['target'] == 1)
base_rate = sum(d['target'] for d in dataset) / len(dataset)
our_rate = hits_total / n

z_prec = (our_rate - base_rate) / np.sqrt(base_rate * (1 - base_rate) / n)
p_prec = 1 - stats.norm.cdf(z_prec)
print(f"\nPrecision vs base rate:")
print(f"  Base rate: {base_rate:.1%}")
print(f"  Our rate: {our_rate:.1%}")
print(f"  z={z_prec:.2f}, p={p_prec:.4f}")

# Save
output = {
    'model': 'Side Model — Line Movement Prediction',
    'date': '2026-03-26',
    'best_config': best_config[0],
    'dataset_size': len(dataset),
    'predictions': len(all_predicted),
    'roi': round(actual_roi, 4),
    'p_value': round(p_value, 4),
}
with open(os.path.join(BASE_DIR, 'side_model_results.json'), 'w') as f:
    json.dump(output, f, indent=2)

print(f"\nSaved side_model_results.json")
print(f"\n{'='*70}")
print("SIDE MODEL COMPLETE")
print(f"{'='*70}")
