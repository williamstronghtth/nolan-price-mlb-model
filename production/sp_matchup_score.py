#!/usr/bin/env python3
"""
sp_matchup_score.py — Daily Starting Pitcher Matchup Scorer
=============================================================
Nolan Price / The Hoover Home Team — Betting Model v2026

Scores each starting pitcher 0-100 for today's slate based on:
  1. Pitcher Quality     (0-45 pts): SIERA / K-BB%
  2. Opponent Offense    (0-30 pts): Opponent RS/G vs league avg
  3. Park Factor         (0-15 pts): Run environment (pitcher-friendly = more pts)
  4. Home Advantage      (0-5 pts):  Small home SP boost
  5. Sample Size         (0-5 pts):  Confidence in stats (BF faced)

Tiers:
  🟢 Auto Start       75–100  Elite matchup — lean this team, consider UNDER
  🔵 Probably Start   55–74   Solid matchup — worth a look
  🟡 Questionable     35–54   Risky — wait for lineup/context
  🔴 Do Not Start     0–34    Avoid — lean against this team, consider OVER

Betting Signals:
  - SP Quality Gap ≥ 20 pts → lean toward high-scorer's team (ML or RL)
  - Both starters 70+ → lean UNDER (pitching duel)
  - Both starters <45 → lean OVER (slugfest)
  - Auto Start vs Do Not Start → strong RL edge

Usage:
  python3 sp_matchup_score.py                # today
  python3 sp_matchup_score.py --date 2026-06-10
  python3 sp_matchup_score.py --json         # raw JSON output for pipeline
  python3 sp_matchup_score.py --notify       # Telegram Chris the results
"""

import json
import os
import sys
import argparse
import datetime
import urllib.request
from typing import Optional

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WORKSPACE = os.path.abspath(os.path.join(BASE_DIR, '..', '..'))
sys.path.insert(0, WORKSPACE)

TEAM_STRENGTH_PATH = os.path.join(BASE_DIR, 'team_strength.json')
PARK_FACTORS_PATH  = os.path.join(BASE_DIR, 'park_factors.json')
PICKS_DIR          = os.path.join(BASE_DIR, 'daily_picks')

MLB_API = "https://statsapi.mlb.com/api/v1"

# ── League constants (2026 YTD) ────────────────────────────────────────────────
LG_AVG_K_RATE     = 0.224
LG_AVG_BB_RATE    = 0.081
LG_AVG_K_MINUS_BB = 0.143    # K% minus BB% league average
LG_AVG_SIERA      = 4.00     # Approximate league SIERA
LG_AVG_RS_G       = 4.44     # 2026 YTD team RS/G league average
LG_HR_FB_RATE     = 0.105
CFIP_CONSTANT     = 3.20

# xFIP/SIERA normalization bounds
SIERA_ELITE   = 2.70   # → 45 pitcher quality pts
SIERA_POOR    = 5.50   # → 0 pitcher quality pts

# Opponent offense bounds
OPP_WEAK      = 3.20   # → 30 pts (great matchup for pitcher)
OPP_STRONG    = 5.50   # → 0 pts  (tough matchup)

# Park factor bounds
PF_PITCHER_FRIENDLY = 0.88   # → 15 pts
PF_HITTER_HEAVEN    = 1.45   # → 0 pts

# Tier breakpoints
TIER_AUTO_START = 75
TIER_PROBABLY   = 55
TIER_QUESTIONABLE = 35
# Below 35 = Do Not Start

# ── Tier labels + emoji ────────────────────────────────────────────────────────
def get_tier(score: int) -> tuple:
    """Return (label, emoji) for a score."""
    if score >= TIER_AUTO_START:
        return ("Auto Start", "🟢")
    if score >= TIER_PROBABLY:
        return ("Probably Start", "🔵")
    if score >= TIER_QUESTIONABLE:
        return ("Questionable", "🟡")
    return ("Do Not Start", "🔴")


# ── MLB API helpers ────────────────────────────────────────────────────────────
def fetch_json(url: str, timeout: int = 12) -> dict:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return json.loads(r.read())
    except Exception:
        return {}


