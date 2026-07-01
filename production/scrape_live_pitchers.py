#!/usr/bin/env python3
"""
scrape_live_pitchers.py — Pull 2026 pitcher stats from MLB Stats API
=====================================================================
Fetches all pitchers with 1+ GS this season and computes estimated SIERA.

SIERA formula (simplified):
  SIERA ≈ 6.145 - 16.986*(K/PA) + 11.434*(BB/PA) - 1.858*(GB/(GB+FB)) 
          + 7.653*(K/PA)^2 + 6.664*(GB/(GB+FB))^2 + 10.130*(K/PA)*(GB/(GB+FB))
          - 5.195*(BB/PA)*(GB/(GB+FB))

Outputs: model/production/live_pitcher_stats.json

Usage:
  python3 scrape_live_pitchers.py
"""

import json, os, sys, datetime, urllib.request, math

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

print(f"Fetching 2026 pitcher stats from MLB Stats API...")

url = ("https://statsapi.mlb.com/api/v1/stats?stats=season&season=2026"
       "&group=pitching&sportId=1&limit=500&sortStat=gamesStarted&order=desc&gameType=R")

try:
    with urllib.request.urlopen(url, timeout=15) as resp:
        data = json.loads(resp.read())
except Exception as e:
    print(f"[ERROR] MLB API failed: {e}")
    sys.exit(1)

def estimate_siera(k, bb, hr, bf, gb, fb, ip):
    """
    Estimate SIERA from counting stats.
    Uses the simplified SIERA formula from Baseball Prospectus.
    """
    if bf == 0 or ip == 0 or (gb + fb) == 0:
        return None
    
    k_pa = k / bf
    bb_pa = bb / bf
    gb_rate = gb / (gb + fb)
    
    siera = (6.145
             - 16.986 * k_pa
             + 11.434 * bb_pa
             - 1.858 * gb_rate
             + 7.653 * (k_pa ** 2)
             + 6.664 * (gb_rate ** 2)
             + 10.130 * k_pa * gb_rate
             - 5.195 * bb_pa * gb_rate)
    
    # Clamp to reasonable range
    return max(1.5, min(8.0, round(siera, 2)))

pitchers = {}
starters_count = 0

for split in data.get('stats', []):
    for player in split.get('splits', []):
        stat = player.get('stat', {})
        gs = int(stat.get('gamesStarted', 0))
        if gs < 1:
            continue
        
        name = player.get('player', {}).get('fullName', '?')
        team = player.get('team', {}).get('abbreviation', '?')
        
        ip = float(stat.get('inningsPitched', 0))
        k = int(stat.get('strikeOuts', 0))
        bb = int(stat.get('baseOnBalls', 0))
        hr = int(stat.get('homeRuns', 0))
        bf = int(stat.get('battersFaced', 0))
        gb = int(stat.get('groundOuts', 0))
        fb = int(stat.get('airOuts', 0))
        g = int(stat.get('gamesPlayed', 0))
        era = stat.get('era', '0.00')
        
        siera = estimate_siera(k, bb, hr, bf, gb, fb, ip)
        
        k_pct = round(k / bf, 3) if bf > 0 else None
        bb_pct = round(bb / bf, 3) if bf > 0 else None
        gb_pct = round(gb / (gb + fb), 3) if (gb + fb) > 0 else None
        hr9 = round(hr * 9 / ip, 1) if ip > 0 else None
        
        pitchers[name] = {
            'team': team,
            'ip': ip,
            'siera': siera,
            'era': float(era) if era else 0,
            'k_pct': k_pct,
            'bb_pct': bb_pct,
            'gb_pct': gb_pct,
            'hr9': hr9,
            'gs': gs,
            'g': g,
            'k': k,
            'bb': bb,
            'hr': hr,
            'bf': bf,
        }
        starters_count += 1

print(f"Found {starters_count} starters with 1+ GS")

# Show top/bottom SIERA
sorted_by_siera = sorted(
    [(n, p) for n, p in pitchers.items() if p.get('siera')],
    key=lambda x: x[1]['siera']
)

print(f"\nBest SIERA (top 10):")
for name, p in sorted_by_siera[:10]:
    print(f"  {name:<25} {p['team']:<4} SIERA={p['siera']:.2f} K%={p['k_pct']:.1%} IP={p['ip']}")

print(f"\nWorst SIERA (bottom 10):")
for name, p in sorted_by_siera[-10:]:
    print(f"  {name:<25} {p['team']:<4} SIERA={p['siera']:.2f} K%={p['k_pct']:.1%} IP={p['ip']}")

# Save
output = {
    'last_updated': datetime.datetime.now(datetime.UTC).isoformat(),
    'season': 2026,
    'total_pitchers': starters_count,
    'starters': starters_count,
    'pitchers': pitchers,
}

out_path = os.path.join(BASE_DIR, 'live_pitcher_stats.json')
with open(out_path, 'w') as f:
    json.dump(output, f, indent=2)
print(f"\nSaved: {out_path}")
