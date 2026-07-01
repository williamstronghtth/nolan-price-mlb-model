#!/usr/bin/env python3
"""
V10 Daily Picks Pipeline — Nolan Price MLB Model
==================================================
Generates daily run line betting recommendations using the V10 composite score.

Usage:
    python run_daily_v10.py                    # Today's picks
    python run_daily_v10.py --date 2026-04-15  # Specific date
    python run_daily_v10.py --bankroll 2000    # Custom bankroll

Timing:
    Run 2-3 hours before first pitch. Lineups must be confirmed.
    - Day games (1:05 PM ET): run by 10:30 AM ET
    - Evening games (7:10 PM ET): run by 4:00 PM ET
    - Late games (10:10 PM ET): run by 7:00 PM ET

    Recommended cron (all times ET / UTC-4):
    10:00 AM ET (14:00 UTC) — Morning scan: schedule, starters, umpires, odds
    12:00 PM ET (16:00 UTC) — Pre-day-game picks (lineups should be posted)
     4:00 PM ET (20:00 UTC) — Pre-evening picks (main slate)
     7:00 PM ET (23:00 UTC) — Pre-late-game picks (West Coast)
    11:00 PM ET (03:00 UTC) — Results + journal update
"""

import json
import os
import sys
import argparse
import requests
import time
from datetime import datetime, date, timedelta
from collections import defaultdict

# ── Paths ─────────────────────────────────────────────────
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PARK_FACTORS_FILE = os.path.join(SCRIPT_DIR, "park_factors.json")
UMPIRE_ZONES_FILE = os.path.join(SCRIPT_DIR, "umpire_zones.json")
TEAM_STRENGTH_FILE = os.path.join(SCRIPT_DIR, "team_strength.json")
BULLPEN_FILE = os.path.join(SCRIPT_DIR, "bullpen_strength.json")
JOURNAL_DIR = os.path.join(SCRIPT_DIR, "journal")
PICKS_DIR = os.path.join(SCRIPT_DIR, "daily_picks")

os.makedirs(JOURNAL_DIR, exist_ok=True)
os.makedirs(PICKS_DIR, exist_ok=True)

# ── Config ────────────────────────────────────────────────
COMPOSITE_THRESHOLD = 4.0    # Minimum composite score to bet
MAX_BETS_PER_DAY = 3         # Hard cap
BASE_BET = 80.0              # Base bet on $1,000 bankroll
INITIAL_BANKROLL = 1000.0
MAX_BET_PCT = 0.12           # Max 12% of bankroll per bet
MIN_BET = 20.0               # Floor

# ── MLB API ───────────────────────────────────────────────
MLB_API = "https://statsapi.mlb.com/api/v1"

# ── Team abbreviation mapping ─────────────────────────────
TEAM_ID_TO_ABBR = {
    109: "ARI", 144: "ATL", 110: "BAL", 111: "BOS", 112: "CHC",
    145: "CWS", 113: "CIN", 114: "CLE", 115: "COL", 116: "DET",
    117: "HOU", 118: "KC",  108: "LAA", 119: "LAD", 146: "MIA",
    158: "MIL", 142: "MIN", 121: "NYM", 147: "NYY", 133: "OAK",
    143: "PHI", 134: "PIT", 135: "SD",  137: "SF",  136: "SEA",
    138: "STL", 139: "TB",  140: "TEX", 141: "TOR", 120: "WSH",
}

# ── Load feature data ─────────────────────────────────────
def load_json(path):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {}

park_data = load_json(PARK_FACTORS_FILE)
umpire_data = load_json(UMPIRE_ZONES_FILE)
strength_data = load_json(TEAM_STRENGTH_FILE)
bullpen_data = load_json(BULLPEN_FILE)

park_lookup = park_data.get("team_lookup", {})
umpire_profiles = umpire_data.get("profiles", {})
bp_rankings = bullpen_data.get("rankings_2025", {})
BASELINE_HOME_COVER = 0.359

# ── Feature scoring functions ─────────────────────────────

def score_bullpen(home_team, away_team):
    """Bullpen save % differential → points."""
    h_bp = bp_rankings.get(home_team, {})
    a_bp = bp_rankings.get(away_team, {})
    if not h_bp or not a_bp:
        return 0.0
    diff = h_bp.get("save_pct", 0.6) - a_bp.get("save_pct", 0.6)
    return diff * 67.0

def score_pythagorean(home_team, away_team):
    """Pythagorean win expectation differential → points."""
    profiles = strength_data.get("profiles_2025", {})
    h = profiles.get(home_team, {})
    a = profiles.get(away_team, {})
    if not h or not a:
        return 0.0
    diff = h.get("pythag_wpct", 0.5) - a.get("pythag_wpct", 0.5)
    return diff * 89.0

def score_umpire(umpire_name):
    """Umpire zone deviation from baseline → points."""
    profile = umpire_profiles.get(umpire_name, {})
    if not profile:
        return 0.0
    ump_cover = profile.get("home_cover_rate", BASELINE_HOME_COVER)
    return (ump_cover - BASELINE_HOME_COVER) * 100