def get_schedule(game_date: str) -> list:
    url = (f"{MLB_API}/schedule?date={game_date}&sportId=1"
           f"&hydrate=probablePitcher,team,venue")
    data = fetch_json(url)
    games = []
    for d in data.get('dates', []):
        for g in d.get('games', []):
            games.append(g)
    return games


def get_pitcher_stats(player_id: int, season: int = 2026) -> Optional[dict]:
    """Fetch pitcher's season stats. Falls back to prior season if no data yet."""
    url = (f"{MLB_API}/people/{player_id}/stats"
           f"?stats=season&season={season}&group=pitching")
    try:
        data = fetch_json(url)
        for sg in data.get('stats', []):
            for split in sg.get('splits', []):
                return split.get('stat', {})
    except Exception:
        pass
    # Fallback to season - 1
    url2 = (f"{MLB_API}/people/{player_id}/stats"
            f"?stats=season&season={season - 1}&group=pitching")
    try:
        data2 = fetch_json(url2)
        for sg in data2.get('stats', []):
            for split in sg.get('splits', []):
                stat = split.get('stat', {})
                stat['_fallback_season'] = season - 1
                return stat
    except Exception:
        pass
    return None


def get_pitcher_hand(player_id: int) -> str:
    """Returns 'L' or 'R'. Defaults to 'R' on failure."""
    url = f"{MLB_API}/people/{player_id}"
    try:
        data = fetch_json(url)
        people = data.get('people', [])
        if people:
            return people[0].get('pitchHand', {}).get('code', 'R')
    except Exception:
        pass
    return 'R'


# ── SIERA calculator (reused from data_pipeline) ──────────────────────────────
def calculate_siera(k_rate: float, bb_rate: float,
                    gb_rate: float, fb_rate: float,
                    popup_rate: float = 0.01) -> float:
    bip_rate = max(0.1, 1.0 - k_rate - bb_rate)
    gb_pa = gb_rate * bip_rate
    fb_pa = fb_rate * bip_rate
    pu_pa = popup_rate * bip_rate
    contact = gb_pa - fb_pa - pu_pa
    siera = (6.145
             - 16.986 * k_rate
             + 11.434 * bb_rate
             - 1.858 * contact
             + 7.653 * k_rate ** 2
             + 6.664 * (k_rate * contact)
             - 3.195 * (bb_rate * contact)
             + 2.066 * contact ** 2)
    return round(max(2.50, min(6.50, siera)), 2)


def calculate_xfip(so: int, bb: int, fly_balls: int, ip: float) -> Optional[float]:
    if ip <= 0 or fly_balls < 0:
        return None
    raw = (13 * (fly_balls * LG_HR_FB_RATE) + 3 * bb - 2 * so) / ip + CFIP_CONSTANT
    return round(max(2.5, min(6.5, raw)), 2)


# ── Data loaders ───────────────────────────────────────────────────────────────
def load_team_offense() -> dict:
    """Load 2026 YTD RS/G for all teams. Returns {abbr: rs_per_game}."""
    try:
        with open(TEAM_STRENGTH_PATH) as f:
            d = json.load(f)
        return {abbr: v['rs_per_game']
                for abbr, v in d.get('profiles_2026', {}).items()}
    except Exception:
        return {}


def load_park_factors() -> dict:
    """Load park run factors keyed by team abbreviation.

    team_lookup can be either:
      {abbr: park_name_str}  → look up in parks dict
      {abbr: {park, runs, hr}}  → use 'runs' directly
    """
    try:
        with open(PARK_FACTORS_PATH) as f:
            d = json.load(f)
        team_lu = d.get('team_lookup', {})
        parks   = d.get('parks', {})
        result  = {}
        for abbr, val in team_lu.items():
            if isinstance(val, dict):
                # Direct format: {abbr: {park, runs, hr}}
                result[abbr] = val.get('runs', 1.00)
            else:
                # Indirect format: {abbr: park_name_str}
                result[abbr] = parks.get(val, {}).get('runs', 1.00)
        return result
    except Exception:
        return {}


