"""
Update Team Bullpen Profiles — 2026 YTD
=========================================
Fetches 2026 YTD relief pitcher stats for all 30 teams from MLB Stats API.
Builds aggregate bullpen profiles: K rate, BB rate, HR rate, ERA, save%.
Stored in team_strength.json['bullpen_2026'] for use by MC engine.

Run daily before the morning model run:
    python3 model/production/update_team_bullpen_2026.py

Design: Individual reliever stats are fetched and grouped by team.
Relievers classified by: gamesStarted / gamesAppeared < 0.25.
Bayesian blend toward league average below 300 BF (noise reduction).
"""

import json
import sys
import os
import urllib.request
from datetime import datetime
from collections import defaultdict

sys.path.insert(0, '/root/.openclaw/workspace-nolan-price')

MLB_API = "https://statsapi.mlb.com/api/v1"

TEAM_STRENGTH_PATH = os.path.join(os.path.dirname(__file__), 'team_strength.json')

# Reliever: fewer than 25% of appearances as starts
RELIEVER_START_PCT_MAX = 0.25
MIN_RP_IP = 5.0           # Minimum IP to include a reliever in team aggregate
MIN_TEAM_BULLPEN_IP = 80.0  # Below this, fall back to league average

# League-average reliever rates (2026 baseline — relievers K more than starters)
LG_RP_K_RATE = 0.265
LG_RP_BB_RATE = 0.090
LG_RP_HR_RATE = 0.032
LG_RP_ERA = 4.20
LG_RP_WHIP = 1.30
LG_RP_SAVE_PCT = 0.65


def fetch_json(url: str) -> dict:
    """Fetch JSON from MLB Stats API."""
    req = urllib.request.Request(url, headers={'User-Agent': 'NP-Bullpen/1.0'})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read())


def fetch_team_id_map(season: int = 2026) -> dict:
    """Fetch team ID → abbreviation mapping from MLB Stats API.

    The /stats individual endpoint returns team as {id, name, link}
    but not abbreviation. This builds the lookup dict.
    Returns {team_id: abbreviation} e.g. {136: 'SEA', 147: 'NYY', ...}.
    """
    url = f"{MLB_API}/teams?sportId=1&season={season}&activeStatus=Y"
    try:
        data = fetch_json(url)
        return {
            t['id']: t.get('abbreviation', t.get('teamCode', '').upper())
            for t in data.get('teams', [])
            if t.get('id') and t.get('abbreviation')
        }
    except Exception as e:
        print(f"  WARNING: Could not fetch team ID map: {e}")
        return {}


def fetch_all_pitcher_stats(season: int = 2026) -> list:
    """Fetch all individual pitcher season stats.

    Uses playerPool=All to capture relievers (not just qualified pitchers).
    Limit 2000 covers all MLB pitchers with any 2026 appearances (~675).
    Returns list of split dicts from MLB Stats API.
    """
    url = (f"{MLB_API}/stats?stats=season&season={season}"
           f"&group=pitching&sportId=1&gameType=R&limit=2000&playerPool=All")
    try:
        data = fetch_json(url)
        splits = []
        for sg in data.get('stats', []):
            splits.extend(sg.get('splits', []))
        return splits
    except Exception as e:
        print(f"  ERROR fetching pitcher stats: {e}")
        return []


def fetch_team_save_stats(season: int = 2026,
                           team_id_map: dict = None) -> dict:
    """Fetch team-level saves and blown saves.

    Returns {team_abbr: {saves, blown_saves, save_pct}}.
    Uses team_id_map to resolve ID → abbreviation (API omits abbreviation).
    """
    url = (f"{MLB_API}/teams/stats?stats=season&season={season}"
           f"&group=pitching&sportId=1&gameType=R")
    if team_id_map is None:
        team_id_map = {}
    try:
        data = fetch_json(url)
        result = {}
        for sg in data.get('stats', []):
            for split in sg.get('splits', []):
                team_obj = split.get('team', {})
                team_id = team_obj.get('id', 0)
                abbr = team_id_map.get(team_id, team_obj.get('abbreviation', ''))
                stat = split.get('stat', {})
                if not abbr:
                    continue
                saves = int(stat.get('saves', 0))
                blown = int(stat.get('blownSaves', 0))
                total = saves + blown
                result[abbr] = {
                    'saves': saves,
                    'blown_saves': blown,
                    'save_pct': saves / total if total > 0 else LG_RP_SAVE_PCT,
                }
        return result
    except Exception as e:
        print(f"  ERROR fetching save stats: {e}")
        return {}


def _is_reliever(stat: dict, games: int) -> bool:
    """Classify pitcher as reliever: < 25% of appearances as starts."""
    if games <= 0:
        return False
    starts = int(stat.get('gamesStarted', 0))
    return (starts / games) < RELIEVER_START_PCT_MAX


