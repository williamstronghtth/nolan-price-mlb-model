#!/usr/bin/env python3
"""
run_ml_v2.py — Moneyline Model v2 Daily Scorer
================================================
Scores today's MLB games using Moneyline Model v2 spec.
Threshold: Score >= 8.0 -> BET underdog ML at opening price.

Features:
  - SIERA gap (dog vs fav)
  - Fav SIERA quality
  - Dog K%
  - Fav stars in lineup
  - Dog lineup WAR vs Fav lineup WAR
  - Umpire favors dog side
  - Dog is home
  - Books disagree on opening line
  - Dog is contender (W% >= .490)
  - Dog is small/medium (implied prob >= 40%)
  - Peak month (May or Jul)

Usage:
  python3 run_ml_v2.py              # scores today
  python3 run_ml_v2.py --verbose    # verbose feature breakdown
  python3 run_ml_v2.py --date 2026-03-27   # score specific date

Author: Nolan Price
Date: 2026-03-27
"""

import json
import os
import sys
import datetime
import unicodedata
import argparse
import numpy as np
from collections import defaultdict

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PICKS_DIR = os.path.join(BASE_DIR, 'daily_picks')

# ── CLI args ────────────────────────────────────────────────────────────────
parser = argparse.ArgumentParser(description='Moneyline Model v2 Daily Scorer')
parser.add_argument('--verbose', '-v', action='store_true', help='Show feature breakdown')
parser.add_argument('--date', default=None, help='Date to score (YYYY-MM-DD, default today)')
args = parser.parse_args()

TODAY = args.date or datetime.date.today().isoformat()
VERBOSE = args.verbose

# ── Helpers ──────────────────────────────────────────────────────────────────
def load_json(path):
    if not os.path.exists(path):
        return None
    with open(path) as f:
        return json.load(f)

def strip_accents(s):
    if not s:
        return s
    return ''.join(c for c in unicodedata.normalize('NFD', s)
                   if unicodedata.category(c) != 'Mn')

def ml_to_prob(odds):
    """American odds -> implied probability (raw, no vig removal)."""
    if odds is None:
        return None
    if odds > 0:
        return 100 / (odds + 100)
    else:
        return abs(odds) / (abs(odds) + 100)

# ── Load data ────────────────────────────────────────────────────────────────
print("=" * 70)
print("MONEYLINE MODEL v2 — DAILY SCORER")
print(f"Date: {TODAY}")
print("=" * 70)

sp_data   = load_json(os.path.join(BASE_DIR, 'starter_profiles_by_season.json')) or {}
fg_projs  = load_json(os.path.join(BASE_DIR, 'fangraphs_2026_projections.json')) or {}
lineup_p  = load_json(os.path.join(BASE_DIR, 'lineup_profiles.json')) or {}
umpire_z  = load_json(os.path.join(BASE_DIR, 'umpire_zones.json')) or {}
live_sp   = load_json(os.path.join(BASE_DIR, 'live_pitcher_stats.json')) or {}

# Build pitcher lookup (accent-stripped)
sp_lookup = {}
for name in sp_data:
    sp_lookup[name] = name
    sp_lookup[strip_accents(name)] = name

def get_pitcher_stats(name, season=2026):
    """Return pitcher stats dict or None. Blends prior-year + live 2026."""
    if not name:
        return None
    matched = sp_lookup.get(name) or sp_lookup.get(strip_accents(name))

    prior_year = str(season - 1)
    prior2_year = str(season - 2)

    prior = None
    if matched and matched in sp_data:
        prior = (sp_data[matched].get(prior_year)
                 or sp_data[matched].get(prior2_year))

    # Check live 2026 stats
    live = None
    live_pitchers = live_sp.get('pitchers', {})
    live_name = live_pitchers.get(name) or live_pitchers.get(matched, {}) if matched else None
    if isinstance(live_name, dict):
        live = live_name
    else:
        # try direct key match
        for lname, ldata in live_pitchers.items():
            if lname == name or strip_accents(lname) == strip_accents(name or ''):
                live = ldata
                break

    if live and prior:
        gs = live.get('gs', 0)
        weight_live = min(gs / 30.0, 1.0)  # full weight at 30 GS
        weight_prior = 1.0 - weight_live
        blended = dict(prior)
        for key in ['siera', 'fip', 'k_pct']:
            lv = live.get(key)
            pv = prior.get(key)
            if lv is not None and pv is not None:
                blended[key] = weight_live * lv + weight_prior * pv
        return blended
    return live or prior

