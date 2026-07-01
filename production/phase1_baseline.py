#!/usr/bin/env python3
"""
Phase 1 — Foundation Baseline
===============================
Step 1: True team strength (Bayesian blend of prior + Pythagorean, K=45)
Step 2: Log5 head-to-head win probability
Step 3: Home field advantage (verify from data, apply flat)

Checkpoint: Does this predict winners better than the closing moneyline?

Walk-forward. No lookahead. Clean data only.

Author: Nolan Price
Date: 2026-03-26
"""

import json
import os
import numpy as np
from collections import defaultdict
from scipy import stats

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), '..', 'data')

def load_json(path):
    with open(path) as f:
        return json.load(f)

print("=" * 70)
print("PHASE 1 — FOUNDATION BASELINE")
print("=" * 70)

games = load_json(os.path.join(DATA_DIR, 'merged_games_clean.json'))
games_sorted = sorted(games, key=lambda g: (g['date'], g['game_id']))

print(f"Clean games: {len(games)}")

# ===================================================================
# STEP 1: True Team Strength
# ===================================================================
# Bayesian blend: Blended = (n/(n+K)) * Current_Pyth + (K/(n+K)) * Prior
# K = 45 games
# Prior for backtesting: prior year's Pythagorean regressed 30% toward .500
# Prior for 2026 live: FanGraphs projections

K = 45
EXP = 1.83
REGRESSION_FACTOR = 0.30  # regress prior-year Pyth 30% toward .500

# Build prior-year Pythagorean for each team-season
def compute_season_pyth(games, season):
    """Compute final Pythagorean for each team in a given season."""
    team_rs = defaultdict(int)
    team_ra = defaultdict(int)
    team_g = defaultdict(int)
    
    for g in games:
        if g['season'] != season:
            continue
        h, a = g['home_team'], g['away_team']
        team_rs[h] += g['home_score']
        team_ra[h] += g['away_score']
        team_g[h] += 1
        team_rs[a] += g['away_score']
        team_ra[a] += g['home_score']
        team_g[a] += 1
    
    pyths = {}
    for team in team_rs:
        rs, ra = team_rs[team], team_ra[team]
        if ra == 0:
            pyths[team] = 0.600
        elif rs == 0:
            pyths[team] = 0.400
        else:
            pyths[team] = rs**EXP / (rs**EXP + ra**EXP)
    return pyths

# Build priors for each test season
# For 2022: use 2021 Pyth regressed toward .500
# For 2023: use 2022 Pyth regressed toward .500
# etc.
season_priors = {}
for prior_year in [2021, 2022, 2023, 2024]:
    test_year = prior_year + 1
    pyths = compute_season_pyth(games, prior_year)
    # Regress toward .500
    regressed = {}
    for team, p in pyths.items():
        regressed[team] = p * (1 - REGRESSION_FACTOR) + 0.500 * REGRESSION_FACTOR
    season_priors[test_year] = regressed

print("\nSeason priors (regressed prior-year Pyth):")
for year, priors in season_priors.items():
    top = sorted(priors.items(), key=lambda x: x[1], reverse=True)[:3]
    bot = sorted(priors.items(), key=lambda x: x[1])[:3]
    print(f"  {year}: Top={[(t,f'{p:.3f}') for t,p in top]}, Bot={[(t,f'{p:.3f}') for t,p in bot]}")

# ===================================================================
# Rolling Pythagorean + Bayesian Blend (walk-forward)
# ===================================================================
print("\nComputing walk-forward blended team strength...")

# Track rolling runs for each team-season
team_runs = defaultdict(lambda: {'rs': 0, 'ra': 0, 'games': 0})
game_team_strength = {}  # game_id -> (home_blended, away_blended)

