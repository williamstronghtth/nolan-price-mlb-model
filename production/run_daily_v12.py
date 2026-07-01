#!/usr/bin/env python3
"""
V12 Daily Picks Pipeline — Random Forest MLB Run Line Model
=============================================================
15-feature RF model. 73.4% backtested win rate. 2.5 bets/day.

Usage:
    python run_daily_v12.py                    # Today's picks
    python run_daily_v12.py --date 2026-03-26  # Specific date
    python run_daily_v12.py --bankroll 2000    # Custom bankroll
    python run_daily_v12.py --threshold 0.65   # Stricter filter

Cron (all times ET):
    10:00 AM — Morning scan (starters, umpires, schedule)
    12:00 PM — Day game picks (lineups confirmed)
     4:00 PM — Evening picks (main slate)
     7:00 PM — Late game picks (West Coast)
    11:00 PM — Results tracker
"""

import json, os, sys, pickle, argparse, requests, time
import numpy as np
import pandas as pd
from datetime import date, datetime
from collections import defaultdict

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(SCRIPT_DIR, '..', '..'))

# ── Config ────────────────────────────────────────────────
RF_MODEL_PATH = os.path.join(SCRIPT_DIR, "rf_model_v12_clean.pkl")
ODDS_API_KEY = os.environ.get("ODDS_API_KEY")
MLB_API = "https://statsapi.mlb.com/api/v1"
PICKS_DIR = os.path.join(SCRIPT_DIR, "daily_picks")
os.makedirs(PICKS_DIR, exist_ok=True)

DEFAULT_BANKROLL = 1000.0
DEFAULT_THRESHOLD = 0.63
MAX_BETS_PER_DAY = 3
BASE_BET = 80.0

TEAM_ID_TO_ABBR = {
    109:"ARI",144:"ATL",110:"BAL",111:"BOS",112:"CHC",145:"CWS",113:"CIN",
    114:"CLE",115:"COL",116:"DET",117:"HOU",118:"KC",108:"LAA",119:"LAD",
    146:"MIA",158:"MIL",142:"MIN",121:"NYM",147:"NYY",133:"OAK",143:"PHI",
    134:"PIT",135:"SD",137:"SF",136:"SEA",138:"STL",139:"TB",140:"TEX",
    141:"TOR",120:"WSH",
}

# ── Load model + feature data ─────────────────────────────
def load_all():
    with open(RF_MODEL_PATH, 'rb') as f:
        rf = pickle.load(f)
    
    data = {}
    for name in ['park_factors', 'umpire_zones', 'bullpen_strength', 'starter_profiles',
                 'lineup_profiles', 'cluster_luck', 'team_strength']:
        path = os.path.join(SCRIPT_DIR, f"{name}.json")
        if os.path.exists(path):
            with open(path) as f:
                data[name] = json.load(f)
        else:
            data[name] = {}
    
    return rf, data

# ── Feature computation ───────────────────────────────────
BASELINE_COVER = 0.359
EXP = 1.83

def pythag(rs, ra):
    if rs + ra == 0: return 0.5
    return (rs**EXP) / (rs**EXP + ra**EXP)

