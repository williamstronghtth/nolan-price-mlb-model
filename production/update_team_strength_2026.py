#!/usr/bin/env python3
"""
Update team_strength.json with 2026 YTD actual RS/G and RA/G.

Replaces 2025 final season data with live 2026 season data from the MLB Stats API.
Run this daily (or before each model run) to keep 2026 actuals current.

Usage:
    python update_team_strength_2026.py
"""

import json
import os
import urllib.request
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TEAM_STRENGTH_PATH = os.path.join(SCRIPT_DIR, 'team_strength.json')

# MLB team ID → abbreviation mapping
TEAM_ID_TO_ABBR = {
    108: 'LAA', 109: 'AZ',  110: 'BAL', 111: 'BOS', 112: 'CHC',
    113: 'CIN', 114: 'CLE', 115: 'COL', 116: 'DET', 117: 'HOU',
    118: 'KC',  119: 'LAD', 120: 'WSH', 121: 'NYM', 133: 'ATH',
    134: 'PIT', 135: 'SD',  136: 'SEA', 137: 'SF',  138: 'STL',
    139: 'TB',  140: 'TEX', 141: 'TOR', 142: 'MIN', 143: 'PHI',
    144: 'ATL', 145: 'CWS', 146: 'MIA', 147: 'NYY', 158: 'MIL',
}


def fetch_json(url):
    """Fetch JSON from URL using stdlib only."""
    req = urllib.request.Request(url, headers={'User-Agent': 'NolanPrice/2.0'})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode())


def fetch_team_stats(group):
    """Fetch 2026 season team stats (hitting, pitching, or fielding) from MLB Stats API."""
    url = (
        f'https://statsapi.mlb.com/api/v1/teams/stats'
        f'?season=2026&group={group}&stats=season&sportId=1'
    )
    data = fetch_json(url)
    return data.get('stats', [{}])[0].get('splits', [])


def compute_babip_against(pitching_splits):
    """
    Compute team BABIP-against from raw pitching splits.
    BABIP = (H - HR) / (AB - K - HR + SF)
    Lower = better defense (fewer balls in play become hits).
    """
    babip_by_id = {}
    for split in pitching_splits:
        tid = split['team']['id']
        s = split['stat']
        H = s.get('hits', 0)
        HR = s.get('homeRuns', 0)
        AB = s.get('atBats', 0)
        K = s.get('strikeOuts', 0)
        SF = s.get('sacFlies', 0)
        denom = AB - K - HR + SF
        # Fall back to league average if insufficient data
        babip_by_id[tid] = round((H - HR) / denom, 3) if denom > 10 else 0.296
    return babip_by_id


def build_defense_profiles():
    """
    Pull 2026 YTD fielding + pitching stats to build team defensive profiles.

    Key metrics:
      babip_against  — BABIP allowed (lower = better defense, directly feeds MC model)
      errors_per_g   — errors per game (proxy for misplay rate)
      dp_per_g       — double plays per game (run prevention)
      opp_sb_pct     — opponent stolen base success rate (baserunner control)
    """
    fielding = fetch_team_stats('fielding')
    pitching = fetch_team_stats('pitching')

    babip_by_id = compute_babip_against(pitching)

    # Compute league average BABIP for normalization
    valid_babips = [b for b in babip_by_id.values() if b > 0]
    league_avg_babip = round(sum(valid_babips) / len(valid_babips), 3) if valid_babips else 0.296

    profiles = {}
    for split in fielding:
        tid = split['team']['id']
        abbr = TEAM_ID_TO_ABBR.get(tid)
        if not abbr:
            continue
        s = split['stat']
        gp = s.get('gamesPlayed', 1)

        errors = s.get('errors', 0)
        dp = s.get('doublePlays', 0)
        # stolenBasePercentage = opponent SB success rate allowed
        opp_sb_pct = float(s.get('stolenBasePercentage', '0.750'))

        babip_against = babip_by_id.get(tid, league_avg_babip)

        profiles[abbr] = {
            'babip_against':   babip_against,
            'errors_per_g':    round(errors / gp, 3) if gp else 0,
            'dp_per_g':        round(dp / gp, 3) if gp else 0,
            'opp_sb_pct':      opp_sb_pct,
            'games':           gp,
            'league_avg_babip': league_avg_babip,
            'source':          'MLB Stats API — 2026 YTD fielding+pitching',
        }

    return profiles, league_avg_babip