def _parse_ip(ip_str) -> float:
    """Parse MLB API inningsPitched format (e.g. '12.1' = 12⅓ innings)."""
    try:
        parts = str(ip_str).strip().split('.')
        whole = int(parts[0])
        thirds = int(parts[1]) if len(parts) > 1 else 0
        return whole + thirds / 3.0
    except (ValueError, TypeError, IndexError):
        return 0.0


def _aggregate_team_bullpens(splits: list, team_id_map: dict) -> dict:
    """Aggregate reliever stats by team from split list.

    Uses team_id_map to resolve team ID → abbreviation since the /stats
    individual endpoint returns team as {id, name} without abbreviation.
    Returns {team_abbr: {ip, bf, k, bb, hr, er, hits, rp_count}}.
    """
    team_stats = defaultdict(lambda: {
        'ip': 0.0, 'bf': 0, 'k': 0, 'bb': 0,
        'hr': 0, 'er': 0, 'hits': 0, 'rp_count': 0,
    })

    for split in splits:
        stat = split.get('stat', {})
        games = int(stat.get('gamesPitched', stat.get('gamesPlayed', 0)))
        if games == 0 or not _is_reliever(stat, games):
            continue

        ip = _parse_ip(stat.get('inningsPitched', 0))
        if ip < MIN_RP_IP:
            continue

        # Resolve team abbreviation from ID map (API doesn't return abbreviation here)
        team_obj = split.get('team', {})
        team_id = team_obj.get('id', 0)
        team = team_id_map.get(team_id, team_obj.get('abbreviation', ''))
        if not team:
            continue

        bf = int(stat.get('battersFaced', 0))
        if bf <= 0:
            bf = int(ip * 4.3)   # estimate BF if not provided

        ts = team_stats[team]
        ts['ip'] += ip
        ts['bf'] += bf
        ts['k'] += int(stat.get('strikeOuts', 0))
        ts['bb'] += int(stat.get('baseOnBalls', 0))
        ts['hr'] += int(stat.get('homeRuns', 0))
        ts['er'] += int(stat.get('earnedRuns', 0))
        ts['hits'] += int(stat.get('hits', 0))
        ts['rp_count'] += 1

    return dict(team_stats)


def _compute_league_averages(team_stats: dict) -> dict:
    """Compute league-average reliever rates from all team aggregates."""
    totals = {'bf': 0, 'k': 0, 'bb': 0, 'hr': 0}
    for ts in team_stats.values():
        for key in totals:
            totals[key] += ts[key]

    bf = totals['bf']
    if bf == 0:
        return {'k_rate': LG_RP_K_RATE, 'bb_rate': LG_RP_BB_RATE, 'hr_rate': LG_RP_HR_RATE}

    return {
        'k_rate': totals['k'] / bf,
        'bb_rate': totals['bb'] / bf,
        'hr_rate': totals['hr'] / bf,
    }


def _build_team_bullpen_profile(team: str, ts: dict, lg: dict,
                                 save_info: dict, season: int) -> dict:
    """Build a single team's bullpen profile with Bayesian blending.

    Blend toward league average below 300 BF to reduce small-sample noise.
    Full trust at 300+ BF (~2 months of relief work).
    """
    ip = ts['ip']
    bf = ts['bf']

    if ip < MIN_TEAM_BULLPEN_IP or bf == 0:
        return {
            'k_rate': lg['k_rate'],
            'bb_rate': lg['bb_rate'],
            'hr_rate': lg['hr_rate'],
            'velocity': 94.5,
            'era': LG_RP_ERA,
            'whip': LG_RP_WHIP,
            'save_pct': save_info.get('save_pct', LG_RP_SAVE_PCT),
            'saves': save_info.get('saves', 0),
            'blown_saves': save_info.get('blown_saves', 0),
            'ip': round(ip, 1),
            'bf': bf,
            'rp_count': ts['rp_count'],
            'blend_weight': 0.0,
            'data_quality': 'insufficient_sample',
            'source': f'MLB Stats API — {season} YTD (lg avg fallback)',
        }

    # Bayesian blend: linear from 0% at 0 BF to 100% at 300 BF
    blend = min(1.0, bf / 300.0)
    k_rate = ts['k'] / bf * blend + lg['k_rate'] * (1 - blend)
    bb_rate = ts['bb'] / bf * blend + lg['bb_rate'] * (1 - blend)
    hr_rate = ts['hr'] / bf * blend + lg['hr_rate'] * (1 - blend)
    era = (ts['er'] / ip) * 9 if ip > 0 else LG_RP_ERA
    whip = (ts['hits'] + ts['bb']) / ip if ip > 0 else LG_RP_WHIP

    # Estimate velocity from K rate: 0.265 K% ≈ 94.5 mph; ±0.04K% per mph
    velocity = 94.5 + (k_rate - 0.265) / 0.04

    return {
        'k_rate': round(max(0.12, min(0.40, k_rate)), 4),
        'bb_rate': round(max(0.04, min(0.16, bb_rate)), 4),
        'hr_rate': round(max(0.01, min(0.07, hr_rate)), 4),
        'velocity': round(max(90.0, min(99.0, velocity)), 1),
        'era': round(max(2.5, min(7.0, era)), 2),
        'whip': round(max(0.90, min(1.80, whip)), 3),
        'save_pct': round(save_info.get('save_pct', LG_RP_SAVE_PCT), 3),
        'saves': save_info.get('saves', 0),
        'blown_saves': save_info.get('blown_saves', 0),
        'ip': round(ip, 1),
        'bf': bf,
        'rp_count': ts['rp_count'],
        'blend_weight': round(blend, 3),
        'data_quality': 'good' if blend > 0.8 else 'partial',
        'source': f'MLB Stats API — {season} YTD',
    }