def get_team_wpc(team):
    """Get 2026 FanGraphs projected W%."""
    projs = fg_projs.get('projections', {})
    entry = projs.get(team)
    if entry:
        return entry.get('pct', 0.500)
    return 0.500

def get_team_roster(team):
    """Return lineup_profiles roster for team."""
    rosters = lineup_p.get('team_rosters', {})
    # Try direct key
    if team in rosters:
        return rosters[team]
    # Try common abbreviation mappings
    ABBREV = {
        'NYY': 'NYY', 'SF': 'SFG', 'SFG': 'SFG', 'SFN': 'SFG',
        'OAK': 'ATH', 'ATH': 'ATH', 'TOR': 'TOR', 'COL': 'COL',
        'MIA': 'MIA', 'KC': 'KCR', 'KCR': 'KCR', 'ATL': 'ATL',
        'LAA': 'LAA', 'HOU': 'HOU', 'DET': 'DET', 'SD': 'SDP',
        'SDP': 'SDP', 'SDN': 'SDP', 'CLE': 'CLE', 'SEA': 'SEA',
        'ARI': 'ARI', 'LAD': 'LAD', 'LAN': 'LAD',
    }
    mapped = ABBREV.get(team)
    if mapped and mapped in rosters:
        return rosters[mapped]
    # Partial match
    for k in rosters:
        if k.startswith(team[:2]):
            return rosters[k]
    return None

def count_fav_stars(team, batter_war_threshold=3.0):
    """Count how many star batters (WAR >= threshold) are in fav lineup."""
    roster = get_team_roster(team)
    if not roster:
        return None  # unknown
    regulars = roster.get('regulars', [])
    stars = sum(1 for p in regulars if p.get('is_star', False))
    # is_star flag is in the data; also check WAR directly if available
    return stars

def get_lineup_war(team):
    """Estimate lineup WAR proxy from roster data."""
    roster = get_team_roster(team)
    if not roster:
        return None
    regulars = roster.get('regulars', [])
    if not regulars:
        return None
    # Use avg OPS as WAR proxy (WAR not directly in lineup_profiles)
    return roster.get('avg_regular_ops', None)

def get_umpire_zone(umpire_name):
    """Return umpire profile or None."""
    if not umpire_name or not umpire_z:
        return None
    profiles = umpire_z.get('profiles', {})
    return profiles.get(umpire_name) or profiles.get(strip_accents(umpire_name))

# ── Load today's game data ────────────────────────────────────────────────────
# Load odds from The-Odds-API (primary and only odds source)
odds_api_file = os.path.join(PICKS_DIR, f'odds_api_{TODAY}.json')
odds_api_data = load_json(odds_api_file)

umpire_file = os.path.join(PICKS_DIR, f'umpires_{TODAY}.json')
umpire_data = load_json(umpire_file)

picks_file = os.path.join(PICKS_DIR, f'picks_{TODAY}.json')
picks_data = load_json(picks_file)

if not odds_api_data:
    print(f"[WARN] No odds data for {TODAY}. Run scrape_odds_api.py first.")
    sys.exit(0)