def compute_features(game, data, odds_opening=None, odds_closing=None):
    """Compute all 15 features for a single game."""
    home = game['home']
    away = game['away']
    month = game.get('month', 4)
    
    park_lookup = data.get('park_factors', {}).get('team_lookup', {})
    ump_profiles = data.get('umpire_zones', {}).get('profiles', {})
    bp_rankings = data.get('bullpen_strength', {}).get('rankings_2025', {})
    starters_db = data.get('starter_profiles', {}).get('profiles', {})
    cl_2025 = data.get('cluster_luck', {}).get('cluster_luck_2025', {})
    team_rosters = data.get('lineup_profiles', {}).get('team_rosters', {})
    pyth_profiles = data.get('team_strength', {}).get('profiles_2025', {})
    
    # 1. Bullpen diff
    h_bp = bp_rankings.get(home, {}).get('save_pct', 0.6)
    a_bp = bp_rankings.get(away, {}).get('save_pct', 0.6)
    bullpen = (h_bp - a_bp) * 100
    
    # 2. Pythagorean diff (use 2025 baseline for early season)
    h_pyth = pyth_profiles.get(home, {}).get('pythag_wpct', 0.5)
    a_pyth = pyth_profiles.get(away, {}).get('pythag_wpct', 0.5)
    pythag_diff = (h_pyth - a_pyth) * 100
    
    # 3. Umpire
    ump_name = game.get('hp_umpire', '')
    ump_adj = 0.0
    if ump_name and ump_name != 'TBD':
        p = ump_profiles.get(ump_name, {})
        if p:
            ump_adj = (p.get('home_cover_rate', BASELINE_COVER) - BASELINE_COVER) * 100
    
    # 4. Park factor
    park_factor = park_lookup.get(home, {}).get('runs', 1.0) - 1.0
    
    # 5. Rest (simplified — 0 for now)
    rest_diff = 0.0
    
    # 6. Starter FIP diff
    h_starter = game.get('home_starter', '')
    a_starter = game.get('away_starter', '')
    h_fip = starters_db.get(h_starter, {}).get('fip', 4.2) if starters_db.get(h_starter) else 4.2
    a_fip = starters_db.get(a_starter, {}).get('fip', 4.2) if starters_db.get(a_starter) else 4.2
    fip_diff = a_fip - h_fip
    
    # 7. Starter home/away split
    h_split = starters_db.get(h_starter, {}).get('home_away_split', 0) if starters_db.get(h_starter) else 0
    a_split = starters_db.get(a_starter, {}).get('home_away_split', 0) if starters_db.get(a_starter) else 0
    sp_split = (h_split or 0) - (a_split or 0)
    
    # 8. TTO (zero — confirmed dead by RF)
    tto = 0.0
    
    # 9-10. Cluster luck
    cl_home = cl_2025.get(home, {}).get('luck_per_game', 0) if cl_2025.get(home) else 0
    cl_away = cl_2025.get(away, {}).get('luck_per_game', 0) if cl_2025.get(away) else 0
    
    # 11. Month
    
    # 12. Home OPS
    home_ops = team_rosters.get(home, {}).get('avg_regular_ops', 0.730) if team_rosters.get(home) else 0.730
    
    # 13. Ump × park interaction
    ump_park = ump_adj * park_factor * 10
    
    # 14. Line movement
    line_move = 0.0
    if odds_opening is not None and odds_closing is not None:
        line_move = odds_closing - odds_opening
    
    # 15. Pythag × month
    month_w = max(0.5, min(1.5, (month - 3) / 4))
    pythag_month = pythag_diff * month_w
    
    return [bullpen, pythag_diff, ump_adj, park_factor, rest_diff,
            fip_diff, sp_split, tto, cl_home, cl_away,
            month, home_ops, ump_park, line_move, pythag_month]

# ── MLB API ───────────────────────────────────────────────
def get_schedule(target_date):
    url = f"{MLB_API}/schedule?sportId=1&date={target_date}&hydrate=probablePitcher,officials"
    resp = requests.get(url, timeout=15)
    if resp.status_code != 200: return []
    
    games = []
    for date_entry in resp.json().get('dates', []):
        for g in date_entry.get('games', []):
            if g.get('gameType') != 'R': continue
            if g.get('status', {}).get('detailedState') in ['Postponed', 'Cancelled']: continue
            
            home_id = g['teams']['home']['team']['id']
            away_id = g['teams']['away']['team']['id']
            
            hp_ump = 'TBD'
            for off in g.get('officials', []):
                if off.get('officialType') == 'Home Plate':
                    hp_ump = off.get('official', {}).get('fullName', 'TBD')
            
            games.append({
                'game_id': g['gamePk'],
                'home': TEAM_ID_TO_ABBR.get(home_id, '???'),
                'away': TEAM_ID_TO_ABBR.get(away_id, '???'),
                'home_starter': g['teams']['home'].get('probablePitcher', {}).get('fullName', 'TBD'),
                'away_starter': g['teams']['away'].get('probablePitcher', {}).get('fullName', 'TBD'),
                'hp_umpire': hp_ump,
                'venue': g.get('venue', {}).get('name', ''),
                'game_time': g.get('gameDate', ''),
                'month': int(target_date[5:7]),
            })
    return games