def build_bullpen_profiles(season: int = 2026) -> tuple:
    """Build 2026 YTD bullpen profiles for all teams.

    Returns (profiles_dict, league_averages_dict).
    """
    print(f"  Fetching {season} team ID map...")
    team_id_map = fetch_team_id_map(season)
    print(f"  Got {len(team_id_map)} team IDs")

    print(f"  Fetching {season} individual pitcher stats...")
    splits = fetch_all_pitcher_stats(season)
    print(f"  Received {len(splits)} pitcher records")

    team_stats = _aggregate_team_bullpens(splits, team_id_map)
    print(f"  Identified relievers on {len(team_stats)} teams")

    lg_avgs = _compute_league_averages(team_stats)
    print(f"  League bullpen: K%={lg_avgs['k_rate']:.3f} "
          f"BB%={lg_avgs['bb_rate']:.3f} HR%={lg_avgs['hr_rate']:.3f}")

    save_stats = fetch_team_save_stats(season, team_id_map)
    print(f"  Save stats: {len(save_stats)} teams")

    profiles = {}
    for team, ts in team_stats.items():
        save_info = save_stats.get(team, {})
        profiles[team] = _build_team_bullpen_profile(
            team, ts, lg_avgs, save_info, season)

    return profiles, lg_avgs


def update_team_strength_json(profiles: dict, lg_avgs: dict,
                               season: int = 2026) -> None:
    """Write bullpen_YYYY section into team_strength.json."""
    try:
        with open(TEAM_STRENGTH_PATH) as f:
            data = json.load(f)
    except FileNotFoundError:
        data = {}

    key = f'bullpen_{season}'
    data[key] = profiles
    data[f'{key}_updated'] = datetime.now().isoformat()
    data[f'{key}_lg_avg'] = lg_avgs

    with open(TEAM_STRENGTH_PATH, 'w') as f:
        json.dump(data, f, indent=2)
    print(f"  Saved {key} ({len(profiles)} teams) → team_strength.json")


def _print_summary(profiles: dict, lg_avgs: dict) -> None:
    """Print sorted bullpen rankings."""
    print(f"\n  League averages (bullpen only):")
    print(f"    K%={lg_avgs['k_rate']:.3f} BB%={lg_avgs['bb_rate']:.3f} "
          f"HR%={lg_avgs['hr_rate']:.3f}")

    print(f"\n  Top 5 bullpens (by K rate):")
    ranked = sorted(profiles.items(), key=lambda x: x[1]['k_rate'], reverse=True)
    for team, p in ranked[:5]:
        print(f"    {team}: K%={p['k_rate']:.3f} BB%={p['bb_rate']:.3f} "
              f"ERA={p['era']:.2f} Sv%={p['save_pct']:.3f} ({p['data_quality']})")

    print(f"\n  Bottom 5 bullpens:")
    for team, p in ranked[-5:]:
        print(f"    {team}: K%={p['k_rate']:.3f} BB%={p['bb_rate']:.3f} "
              f"ERA={p['era']:.2f} Sv%={p['save_pct']:.3f} ({p['data_quality']})")


def main() -> None:
    """Run the bullpen profile update."""
    season = 2026
    print(f"\n{'='*60}")
    print(f"  BULLPEN PROFILE UPDATE — {season} YTD")
    print(f"{'='*60}")

    profiles, lg_avgs = build_bullpen_profiles(season)

    if not profiles:
        print("  ERROR: No profiles built. Check MLB API connectivity.")
        return

    update_team_strength_json(profiles, lg_avgs, season)
    _print_summary(profiles, lg_avgs)
    print(f"\n  Done. {len(profiles)} team bullpen profiles updated.\n")


if __name__ == '__main__':
    main()
