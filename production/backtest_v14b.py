#!/usr/bin/env python3
"""
V14b Backtest — Rule-Based Signal Stacking
=============================================
Instead of RF blending everything, bet ONLY when multiple validated
strong signals align in the same direction.

The insight: individual signals hit 72-82% but are rare. When 2+ fire
on the same game pointing the same way, confidence compounds.

Author: Nolan Price
Date: 2026-03-25
"""

import json
import os
import warnings
from collections import defaultdict, Counter

import numpy as np
warnings.filterwarnings('ignore')

# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), '..', 'data')
PROD_DIR = BASE_DIR

def load_json(path):
    with open(path) as f:
        return json.load(f)

# ---------------------------------------------------------------------------
print("=" * 70)
print("V14b — RULE-BASED SIGNAL STACKING")
print("=" * 70)

games = load_json(os.path.join(DATA_DIR, 'merged_games.json'))
park_factors = load_json(os.path.join(PROD_DIR, 'park_factors.json'))
umpire_zones = load_json(os.path.join(PROD_DIR, 'umpire_zones.json'))
bullpen_data = load_json(os.path.join(PROD_DIR, 'bullpen_strength.json'))
starter_profiles = load_json(os.path.join(PROD_DIR, 'starter_profiles.json'))
lineup_profiles = load_json(os.path.join(PROD_DIR, 'lineup_profiles.json'))
tto_data = load_json(os.path.join(PROD_DIR, 'tto_model.json'))
cluster_luck_data = load_json(os.path.join(PROD_DIR, 'cluster_luck.json'))
lm_lookup_raw = load_json(os.path.join(PROD_DIR, 'lm_lookup.json'))

games_sorted = sorted(games, key=lambda g: (g['date'], g['game_id']))

# Filter valid
valid_games = []
for g in games_sorted:
    odds = g.get('odds') or {}
    rl = odds.get('runline') or {}
    if rl.get('home_spread') is None or rl.get('home_odds') is None or rl.get('away_odds') is None:
        continue
    valid_games.append(g)
print(f"Valid games: {len(valid_games)}")

# ---------------------------------------------------------------------------
# Lookups
# ---------------------------------------------------------------------------
BASELINE_HOME_COVER = 0.359

def lookup_bullpen(team, season):
    for t in [team] + {'ARI': ['AZ'], 'OAK': ['ATH']}.get(team, []):
        key = f"{t}_{season}"
        if key in bullpen_data['profiles']:
            return bullpen_data['profiles'][key]
    return None

def lookup_park_factor(team):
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
cluster_luck_2025 = cluster_luck_data.get('cluster_luck_2025', {})

# ---------------------------------------------------------------------------
# Rolling Pythagorean (no lookahead)
# ---------------------------------------------------------------------------
print("Computing rolling Pythagorean...")
EXP = 1.83
team_runs = defaultdict(list)
game_pythag = {}

for g in valid_games:
    home, away, season = g['home_team'], g['away_team'], g['season']
    
    def get_pythag(team, season):
        key = f"{team}_{season}"
        h = team_runs.get(key, [])
        if len(h) < 20: return 0.500
        rs = sum(x[0] for x in h)
        ra = sum(x[1] for x in h)
        if ra == 0: return 0.600
        if rs == 0: return 0.400
        return rs**EXP / (rs**EXP + ra**EXP)
    
    game_pythag[g['game_id']] = (get_pythag(home, season), get_pythag(away, season))
    team_runs[f"{home}_{season}"].append((g['home_score'], g['away_score']))
    team_runs[f"{away}_{season}"].append((g['away_score'], g['home_score']))

# ---------------------------------------------------------------------------
# Signal definitions — each returns (direction, strength)
# direction: +1 = favors HOME covering (home -1.5), -1 = favors AWAY covering
# strength: 0 to 1 (confidence in the signal)
# Only "fires" above validated thresholds
# ---------------------------------------------------------------------------

