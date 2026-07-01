#!/usr/bin/env python3
"""
run_runline_v2.py — Run Line Model v2 Daily Scorer
====================================================
Foundation Model (Phase 1+2) -> expected run margin -> compare to market run line.
Bets when |expected_margin - spread| > 1.5.

Architecture:
  1. Phase 1: Bayesian team strength (FanGraphs 2026 prior + rolling Pyth, K=45)
  2. Phase 2: SIERA pitcher adjustment (rotation-relative, weight=0.012)
  3. Calibration: shrink toward 50% by factor 0.85
  4. Margin conversion: k=1.95 logistic
  5. Edge filter: > 1.5 runs vs market spread
  6. Filters: no September, no high-run parks (PF >= 1.05)

Usage:
  python3 run_runline_v2.py
  python3 run_runline_v2.py --verbose
  python3 run_runline_v2.py --date 2026-03-27

Author: Nolan Price
Date: 2026-03-27
"""

import json
import os
import sys
import datetime
import unicodedata
import argparse
import math
import numpy as np
from scipy.stats import norm
from collections import defaultdict

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PICKS_DIR = os.path.join(BASE_DIR, 'daily_picks')

# ── CLI ──────────────────────────────────────────────────────────────────────
parser = argparse.ArgumentParser(description='Run Line Model v2 Daily Scorer')
parser.add_argument('--verbose', '-v', action='store_true')
parser.add_argument('--date', default=None)
args = parser.parse_args()

TODAY = args.date or datetime.date.today().isoformat()
VERBOSE = args.verbose
MONTH = int(TODAY.split('-')[1])

# ── Constants ────────────────────────────────────────────────────────────────
K_TEAM          = 45       # Bayesian blend K
EXP_PYTH        = 1.83     # Pythagorean exponent
HFA             = 0.032    # Home field advantage
SIERA_WEIGHT    = 0.012    # 1 pt SIERA net = +1.2% win prob
CALIBRATION     = 0.85     # Shrink toward 50%
MARGIN_K        = 1.95     # Logistic scale for margin conversion
MIN_EDGE        = 1.5      # Run line edge to bet
HIGH_EDGE       = 2.0      # High confidence tier
MAX_PARK_FACTOR = 1.05     # Skip parks above this
LEAGUE_AVG_SIERA = 4.15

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
    if odds is None:
        return None
    if odds > 0:
        return 100 / (odds + 100)
    return abs(odds) / (abs(odds) + 100)

def log5(wa, wb):
    num = wa * (1 - wb)
    denom = wa * (1 - wb) + wb * (1 - wa)
    return num / denom if denom > 0 else 0.5

def win_prob_to_margin(prob, k=MARGIN_K):
    """Convert win probability to expected run margin via logistic."""
    prob = max(0.01, min(0.99, prob))
    return k * math.log(prob / (1 - prob))

# ── Load data ────────────────────────────────────────────────────────────────
print("=" * 70)
print("RUN LINE MODEL v2 — DAILY SCORER")
print(f"Date: {TODAY}")
print("=" * 70)

fg_projs   = load_json(os.path.join(BASE_DIR, 'fangraphs_2026_projections.json')) or {}
sp_data    = load_json(os.path.join(BASE_DIR, 'starter_profiles_by_season.json')) or {}
live_sp    = load_json(os.path.join(BASE_DIR, 'live_pitcher_stats.json')) or {}
park_data  = load_json(os.path.join(BASE_DIR, 'park_factors.json')) or {}

# Build pitcher lookup
sp_lookup = {}
for name in sp_data:
    sp_lookup[name] = name
    sp_lookup[strip_accents(name)] = name

def get_pitcher_siera(name, season=2026):
    """Return blended SIERA for a pitcher."""
    if not name:
        return None
    matched = sp_lookup.get(name) or sp_lookup.get(strip_accents(name))
    prior_year = str(season - 1)
    prior2_year = str(season - 2)

    prior_stats = None
    if matched and matched in sp_data:
        prior_stats = (sp_data[matched].get(prior_year)
                       or sp_data[matched].get(prior2_year))

    # Check live 2026
    live_pitchers = live_sp.get('pitchers', {})
    live_stats = live_pitchers.get(name)
    if not live_stats and matched:
        live_stats = live_pitchers.get(matched)
    if not live_stats:
        for lname, ldata in live_pitchers.items():
            if strip_accents(lname) == strip_accents(name):
                live_stats = ldata
                break

    prior_siera = prior_stats.get('siera') if prior_stats else None
    live_siera  = live_stats.get('siera') if live_stats else None
    live_gs     = live_stats.get('gs', 0) if live_stats else 0

    if live_siera and prior_siera:
        w = min(live_gs / 30.0, 1.0)
        return w * live_siera + (1 - w) * prior_siera
    return live_siera or prior_siera

