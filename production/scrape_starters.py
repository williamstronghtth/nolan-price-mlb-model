#!/usr/bin/env python3
"""
scrape_starters.py — Pull probable pitchers from MLB Stats API
================================================================
Outputs: daily_picks/starters_YYYY-MM-DD.json

Usage:
  python3 scrape_starters.py
  python3 scrape_starters.py --date 2026-03-30
"""

import json, os, sys, datetime, urllib.request, argparse
from datetime import timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PICKS_DIR = os.path.join(BASE_DIR, 'daily_picks')

parser = argparse.ArgumentParser()
parser.add_argument('--date', default=None)
args = parser.parse_args()

TARGET_DATE = args.date or datetime.date.today().isoformat()

print(f"Fetching probable pitchers + game times for {TARGET_DATE}")

url = f"https://statsapi.mlb.com/api/v1/schedule?date={TARGET_DATE}&sportId=1&hydrate=probablePitcher,team"
try:
    with urllib.request.urlopen(url, timeout=15) as resp:
        data = json.loads(resp.read())
except Exception as e:
    print(f"[ERROR] MLB API failed: {e}")
    sys.exit(1)

results = []
for date_entry in data.get('dates', []):
    for game in date_entry.get('games', []):
        home = game.get('teams', {}).get('home', {})
        away = game.get('teams', {}).get('away', {})
        ht = home.get('team', {}).get('abbreviation', '?')
        at = away.get('team', {}).get('abbreviation', '?')
        hp = home.get('probablePitcher', {}).get('fullName')
        ap = away.get('probablePitcher', {}).get('fullName')

        # Game time (UTC → ET)
        gt = game.get('gameDate', '')
        time_et = ''
        if gt:
            try:
                utc = datetime.datetime.fromisoformat(gt.replace('Z', '+00:00'))
                et = utc - timedelta(hours=4)
                time_et = et.strftime('%-I:%M %p ET')
            except:
                pass

        entry = {
            'game': f"{at} @ {ht}",
            'home_team': ht,
            'away_team': at,
            'home_sp': hp,
            'away_sp': ap,
            'game_time': time_et,
            'game_time_utc': gt,
        }
        results.append(entry)
        print(f"  {at:>4} @ {ht:<4}  {time_et:<14} {ap or 'TBD':<25} vs  {hp or 'TBD'}")

output = {
    'date': TARGET_DATE,
    'games': results,
}

out_path = os.path.join(PICKS_DIR, f'starters_{TARGET_DATE}.json')
with open(out_path, 'w') as f:
    json.dump(output, f, indent=2)
print(f"\nSaved: {out_path} ({len(results)} games)")