# ── Score components ───────────────────────────────────────────────────────────
def score_pitcher_quality(siera: float, k_rate: float, bb_rate: float,
                           bf: int) -> float:
    """0–45 pts: pitcher's raw skill from SIERA (or K-BB% if no SIERA)."""
    if siera is not None and 2.0 < siera < 7.0:
        # SIERA: lower is better. Linear interpolation: 2.70 → 45, 5.50 → 0
        raw = (SIERA_POOR - siera) / (SIERA_POOR - SIERA_ELITE) * 45
    else:
        # Fallback: K-BB%
        k_minus_bb = k_rate - bb_rate
        # 0.25 = elite, 0.05 = poor
        raw = (k_minus_bb - 0.05) / (0.25 - 0.05) * 45

    return max(0.0, min(45.0, raw))


def score_opponent_offense(opp_rs_g: float) -> float:
    """0–30 pts: weaker opponent offense = higher score for pitcher."""
    if opp_rs_g is None:
        return 15.0  # league average fallback
    raw = (OPP_STRONG - opp_rs_g) / (OPP_STRONG - OPP_WEAK) * 30
    return max(0.0, min(30.0, raw))


def score_park_factor(park_runs: float) -> float:
    """0–15 pts: pitcher-friendly park = more points."""
    raw = (PF_HITTER_HEAVEN - park_runs) / (PF_HITTER_HEAVEN - PF_PITCHER_FRIENDLY) * 15
    return max(0.0, min(15.0, raw))


def score_home_advantage(is_home: bool) -> float:
    """0–5 pts: home pitcher gets a small edge."""
    return 5.0 if is_home else 0.0


def score_sample_size(bf: int) -> float:
    """0–5 pts: confidence bonus based on batters faced."""
    if bf >= 400:
        return 5.0
    if bf >= 200:
        return 3.0
    if bf >= 80:
        return 1.5
    return 0.5


# ── Build pitcher score entry ──────────────────────────────────────────────────
def build_sp_entry(pitcher_id: int, pitcher_name: str,
                   pitcher_team: str, opponent_team: str,
                   is_home: bool, venue: str,
                   team_offense: dict, park_factors: dict,
                   season: int) -> dict:
    """Fetch stats + compute SP Matchup Score for one starter."""
    stats = get_pitcher_stats(pitcher_id, season)
    fallback_season = None

    bf = 0
    k_rate  = LG_AVG_K_RATE
    bb_rate = LG_AVG_BB_RATE
    gb_rate = 0.43
    fb_rate = 0.35
    pop_rate = 0.01
    siera   = None
    xfip    = None
    ip      = 0.0
    hand    = get_pitcher_hand(pitcher_id)

    if stats:
        fallback_season = stats.pop('_fallback_season', None)
        bf_raw = int(stats.get('battersFaced', 0))
        ip_raw = float(str(stats.get('inningsPitched', '0')).replace(' ', '') or '0')

        # Estimate BF from IP if 0
        bf = bf_raw if bf_raw > 0 else int(ip_raw * 4.3)
        ip = ip_raw

        if bf > 0:
            so = int(stats.get('strikeOuts', 0))
            bb = int(stats.get('baseOnBalls', 0))
            hr = int(stats.get('homeRuns', 0))
            go = int(stats.get('groundOuts', 0))
            ao = int(stats.get('airOuts', 0))

            k_rate  = max(0.05, min(0.45, so / bf))
            bb_rate = max(0.02, min(0.18, bb / bf))

            total_bip = go + ao
            if total_bip > 0:
                raw_gb = go / total_bip
                raw_fb = ao / total_bip
                gb_rate = max(0.20, min(0.65, raw_gb))
                fb_rate = max(0.15, min(0.55, raw_fb))
                ld_rate = 0.21
                total = gb_rate + fb_rate + ld_rate + pop_rate
                gb_rate  /= total
                fb_rate  /= total

            fly_balls = ao + hr
            xfip  = calculate_xfip(so, bb, fly_balls, ip)
            siera = calculate_siera(k_rate, bb_rate, gb_rate, fb_rate, pop_rate)

    # Team offense + park factor
    opp_rs_g   = team_offense.get(opponent_team)
    park_home  = park_factors.get(pitcher_team if is_home else opponent_team, 1.00)

    # Score components
    q  = score_pitcher_quality(siera, k_rate, bb_rate, bf)
    o  = score_opponent_offense(opp_rs_g)
    p  = score_park_factor(park_home)
    h  = score_home_advantage(is_home)
    s  = score_sample_size(bf)
    total = round(q + o + p + h + s)

    tier, emoji = get_tier(total)

    return {
        'pitcher_id':      pitcher_id,
        'name':            pitcher_name,
        'team':            pitcher_team,
        'opponent':        opponent_team,
        'hand':            hand,
        'is_home':         is_home,
        'venue':           venue,
        'score':           total,
        'tier':            tier,
        'emoji':           emoji,
        'components': {
            'pitcher_quality': round(q, 1),
            'opponent_offense': round(o, 1),
            'park_factor': round(p, 1),
            'home_advantage': round(h, 1),
            'sample_size': round(s, 1),
        },
        'stats': {
            'k_rate':   round(k_rate, 3),
            'bb_rate':  round(bb_rate, 3),
            'k_minus_bb': round(k_rate - bb_rate, 3),
            'siera':    siera,
            'xfip':     xfip,
            'ip':       round(ip, 1),
            'bf':       bf,
        },
        'context': {
            'opp_rs_g':    round(opp_rs_g, 2) if opp_rs_g else None,
            'park_factor': round(park_home, 3),
        },
        'fallback_season': fallback_season,
    }


