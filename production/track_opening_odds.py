#!/usr/bin/env python3
"""
Opening Odds Snapshot — Run at 10AM ET daily.
Captures opening lines so V12 can compute line movement later.
"""
import json, os, requests
from datetime import date

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ODDS_DIR = os.path.join(SCRIPT_DIR, "daily_picks")
ODDS_API_KEY = os.environ.get("ODDS_API_KEY")

def snapshot_opening_odds(target_date=None):
    if target_date is None:
        target_date = date.today().strftime("%Y-%m-%d")
    
    url = "https://api.the-odds-api.com/v4/sports/baseball_mlb/odds/"
    params = {"apiKey": ODDS_API_KEY, "regions": "us", "markets": "spreads,h2h", "oddsFormat": "american"}
    
    resp = requests.get(url, params=params, timeout=15)
    remaining = resp.headers.get('x-requests-remaining', '?')
    
    if resp.status_code != 200:
        print(f"❌ Odds API error: {resp.status_code}")
        return
    
    data = resp.json()
    
    # Extract key odds per game
    snapshot = {}
    for game in data:
        home = game.get('home_team', '')
        away = game.get('away_team', '')
        
        for book in game.get('bookmakers', []):
            if book.get('key') != 'fanduel': continue  # use FanDuel as reference
            for market in book.get('markets', []):
                if market.get('key') == 'h2h':
                    for outcome in market.get('outcomes', []):
                        if outcome.get('name') == home:
                            snapshot.setdefault(f"{away}@{home}", {})['home_ml_open'] = outcome.get('price')
                        elif outcome.get('name') == away:
                            snapshot.setdefault(f"{away}@{home}", {})['away_ml_open'] = outcome.get('price')
                elif market.get('key') == 'spreads':
                    for outcome in market.get('outcomes', []):
                        if outcome.get('name') == home and outcome.get('point') == -1.5:
                            snapshot.setdefault(f"{away}@{home}", {})['home_rl_open'] = outcome.get('price')
                        elif outcome.get('name') == away and outcome.get('point') == 1.5:
                            snapshot.setdefault(f"{away}@{home}", {})['away_rl_open'] = outcome.get('price')
    
    outfile = os.path.join(ODDS_DIR, f"opening_odds_{target_date}.json")
    with open(outfile, 'w') as f:
        json.dump({"date": target_date, "snapshot_time": "morning", "remaining_api": remaining, "games": snapshot}, f, indent=2)
    
    print(f"✅ Opening odds snapshot: {len(snapshot)} games → {outfile}")
    print(f"   API remaining: {remaining}")
    return snapshot

if __name__ == "__main__":
    snapshot_opening_odds()