def build_rotation_avg_siera(team, season=2026):
    """Estimate rotation average SIERA for a team using prior-year data."""
    projs = fg_projs.get('projections', {})
    # Fallback to league average if we can't compute
    return LEAGUE_AVG_SIERA

def get_park_factor(home_team):
    """Return runs park factor for the home team's park."""
    team_lookup = park_data.get('team_lookup', {})
    entry = team_lookup.get(home_team)
    if entry:
        return entry.get('runs', 1.0)
    # Try abbreviation variants
    ABBREV = {
        'SFG': 'SFG', 'SF': 'SFG', 'OAK': 'ATH', 'ATH': 'ATH',
        'KC': 'KCR', 'KCR': 'KCR', 'LAD': 'LAD', 'LAN': 'LAD',
        'SD': 'SDP', 'SDP': 'SDP', 'SDN': 'SDP',
    }
    mapped = ABBREV.get(home_team)
    if mapped:
        entry = team_lookup.get(mapped)
        if entry:
            return entry.get('runs', 1.0)
    return 1.0

def get_team_strength(team, season=2026):
    """Get team's baseline win probability from FanGraphs 2026 projections."""
    projs = fg_projs.get('projections', {})
    ABBREV = {
        'SFG': 'SFG', 'SF': 'SFG', 'OAK': 'ATH', 'ATH': 'ATH',
        'KC': 'KCR', 'KCR': 'KCR', 'LAD': 'LAD', 'LAN': 'LAD',
        'SD': 'SDP', 'SDP': 'SDP', 'SDN': 'SDP',
    }
    entry = projs.get(team) or projs.get(ABBREV.get(team, ''))
    if entry:
        return entry.get('pct', 0.500)
    return 0.500

def parse_run_line(rl_string):
    """Parse a run line string like '-1.5' or '+1.5' to float."""
    if rl_string is None:
        return None
    try:
        return float(str(rl_string).replace('+', ''))
    except ValueError:
        return None

# ── Today's game data ────────────────────────────────────────────────────────
# Load odds from The-Odds-API (primary and only odds source)
odds_api_file = os.path.join(PICKS_DIR, f'odds_api_{TODAY}.json')
odds_api_data = load_json(odds_api_file)

# Build run line lookup from Odds API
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
ODDS_API_RL = {}
if odds_api_data:
    for og in odds_api_data.get('games', []):
        cons = og.get('consensus', {})
        home_full = og.get('home_team', '')
        away_full = og.get('away_team', '')
        ha = FULL_TO_ABBREV.get(home_full, home_full[:3].upper())
        aa = FULL_TO_ABBREV.get(away_full, away_full[:3].upper())
        abbrev_key = f"{aa} @ {ha}"
        if cons.get('home_rl_spread') is not None:
            ODDS_API_RL[abbrev_key] = {
                'home_rl': cons['home_rl_spread'],
                'away_rl': cons['away_rl_spread'],
                'home_rl_odds': cons.get('home_rl_odds'),
                'away_rl_odds': cons.get('away_rl_odds'),
            }
    print(f"Loaded Odds API run lines: {len(ODDS_API_RL)} games")

picks_file = os.path.join(PICKS_DIR, f'picks_{TODAY}.json')
picks_data = load_json(picks_file)

if not odds_api_data:
    print(f"[WARN] No odds data for {TODAY}. Run scrape_odds_api.py first.")
    sys.exit(0)

# Known starters today
# Load starters from MLB API scrape
starters_file = os.path.join(PICKS_DIR, f'starters_{TODAY}.json')
starters_data = load_json(starters_file)
KNOWN_STARTERS = {}
if starters_data:
    for entry in starters_data.get('games', []):
        gs = entry.get('game', '')
        KNOWN_STARTERS[gs] = {
            'home_sp': entry.get('home_sp'),
            'away_sp': entry.get('away_sp'),
        }
    print(f"Loaded starters: {len(starters_data.get('games', []))} games")

# Legacy hardcoded data — empty, all data now comes from scrapers
KNOWN_RL = {}

# Build game list from starters (MLB API = authority on away/home)
if starters_data and not picks_data:
    picks_data = {
        'date': TODAY,
        'all_scores': [{'game': s['game'], 'composite': 0, 'signal': 'PASS'}
                      for s in starters_data.get('games', [])]
    }
    print(f"Built game list from starters: {len(picks_data['all_scores'])} games")