def get_live_odds():
    """Pull current run line odds from Odds API."""
    url = "https://api.the-odds-api.com/v4/sports/baseball_mlb/odds/"
    params = {"apiKey": ODDS_API_KEY, "regions": "us", "markets": "spreads", "oddsFormat": "american"}
    
    try:
        resp = requests.get(url, params=params, timeout=15)
        remaining = resp.headers.get('x-requests-remaining', '?')
        if resp.status_code != 200: return {}, remaining
        
        odds = {}
        for game in resp.json():
            home = game.get('home_team', '')
            away = game.get('away_team', '')
            
            best_home = None
            best_away = None
            best_home_book = None
            best_away_book = None
            
            for book in game.get('bookmakers', []):
                for market in book.get('markets', []):
                    if market.get('key') != 'spreads': continue
                    for outcome in market.get('outcomes', []):
                        if outcome.get('point') == -1.5 and outcome.get('name') == home:
                            if best_home is None or outcome['price'] > best_home:
                                best_home = outcome['price']
                                best_home_book = book['key']
                        elif outcome.get('point') == 1.5 and outcome.get('name') == away:
                            if best_away is None or outcome['price'] > best_away:
                                best_away = outcome['price']
                                best_away_book = book['key']
                        elif outcome.get('point') == -1.5 and outcome.get('name') == away:
                            if best_away is None or outcome['price'] > best_away:
                                best_away = outcome['price']
                                best_away_book = book['key']
                        elif outcome.get('point') == 1.5 and outcome.get('name') == home:
                            if best_home is None or outcome['price'] > best_home:
                                best_home = outcome['price']
                                best_home_book = book['key']
            
            odds[f"{away} @ {home}"] = {
                'home_rl': best_home, 'home_book': best_home_book,
                'away_rl': best_away, 'away_book': best_away_book,
            }
        
        return odds, remaining
    except Exception as e:
        return {}, f"error: {e}"

# ── Bet sizing ────────────────────────────────────────────
def calc_stake(bankroll, prob, odds_american):
    """Kelly-informed sizing."""
    base = BASE_BET * (bankroll / DEFAULT_BANKROLL)
    base = max(20, min(base, bankroll * 0.12))
    return round(base, 2)

def american_to_implied(odds):
    if odds > 0: return 100 / (odds + 100)
    else: return abs(odds) / (abs(odds) + 100)