# Build odds lookup from Odds API
ODDS_API_ML = {}
if odds_api_data:
    for og in odds_api_data.get('games', []):
        cons = og.get('consensus', {})
        # Build abbreviated game string to match our format
        home_full = og.get('home_team', '')
        away_full = og.get('away_team', '')
        game_str_full = og.get('game_str', '')

        if cons.get('home_ml') and cons.get('away_ml'):
            ODDS_API_ML[game_str_full] = {
                'away_ml': cons['away_ml'],
                'home_ml': cons['home_ml'],
                'away_prob': cons.get('away_fair'),
                'home_prob': cons.get('home_fair'),
                'home_rl_spread': cons.get('home_rl_spread'),
                'home_rl_odds': cons.get('home_rl_odds'),
                'away_rl_spread': cons.get('away_rl_spread'),
                'away_rl_odds': cons.get('away_rl_odds'),
                'total': cons.get('total'),
                'source': cons.get('source', 'odds_api'),
            }
    # Also build abbreviated key lookup
    FULL_TO_ABBREV = {
        'Minnesota Twins': 'MIN', 'Kansas City Royals': 'KC', 'Texas Rangers': 'TEX',
        'Baltimore Orioles': 'BAL', 'Chicago White Sox': 'CWS', 'Miami Marlins': 'MIA',
        'Pittsburgh Pirates': 'PIT', 'Cincinnati Reds': 'CIN', 'Washington Nationals': 'WSH',
        'Philadelphia Phillies': 'PHI', 'Colorado Rockies': 'COL', 'Toronto Blue Jays': 'TOR',
        'Atlanta Braves': 'ATL', 'Athletics': 'ATH', 'Oakland Athletics': 'OAK',
        'Los Angeles Angels': 'LAA', 'Chicago Cubs': 'CHC', 'Tampa Bay Rays': 'TB',
        'Milwaukee Brewers': 'MIL', 'New York Mets': 'NYM', 'St. Louis Cardinals': 'STL',
        'Boston Red Sox': 'BOS', 'Houston Astros': 'HOU', 'New York Yankees': 'NYY',
        'Seattle Mariners': 'SEA', 'San Francisco Giants': 'SF', 'San Diego Padres': 'SD',
        'Los Angeles Dodgers': 'LAD', 'Cleveland Guardians': 'CLE', 'Detroit Tigers': 'DET',
        'Arizona Diamondbacks': 'AZ',
    }
    ODDS_API_ABBREV = {}
    for og in odds_api_data.get('games', []):
        home_full = og.get('home_team', '')
        away_full = og.get('away_team', '')
        ha = FULL_TO_ABBREV.get(home_full, home_full[:3].upper())
        aa = FULL_TO_ABBREV.get(away_full, away_full[:3].upper())
        abbrev_key = f"{aa} @ {ha}"
        if og.get('game_str') in ODDS_API_ML:
            ODDS_API_ABBREV[abbrev_key] = ODDS_API_ML[og['game_str']]
    # Also compute book disagreement per game
    BOOK_DISAGREE = {}
    for og in odds_api_data.get('games', []):
        home_full = og.get('home_team', '')
        away_full = og.get('away_team', '')
        ha = FULL_TO_ABBREV.get(home_full, home_full[:3].upper())
        aa = FULL_TO_ABBREV.get(away_full, away_full[:3].upper())
        abbrev_key = f"{aa} @ {ha}"
        
        home_probs = []
        for bk, data in og.get('books', {}).items():
            hml = data.get('home_ml')
            aml = data.get('away_ml')
            if hml is not None and aml is not None:
                hp = ml_to_prob(hml)
                ap = ml_to_prob(aml)
                total = hp + ap
                if total > 0:
                    home_probs.append(hp / total)
        
        if len(home_probs) >= 2:
            import numpy as np
            std = float(np.std(home_probs))
            BOOK_DISAGREE[abbrev_key] = {
                'std': round(std, 4),
                'n_books': len(home_probs),
                'disagree': std > 0.02,
            }
    
    print(f"Loaded Odds API data: {len(ODDS_API_ML)} games ({len(ODDS_API_ABBREV)} abbreviated)")
    print(f"Book disagreement computed: {sum(1 for v in BOOK_DISAGREE.values() if v['disagree'])} games with disagreement")

# Build umpire lookup: "AWAY @ HOME" -> umpire entry
umpire_lookup = {}
if umpire_data:
    for entry in umpire_data.get('games', []):
        umpire_lookup[entry['game']] = entry
    print(f"Loaded umpire data: {len(umpire_lookup)} games")
else:
    print("No umpire data — umpire feature will score 0")

# Legacy hardcoded odds — empty, all data now comes from scrapers
KNOWN_ML = {}

# Load starters from MLB API scrape
starters_file = os.path.join(PICKS_DIR, f'starters_{TODAY}.json')
starters_data = load_json(starters_file)
if starters_data:
    for entry in starters_data.get('games', []):
        gs = entry.get('game', '')
        if entry.get('home_sp') or entry.get('away_sp'):
            # Will be looked up by game string below
            pass
    print(f"Loaded starters: {len(starters_data.get('games', []))} games")

# Starters lookup: build from scraped data + hardcoded fallback
KNOWN_STARTERS = {}
if starters_data:
    for entry in starters_data.get('games', []):
        gs = entry.get('game', '')
        KNOWN_STARTERS[gs] = {
            'home_sp': entry.get('home_sp'),
            'away_sp': entry.get('away_sp'),
        }

# Legacy hardcoded odds — empty, all data now comes from scrapers
KNOWN_ML = {}

# ── Score each game ─────────────────────────────────────────────────────────
month = int(TODAY.split('-')[1])
all_scores = []