def score_park(home_team):
    """Park factor → points."""
    park = park_lookup.get(home_team, {})
    if not park:
        return 0.0
    runs_factor = park.get("runs", 1.0)
    return (runs_factor - 1.0) * -20.0

def score_rest(home_team, away_team, game_date):
    """Rest differential → points. (Weak signal, small weight.)"""
    # For live use: would check recent schedule
    # For now: return 0 (neutral)
    return 0.0

def score_platoon(home_starter_hand, away_starter_hand):
    """Platoon advantage → points. (Near zero signal.)"""
    return 0.0

# ── MLB API functions ─────────────────────────────────────

def get_schedule(target_date):
    """Pull today's schedule with starters, umpires, odds."""
    url = f"{MLB_API}/schedule?sportId=1&date={target_date}&hydrate=probablePitcher,officials,lineups"
    resp = requests.get(url, timeout=15)
    if resp.status_code != 200:
        print(f"❌ MLB API error: {resp.status_code}")
        return []
    
    data = resp.json()
    games = []
    
    for date_entry in data.get("dates", []):
        for game in date_entry.get("games", []):
            if game.get("gameType") != "R":
                continue
            if game.get("status", {}).get("detailedState") in ["Postponed", "Cancelled"]:
                continue
            
            home_team_id = game["teams"]["home"]["team"]["id"]
            away_team_id = game["teams"]["away"]["team"]["id"]
            home_abbr = TEAM_ID_TO_ABBR.get(home_team_id, "???")
            away_abbr = TEAM_ID_TO_ABBR.get(away_team_id, "???")
            
            # Probable pitchers
            home_starter = game["teams"]["home"].get("probablePitcher", {}).get("fullName", "TBD")
            away_starter = game["teams"]["away"].get("probablePitcher", {}).get("fullName", "TBD")
            
            # Home plate umpire
            hp_umpire = "TBD"
            for official in game.get("officials", []):
                if official.get("officialType") == "Home Plate":
                    hp_umpire = official.get("official", {}).get("fullName", "TBD")
            
            # Game time
            game_time = game.get("gameDate", "")
            venue = game.get("venue", {}).get("name", "")
            
            games.append({
                "game_id": game["gamePk"],
                "home": home_abbr,
                "away": away_abbr,
                "home_starter": home_starter,
                "away_starter": away_starter,
                "hp_umpire": hp_umpire,
                "venue": venue,
                "game_time": game_time,
                "game_time_et": "",  # Could convert from UTC
            })
    
    return games

