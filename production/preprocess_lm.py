#!/usr/bin/env python3
"""Pre-process the 77MB odds dataset into a lightweight line movement lookup."""
import json
import numpy as np
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), '..', 'data')

print("Loading odds dataset (77MB)...")
with open(os.path.join(DATA_DIR, 'mlb-odds-scraper', 'mlb_odds_dataset.json')) as f:
    odds_dataset = json.load(f)
print(f"Loaded {len(odds_dataset)} dates")

def ml_to_prob(ml):
    if ml is None: return None
    if ml > 0: return 100 / (ml + 100)
    else: return abs(ml) / (abs(ml) + 100)

lm_lookup = {}
matched = 0

for date_str, day_games in odds_dataset.items():
    for og in day_games:
        gv = og.get('gameView', {})
        home_short = gv.get('homeTeam', {}).get('shortName', '')
        away_short = gv.get('awayTeam', {}).get('shortName', '')
        if not home_short or not away_short:
            continue
        
        key = f"{date_str}|{home_short}|{away_short}"
        odds = og.get('odds', {})
        
        # ML shifts across books
        ml_shifts = []
        for book in odds.get('moneyline', []):
            op = book.get('openingLine', {})
            cl = book.get('currentLine', {})
            op_h = ml_to_prob(op.get('homeOdds'))
            cl_h = ml_to_prob(cl.get('homeOdds'))
            if op_h is not None and cl_h is not None:
                ml_shifts.append(cl_h - op_h)
        
        # RL odds shifts
        rl_shifts = []
        for book in odds.get('pointspread', []):
            op = book.get('openingLine', {})
            cl = book.get('currentLine', {})
            if op.get('homeOdds') is not None and cl.get('homeOdds') is not None:
                rl_shifts.append(cl['homeOdds'] - op['homeOdds'])
        
        # Total shifts
        total_shifts = []
        for book in odds.get('totals', []):
            op = book.get('openingLine', {})
            cl = book.get('currentLine', {})
            if op.get('total') is not None and cl.get('total') is not None:
                total_shifts.append(cl['total'] - op['total'])
        
        feat = {}
        if ml_shifts:
            feat['ml_shift'] = round(float(np.mean(ml_shifts)), 5)
            directions = [1 if s > 0.005 else (-1 if s < -0.005 else 0) for s in ml_shifts]
            most_common = max(set(directions), key=directions.count) if directions else 0
            feat['book_consensus'] = sum(1 for d in directions if d == most_common and d != 0)
        else:
            feat['ml_shift'] = 0.0
            feat['book_consensus'] = 0
        
        feat['rl_odds_shift'] = round(float(np.mean(rl_shifts)), 2) if rl_shifts else 0.0
        feat['total_shift'] = round(float(np.mean(total_shifts)), 2) if total_shifts else 0.0
        
        lm_lookup[key] = feat
        matched += 1

print(f"Processed {matched} games")

out_path = os.path.join(BASE_DIR, 'lm_lookup.json')
with open(out_path, 'w') as f:
    json.dump(lm_lookup, f)
print(f"Saved: {out_path} ({os.path.getsize(out_path) / 1024 / 1024:.1f} MB)")