# Always use starters file for game list (MLB API = authority on away/home)
if starters_data:
    picks_data = {
        'date': TODAY,
        'all_scores': [{'game': s['game'], 'composite': 0, 'signal': 'PASS'}
                      for s in starters_data.get('games', [])]
    }
    print(f"Built game list from starters: {len(picks_data['all_scores'])} games")

game_entries = picks_data.get('all_scores', [])
if not game_entries:
    print("[WARN] No games in picks file.")
    sys.exit(0)

print(f"\nScoring {len(game_entries)} games...\n")

for entry in game_entries:
    game_str = entry.get('game', '')
    parts = game_str.split(' @ ')
    if len(parts) != 2:
        continue
    away_team, home_team = parts[0].strip(), parts[1].strip()

    # Get starters
    starters = KNOWN_STARTERS.get(game_str, {})
    away_sp_name = starters.get('away_sp')
    home_sp_name = starters.get('home_sp')

    # Get ML odds from Odds API
    ml = ODDS_API_ABBREV.get(game_str, {})
    
    # If we have probability directly, use that
    if 'away_prob' in ml:
        away_fair = ml['away_prob']
        home_fair = ml['home_prob']
        away_ml = ml.get('away_ml', 0)
        home_ml = ml.get('home_ml', 0)
    else:
        away_ml = ml.get('away_ml')
        home_ml = ml.get('home_ml')
        if away_ml is None or home_ml is None:
            if VERBOSE:
                print(f"  {game_str}: SKIP — no ML odds")
            continue
        away_prob = ml_to_prob(away_ml)
        home_prob = ml_to_prob(home_ml)
        if away_prob is None or home_prob is None:
            continue
        total = away_prob + home_prob
        away_fair = away_prob / total
        home_fair = home_prob / total

    # Dog = team with fair prob < 50%
    if away_fair < home_fair:
        dog_team, fav_team = away_team, home_team
        dog_ml, fav_ml = away_ml, home_ml
        dog_sp_name, fav_sp_name = away_sp_name, home_sp_name
        dog_prob = away_fair
        dog_is_home = False
    elif home_fair < away_fair:
        dog_team, fav_team = home_team, away_team
        dog_ml, fav_ml = home_ml, away_ml
        dog_sp_name, fav_sp_name = home_sp_name, away_sp_name
        dog_prob = home_fair
        dog_is_home = True
    else:
        # Pick-em — skip
        if VERBOSE:
            print(f"  {game_str}: SKIP — pick-em (both 50%)")
        continue

    # ── Load pitcher stats ──────────────────────────────────────────────
    dog_sp  = get_pitcher_stats(dog_sp_name)
    fav_sp  = get_pitcher_stats(fav_sp_name)

    dog_siera = dog_sp.get('siera') if dog_sp else None
    fav_siera = fav_sp.get('siera') if fav_sp else None
    dog_kpct  = dog_sp.get('k_pct') if dog_sp else None

    # ── Scoring ─────────────────────────────────────────────────────────
    score = 0.0
    features = {}
    notes = []

    # 1. SIERA gap (dog - fav; negative = dog is BETTER)
    if dog_siera is not None and fav_siera is not None:
        gap = dog_siera - fav_siera  # negative = dog pitcher better
        if gap <= -1.0:
            pts = 3.0
        elif gap <= -0.5:
            pts = 2.5
        elif gap <= 0.0:
            pts = 2.0
        elif gap <= 0.3:
            pts = 1.5
        else:
            pts = 0.0
        score += pts
        features['siera_gap'] = pts
        notes.append(f"SIERA gap={gap:+.2f} → {pts}pts")
    else:
        features['siera_gap'] = 0.0
        notes.append(f"SIERA gap: missing (dog={dog_siera}, fav={fav_siera})")

    # 2. Fav SIERA (higher = worse)
    if fav_siera is not None:
        if fav_siera > 4.5:
            pts = 2.0
        elif fav_siera > 4.0:
            pts = 1.5
        else:
            pts = 0.0
        score += pts
        features['fav_siera'] = pts
        notes.append(f"Fav SIERA={fav_siera:.2f} → {pts}pts")
    else:
        features['fav_siera'] = 0.0
        notes.append("Fav SIERA: missing")

    # 3. Dog K%
    if dog_kpct is not None:
        if dog_kpct > 0.25:
            pts = 1.5
        elif dog_kpct > 0.22:
            pts = 1.0
        else:
            pts = 0.0
        score += pts
        features['dog_kpct'] = pts
        notes.append(f"Dog K%={dog_kpct:.1%} → {pts}pts")
    else:
        features['dog_kpct'] = 0.0
        notes.append("Dog K%: missing")

    # 4. Fav stars in lineup
    fav_stars = count_fav_stars(fav_team)
    if fav_stars is not None:
        if fav_stars == 0:
            pts = 2.0
        elif fav_stars == 1:
            pts = 1.0
        else:
            pts = 0.0
        score += pts
        features['fav_stars'] = pts
        notes.append(f"Fav stars={fav_stars} → {pts}pts")
    else:
        features['fav_stars'] = 0.0
        notes.append("Fav stars: roster unknown")

    # 5. Dog lineup WAR > Fav lineup WAR (using avg OPS as proxy)
    dog_war  = get_lineup_war(dog_team)
    fav_war  = get_lineup_war(fav_team)
    if dog_war is not None and fav_war is not None:
        pts = 1.0 if dog_war > fav_war else 0.0
        score += pts
        features['lineup_war'] = pts
        notes.append(f"Lineup OPS: dog={dog_war:.3f} fav={fav_war:.3f} → {pts}pts")
    else:
        features['lineup_war'] = 0.0
        notes.append("Lineup WAR: missing")

    # 6. Umpire favors dog side
    ump_entry = umpire_lookup.get(game_str) or umpire_lookup.get(f"{away_team} @ {home_team}")
    if ump_entry and ump_entry.get('favors'):
        ump_favors = ump_entry['favors']
        # Does umpire favor the dog's side?
        if (dog_is_home and ump_favors == 'home') or (not dog_is_home and ump_favors == 'away'):
            pts = 1.0
        else:
            pts = 0.0
        score += pts
        features['umpire'] = pts
        ump_name = ump_entry.get('hp_umpire', '?')
        notes.append(f"Umpire: {ump_name} favors {ump_favors} → {pts}pts (dog_home={dog_is_home})")
    else:
        features['umpire'] = 0.0
        ump_name = ump_entry.get('hp_umpire', 'unknown') if ump_entry else 'not assigned'
        notes.append(f"Umpire: {ump_name} — neutral or no data (0pts)")

    # 7. Dog is home
    pts = 0.5 if dog_is_home else 0.0
    score += pts
    features['dog_home'] = pts
    notes.append(f"Dog home={dog_is_home} → {pts}pts")

    # 8. Books disagree (std of opening probs > 0.02)
    # Use VegasInsider spread across books as proxy — skip for now (single FD line)
    # 8. Books disagree (std of opening probs > 0.02)
    bd = BOOK_DISAGREE.get(game_str, {}) if odds_api_data else {}
    if bd.get('disagree'):
        pts = 1.0
        score += pts
        features['book_disagree'] = pts
        notes.append(f"Book disagree: std={bd['std']:.4f} ({bd['n_books']} books) → {pts}pts")
    else:
        features['book_disagree'] = 0.0
        if bd:
            notes.append(f"Book disagree: std={bd.get('std',0):.4f} ({bd.get('n_books',0)} books) → 0pts")
        else:
            notes.append("Book disagree: no multi-book data (0pts)")

    # 9. Dog projected W% >= .490
    dog_wpc = get_team_wpc(dog_team)
    if dog_wpc is not None:
        pts = 0.5 if dog_wpc >= 0.490 else 0.0
        score += pts
        features['dog_contender'] = pts
        notes.append(f"Dog W%={dog_wpc:.3f} → {pts}pts")
    else:
        features['dog_contender'] = 0.0

    # 10. Dog implied prob >= 40%
    pts = 0.5 if dog_prob >= 0.40 else 0.0
    score += pts
    features['dog_size'] = pts
    notes.append(f"Dog prob={dog_prob:.1%} → {pts}pts")

    # 11. Peak month (May=5, Jul=7)
    pts = 0.5 if month in (5, 7) else 0.0
    score += pts
    features['peak_month'] = pts
    notes.append(f"Month={month} {'(peak +0.5)' if pts else '(not peak)'} → {pts}pts")

    # ── Signal ──────────────────────────────────────────────────────────
    signal = "BET" if score >= 8.0 else "PASS"

    # Format ML string
    dog_ml_str = f"+{dog_ml}" if dog_ml > 0 else str(dog_ml)

    # Estimate model probability from score (calibrated from backtest)
    # Score 8.0 → ~53%, Score 14.0 → ~65%, linear interpolation
    model_prob_est = min(0.65, max(0.50, 0.50 + (score - 8.0) * 0.025))

    result = {
        "game": game_str,
        "dog": dog_team,
        "fav": fav_team,
        "dog_sp": dog_sp_name or "TBD",
        "fav_sp": fav_sp_name or "TBD",
        "score": round(score, 1),
        "signal": signal,
        "dog_ml": dog_ml_str,
        "dog_market_prob": round(dog_prob, 3),
        "model_prob": round(model_prob_est, 4),
        "features": features,
    }
    all_scores.append(result)

    if VERBOSE or signal == "BET":
        flag = "🎯 BET" if signal == "BET" else "   PASS"
        print(f"{flag} | {game_str:<15} | Dog: {dog_team:<5} {dog_ml_str:<6} | Score: {score:.1f}/14")
        if VERBOSE:
            for note in notes:
                print(f"       {note}")
            print()