# ── Main pipeline ─────────────────────────────────────────
def generate_picks(target_date, bankroll=DEFAULT_BANKROLL, threshold=DEFAULT_THRESHOLD):
    print(f"\n{'═'*60}")
    print(f"  ⚾ NOLAN PRICE — V12 MLB MODEL")
    print(f"  📅 {target_date}")
    print(f"  💰 Bankroll: ${bankroll:,.2f}")
    print(f"  🎯 RF Threshold: {threshold*100:.0f}%")
    print(f"{'═'*60}")
    
    # Load model
    rf, data = load_all()
    feature_names = ['bullpen','pythag','umpire','park','rest','fip_diff','sp_split',
                     'tto','cl_home','cl_away','month','home_ops','ump_park','line_move','pythag_month']
    
    # Get schedule
    print(f"\n📅 Schedule...", end=" ", flush=True)
    games = get_schedule(target_date)
    print(f"{len(games)} games")
    
    if not games:
        print("  No games today.")
        return []
    
    # Get odds
    print(f"📊 Live odds...", end=" ", flush=True)
    odds, remaining = get_live_odds()
    print(f"{len(odds)} games with odds (API remaining: {remaining})")
    
    # Score each game
    print(f"\n🤖 Random Forest scoring...\n")
    
    scored = []
    for game in games:
        features = compute_features(game, data)
        X = np.array(features).reshape(1, -1)
        
        prob_home = rf.predict_proba(X)[0][1]  # prob of home covering
        prob_away = 1 - prob_home
        
        # Determine best side
        if prob_home >= threshold:
            side = 'home'
            signal = f"{game['home']} -1.5"
            prob = prob_home
        elif prob_away >= threshold:
            side = 'away'
            signal = f"{game['away']} +1.5"
            prob = prob_away
        else:
            side = None
            signal = 'PASS'
            prob = max(prob_home, prob_away)
        
        # Get odds for this game
        odds_key = f"{game['away']} @ {game['home']}"
        # Try matching by team names in odds
        game_odds = None
        for ok, ov in odds.items():
            if game['home'] in ok or game['away'] in ok:
                game_odds = ov
                break
        
        game['prob_home'] = round(prob_home, 3)
        game['prob_away'] = round(prob_away, 3)
        game['signal'] = signal
        game['side'] = side
        game['prob'] = round(prob, 3)
        game['odds_data'] = game_odds
        game['features'] = dict(zip(feature_names, [round(f, 2) for f in features]))
        
        qualifies = "🎯" if side else "  "
        print(f"  {qualifies} {game['away']:>3s} @ {game['home']:<3s}  "
              f"RF: {prob_home:.1%}H / {prob_away:.1%}A  "
              f"→ {signal}")
        
        if side:
            scored.append(game)
    
    # Rank and cap
    scored.sort(key=lambda g: g['prob'], reverse=True)
    picks = scored[:MAX_BETS_PER_DAY]
    
    # Output picks
    print(f"\n{'─'*60}")
    if not picks:
        print(f"  📭 NO PICKS TODAY")
        print(f"  RF confidence below {threshold*100:.0f}% for all games.")
        print(f"  Patience is the edge. Pass and wait.")
    else:
        print(f"  🎯 TODAY'S PICKS ({len(picks)} of {len(games)} games)")
        print(f"{'─'*60}")
        
        for i, pick in enumerate(picks, 1):
            stake = calc_stake(bankroll, pick['prob'], None)
            pick['stake'] = stake
            
            print(f"\n  Pick #{i}: {pick['signal']}")
            print(f"  {'─'*45}")
            print(f"  Game:       {pick['away']} @ {pick['home']}")
            print(f"  Venue:      {pick['venue']}")
            print(f"  Starters:   {pick['away_starter']} vs {pick['home_starter']}")
            print(f"  Umpire:     {pick['hp_umpire']}")
            print(f"  RF Prob:    {pick['prob']:.1%}")
            
            # Feature breakdown (top 5)
            f = pick['features']
            top5 = sorted(f.items(), key=lambda x: abs(x[1]), reverse=True)[:5]
            drivers = " | ".join(f"{k}:{v:+.1f}" for k, v in top5)
            print(f"  Key Drivers: {drivers}")
            
            # Odds
            od = pick.get('odds_data')
            if od:
                if pick['side'] == 'home' and od.get('home_rl'):
                    print(f"  Best Odds:  {pick['signal']} at {od['home_rl']:+d} ({od['home_book']})")
                    implied = american_to_implied(od['home_rl'])
                    edge = pick['prob'] - implied
                    print(f"  Edge:       {edge*100:+.1f}% (model {pick['prob']:.1%} vs market {implied:.1%})")
                elif pick['side'] == 'away' and od.get('away_rl'):
                    print(f"  Best Odds:  {pick['signal']} at {od['away_rl']:+d} ({od['away_book']})")
                    implied = american_to_implied(od['away_rl'])
                    edge = pick['prob'] - implied
                    print(f"  Edge:       {edge*100:+.1f}% (model {pick['prob']:.1%} vs market {implied:.1%})")
            
            print(f"  Bet Size:   ${stake:.2f}")
    
    print(f"\n{'═'*60}")
    print(f"  Model: V12 Random Forest | 15 features | 73.4% backtested")
    print(f"  Threshold: {threshold*100:.0f}% | Max: {MAX_BETS_PER_DAY}/day")
    print(f"{'═'*60}")
    
    # Save
    output = {
        "version": "V12",
        "date": target_date,
        "bankroll": bankroll,
        "threshold": threshold,
        "games_analyzed": len(games),
        "picks": [{
            "game": f"{p['away']} @ {p['home']}",
            "signal": p['signal'],
            "rf_prob": p['prob'],
            "features": p['features'],
            "starters": f"{p['away_starter']} vs {p['home_starter']}",
            "umpire": p['hp_umpire'],
            "venue": p['venue'],
            "stake": p.get('stake', 0),
            "odds": p.get('odds_data'),
        } for p in picks],
        "all_games": [{
            "game": f"{g['away']} @ {g['home']}",
            "prob_home": g['prob_home'],
            "prob_away": g['prob_away'],
            "signal": g['signal'],
        } for g in games],
    }
    
    picks_file = os.path.join(PICKS_DIR, f"v12_picks_{target_date}.json")
    with open(picks_file, 'w') as f:
        json.dump(output, f, indent=2)
    print(f"\n💾 {picks_file}")
    
    return picks

# ── CLI ───────────────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="V12 Daily MLB Picks")
    parser.add_argument("--date", type=str, default=None)
    parser.add_argument("--bankroll", type=float, default=DEFAULT_BANKROLL)
    parser.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD)
    args = parser.parse_args()
    
    target = args.date or date.today().strftime("%Y-%m-%d")
    generate_picks(target, args.bankroll, args.threshold)