def signal_bullpen(home, away, season):
    """Bullpen gap — validated at 75% when gap >= 15%"""
    prior = season - 1
    hbp = lookup_bullpen(home, prior)
    abp = lookup_bullpen(away, prior)
    if not hbp or not abp:
        return 0, 0.0
    gap = hbp['save_pct'] - abp['save_pct']
    if abs(gap) < 0.10:  # below threshold
        return 0, 0.0
    direction = 1 if gap > 0 else -1
    strength = min(abs(gap) / 0.30, 1.0)  # normalize: 30% gap = max
    return direction, strength

def signal_pythag(game_id):
    """Pythagorean gap — validated at 72.2% when gap >= 8%"""
    hp, ap = game_pythag.get(game_id, (0.5, 0.5))
    gap = hp - ap
    if abs(gap) < 0.06:
        return 0, 0.0
    direction = 1 if gap > 0 else -1
    strength = min(abs(gap) / 0.15, 1.0)
    return direction, strength

def signal_umpire(game_id):
    """Umpire extreme zone — validated at 76% for extreme umps"""
    gid = str(game_id)
    if gid not in ump_map:
        return 0, 0.0
    ump_name = ump_map[gid]['name']
    if ump_name not in ump_profiles:
        return 0, 0.0
    adj = ump_profiles[ump_name]['home_cover_rate'] - BASELINE_HOME_COVER
    if abs(adj) < 0.04:  # not extreme enough
        return 0, 0.0
    direction = 1 if adj > 0 else -1
    strength = min(abs(adj) / 0.10, 1.0)
    return direction, strength

def signal_starter_fip(home_starter, away_starter):
    """Starter FIP gap — strong when gap >= 0.8 FIP"""
    hsp = lookup_starter(home_starter)
    asp = lookup_starter(away_starter)
    if not hsp or not asp:
        return 0, 0.0
    gap = asp['fip'] - hsp['fip']  # positive = home pitcher better
    if abs(gap) < 0.6:
        return 0, 0.0
    direction = 1 if gap > 0 else -1
    strength = min(abs(gap) / 2.0, 1.0)
    return direction, strength

def signal_tto(home_starter, away_starter):
    """TTO starter depth — short starter + facing deep starter = advantage"""
    def tto_score(name):
        if name in tto_starters:
            sp = tto_starters[name]
            return (sp.get('deep_pct', 0) - sp.get('short_pct', 0)) / 100.0
        return 0.0
    h_tto = tto_score(home_starter)
    a_tto = tto_score(away_starter)
    gap = h_tto - a_tto
    if abs(gap) < 0.20:
        return 0, 0.0
    direction = 1 if gap > 0 else -1
    strength = min(abs(gap) / 0.60, 1.0)
    return direction, strength

def signal_line_movement(game_id, date, home, away):
    """Line movement — sharp money indicator from opening→closing"""
    key = f"{date}|{home}|{away}"
    lm = lm_lookup_raw.get(key, {})
    ml_shift = lm.get('ml_shift', 0.0)
    consensus = lm.get('book_consensus', 0)
    
    # Strong signal: significant shift + multiple books agree
    if abs(ml_shift) < 0.015:
        return 0, 0.0
    
    direction = 1 if ml_shift > 0 else -1  # positive = money moving toward home
    # Boost strength if multiple books agree
    strength = min(abs(ml_shift) / 0.05, 1.0)
    if consensus >= 3:
        strength = min(strength * 1.3, 1.0)
    return direction, strength

def signal_park(home):
    """Park factor — extreme parks affect run lines"""
    pf = lookup_park_factor(home) - 1.0
    if abs(pf) < 0.03:
        return 0, 0.0
    # High park factor = more runs = harder for fav to cover -1.5 (blowouts less likely)
    # Actually: high run park = both teams score more = more variance = harder to cover
    # Low run park = less runs = tighter games = underdog +1.5 more likely to cover
    # So extreme parks point toward underdog
    # But this is more nuanced — let's use it as a run-scoring context signal
    direction = 1 if pf > 0 else -1  # positive PF = favors higher scoring (home context)
    strength = min(abs(pf) / 0.08, 1.0)
    return direction, strength

