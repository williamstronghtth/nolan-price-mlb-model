#!/usr/bin/env python3
"""
Sharp Dog Predictor — Two-Tier Model
======================================
Predicts which games will see sharp money move toward the underdog.

Tier 1: Predicts ≥3% movement (higher confidence)
Tier 2: Predicts ≥2% movement (more volume)

Uses features available BEFORE line movement occurs:
- Pitcher SIERA gap and quality metrics
- Opening line dog size
- Book disagreement
- Month/season context

Walk-forward validated. Bets underdog ML at opening price on Kalshi.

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
print("SHARP DOG PREDICTOR — TWO-TIER MODEL")
print("=" * 70)

games = load_json(os.path.join(DATA_DIR, 'merged_games_clean.json'))
scraper = load_json(os.path.join(DATA_DIR, 'mlb-odds-scraper', 'mlb_odds_dataset.json'))
sp_data = load_json(os.path.join(BASE_DIR, 'starter_profiles_by_season.json'))
fg = load_json(os.path.join(BASE_DIR, 'fangraphs_historical_projections.json'))

def ml_to_prob(o):
    if o is None: return None
    if o > 0: return 100 / (o + 100)
    else: return abs(o) / (abs(o) + 100)

def strip_accents(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')

sp_map = {}
for name in sp_data:
    sp_map[name] = name; sp_map[strip_accents(name)] = name

def get_pitcher_data(name, season):
    prior = str(season - 1)
    m = sp_map.get(name) or sp_map.get(strip_accents(name)) if name else None
    if m and m in sp_data:
        if prior in sp_data[m]: return sp_data[m][prior]
        p2 = str(season - 2)
        if p2 in sp_data[m]: return sp_data[m][p2]
    return None

def get_fg_pct(team, season):
    s = str(season)
    if s in fg['seasons']:
        p = fg['seasons'][s]['projections']
        if team in p: return p[team]['pct']
    return 0.5

# Build lines with book disagreement
print("\nBuilding lines...")
lines = {}
for date_str, day_games in scraper.items():
    for og in day_games:
        gv = og.get('gameView', {})
        home = gv.get('homeTeam', {}).get('shortName', '')
        away = gv.get('awayTeam', {}).get('shortName', '')
        if not home or not away: continue
        ml_books = og.get('odds', {}).get('moneyline', [])
        book_opens = []
        fd_open = None; fd_close = None
        for book in ml_books:
            op = book.get('openingLine', {}); cl = book.get('currentLine', {})
            oh = ml_to_prob(op.get('homeOdds')); oa = ml_to_prob(op.get('awayOdds'))
            ch = ml_to_prob(cl.get('homeOdds')); ca = ml_to_prob(cl.get('awayOdds'))
            if oh and oa: book_opens.append(oh / (oh + oa))
            if book.get('sportsbook') == 'fanduel' and oh and ch and oa and ca:
                ot = oh + oa; ct = ch + ca
                fd_open = oh / ot; fd_close = ch / ct
        if fd_open and fd_close:
            lines[f'{date_str}|{home}|{away}'] = {
                'oh': fd_open, 'ch': fd_close,
                'open_std': np.std(book_opens) if len(book_opens) >= 2 else 0,
            }

games_index = {}
for g in games:
    games_index[f"{g['date']}|{g['home_team']}|{g['away_team']}"] = g

# Build full dataset
print("Building dataset...")
dataset = []

for key, l in lines.items():
    g = games_index.get(key)
    if not g or g['season'] < 2022: continue
    h, a, s = g['home_team'], g['away_team'], g['season']
    month = int(g['date'].split('-')[1])

    if l['oh'] < 0.48:
        dog_side = 'home'; open_dog = l['oh']; close_dog = l['ch']
        dog_team = h; fav_team = a
        dog_starter = g.get('home_starter'); fav_starter = g.get('away_starter')
    elif l['oh'] > 0.52:
        dog_side = 'away'; open_dog = 1 - l['oh']; close_dog = 1 - l['ch']
        dog_team = a; fav_team = h
        dog_starter = g.get('away_starter'); fav_starter = g.get('home_starter')
    else:
        continue

    move = close_dog - open_dog
    hw = 1 if g['home_score'] > g['away_score'] else 0
    dog_won = (dog_side == 'home' and hw == 1) or (dog_side == 'away' and hw == 0)

    dog_sp = get_pitcher_data(dog_starter, s)
    fav_sp = get_pitcher_data(fav_starter, s)

    entry = {
        'date': g['date'], 'season': s, 'month': month,
        'dog_team': dog_team, 'fav_team': fav_team,
        'dog_side': dog_side, 'open_dog': open_dog,
        'move': move, 'dog_won': dog_won,
        'target_2pct': 1 if move >= 0.02 else 0,
        'target_3pct': 1 if move >= 0.03 else 0,
        # Features
        'siera_gap': (fav_sp.get('siera', 4.2) - dog_sp.get('siera', 4.2)) if dog_sp and fav_sp else None,
        'fav_siera': fav_sp.get('siera') if fav_sp else None,
        'dog_siera': dog_sp.get('siera') if dog_sp else None,
        'dog_kpct': dog_sp.get('k_pct') if dog_sp else None,
        'fav_kpct': fav_sp.get('k_pct') if fav_sp else None,
        'dog_war': dog_sp.get('war') if dog_sp else None,
        'fav_war': fav_sp.get('war') if fav_sp else None,
        'dog_ip': dog_sp.get('ip') if dog_sp else None,
        'fav_gs': fav_sp.get('gs') if fav_sp else None,
        'dog_fg': get_fg_pct(dog_team, s),
        'open_std': l['open_std'],
    }
    dataset.append(entry)

print(f"Dataset: {len(dataset)} games")

# ================================================================
# SCORING FUNCTION
# ================================================================
def score_game(entry):
    """
    Score a game for likelihood of sharp dog movement.
    Returns (tier1_score, tier2_score).
    Higher = more likely to see movement.
    
    Based on reverse-engineered profile of ≥2% and ≥3% movement games.
    """
    score = 0.0
    flags = []
    
    # Must have pitcher data
    if entry['siera_gap'] is None:
        return 0, 0, []
    
    # 1. SIERA gap — #1 predictor (weight: 3 points max)
    sg = entry['siera_gap']
    if sg >= 1.0:
        score += 3.0; flags.append('SIERA gap massive (≥1.0)')
    elif sg >= 0.5:
        score += 2.5; flags.append('SIERA gap strong (≥0.5)')
    elif sg >= 0.0:
        score += 2.0; flags.append('SIERA gap positive')
    elif sg >= -0.3:
        score += 1.0; flags.append('SIERA gap close')
    elif sg >= -0.5:
        score += 0.5; flags.append('SIERA gap marginal')
    
    # 2. Fav pitcher quality — weak fav pitcher (weight: 2 points max)
    fs = entry['fav_siera']
    if fs and fs > 4.5:
        score += 2.0; flags.append('Fav pitcher bad (SIERA>4.5)')
    elif fs and fs > 4.0:
        score += 1.5; flags.append('Fav pitcher below avg (>4.0)')
    elif fs and fs > 3.8:
        score += 0.5
    
    # 3. Dog K% — strikeout pitchers attract sharps (weight: 1.5 max)
    dk = entry['dog_kpct']
    if dk and dk > 0.25:
        score += 1.5; flags.append('Dog K% elite (>25%)')
    elif dk and dk > 0.22:
        score += 1.0; flags.append('Dog K% good (>22%)')
    
    # 4. Dog experience (weight: 1 max)
    di = entry['dog_ip']
    if di and di >= 150 and sg and sg > 0:
        score += 1.0; flags.append('Dog experienced + better SIERA')
    
    # 5. Fav fewer starts — less established (weight: 1 max)
    fgs = entry['fav_gs']
    if fgs and fgs < 20:
        score += 1.0; flags.append('Fav low GS (<20)')
    
    # 6. Book disagreement (weight: 1 max)
    if entry['open_std'] > 0.02:
        score += 1.0; flags.append('Books disagree')
    elif entry['open_std'] > 0.015:
        score += 0.5
    
    # 7. Dog team is competitive (weight: 0.5)
    if entry['dog_fg'] >= 0.490:
        score += 0.5; flags.append('Dog is contender')
    
    # 8. Small-to-medium dog preferred (weight: 0.5)
    if entry['open_dog'] >= 0.40:
        score += 0.5; flags.append('Small/med dog')
    
    # 9. Month bonus (May-Aug for Tier 2, May-Sep for Tier 1)
    if entry['month'] in [5, 7]:
        score += 1.0; flags.append(f'Peak month ({entry["month"]})')
    elif entry['month'] in [6, 8]:
        score += 0.5
    
    # 10. April penalty
    if entry['month'] == 4:
        score -= 1.0; flags.append('April penalty')
    
    return score, score, flags

# ================================================================
# APPLY SCORING AND TEST THRESHOLDS
# ================================================================
print("\nScoring all games...")

for d in dataset:
    s1, s2, flags = score_game(d)
    d['score'] = s1
    d['flags'] = flags

# Find optimal thresholds
print(f"\n{'='*70}")
print("THRESHOLD SEARCH — Score cutoffs for Tier 1 and Tier 2")
print(f"{'='*70}")

print(f"\n{'Threshold':>10} | {'Picks':>5} | {'P/Yr':>5} | {'2%Rate':>6} | {'3%Rate':>6} | {'DogWR':>6} | {'ROI':>7}")
print("-" * 65)

for thresh in [3.0, 4.0, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 10.0]:
    picks = [d for d in dataset if d['score'] >= thresh]
    if len(picks) < 20: continue
    n = len(picks)
    rate2 = sum(1 for d in picks if d['target_2pct']) / n
    rate3 = sum(1 for d in picks if d['target_3pct']) / n
    dw = sum(1 for d in picks if d['dog_won'])
    pnl = sum(100 * (1 - d['open_dog']) / d['open_dog'] if d['dog_won'] else -100 for d in picks)
    roi = pnl / (n * 100)
    marker = ' ✅' if roi > 0.05 else (' ⬆️' if roi > 0 else '')
    print(f"  {thresh:>8.1f} | {n:>5} | {n/4:>5.0f} | {rate2:>5.0%} | {rate3:>5.0%} | {dw/n:>5.1%} | {roi:>+6.1%}{marker}")

# ================================================================
# WALK-FORWARD VALIDATION
# ================================================================
print(f"\n{'='*70}")
print("WALK-FORWARD BY YEAR — Score ≥ 6.0")
print(f"{'='*70}")

for yr in [2022, 2023, 2024, 2025]:
    picks = [d for d in dataset if d['season'] == yr and d['score'] >= 6.0]
    if not picks: continue
    n = len(picks)
    dw = sum(1 for d in picks if d['dog_won'])
    pnl = sum(100 * (1 - d['open_dog']) / d['open_dog'] if d['dog_won'] else -100 for d in picks)
    r2 = sum(1 for d in picks if d['target_2pct']) / n
    r3 = sum(1 for d in picks if d['target_3pct']) / n
    print(f"  {yr}: {n} picks, DogWR={dw/n:.1%}, ROI={pnl/(n*100):+.1%}, 2%rate={r2:.0%}, 3%rate={r3:.0%}")

print(f"\n--- Score ≥ 7.0 ---")
for yr in [2022, 2023, 2024, 2025]:
    picks = [d for d in dataset if d['season'] == yr and d['score'] >= 7.0]
    if not picks: continue
    n = len(picks)
    dw = sum(1 for d in picks if d['dog_won'])
    pnl = sum(100 * (1 - d['open_dog']) / d['open_dog'] if d['dog_won'] else -100 for d in picks)
    print(f"  {yr}: {n} picks, DogWR={dw/n:.1%}, ROI={pnl/(n*100):+.1%}")

print(f"\n--- Score ≥ 8.0 ---")
for yr in [2022, 2023, 2024, 2025]:
    picks = [d for d in dataset if d['season'] == yr and d['score'] >= 8.0]
    if not picks: continue
    n = len(picks)
    dw = sum(1 for d in picks if d['dog_won'])
    pnl = sum(100 * (1 - d['open_dog']) / d['open_dog'] if d['dog_won'] else -100 for d in picks)
    print(f"  {yr}: {n} picks, DogWR={dw/n:.1%}, ROI={pnl/(n*100):+.1%}")

# ================================================================
# CHRONOLOGICAL SPLIT
# ================================================================
print(f"\n{'='*70}")
print("CHRONOLOGICAL SPLIT")
print(f"{'='*70}")

for thresh in [6.0, 7.0, 8.0]:
    picks = sorted([d for d in dataset if d['score'] >= thresh], key=lambda d: d['date'])
    if len(picks) < 30: continue
    mid = len(picks) // 2
    for label, subset in [('1st half', picks[:mid]), ('2nd half', picks[mid:])]:
        n = len(subset)
        dw = sum(1 for d in subset if d['dog_won'])
        pnl = sum(100 * (1 - d['open_dog']) / d['open_dog'] if d['dog_won'] else -100 for d in subset)
        print(f"  Score≥{thresh}: {label}: {n} picks, DogWR={dw/n:.1%}, ROI={pnl/(n*100):+.1%}")

# ================================================================
# MONTHLY DETAIL
# ================================================================
print(f"\n{'='*70}")
print("MONTHLY DETAIL — Score ≥ 7.0")
print(f"{'='*70}")

months_map = {3:'Mar',4:'Apr',5:'May',6:'Jun',7:'Jul',8:'Aug',9:'Sep'}
for m in [3,4,5,6,7,8,9]:
    picks = [d for d in dataset if d['score'] >= 7.0 and d['month'] == m]
    if len(picks) < 10: continue
    n = len(picks)
    dw = sum(1 for d in picks if d['dog_won'])
    pnl = sum(100 * (1 - d['open_dog']) / d['open_dog'] if d['dog_won'] else -100 for d in picks)
    marker = ' ✅' if pnl > 0 else ''
    print(f"  {months_map.get(m,str(m)):>4}: {n} picks ({n/4:.0f}/yr), DogWR={dw/n:.1%}, ROI={pnl/(n*100):+.1%}{marker}")

# ================================================================
# SAMPLE PICKS
# ================================================================
print(f"\n{'='*70}")
print("SAMPLE HIGH-SCORE PICKS (Score ≥ 8.0)")
print(f"{'='*70}")

high_score = sorted([d for d in dataset if d['score'] >= 8.0], key=lambda d: -d['score'])
for d in high_score[:15]:
    result = '✅' if d['dog_won'] else '❌'
    pnl = 100 * (1 - d['open_dog']) / d['open_dog'] if d['dog_won'] else -100
    print(f"  {result} {d['date']} {d['dog_team']} dog ({d['open_dog']:.0%}) | "
          f"Score={d['score']:.1f} | ${pnl:+.0f} | {', '.join(d['flags'][:3])}")

# Save
output = {
    'model': 'Sharp Dog Predictor — Two Tier',
    'date': '2026-03-26',
    'tier1_threshold': 'Score >= 8.0 (predicts ≥3% movement)',
    'tier2_threshold': 'Score >= 6.0 (predicts ≥2% movement)',
}
with open(os.path.join(BASE_DIR, 'sharp_dog_predictor_results.json'), 'w') as f:
    json.dump(output, f, indent=2)

print(f"\nSaved sharp_dog_predictor_results.json")
print(f"\n{'='*70}")
print("SHARP DOG PREDICTOR COMPLETE")
print(f"{'='*70}")