for g in games_sorted:
    gid = g['game_id']
    season = g['season']
    home, away = g['home_team'], g['away_team']
    
    if season < 2022:
        # Just accumulate data for priors, don't test
        team_runs[f"{home}_{season}"]['rs'] += g['home_score']
        team_runs[f"{home}_{season}"]['ra'] += g['away_score']
        team_runs[f"{home}_{season}"]['games'] += 1
        team_runs[f"{away}_{season}"]['rs'] += g['away_score']
        team_runs[f"{away}_{season}"]['ra'] += g['home_score']
        team_runs[f"{away}_{season}"]['games'] += 1
        continue
    
    # Get prior for this team
    priors = season_priors.get(season, {})
    home_prior = priors.get(home, 0.500)
    away_prior = priors.get(away, 0.500)
    
    # Get current-season rolling Pythagorean
    home_key = f"{home}_{season}"
    away_key = f"{away}_{season}"
    
    home_data = team_runs[home_key]
    away_data = team_runs[away_key]
    
    def current_pyth(data):
        if data['games'] < 5 or data['ra'] == 0:
            return None  # not enough data
        rs, ra = data['rs'], data['ra']
        return rs**EXP / (rs**EXP + ra**EXP)
    
    home_current = current_pyth(home_data)
    away_current = current_pyth(away_data)
    
    # Bayesian blend
    def blend(prior, current, n):
        if current is None:
            return prior
        weight_current = n / (n + K)
        weight_prior = K / (n + K)
        return weight_current * current + weight_prior * prior
    
    home_blended = blend(home_prior, home_current, home_data['games'])
    away_blended = blend(away_prior, away_current, away_data['games'])
    
    game_team_strength[gid] = (home_blended, away_blended)
    
    # Update AFTER computing (no lookahead)
    team_runs[home_key]['rs'] += g['home_score']
    team_runs[home_key]['ra'] += g['away_score']
    team_runs[home_key]['games'] += 1
    team_runs[away_key]['rs'] += g['away_score']
    team_runs[away_key]['ra'] += g['home_score']
    team_runs[away_key]['games'] += 1

print(f"Games with team strength: {len(game_team_strength)}")

# ===================================================================
# STEP 2: Log5 Head-to-Head Win Probability
# ===================================================================
# P(A wins) = (WA * (1-WB)) / ((WA * (1-WB)) + (WB * (1-WA)))

def log5(wa, wb):
    """Neutral-field win probability for team A vs team B."""
    num = wa * (1 - wb)
    denom = wa * (1 - wb) + wb * (1 - wa)
    if denom == 0:
        return 0.5
    return num / denom

# ===================================================================
# STEP 3: Home Field Advantage
# ===================================================================
# Data says 53.2% overall (2021-2025)
# Book says 54.0%
# Cannot reject 54% (p=0.066), and 54% is inside 95% CI
# Use our data: 53.2% = +3.2% HFA

HFA = 0.032  # home team gets +3.2% above neutral

def apply_hfa(neutral_prob, is_home_team_a=True):
    """Apply HFA to neutral-field probability."""
    if is_home_team_a:
        return min(neutral_prob + HFA, 0.95)
    else:
        return max(neutral_prob - HFA, 0.05)

# ===================================================================
# COMPUTE PREDICTIONS FOR ALL TEST GAMES
# ===================================================================
print("\n" + "=" * 70)
print("COMPUTING PREDICTIONS (2022-2025)")
print("=" * 70)

def ml_to_implied(odds):
    """Convert American odds to implied probability."""
    if odds > 0:
        return 100 / (odds + 100)
    else:
        return abs(odds) / (abs(odds) + 100)

predictions = []

for g in games_sorted:
    gid = g['game_id']
    season = g['season']
    if season < 2022:
        continue
    if gid not in game_team_strength:
        continue
    
    odds = g.get('odds') or {}
    ml = odds.get('moneyline') or {}
    ml_home = ml.get('home')
    ml_away = ml.get('away')
    
    if ml_home is None or ml_away is None:
        continue
    
    home, away = g['home_team'], g['away_team']
    home_str, away_str = game_team_strength[gid]
    
    # Log5 neutral
    neutral_home = log5(home_str, away_str)
    
    # Apply HFA
    model_home_prob = apply_hfa(neutral_home, is_home_team_a=True)
    
    # Market implied
    market_home = ml_to_implied(ml_home)
    market_away = ml_to_implied(ml_away)
    # Normalize to remove vig
    total_implied = market_home + market_away
    if total_implied == 0:
        continue
    market_home_fair = market_home / total_implied
    
    # Actual result
    home_won = 1 if g['home_score'] > g['away_score'] else 0
    
    predictions.append({
        'gid': gid,
        'season': season,
        'date': g['date'],
        'month': int(g['date'].split('-')[1]),
        'home': home,
        'away': away,
        'home_str': round(home_str, 4),
        'away_str': round(away_str, 4),
        'neutral_home': round(neutral_home, 4),
        'model_home_prob': round(model_home_prob, 4),
        'market_home_fair': round(market_home_fair, 4),
        'ml_home': ml_home,
        'ml_away': ml_away,
        'home_won': home_won,
        'score': f"{g['home_score']}-{g['away_score']}",
    })

print(f"Total predictions: {len(predictions)}")