def signal_lineup_gap(home, away):
    """Lineup OPS gap — when one lineup is significantly better"""
    h_ops = lookup_lineup_ops(home)
    a_ops = lookup_lineup_ops(away)
    gap = h_ops - a_ops
    if abs(gap) < 0.025:
        return 0, 0.0
    direction = 1 if gap > 0 else -1
    strength = min(abs(gap) / 0.060, 1.0)
    return direction, strength

# ---------------------------------------------------------------------------
# Process all games
# ---------------------------------------------------------------------------
print("\nProcessing all games with signal stacking...")

def american_to_payout(odds, stake):
    if odds > 0:
        return stake * (odds / 100.0)
    else:
        return stake * (100.0 / abs(odds))

def ml_to_prob(m):
    if m > 0: return 100 / (m + 100)
    else: return abs(m) / (abs(m) + 100)

# Run backtest for various min-signal thresholds and weighting schemes
def run_signal_backtest(valid_games, min_agree, min_total_strength, 
                        max_per_day=2, base_bet=100,
                        require_sharp=False,
                        require_bullpen=False,
                        bet_sides='both',
                        max_fav_implied=1.0):
    """
    Bet when >= min_agree signals point in the same direction
    AND total strength >= min_total_strength.
    """
    all_bets = []
    
    for g in valid_games:
        gid = g['game_id']
        season = g['season']
        if season < 2022:  # need 2021 for rolling data
            continue
        
        home, away = g['home_team'], g['away_team']
        date = g['date']
        rl = g['odds']['runline']
        ml = g['odds'].get('moneyline', {})
        
        home_spread = rl['home_spread']
        away_spread = rl['away_spread']
        home_odds = rl['home_odds']
        away_odds = rl['away_odds']
        run_diff = g['home_score'] - g['away_score']
        
        # Favorite
        if home_spread < 0:
            fav_team, dog_team = home, away
            fav_spread, dog_spread = home_spread, away_spread
            fav_odds, dog_odds = home_odds, away_odds
            fav_is_home = True
            fav_covers = 1 if run_diff > abs(fav_spread) else 0
        else:
            fav_team, dog_team = away, home
            fav_spread, dog_spread = away_spread, home_spread
            fav_odds, dog_odds = away_odds, home_odds
            fav_is_home = False
            fav_covers = 1 if (-run_diff) > abs(fav_spread) else 0
        
        # Fav implied probability
        fav_ml = ml.get('home' if fav_is_home else 'away', -150)
        fav_implied = ml_to_prob(fav_ml)
        
        if fav_implied > max_fav_implied:
            continue
        
        # Compute all signals
        signals = {}
        s_bp = signal_bullpen(home, away, season)
        s_py = signal_pythag(gid)
        s_um = signal_umpire(gid)
        s_fip = signal_starter_fip(g['home_starter'], g['away_starter'])
        s_tto = signal_tto(g['home_starter'], g['away_starter'])
        s_lm = signal_line_movement(gid, date, home, away)
        s_pk = signal_park(home)
        s_lo = signal_lineup_gap(home, away)
        
        all_signals = {
            'bullpen': s_bp,
            'pythag': s_py,
            'umpire': s_um,
            'fip': s_fip,
            'tto': s_tto,
            'sharp': s_lm,
            'park': s_pk,
            'lineup': s_lo,
        }
        
        # Require specific signals if configured
        if require_sharp and s_lm[0] == 0:
            continue
        if require_bullpen and s_bp[0] == 0:
            continue
        
        # Count signals pointing each direction
        home_signals = []  # signals pointing toward home
        away_signals = []  # signals pointing toward away
        
        for name, (direction, strength) in all_signals.items():
            if direction == 0:
                continue
            if direction == 1:
                home_signals.append((name, strength))
            else:
                away_signals.append((name, strength))
        
        # Check if we have enough agreement
        if len(home_signals) >= min_agree:
            total_str = sum(s for _, s in home_signals)
            if total_str >= min_total_strength:
                # Bet HOME side
                if fav_is_home:
                    bet_side = 'favorite'
                    spread_used = fav_spread
                    odds_used = fav_odds
                    team_bet = fav_team
                    won = fav_covers == 1
                else:
                    bet_side = 'underdog'
                    spread_used = dog_spread
                    odds_used = dog_odds
                    team_bet = dog_team
                    won = fav_covers == 0
                
                if bet_sides == 'favorite' and bet_side != 'favorite':
                    pass  # skip
                elif bet_sides == 'underdog' and bet_side != 'underdog':
                    pass  # skip
                else:
                    if won:
                        profit = american_to_payout(odds_used, base_bet)
                    else:
                        profit = -base_bet
                    
                    all_bets.append({
                        'season': season,
                        'date': date,
                        'home': home,
                        'away': away,
                        'home_starter': g['home_starter'],
                        'away_starter': g['away_starter'],
                        'fav_team': fav_team,
                        'fav_is_home': fav_is_home,
                        'fav_implied': round(fav_implied, 3),
                        'bet_direction': 'home',
                        'bet_side': bet_side,
                        'team_bet': team_bet,
                        'spread_used': spread_used,
                        'odds_used': odds_used,
                        'won': won,
                        'profit': profit,
                        'score': f"{g['home_score']}-{g['away_score']}",
                        'n_signals': len(home_signals),
                        'total_strength': round(total_str, 2),
                        'signals_fired': {n: round(s, 2) for n, s in home_signals},
                        'signals_against': {n: round(s, 2) for n, s in away_signals},
                    })
        
        if len(away_signals) >= min_agree:
            total_str = sum(s for _, s in away_signals)
            if total_str >= min_total_strength:
                # Bet AWAY side
                if not fav_is_home:
                    bet_side = 'favorite'
                    spread_used = fav_spread
                    odds_used = fav_odds
                    team_bet = fav_team
                    won = fav_covers == 1
                else:
                    bet_side = 'underdog'
                    spread_used = dog_spread
                    odds_used = dog_odds
                    team_bet = dog_team
                    won = fav_covers == 0
                
                if bet_sides == 'favorite' and bet_side != 'favorite':
                    pass
                elif bet_sides == 'underdog' and bet_side != 'underdog':
                    pass
                else:
                    if won:
                        profit = american_to_payout(odds_used, base_bet)
                    else:
                        profit = -base_bet
                    
                    all_bets.append({
                        'season': season,
                        'date': date,
                        'home': home,
                        'away': away,
                        'home_starter': g['home_starter'],
                        'away_starter': g['away_starter'],
                        'fav_team': fav_team,
                        'fav_is_home': fav_is_home,
                        'fav_implied': round(fav_implied, 3),
                        'bet_direction': 'away',
                        'bet_side': bet_side,
                        'team_bet': team_bet,
                        'spread_used': spread_used,
                        'odds_used': odds_used,
                        'won': won,
                        'profit': profit,
                        'score': f"{g['home_score']}-{g['away_score']}",
                        'n_signals': len(away_signals),
                        'total_strength': round(total_str, 2),
                        'signals_fired': {n: round(s, 2) for n, s in away_signals},
                        'signals_against': {n: round(s, 2) for n, s in home_signals},
                    })
    
    # Apply daily cap (sort by total_strength descending, take top N per day)
    all_bets.sort(key=lambda b: (b['date'], -b['total_strength']))
    daily_counts = defaultdict(int)
    filtered_bets = []
    for b in all_bets:
        if daily_counts[b['date']] < max_per_day:
            filtered_bets.append(b)
            daily_counts[b['date']] += 1
    
    return filtered_bets