def get_odds(target_date):
    """Pull current odds from the Odds API (if configured)."""
    api_key = os.environ.get("ODDS_API_KEY", "")
    if not api_key:
        return {}
    
    try:
        url = f"https://api.the-odds-api.com/v4/sports/baseball_mlb/odds/"
        params = {
            "apiKey": api_key,
            "regions": "us",
            "markets": "spreads",
            "oddsFormat": "american",
        }
        resp = requests.get(url, params=params, timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            odds_map = {}
            for game in data:
                home = game.get("home_team", "")
                away = game.get("away_team", "")
                for book in game.get("bookmakers", []):
                    for market in book.get("markets", []):
                        if market.get("key") == "spreads":
                            for outcome in market.get("outcomes", []):
                                if outcome.get("point") == -1.5:
                                    key = f"{home}_{away}"
                                    odds_map[key] = {
                                        "book": book.get("key"),
                                        "home_rl": outcome.get("price"),
                                    }
            return odds_map
    except Exception as e:
        print(f"  ⚠️ Odds API error: {e}")
    
    return {}

# ── Main pipeline ─────────────────────────────────────────

def generate_picks(target_date, bankroll=INITIAL_BANKROLL):
    """Generate V10 picks for a given date."""
    
    print(f"{'═'*60}")
    print(f"  NOLAN PRICE — V10 MLB MODEL")
    print(f"  {target_date}")
    print(f"  Bankroll: ${bankroll:,.2f}")
    print(f"{'═'*60}")
    
    # Step 1: Get schedule
    print(f"\n📅 Pulling schedule...", end=" ", flush=True)
    games = get_schedule(target_date)
    print(f"{len(games)} games found")
    
    if not games:
        print("  No games today.")
        return []
    
    # Step 2: Score each game
    print(f"\n🔢 Scoring games...")
    scored = []
    
    for game in games:
        f1 = score_bullpen(game["home"], game["away"])
        f2 = score_pythagorean(game["home"], game["away"])
        f3 = score_umpire(game["hp_umpire"])
        f4 = score_park(game["home"])
        f5 = score_rest(game["home"], game["away"], target_date)
        f6 = score_platoon("", "")  # Would need starter handedness lookup
        
        composite = (f1 + f2 + f3 + f4 + f5 + f6) / 6.0
        
        game["scores"] = {
            "bullpen": round(f1, 2),
            "pythagorean": round(f2, 2),
            "umpire": round(f3, 2),
            "park": round(f4, 2),
            "rest": round(f5, 2),
            "platoon": round(f6, 2),
            "composite": round(composite, 2),
        }
        
        # Determine side
        if composite > 0:
            game["signal"] = f"{game['home']} -1.5"
            game["signal_side"] = "home"
        else:
            game["signal"] = f"{game['away']} +1.5"
            game["signal_side"] = "away"
        
        scored.append(game)
        
        # Print scoring breakdown
        qualifies = "✅" if abs(composite) >= COMPOSITE_THRESHOLD else "  "
        print(f"  {qualifies} {game['away']:>3s} @ {game['home']:<3s}  "
              f"BP:{f1:+5.1f} PY:{f2:+5.1f} UMP:{f3:+5.1f} PK:{f4:+5.1f}  "
              f"→ {composite:+5.1f}  {game['signal'] if abs(composite) >= COMPOSITE_THRESHOLD else 'PASS'}")
    
    # Step 3: Filter and rank
    qualifying = [g for g in scored if abs(g["scores"]["composite"]) >= COMPOSITE_THRESHOLD]
    qualifying.sort(key=lambda g: abs(g["scores"]["composite"]), reverse=True)
    
    # Cap at max per day
    picks = qualifying[:MAX_BETS_PER_DAY]
    
    # Step 4: Size bets
    print(f"\n{'─'*60}")
    if not picks:
        print(f"  📭 NO PICKS TODAY — No games exceeded {COMPOSITE_THRESHOLD}pt threshold")
        print(f"  Patience is the edge. Pass and wait.")
    else:
        print(f"  🎯 TODAY'S PICKS ({len(picks)} of {len(games)} games)")
        print(f"{'─'*60}")
        
        for i, pick in enumerate(picks, 1):
            stake = BASE_BET * (bankroll / INITIAL_BANKROLL)
            stake = max(MIN_BET, min(stake, bankroll * MAX_BET_PCT))
            stake = round(stake, 2)
            
            pick["stake"] = stake
            
            comp = pick["scores"]["composite"]
            print(f"\n  Pick #{i}: {pick['signal']}")
            print(f"  {'─'*40}")
            print(f"  Game:      {pick['away']} @ {pick['home']}")
            print(f"  Venue:     {pick['venue']}")
            print(f"  Starters:  {pick['away_starter']} vs {pick['home_starter']}")
            print(f"  Umpire:    {pick['hp_umpire']}")
            print(f"  Composite: {comp:+.1f} pts")
            print(f"  Breakdown: BP:{pick['scores']['bullpen']:+.1f} | "
                  f"PY:{pick['scores']['pythagorean']:+.1f} | "
                  f"UMP:{pick['scores']['umpire']:+.1f} | "
                  f"PK:{pick['scores']['park']:+.1f}")
            print(f"  Bet Size:  ${stake:.2f}")
    
    print(f"\n{'═'*60}")
    print(f"  Model: V10 Composite | Threshold: {COMPOSITE_THRESHOLD}pts | Max: {MAX_BETS_PER_DAY}/day")
    print(f"  Features: Bullpen + Pythagorean + Umpire + Park + Rest + Platoon")
    print(f"{'═'*60}")
    
    # Save picks
    output = {
        "date": target_date,
        "bankroll": bankroll,
        "games_analyzed": len(games),
        "picks": [
            {
                "game": f"{p['away']} @ {p['home']}",
                "signal": p["signal"],
                "composite": p["scores"]["composite"],
                "scores": p["scores"],
                "starters": f"{p['away_starter']} vs {p['home_starter']}",
                "umpire": p["hp_umpire"],
                "venue": p["venue"],
                "stake": p.get("stake", 0),
            }
            for p in picks
        ],
        "all_scores": [
            {
                "game": f"{g['away']} @ {g['home']}",
                "composite": g["scores"]["composite"],
                "signal": g["signal"] if abs(g["scores"]["composite"]) >= COMPOSITE_THRESHOLD else "PASS",
            }
            for g in sorted(scored, key=lambda x: abs(x["scores"]["composite"]), reverse=True)
        ],
    }
    
    picks_file = os.path.join(PICKS_DIR, f"picks_{target_date}.json")
    with open(picks_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n💾 Saved to {picks_file}")
    
    return picks

# ── CLI ───────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="V10 Daily MLB Picks")
    parser.add_argument("--date", type=str, default=None, help="Date (YYYY-MM-DD). Default: today")
    parser.add_argument("--bankroll", type=float, default=INITIAL_BANKROLL, help="Current bankroll")
    parser.add_argument("--threshold", type=float, default=COMPOSITE_THRESHOLD, help="Min composite score")
    parser.add_argument("--max-bets", type=int, default=MAX_BETS_PER_DAY, help="Max bets per day")
    
    args = parser.parse_args()
    
    target_date = args.date or date.today().strftime("%Y-%m-%d")
    
    generate_picks(target_date, args.bankroll)

if __name__ == "__main__":
    main()