# Sort by score desc
all_scores.sort(key=lambda x: -x['score'])

picks = [g for g in all_scores if g['signal'] == "BET"]

# ── Summary ──────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("RESULTS — MONEYLINE MODEL v2")
print("=" * 70)
print(f"\nGames scored: {len(all_scores)}")
print(f"Picks (score ≥ 8.0): {len(picks)}")
print()

if picks:
    print("🎯 TODAY'S PICKS:\n")
    for p in picks:
        print(f"  ✅ {p['game']}: BET {p['dog']} ML at {p['dog_ml']}")
        print(f"     Score: {p['score']:.1f} | Dog SP: {p['dog_sp']}")
        print()
else:
    print("No picks today (no game scored ≥ 8.0)\n")

print("All scores:")
for g in all_scores:
    bar = "█" * int(g['score'])
    print(f"  {g['game']:<15} | {g['score']:>4.1f} | {bar}")

# ── Save output ──────────────────────────────────────────────────────────────
def kelly_size(model_prob, american_odds, bankroll=1268.00, fraction=0.25):
    """Fractional Kelly Criterion bet sizing (25% Kelly).

    f = (p*b - q) / b  where p=win prob, q=1-p, b=net decimal odds
    Capped at 5% bankroll, $5 floor.
    """
    if model_prob is None or american_odds is None:
        return 0, 0.0
    if isinstance(american_odds, str):
        american_odds = int(american_odds.replace('+', ''))
    if american_odds > 0:
        b = american_odds / 100.0
    else:
        b = 100.0 / abs(american_odds)
    p = model_prob
    q = 1.0 - p
    full_kelly = (p * b - q) / b if b > 0 else 0
    if full_kelly <= 0:
        return 0, 0.0
    frac_kelly = full_kelly * fraction
    frac_kelly = min(frac_kelly, 0.05)
    stake = round(bankroll * frac_kelly, 2)
    if stake < 5:
        return 0, 0.0
    return stake, round(frac_kelly * 100, 1)