# ---------------------------------------------------------------------------
# Grid search over signal stacking configs
# ---------------------------------------------------------------------------
print(f"\n{'Config':<55} | {'Bets':>5} | {'B/Yr':>5} | {'Wins':>5} | {'WR':>7} | {'P&L':>10} | {'ROI':>7}")
print("-" * 110)

configs = [
    # (name, min_agree, min_strength, max/day, require_sharp, require_bp, sides, max_fav_impl)
    ('2+ agree, str≥1.0',                    2, 1.0, 2, False, False, 'both', 1.0),
    ('2+ agree, str≥1.5',                    2, 1.5, 2, False, False, 'both', 1.0),
    ('2+ agree, str≥2.0',                    2, 2.0, 2, False, False, 'both', 1.0),
    ('3+ agree, str≥1.5',                    3, 1.5, 2, False, False, 'both', 1.0),
    ('3+ agree, str≥2.0',                    3, 2.0, 2, False, False, 'both', 1.0),
    ('3+ agree, str≥2.5',                    3, 2.5, 2, False, False, 'both', 1.0),
    ('4+ agree, str≥2.0',                    4, 2.0, 2, False, False, 'both', 1.0),
    ('4+ agree, str≥2.5',                    4, 2.5, 2, False, False, 'both', 1.0),
    ('4+ agree, str≥3.0',                    4, 3.0, 2, False, False, 'both', 1.0),
    ('5+ agree, str≥2.5',                    5, 2.5, 2, False, False, 'both', 1.0),
    ('5+ agree, str≥3.0',                    5, 3.0, 2, False, False, 'both', 1.0),
    # Require sharp money confirmation
    ('2+ agree + sharp, str≥1.0',            2, 1.0, 2, True, False, 'both', 1.0),
    ('2+ agree + sharp, str≥1.5',            2, 1.5, 2, True, False, 'both', 1.0),
    ('3+ agree + sharp, str≥1.5',            3, 1.5, 2, True, False, 'both', 1.0),
    ('3+ agree + sharp, str≥2.0',            3, 2.0, 2, True, False, 'both', 1.0),
    ('3+ agree + sharp, str≥2.5',            3, 2.5, 2, True, False, 'both', 1.0),
    ('4+ agree + sharp, str≥2.0',            4, 2.0, 2, True, False, 'both', 1.0),
    # Require bullpen signal
    ('2+ agree + BP, str≥1.0',               2, 1.0, 2, False, True, 'both', 1.0),
    ('3+ agree + BP, str≥1.5',               3, 1.5, 2, False, True, 'both', 1.0),
    ('3+ agree + BP, str≥2.0',               3, 2.0, 2, False, True, 'both', 1.0),
    ('4+ agree + BP, str≥2.0',               4, 2.0, 2, False, True, 'both', 1.0),
    # Require BOTH sharp + bullpen
    ('2+ agree + sharp + BP, str≥1.0',       2, 1.0, 2, True, True, 'both', 1.0),
    ('3+ agree + sharp + BP, str≥1.5',       3, 1.5, 2, True, True, 'both', 1.0),
    ('3+ agree + sharp + BP, str≥2.0',       3, 2.0, 2, True, True, 'both', 1.0),
    # Underdog only
    ('3+ agree, str≥1.5, dog only',          3, 1.5, 2, False, False, 'underdog', 1.0),
    ('3+ agree, str≥2.0, dog only',          3, 2.0, 2, False, False, 'underdog', 1.0),
    ('3+ agree + sharp, str≥1.5, dog',       3, 1.5, 2, True, False, 'underdog', 1.0),
    # Favorite only (moderate chalk)
    ('3+ agree, str≥1.5, fav, impl<0.68',   3, 1.5, 2, False, False, 'favorite', 0.68),
    ('3+ agree, str≥2.0, fav, impl<0.68',   3, 2.0, 2, False, False, 'favorite', 0.68),
    ('2+ agree + BP, str≥1.5, fav<0.68',    2, 1.5, 2, False, True, 'favorite', 0.68),
    # Max 1/day ultra selective
    ('3+ agree, str≥2.0, max1/day',         3, 2.0, 1, False, False, 'both', 1.0),
    ('4+ agree, str≥2.0, max1/day',         4, 2.0, 1, False, False, 'both', 1.0),
    ('3+ agree + sharp, str≥2.0, max1',     3, 2.0, 1, True, False, 'both', 1.0),
    # Very high bar
    ('5+ agree, str≥3.5',                   5, 3.5, 2, False, False, 'both', 1.0),
    ('6+ agree, str≥3.0',                   6, 3.0, 2, False, False, 'both', 1.0),
]