if not picks_data:
    print(f"[WARN] No game data for {TODAY}")
    sys.exit(0)

# ── Score each game ─────────────────────────────────────────────────────────
game_entries = picks_data.get('all_scores', [])
all_scores = []

print(f"\nScoring {len(game_entries)} games (month={MONTH}, filters: no Sep, no PF≥{MAX_PARK_FACTOR})\n")

for entry in game_entries:
    game_str = entry.get('game', '')
    parts = game_str.split(' @ ')
    if len(parts) != 2:
        continue
    away_team, home_team = parts[0].strip(), parts[1].strip()

    # ── Filter: September ───────────────────────────────────────────────
    if MONTH == 9:
        all_scores.append({
            "game": game_str, "edge": 0, "signal": "FILTER-SEP",
            "reason": "September filter"
        })
        continue

    # ── Filter: High-run park ───────────────────────────────────────────
    pf = get_park_factor(home_team)
    if pf >= MAX_PARK_FACTOR:
        if VERBOSE:
            print(f"  {game_str}: SKIP — high-run park (PF={pf:.2f})")
        all_scores.append({
            "game": game_str, "edge": 0, "signal": "FILTER-PARK",
            "reason": f"Park factor {pf:.2f} >= {MAX_PARK_FACTOR}"
        })
        continue

    # ── Run line data from Odds API ────────────────────────────────────
    home_rl_prob = None
    away_rl_prob = None
    market_home_spread = None

    rl_api = ODDS_API_RL.get(game_str, {})
    if rl_api:
        market_home_spread = rl_api.get('home_rl')
        home_rl_odds = rl_api.get('home_rl_odds')
        away_rl_odds = rl_api.get('away_rl_odds')
        if home_rl_odds is not None:
            home_rl_prob = ml_to_prob(home_rl_odds)
        if away_rl_odds is not None:
            away_rl_prob = ml_to_prob(away_rl_odds)

    if market_home_spread is None:
        all_scores.append({
            "game": game_str, "edge": 0, "signal": "PASS",
            "reason": "No run line data"
        })
        continue

    # ── Phase 1: Team strength ──────────────────────────────────────────
    home_strength = get_team_strength(home_team)
    away_strength = get_team_strength(away_team)

    # Log5 neutral win prob
    neutral_home = log5(home_strength, away_strength)

    # Apply HFA
    phase1_prob = neutral_home + HFA

    # ── Phase 2: SIERA adjustment ───────────────────────────────────────
    starters = KNOWN_STARTERS.get(game_str, {})
    home_sp_name = starters.get('home_sp')
    away_sp_name = starters.get('away_sp')

    home_siera = get_pitcher_siera(home_sp_name)
    away_siera = get_pitcher_siera(away_sp_name)

    home_rot_avg = build_rotation_avg_siera(home_team)
    away_rot_avg = build_rotation_avg_siera(away_team)

    sp_adj = 0.0
    sp_note = "no SP data"
    if home_siera and away_siera:
        home_dev = home_rot_avg - home_siera   # positive = home starter better than avg
        away_dev = away_rot_avg - away_siera   # positive = away starter better than avg
        net_adv = home_dev - away_dev           # positive = home has better pitcher
        sp_adj = net_adv * SIERA_WEIGHT
        sp_note = f"home_SIERA={home_siera:.2f} away_SIERA={away_siera:.2f} adj={sp_adj:+.4f}"
    elif home_siera:
        home_dev = home_rot_avg - home_siera
        sp_adj = home_dev * SIERA_WEIGHT * 0.5
        sp_note = f"home_SIERA={home_siera:.2f} only, adj={sp_adj:+.4f}"
    elif away_siera:
        away_dev = away_rot_avg - away_siera
        sp_adj = -away_dev * SIERA_WEIGHT * 0.5
        sp_note = f"away_SIERA={away_siera:.2f} only, adj={sp_adj:+.4f}"

    raw_prob = np.clip(phase1_prob + sp_adj, 0.05, 0.95)

    # ── Calibration: shrink toward 50% ─────────────────────────────────
    calibrated_prob = 0.5 + (raw_prob - 0.5) * CALIBRATION

    # ── Margin conversion ───────────────────────────────────────────────
    expected_margin = win_prob_to_margin(calibrated_prob)
    # expected_margin > 0 = home team expected to win by that many runs

    # ── Edge calculation ────────────────────────────────────────────────
    # Two modes:
    # A) If we have spread probabilities, compare model vs market directly
    # B) If not, compare expected margin vs 1.5 run spread (old method)

    bet_side = None
    bet_rl = None
    abs_edge = 0
    edge_note = ""

    if home_rl_prob is not None or away_rl_prob is not None:
        # MODE A: Direct probability comparison against spread market
        # Our model gives expected margin. Convert to "wins by 1.5+" probability
        # using normal approx: P(margin > 1.5) ≈ P(Z > (1.5 - exp_margin) / sigma)
        # Empirical sigma for MLB run margin ≈ 3.5 runs
        from scipy.stats import norm
        MARGIN_SIGMA = 3.5

        model_home_rl_prob = 1 - norm.cdf(1.5, loc=expected_margin, scale=MARGIN_SIGMA)
        model_away_rl_prob = 1 - norm.cdf(1.5, loc=-expected_margin, scale=MARGIN_SIGMA)

        # Compare to market
        h_mkt = home_rl_prob or 0
        a_mkt = away_rl_prob or 0

        home_edge = model_home_rl_prob - h_mkt  # positive = model thinks home -1.5 is underpriced
        away_edge = model_away_rl_prob - a_mkt  # positive = model thinks away -1.5 is underpriced

        # Take the side with bigger edge
        if home_edge > away_edge and home_edge > 0:
            abs_edge = round(home_edge, 3)
            bet_side = home_team
            bet_rl = -1.5
            edge_note = f"home RL: model={model_home_rl_prob:.0%} mkt={h_mkt:.0%} edge={home_edge:+.1%}"
        elif away_edge > 0:
            abs_edge = round(away_edge, 3)
            bet_side = away_team
            bet_rl = -1.5  # betting this team to win by 1.5+
            edge_note = f"away RL: model={model_away_rl_prob:.0%} mkt={a_mkt:.0%} edge={away_edge:+.1%}"
        else:
            abs_edge = 0
            edge_note = f"no edge (home_edge={home_edge:+.1%} away_edge={away_edge:+.1%})"

        # Use probability-based threshold: 5% edge = BET (was 1.5 run edge before)
        MIN_PROB_EDGE = 0.05  # 5% probability edge
        HIGH_PROB_EDGE = 0.08  # 8% = high confidence

        if abs_edge >= HIGH_PROB_EDGE:
            signal = "BET-HIGH"
        elif abs_edge >= MIN_PROB_EDGE:
            signal = "BET"
        else:
            signal = "PASS"
            bet_side = None
            bet_rl = None

    else:
        # MODE B: Legacy — compare expected margin to 1.5 spread
        edge_vs_home = expected_margin - (-market_home_spread)

        abs_edge = abs(edge_vs_home)
        edge_note = f"legacy margin mode: edge_vs_home={edge_vs_home:+.2f}R"

        if abs_edge >= HIGH_EDGE:
            signal = "BET-HIGH"
            bet_side = home_team if edge_vs_home > 0 else away_team
            bet_rl = market_home_spread if edge_vs_home > 0 else -market_home_spread
        elif abs_edge >= MIN_EDGE:
            signal = "BET"
            bet_side = home_team if edge_vs_home > 0 else away_team
            bet_rl = market_home_spread if edge_vs_home > 0 else -market_home_spread
        else:
            signal = "PASS"
            bet_side = None
            bet_rl = None

    # Compute model probability for Kelly sizing
    # For RL bets, model_prob is the calibrated probability of covering the spread
    if bet_side == home_team:
        model_prob_rl = float(1 - norm.cdf(1.5, loc=expected_margin, scale=3.5)) if signal.startswith("BET") else None
        bet_odds = rl_api.get('home_rl_odds', -110) if rl_api else -110
    elif bet_side == away_team:
        model_prob_rl = float(1 - norm.cdf(1.5, loc=-expected_margin, scale=3.5)) if signal.startswith("BET") else None
        bet_odds = rl_api.get('away_rl_odds', -110) if rl_api else -110
    else:
        model_prob_rl = None
        bet_odds = -110

    result = {
        "game": game_str,
        "home_team": home_team,
        "away_team": away_team,
        "home_sp": home_sp_name or "TBD",
        "away_sp": away_sp_name or "TBD",
        "park_factor": round(pf, 3),
        "phase1_prob": round(phase1_prob, 4),
        "sp_adj": round(sp_adj, 4),
        "calibrated_prob": round(calibrated_prob, 4),
        "expected_margin": round(expected_margin, 2),
        "market_home_spread": market_home_spread,
        "home_rl_prob": home_rl_prob,
        "away_rl_prob": away_rl_prob,
        "edge": round(abs_edge, 4),
        "signal": signal,
        "bet_team": bet_side,
        "bet_rl": bet_rl,
        "model_prob": round(model_prob_rl, 4) if model_prob_rl else None,
        "bet_odds": bet_odds,
        "sp_note": sp_note,
        "edge_note": edge_note,
    }
    all_scores.append(result)

    if VERBOSE or signal.startswith("BET"):
        flag = "🎯 BET-HIGH" if signal == "BET-HIGH" else ("✅ BET" if signal == "BET" else "   PASS")
        rl_str = f"{bet_rl:+.1f}" if bet_rl else "—"
        print(f"{flag} | {game_str:<15} | P1={phase1_prob:.3f} adj={sp_adj:+.4f} "
              f"cal={calibrated_prob:.3f} exp_margin={expected_margin:+.2f}R "
              f"mkt={market_home_spread:+.1f} edge={abs_edge:.2f}")
        if VERBOSE:
            print(f"       Park: {home_team} PF={pf:.2f} | SP: {sp_note}")
            print()