# ── Betting signals ─────────────────────────────────────────────────────────────
def derive_betting_signals(away_entry: dict, home_entry: dict) -> list:
    """Identify actionable betting signals from a pair of SP scores."""
    signals = []
    a_score = away_entry['score']
    h_score = home_entry['score']
    gap = abs(a_score - h_score)

    # Pitching duel → UNDER
    if a_score >= 70 and h_score >= 70:
        signals.append(f"⬇️  UNDER lean — elite pitching matchup "
                       f"({away_entry['name']} {a_score} vs {home_entry['name']} {h_score})")

    # Slugfest → OVER
    elif a_score < 45 and h_score < 45:
        signals.append(f"⬆️  OVER lean — both starters questionable "
                       f"({away_entry['name']} {a_score} vs {home_entry['name']} {h_score})")

    # One dominant, one weak → run line edge
    if gap >= 20:
        better = away_entry if a_score > h_score else home_entry
        worse  = home_entry if a_score > h_score else away_entry
        signals.append(f"📌 Run Line lean — {better['team']} ({better['name']} {better['score']}) "
                       f"vs {worse['team']} ({worse['name']} {worse['score']}) | "
                       f"Gap: {gap} pts")

    # Auto Start facing weak offense
    for entry in [away_entry, home_entry]:
        if entry['score'] >= TIER_AUTO_START:
            opp_rs = entry['context'].get('opp_rs_g')
            if opp_rs and opp_rs < 3.8:
                signals.append(f"🎯 Elite SP + weak offense: {entry['name']} "
                                f"({entry['team']}) vs {entry['opponent']} "
                                f"({opp_rs:.2f} RS/G) — strong UNDER / lean {entry['team']}")

    return signals


# ── Display ────────────────────────────────────────────────────────────────────
TIER_ORDER = {"Auto Start": 0, "Probably Start": 1, "Questionable": 2, "Do Not Start": 3}