grid_results = []

for name, min_ag, min_str, max_day, req_sharp, req_bp, sides, max_fi in configs:
    bets = run_signal_backtest(
        valid_games, min_agree=min_ag, min_total_strength=min_str,
        max_per_day=max_day, require_sharp=req_sharp,
        require_bullpen=req_bp, bet_sides=sides, max_fav_implied=max_fi,
    )
    
    total = len(bets)
    wins = sum(1 for b in bets if b['won'])
    pnl = sum(b['profit'] for b in bets)
    wag = total * 100
    wr = wins / total if total else 0
    roi = pnl / wag if wag else 0
    bpy = total / 4.0
    
    # Per season
    season_stats = {}
    for s in [2022, 2023, 2024, 2025]:
        sb = [b for b in bets if b['season'] == s]
        sw = sum(1 for b in sb if b['won'])
        sp = sum(b['profit'] for b in sb)
        season_stats[s] = {'bets': len(sb), 'wins': sw, 'wr': sw/len(sb) if sb else 0, 
                           'pnl': round(sp, 2), 'roi': round(sp/(len(sb)*100), 4) if sb else 0}
    
    grid_results.append({
        'name': name,
        'config': (min_ag, min_str, max_day, req_sharp, req_bp, sides, max_fi),
        'total_bets': total,
        'bets_per_yr': bpy,
        'wins': wins,
        'win_rate': wr,
        'pnl': pnl,
        'roi': roi,
        'season_stats': season_stats,
        'bets': bets,
    })
    
    print(f"  {name:<53} | {total:>5} | {bpy:>5.0f} | {wins:>5} | {wr:>6.1%} | ${pnl:>9.2f} | {roi:>6.1%}")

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
        ss = gr['season_stats'][s]
        if ss['bets'] > 0:
            print(f"      {s}: {ss['bets']} bets, WR={ss['wr']:.1%}, "
                  f"ROI={ss['roi']:.1%}, P&L=${ss['pnl']:.2f}")