# Sort by edge desc
all_scores.sort(key=lambda x: -x.get('edge', 0))

picks = [g for g in all_scores if g.get('signal', '').startswith('BET')]
high_picks = [g for g in picks if g.get('signal') == 'BET-HIGH']

# ── Summary ──────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("RESULTS — RUN LINE MODEL v2")
print("=" * 70)
print(f"\nGames scored: {len(all_scores)}")
filtered = [g for g in all_scores if g.get('signal', '').startswith('FILTER')]
print(f"Filtered out: {len(filtered)} ({', '.join(g['reason'] for g in filtered)})" if filtered else "Filtered out: 0")
print(f"Picks (edge ≥ {MIN_EDGE}): {len(picks)} [{len(high_picks)} high-confidence edge ≥ {HIGH_EDGE}]")
print()

if picks:
    print("🎯 TODAY'S PICKS:\n")
    for p in picks:
        tier = "🔥 HIGH" if p['signal'] == "BET-HIGH" else "✅"
        rl_str = f"{p['bet_rl']:+.1f}" if p['bet_rl'] else ""
        print(f"  {tier} {p['game']}: BET {p['bet_team']} RL {rl_str}")
        print(f"     Edge: {p['edge']:.2f}R | Exp margin: {p['expected_margin']:+.2f}R | Market: {p['market_home_spread']:+.1f}")
        print(f"     Sizing: {p['sizing']}")
        print()