def print_ranked_table(entries: list, game_date: str):
    """Print pitcherlist-style ranked table to console."""
    sorted_entries = sorted(entries, key=lambda e: (-TIER_ORDER[e['tier']] * -1,
                                                      -e['score']))
    # Group by tier
    tiers_seen = []
    current_tier = None
    rank = 0

    print(f"\n⚾  SP MATCHUP SCORES — {game_date}")
    print("=" * 72)

    tier_groups = {}
    for e in sorted_entries:
        t = e['tier']
        tier_groups.setdefault(t, []).append(e)

    tier_display_order = ["Auto Start", "Probably Start", "Questionable", "Do Not Start"]
    rank = 1

    for tier in tier_display_order:
        group = tier_groups.get(tier, [])
        if not group:
            continue
        # Tier header
        _, emoji = get_tier(
            TIER_AUTO_START if tier == "Auto Start" else
            TIER_PROBABLY if tier == "Probably Start" else
            TIER_QUESTIONABLE if tier == "Questionable" else 0
        )
        print(f"\n  {emoji}  {tier.upper()}")
        print(f"  {'#':<4} {'Pitcher':<24} {'Team':<5} {'vs':<5} {'Score':>5}  "
              f"{'K-BB%':>6}  {'SIERA':>5}  {'IP':>4}  {'Park':>4}")
        print("  " + "-" * 68)

        for e in sorted(group, key=lambda x: -x['score']):
            siera_str = f"{e['stats']['siera']:.2f}" if e['stats']['siera'] else " n/a"
            fallback_note = f"*{e['fallback_season']}" if e.get('fallback_season') else ""
            matchup = f"{'@ ' if not e['is_home'] else 'vs '}{e['opponent']}"
            km_str = f"{e['stats']['k_minus_bb']:.3f}"
            ip_str = f"{e['stats']['ip']:.0f}"
            park_str = f"{e['context']['park_factor']:.2f}"
            print(f"  {rank:<4} {e['name']:<24} {e['team']:<5} {matchup:<8} "
                  f"{e['score']:>5}  "
                  f"{km_str:>6}  {siera_str:>5}  {ip_str:>4}  {park_str:>4}"
                  f"{fallback_note}")
            rank += 1

    print()


def print_game_signals(games_data: list):
    """Print per-game betting signals."""
    has_signals = False
    for game in games_data:
        sigs = game.get('signals', [])
        if sigs:
            if not has_signals:
                print("📊  BETTING SIGNALS")
                print("=" * 72)
                has_signals = True
            venue_short = game['venue'].replace(' Field', '').replace(' Park', '')
            print(f"\n  {game['away_team']} @ {game['home_team']}  ({venue_short})")
            for sig in sigs:
                print(f"    {sig}")
    if has_signals:
        print()


def build_telegram_message(entries: list, games_data: list, game_date: str) -> str:
    """Build a formatted Telegram message for Chris."""
    lines = [f"⚾ *SP Matchup Scores — {game_date}*\n"]

    tier_groups = {}
    for e in entries:
        tier_groups.setdefault(e['tier'], []).append(e)

    tier_order = ["Auto Start", "Probably Start", "Questionable", "Do Not Start"]
    tier_emojis = {
        "Auto Start":     "🟢",
        "Probably Start": "🔵",
        "Questionable":   "🟡",
        "Do Not Start":   "🔴",
    }

    for tier in tier_order:
        group = sorted(tier_groups.get(tier, []), key=lambda x: -x['score'])
        if not group:
            continue
        lines.append(f"{tier_emojis[tier]} *{tier}*")
        for e in group:
            siera_str = f"SIERA {e['stats']['siera']:.2f}" if e['stats']['siera'] else "K-BB% based"
            matchup = f"{'@' if not e['is_home'] else 'vs'} {e['opponent']}"
            lines.append(f"  {e['score']} — {e['name']} ({e['team']}) {matchup} | {siera_str}")
        lines.append("")

    # Signals
    all_signals = []
    for g in games_data:
        all_signals.extend(g.get('signals', []))
    if all_signals:
        lines.append("📊 *Betting Signals*")
        for sig in all_signals:
            lines.append(f"  {sig}")
        lines.append("")

    lines.append("_Source: MLB Stats API 2026 YTD + park factors_")
    return "\n".join(lines)