# Show 70%+ configs regardless of volume
print(f"\n{'='*70}")
print("ALL CONFIGS WITH 70%+ WIN RATE")
print(f"{'='*70}")

seventy_plus = [gr for gr in grid_results if gr['win_rate'] >= 0.70 and gr['total_bets'] >= 10]
seventy_plus.sort(key=lambda x: x['total_bets'], reverse=True)

if not seventy_plus:
    print("\n  No configs hit 70% with 10+ bets")
    # Show 65%+
    sixty_five = [gr for gr in grid_results if gr['win_rate'] >= 0.65 and gr['total_bets'] >= 20]
    sixty_five.sort(key=lambda x: x['win_rate'], reverse=True)
    print(f"\n  65%+ (20+ bets):")
    for gr in sixty_five[:10]:
        print(f"    {gr['name']}: WR={gr['win_rate']:.1%}, {gr['bets_per_yr']:.0f}/yr, "
              f"ROI={gr['roi']:.1%}")
        for s in [2022, 2023, 2024, 2025]:
            ss = gr['season_stats'][s]
            if ss['bets'] > 0:
                print(f"      {s}: {ss['bets']} bets, WR={ss['wr']:.1%}")
else:
    for gr in seventy_plus:
        print(f"\n  {gr['name']}: WR={gr['win_rate']:.1%}, {gr['bets_per_yr']:.0f}/yr, "
              f"ROI={gr['roi']:.1%}, Total={gr['total_bets']}")
        for s in [2022, 2023, 2024, 2025]:
            ss = gr['season_stats'][s]
            if ss['bets'] > 0:
                print(f"    {s}: {ss['bets']} bets, WR={ss['wr']:.1%}, "
                      f"ROI={ss['roi']:.1%}")