else:
    print("No picks today (no game exceeded edge threshold)\n")

print("All scores:")
for g in all_scores:
    if g.get('signal', '').startswith('FILTER'):
        print(f"  {g['game']:<15} | FILTERED — {g['reason']}")
    else:
        bar = "█" * int(g.get('edge', 0))
        sig = g.get('signal', 'PASS')
        print(f"  {g['game']:<15} | edge={g.get('edge',0):.2f}R | margin={g.get('expected_margin',0):+.2f}R | {sig}")

# ── Kelly sizing ─────────────────────────────────────────────────────────────
BANKROLL = 1553.00  # Synced from BANKROLL.md (2026-05-23)

def kelly_size_rl(model_prob, american_odds, bankroll=BANKROLL, fraction=0.25):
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

# ── Save output ──────────────────────────────────────────────────────────────
output = {
    "date": TODAY,
    "model": "RL_v2",
    "min_edge": MIN_EDGE,
    "high_edge": HIGH_EDGE,
    "picks": [
        {
            "game": p["game"],
            "bet_team": p["bet_team"],
            "bet_rl": p["bet_rl"],
            "edge": p["edge"],
            "expected_margin": p["expected_margin"],
            "market_spread": p["market_home_spread"],
            "model_prob": p.get("model_prob"),
            "bet_odds": p.get("bet_odds", -110),
            "kelly_stake": kelly_size_rl(p.get("model_prob"), p.get("bet_odds", -110))[0],
            "kelly_pct": kelly_size_rl(p.get("model_prob"), p.get("bet_odds", -110))[1],
            "tier": "high" if p["signal"] == "BET-HIGH" else "standard",
        }
        for p in picks
    ],
    "all_scores": [
        {
            "game": g["game"],
            "edge": g.get("edge", 0),
            "signal": g.get("signal", "PASS"),
            "expected_margin": g.get("expected_margin", 0),
            "calibrated_prob": g.get("calibrated_prob", 0),
        }
        for g in all_scores
    ],
    "no_picks_reason": None if picks else f"No game exceeded edge {MIN_EDGE}R threshold",
}

out_path = os.path.join(PICKS_DIR, f'rl_v2_picks_{TODAY}.json')
with open(out_path, 'w') as f:
    json.dump(output, f, indent=2)
print(f"\nSaved: {out_path}")
print("\n" + "=" * 70)
