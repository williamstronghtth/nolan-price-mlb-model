#!/usr/bin/env python3
"""
scrape_umpires.py — Pull today's HP umpire assignments from MLB Stats API
===========================================================================
Cross-references with umpire_zones.json profiles.

Outputs: daily_picks/umpires_YYYY-MM-DD.json

Usage:
  python3 scrape_umpires.py
  python3 scrape_umpires.py --date 2026-03-29

Author: Nolan Price
Date: 2026-03-28
"""

import json
import os
import sys
import datetime
import urllib.request
import argparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PICKS_DIR = os.path.join(BASE_DIR, 'daily_picks')

parser = argparse.ArgumentParser()
parser.add_argument('--date', default=None)
args = parser.parse_args()

TARGET_DATE = args.date or datetime.date.today().isoformat()

print(f"Fetching umpire assignments for {TARGET_DATE}")

# Load umpire profiles
uz_path = os.path.join(BASE_DIR, 'umpire_zones.json')
with open(uz_path) as f:
    uz = json.load(f)
profiles = uz.get('profiles', {})
league_avg_runs = uz.get('league_avg_runs', 8.91)
league_hcr = uz.get('league_home_cover_rate', 0.3588)

# Fetch from MLB API
url = f"https://statsapi.mlb.com/api/v1/schedule?date={TARGET_DATE}&sportId=1&hydrate=officials,team"
try:
    with urllib.request.urlopen(url, timeout=15) as resp:
        data = json.loads(resp.read())
except Exception as e:
    print(f"[ERROR] MLB API failed: {e}")
    sys.exit(1)

results = []
assigned = 0
matched = 0

for date_entry in data.get('dates', []):
    for game in date_entry.get('games', []):
        home = game.get('teams', {}).get('home', {}).get('team', {}).get('abbreviation', '?')
        away = game.get('teams', {}).get('away', {}).get('team', {}).get('abbreviation', '?')
        
        officials = game.get('officials', [])
        hp_ump = None
        for o in officials:
            if o.get('officialType') == 'Home Plate':
                hp_ump = o.get('official', {}).get('fullName')
        
        entry = {
            'game': f"{away} @ {home}",
            'home_team': home,
            'away_team': away,
            'hp_umpire': hp_ump,
            'profile': None,
            'favors': None,  # 'home', 'away', or None
        }
        
        if hp_ump:
            assigned += 1
            profile = profiles.get(hp_ump)
            if profile:
                matched += 1
                hcr = profile.get('home_cover_rate', league_hcr)
                avg_runs = profile.get('avg_runs', league_avg_runs)
                zone = profile.get('zone_type', 'NEUTRAL')
                
                # Determine if umpire favors home or away
                # home_cover_rate > 0.37 = favors home; < 0.34 = favors away
                if hcr > 0.37:
                    favors = 'home'
                elif hcr < 0.34:
                    favors = 'away'
                else:
                    favors = None
                
                entry['profile'] = {
                    'games': profile.get('games', 0),
                    'avg_runs': avg_runs,
                    'runs_vs_avg': profile.get('runs_vs_avg', 0),
                    'home_cover_rate': hcr,
                    'zone_type': zone,
                }
                entry['favors'] = favors
                
                favor_str = f"favors {favors}" if favors else "neutral"
                print(f"  {away:>4} @ {home:<4}  HP: {hp_ump:<20} zone={zone:<8} HCR={hcr:.3f} → {favor_str}")
            else:
                print(f"  {away:>4} @ {home:<4}  HP: {hp_ump:<20} *** NOT IN DATABASE ***")
        else:
            print(f"  {away:>4} @ {home:<4}  HP: NOT ASSIGNED YET")
        
        results.append(entry)

print(f"\nGames: {len(results)} | Assigned: {assigned} | Matched profiles: {matched}")

output = {
    'date': TARGET_DATE,
    'scraped_at': datetime.datetime.utcnow().isoformat() + 'Z',
    'source': 'mlb_stats_api',
    'games': results,
    'stats': {
        'total_games': len(results),
        'umpires_assigned': assigned,
        'profiles_matched': matched,
    }
}

out_path = os.path.join(PICKS_DIR, f'umpires_{TARGET_DATE}.json')
with open(out_path, 'w') as f:
    json.dump(output, f, indent=2)
print(f"Saved: {out_path}")