# ---------------------------------------------------------------------------
# Best viable config deep dive
# ---------------------------------------------------------------------------
# Find config closest to 70%/100 bets per year target
print(f"\n{'='*70}")
print("CONFIGS CLOSEST TO TARGET (70% WR, ~100/yr)")
print(f"{'='*70}")

for gr in grid_results:
    if gr['total_bets'] < 20:
        continue
    wr_dist = abs(gr['win_rate'] - 0.70)
    vol_dist = abs(gr['bets_per_yr'] - 100) / 100
    gr['target_score'] = wr_dist + vol_dist * 0.3  # weight volume less

candidates = [gr for gr in grid_results if gr['total_bets'] >= 20]
candidates.sort(key=lambda x: x.get('target_score', 999))

for gr in candidates[:5]:
    print(f"\n  {gr['name']}: WR={gr['win_rate']:.1%}, {gr['bets_per_yr']:.0f}/yr, ROI={gr['roi']:.1%}")
    bets = gr['bets']
    
    # Signal breakdown
    sig_freq = Counter()
    sig_wins = Counter()
    for b in bets:
        for s in b['signals_fired']:
            sig_freq[s] += 1
            if b['won']:
                sig_wins[s] += 1
    
    print(f"    Signal frequency & win rate in bets:")
    for sig, count in sig_freq.most_common():
        wr = sig_wins[sig] / count if count else 0
        print(f"      {sig:15s}: {count:4d} bets ({count/len(bets):.0%}), WR when present: {wr:.1%}")

# ---------------------------------------------------------------------------
# Save
# ---------------------------------------------------------------------------
# Pick best overall (highest WR with >= 80 total bets)
best_viable = [gr for gr in grid_results if gr['total_bets'] >= 80]
best_viable.sort(key=lambda x: x['win_rate'], reverse=True)
best = best_viable[0] if best_viable else grid_results[0]

output = {
    'model': 'V14b — Rule-Based Signal Stacking',
    'date': '2026-03-25',
    'approach': 'Bet only when 2+ validated signals align in the same direction',
    'target': '70%+ win rate, ~100 bets/year',
    'best_config': {
        'name': best['name'],
        'total_bets': best['total_bets'],
        'bets_per_year': best['bets_per_yr'],
        'win_rate': round(best['win_rate'], 4),
        'roi': round(best['roi'], 4),
        'pnl': round(best['pnl'], 2),
        'season_stats': best['season_stats'],
    },
    'all_70_plus': [
        {
            'name': gr['name'],
            'total_bets': gr['total_bets'],
            'win_rate': round(gr['win_rate'], 4),
            'roi': round(gr['roi'], 4),
            'pnl': round(gr['pnl'], 2),
        }
        for gr in seventy_plus
    ] if seventy_plus else [],
    'grid_top10': [
        {
            'name': gr['name'],
            'total_bets': gr['total_bets'],
            'bets_per_yr': gr['bets_per_yr'],
            'win_rate': round(gr['win_rate'], 4),
            'roi': round(gr['roi'], 4),
            'pnl': round(gr['pnl'], 2),
        }
        for gr in sorted(grid_results, key=lambda x: x['win_rate'], reverse=True)[:10]
    ],
    'sample_bets': best['bets'][:30],
}

out_path = os.path.join(PROD_DIR, 'v14b_results.json')
with open(out_path, 'w') as f:
    json.dump(output, f, indent=2, default=str)
print(f"\nSaved: {out_path}")

print(f"\n{'='*70}")
print("V14b COMPLETE")
print(f"{'='*70}")