def build_profiles():
    """
    Pull 2026 YTD hitting + pitching stats for all 30 teams.
    Returns dict keyed by team abbreviation with RS/G and RA/G.
    """
    hitting  = fetch_team_stats('hitting')
    pitching = fetch_team_stats('pitching')

    # Build lookup: team_id → runs scored per game
    rs_by_id = {}
    gp_by_id = {}
    for split in hitting:
        tid   = split['team']['id']
        runs  = split['stat'].get('runs', 0)
        games = split['stat'].get('gamesPlayed', 1)
        rs_by_id[tid] = runs
        gp_by_id[tid] = games

    # Build lookup: team_id → runs allowed per game (pitching runs allowed)
    ra_by_id = {}
    for split in pitching:
        tid  = split['team']['id']
        runs = split['stat'].get('runs', 0)
        ra_by_id[tid] = runs

    profiles = {}
    for tid, abbr in TEAM_ID_TO_ABBR.items():
        games = gp_by_id.get(tid, 1)
        rs    = rs_by_id.get(tid, 0)
        ra    = ra_by_id.get(tid, 0)
        rs_pg = round(rs / games, 3) if games else 0
        ra_pg = round(ra / games, 3) if games else 0

        # Pythagorean expectation (exponent 1.83)
        exp = 1.83
        if rs_pg > 0 and ra_pg > 0:
            pythag = round(rs_pg ** exp / (rs_pg ** exp + ra_pg ** exp), 3)
        else:
            pythag = 0.500

        profiles[abbr] = {
            'games':       games,
            'rs_total':    rs,
            'ra_total':    ra,
            'rs_per_game': rs_pg,
            'ra_per_game': ra_pg,
            'pythag_wpct': pythag,
            'source':      'MLB Stats API — 2026 YTD',
        }

    return profiles


def main():
    print('Fetching 2026 YTD team stats from MLB Stats API...')
    profiles = build_profiles()
    defense_profiles, league_avg_babip = build_defense_profiles()

    # Sanity check — offense/pitching
    sample = list(profiles.items())[:3]
    for abbr, p in sample:
        print(f'  {abbr}: RS/G={p["rs_per_game"]}, RA/G={p["ra_per_game"]}, '
              f'G={p["games"]}, Pythag={p["pythag_wpct"]}')

    # Sanity check — defense
    print(f'\n  Defense (BABIP-against — lower = better):')
    sorted_d = sorted(defense_profiles.items(), key=lambda x: x[1]['babip_against'])
    for abbr, d in sorted_d[:5]:
        print(f'    {abbr}: BABIP={d["babip_against"]}, E/G={d["errors_per_g"]}, '
              f'DP/G={d["dp_per_g"]}')
    print(f'  ... league avg BABIP-against: {league_avg_babip}')

    # Load existing team_strength.json
    if os.path.exists(TEAM_STRENGTH_PATH):
        with open(TEAM_STRENGTH_PATH) as f:
            ts = json.load(f)
    else:
        ts = {}

    # Replace offense/pitching profiles (keep profiles_2025 for reference)
    ts['profiles_2026'] = profiles
    ts['profiles_2026_updated'] = datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')

    # Add/update defense profiles
    ts['defense_2026'] = defense_profiles
    ts['defense_2026_updated'] = datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
    ts['defense_2026_league_avg_babip'] = league_avg_babip

    # Update description
    ts['description'] = (
        'Pythagorean Win Expectation — Team strength profiles. '
        'profiles_2026: live 2026 YTD actuals (updated daily). '
        'defense_2026: fielding metrics — babip_against, errors/g, DP/g (updated daily). '
        'profiles_2025: 2025 final season (kept for reference).'
    )

    with open(TEAM_STRENGTH_PATH, 'w') as f:
        json.dump(ts, f, indent=2)

    league_avg_rs = round(sum(p['rs_per_game'] for p in profiles.values()) / 30, 3)
    league_avg_ra = round(sum(p['ra_per_game'] for p in profiles.values()) / 30, 3)
    print(f'\nDone. {len(profiles)} teams updated, {len(defense_profiles)} defense profiles added.')
    print(f'2026 league avg RS/G: {league_avg_rs}  |  RA/G: {league_avg_ra}')
    print(f'2026 league avg BABIP-against: {league_avg_babip}')
    print(f'Saved to: {TEAM_STRENGTH_PATH}')


if __name__ == '__main__':
    main()