# ===================================================================
# CHECKPOINT: Does our model predict winners better than the market?
# ===================================================================
print("\n" + "=" * 70)
print("CHECKPOINT — MODEL vs MARKET")
print("=" * 70)

# Metric 1: Accuracy (when model says >50%, did home win?)
model_correct = 0
market_correct = 0
both_correct = 0
total = len(predictions)

for p in predictions:
    model_says_home = p['model_home_prob'] > 0.5
    market_says_home = p['market_home_fair'] > 0.5
    actual_home = p['home_won'] == 1
    
    if model_says_home == actual_home:
        model_correct += 1
    if market_says_home == actual_home:
        market_correct += 1
    if model_says_home == actual_home and market_says_home == actual_home:
        both_correct += 1

print(f"\n1. RAW ACCURACY (picking the winner):")
print(f"   Model:  {model_correct}/{total} = {model_correct/total:.1%}")
print(f"   Market: {market_correct}/{total} = {market_correct/total:.1%}")
print(f"   Gap: {(model_correct - market_correct)/total:+.1%}")

# Metric 2: Brier Score (calibration — lower is better)
model_brier = np.mean([(p['model_home_prob'] - p['home_won'])**2 for p in predictions])
market_brier = np.mean([(p['market_home_fair'] - p['home_won'])**2 for p in predictions])
naive_brier = np.mean([(0.532 - p['home_won'])**2 for p in predictions])  # always predict HFA

print(f"\n2. BRIER SCORE (calibration, lower=better):")
print(f"   Model:  {model_brier:.4f}")
print(f"   Market: {market_brier:.4f}")
print(f"   Naive (always 53.2%): {naive_brier:.4f}")
print(f"   Model vs Market: {model_brier - market_brier:+.4f} ({'WORSE' if model_brier > market_brier else 'BETTER'})")

# Metric 3: Log-loss (more sensitive to confident wrong predictions)
def log_loss(prob, actual):
    prob = np.clip(prob, 0.01, 0.99)
    return -(actual * np.log(prob) + (1-actual) * np.log(1-prob))

model_logloss = np.mean([log_loss(p['model_home_prob'], p['home_won']) for p in predictions])
market_logloss = np.mean([log_loss(p['market_home_fair'], p['home_won']) for p in predictions])

print(f"\n3. LOG-LOSS (lower=better):")
print(f"   Model:  {model_logloss:.4f}")
print(f"   Market: {market_logloss:.4f}")
print(f"   Model vs Market: {model_logloss - market_logloss:+.4f} ({'WORSE' if model_logloss > market_logloss else 'BETTER'})")

# Metric 4: Where model disagrees with market — is model right?
print(f"\n4. DISAGREEMENT ANALYSIS:")
disagree_thresholds = [0.02, 0.03, 0.05, 0.07, 0.10]
for thresh in disagree_thresholds:
    disagree = [p for p in predictions if abs(p['model_home_prob'] - p['market_home_fair']) >= thresh]
    if len(disagree) < 20:
        continue
    # When model says higher than market, did home win more?
    model_higher = [p for p in disagree if p['model_home_prob'] > p['market_home_fair']]
    model_lower = [p for p in disagree if p['model_home_prob'] < p['market_home_fair']]
    
    mh_correct = sum(1 for p in model_higher if p['home_won'] == 1) if model_higher else 0
    ml_correct = sum(1 for p in model_lower if p['home_won'] == 0) if model_lower else 0
    
    total_disagree = len(model_higher) + len(model_lower)
    total_correct = mh_correct + ml_correct
    
    print(f"   Disagree by >= {thresh:.0%}: {total_disagree} games, "
          f"model right {total_correct}/{total_disagree} = {total_correct/total_disagree:.1%}" if total_disagree > 0 else "")

# Metric 5: Simulated moneyline betting
print(f"\n5. SIMULATED MONEYLINE BETTING:")
print(f"   (Bet $100 on model's pick when model disagrees with market by X%)")

def payout(odds, stake):
    if odds > 0:
        return stake * (odds / 100.0)
    else:
        return stake * (100.0 / abs(odds))