def send_telegram(message: str):
    """Send message to Chris via Telegram."""
    import urllib.parse
    token   = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = urllib.parse.urlencode({
        'chat_id':    chat_id,
        'text':       message,
        'parse_mode': 'Markdown',
    }).encode()
    try:
        req = urllib.request.Request(url, data=payload, method='POST')
        with urllib.request.urlopen(req, timeout=10) as r:
            resp = json.loads(r.read())
            if resp.get('ok'):
                print("[Telegram] ✅ Sent to Chris")
            else:
                print(f"[Telegram] ❌ {resp}")
    except Exception as e:
        print(f"[Telegram] ❌ Error: {e}")


# ── Main ───────────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="SP Matchup Scorer")
    parser.add_argument('--date', default=None, help="YYYY-MM-DD (default: today)")
    parser.add_argument('--json', action='store_true', help="Output raw JSON")
    parser.add_argument('--notify', action='store_true', help="Send results to Chris via Telegram")
    parser.add_argument('--season', type=int, default=2026, help="MLB season (default 2026)")
    args = parser.parse_args()

    game_date = args.date or datetime.date.today().isoformat()
    print(f"[SP Scorer] Fetching slate for {game_date} ...")

    # Load supporting data
    team_offense  = load_team_offense()
    park_factors  = load_park_factors()

    if not team_offense:
        print("[WARN] team_strength.json not loaded — run update_team_strength_2026.py first")
    if not park_factors:
        print("[WARN] park_factors.json not loaded — using PF 1.00 for all parks")

    # Fetch schedule
    games_raw = get_schedule(game_date)
    if not games_raw:
        print(f"[ERROR] No games found for {game_date}")
        sys.exit(1)

    print(f"[SP Scorer] {len(games_raw)} games found. Fetching pitcher stats ...")

    all_entries = []
    games_data  = []

    for game in games_raw:
        away_info = game['teams']['away']
        home_info = game['teams']['home']
        away_team = away_info['team'].get('abbreviation', '???')
        home_team = home_info['team'].get('abbreviation', '???')
        venue     = game.get('venue', {}).get('name', 'Unknown')

        away_pitcher = away_info.get('probablePitcher', {})
        home_pitcher = home_info.get('probablePitcher', {})

        away_id   = away_pitcher.get('id')
        home_id   = home_pitcher.get('id')
        away_name = away_pitcher.get('fullName', 'TBD')
        home_name = home_pitcher.get('fullName', 'TBD')

        away_entry = None
        home_entry = None

        if away_id:
            print(f"  [{away_team}] {away_name} ...")
            away_entry = build_sp_entry(
                away_id, away_name, away_team, home_team,
                is_home=False, venue=venue,
                team_offense=team_offense, park_factors=park_factors,
                season=args.season,
            )
            all_entries.append(away_entry)

        if home_id:
            print(f"  [{home_team}] {home_name} ...")
            home_entry = build_sp_entry(
                home_id, home_name, home_team, away_team,
                is_home=True, venue=venue,
                team_offense=team_offense, park_factors=park_factors,
                season=args.season,
            )
            all_entries.append(home_entry)

        # Derive signals only if both starters are available
        signals = []
        if away_entry and home_entry:
            signals = derive_betting_signals(away_entry, home_entry)

        games_data.append({
            'away_team':   away_team,
            'home_team':   home_team,
            'venue':       venue,
            'away_pitcher': away_entry,
            'home_pitcher': home_entry,
            'signals':     signals,
        })

    # Output
    if args.json:
        output = {
            'date':    game_date,
            'entries': all_entries,
            'games':   games_data,
        }
        print(json.dumps(output, indent=2))
        return

    # Console display
    print_ranked_table(all_entries, game_date)
    print_game_signals(games_data)

    # Save to daily_picks/
    os.makedirs(PICKS_DIR, exist_ok=True)
    out_path = os.path.join(PICKS_DIR, f'sp_scores_{game_date}.json')
    with open(out_path, 'w') as f:
        json.dump({
            'date':    game_date,
            'entries': all_entries,
            'games':   games_data,
        }, f, indent=2)
    print(f"[SP Scorer] Saved → {out_path}")

    # Telegram
    if args.notify:
        msg = build_telegram_message(all_entries, games_data, game_date)
        send_telegram(msg)


if __name__ == '__main__':
    main()