BANKROLL = 1553.00  # Synced from BANKROLL.md (2026-05-23)

output = {
    "date": TODAY,
    "model": "ML_v2",
    "threshold": 8.0,
    "picks": [
        {
            "game": p["game"],
            "dog": p["dog"],
            "fav": p["fav"],
            "dog_sp": p["dog_sp"],
            "fav_sp": p["fav_sp"],
            "score": p["score"],
            "dog_ml": p["dog_ml"],
            "bet": f"{p['dog']} ML",
            "model_prob": p.get("model_prob", 0.53),
            "kelly_stake": kelly_size(p.get("model_prob", 0.53), p["dog_ml"], BANKROLL)[0],
            "kelly_pct": kelly_size(p.get("model_prob", 0.53), p["dog_ml"], BANKROLL)[1],
            "features": p["features"],
        }
        for p in picks
    ],
    "all_scores": [
        {"game": g["game"], "score": g["score"], "signal": g["signal"],
         "dog": g["dog"], "dog_ml": g["dog_ml"]}
        for g in all_scores
    ],
    "no_picks_reason": None if picks else "No game scored >= 8.0",
}

out_path = os.path.join(PICKS_DIR, f'ml_v2_picks_{TODAY}.json')
with open(out_path, 'w') as f:
    json.dump(output, f, indent=2)
print(f"\nSaved: {out_path}")
print("\n" + "=" * 70)