for min_edge in [0.01, 0.02, 0.03, 0.05, 0.07, 0.10]:
    bets = []
    for p in predictions:
        edge = p['model_home_prob'] - p['market_home_fair']
        
        if edge >= min_edge:
            # Bet home
            won = p['home_won'] == 1
            profit = payout(p['ml_home'], 100) if won else -100
            bets.append({'won': won, 'profit': profit})
        elif edge <= -min_edge:
            # Bet away
            won = p['home_won'] == 0
            profit = payout(p['ml_away'], 100) if won else -100
            bets.append({'won': won, 'profit': profit})
    
    if len(bets) < 20:
        continue
    
    n = len(bets)
    w = sum(1 for b in bets if b['won'])
    pnl = sum(b['profit'] for b in bets)
    wag = n * 100
    wr = w/n
    roi = pnl/wag
    
    print(f"   Edge >= {min_edge:.0%}: {n} bets ({n/4:.0f}/yr), "
          f"WR={wr:.1%}, ROI={roi:+.1%}, P&L=${pnl:+.0f}")

# Per-season breakdown for best config
print(f"\n6. PER-SEASON DETAIL (edge >= 3%):")
for season in [2022, 2023, 2024, 2025]:
    bets = []
    for p in predictions:
        if p['season'] != season:
            continue
        edge = p['model_home_prob'] - p['market_home_fair']
        if abs(edge) >= 0.03:
            if edge > 0:
                won = p['home_won'] == 1
                profit = payout(p['ml_home'], 100) if won else -100
            else:
                won = p['home_won'] == 0
                profit = payout(p['ml_away'], 100) if won else -100
            bets.append({'won': won, 'profit': profit})
    
    if not bets:
        continue
    n = len(bets)
    w = sum(1 for b in bets if b['won'])
    pnl = sum(b['profit'] for b in bets)
    print(f"   {season}: {n} bets, WR={w/n:.1%}, ROI={pnl/(n*100):+.1%}, P&L=${pnl:+.0f}")

# Significance test
print(f"\n7. SIGNIFICANCE TEST:")
# Is model accuracy significantly different from market accuracy?
# McNemar's test
model_right_market_wrong = 0
model_wrong_market_right = 0
for p in predictions:
    model_correct_p = (p['model_home_prob'] > 0.5) == (p['home_won'] == 1)
    market_correct_p = (p['market_home_fair'] > 0.5) == (p['home_won'] == 1)
    if model_correct_p and not market_correct_p:
        model_right_market_wrong += 1
    elif not model_correct_p and market_correct_p:
        model_wrong_market_right += 1

n_discordant = model_right_market_wrong + model_wrong_market_right
if n_discordant > 0:
    mcnemar_chi2 = (abs(model_right_market_wrong - model_wrong_market_right) - 1)**2 / n_discordant
    mcnemar_p = 1 - stats.chi2.cdf(mcnemar_chi2, 1)
    print(f"   McNemar's test (model vs market accuracy):")
    print(f"   Model right, market wrong: {model_right_market_wrong}")
    print(f"   Model wrong, market right: {model_wrong_market_right}")
    print(f"   Chi-squared: {mcnemar_chi2:.2f}, p-value: {mcnemar_p:.6f}")
    if mcnemar_p < 0.001:
        print(f"   ✅ Significant difference at p < 0.001")
    elif mcnemar_p < 0.05:
        print(f"   ⚠️ Significant at p < 0.05 but NOT at p < 0.001")
    else:
        print(f"   ❌ NOT significantly different from market")

# Is model accuracy significantly better than 50%?
z_model = (model_correct/total - 0.5) / np.sqrt(0.25/total)
p_model = 1 - stats.norm.cdf(z_model)  # one-tailed
print(f"\n   Model accuracy vs 50% (one-tailed):")
print(f"   z={z_model:.2f}, p={p_model:.6f}")
if p_model < 0.001:
    print(f"   ✅ Model significantly better than coin flip at p < 0.001")

# Save results
output = {
    'model': 'Phase 1 Baseline',
    'date': '2026-03-26',
    'config': {
        'K': K,
        'EXP': EXP,
        'REGRESSION_FACTOR': REGRESSION_FACTOR,
        'HFA': HFA,
    },
    'results': {
        'total_predictions': total,
        'model_accuracy': round(model_correct/total, 4),
        'market_accuracy': round(market_correct/total, 4),
        'model_brier': round(model_brier, 6),
        'market_brier': round(market_brier, 6),
        'model_logloss': round(model_logloss, 6),
        'market_logloss': round(market_logloss, 6),
    },
    'sample_predictions': predictions[:20],
}

out_path = os.path.join(BASE_DIR, 'phase1_results.json')
with open(out_path, 'w') as f:
    json.dump(output, f, indent=2, default=str)
print(f"\nSaved: {out_path}")

print(f"\n{'='*70}")
print("PHASE 1 COMPLETE")
print(f"{'='*70}")
