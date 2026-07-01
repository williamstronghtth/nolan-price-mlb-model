#!/usr/bin/env python3
"""
scrape_closing_odds.py — Capture Closing Moneylines Near First Pitch
=====================================================================
Runs every 30 minutes via cron (same cadence as run_mc_pregame.py).
For games starting in 5–30 minutes, pulls current Odds API lines and
saves them as "closing odds" for CLV (Closing Line Value) tracking.

CLV = model_prob - closing_market_prob (vig-removed)
Positive CLV = we beat the close = the model saw value the market confirmed.
Consistent +CLV (even 0.5–1%) = real, sustainable edge.

Output per game:
    daily_picks/closing_odds/closing_{date}_{game_pk}.json

Usage:
    python3 scrape_closing_odds.py [--date YYYY-MM-DD] [--dry-run]

Author: Nolan Price
Date: 2026-05-26
"""

import sys
import os
import json
import datetime
import urllib.request
import argparse

WORKSPACE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, WORKSPACE)

from model.monte_carlo.data_pipeline import get_schedule

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PICKS_DIR = os.path.join(BASE_DIR, 'daily_picks')
CLOSING_DIR = os.path.join(PICKS_DIR, 'closing_odds')

# Capture window: first pitch is 5–30 minutes away
# Distinct from MC pregame window (T-45 to T-80)
WINDOW_MIN = 5
WINDOW_MAX = 30

# Odds API team name → MLB abbreviation
ODDS_API_TO_ABB = {
    "Arizona Diamondbacks": "ARI",
    "Atlanta Braves": "ATL",
    "Baltimore Orioles": "BAL",
    "Boston Red Sox": "BOS",
    "Chicago Cubs": "CHC",
    "Chicago White Sox": "CWS",
    "Cincinnati Reds": "CIN",
    "Cleveland Guardians": "CLE",
    "Colorado Rockies": "COL",
    "Detroit Tigers": "DET",
    "Houston Astros": "HOU",
    "Kansas City Royals": "KC",
    "Los Angeles Angels": "LAA",
    "Los Angeles Dodgers": "LAD",
    "Miami Marlins": "MIA",
    "Milwaukee Brewers": "MIL",
    "Minnesota Twins": "MIN",
    "New York Mets": "NYM",
    "New York Yankees": "NYY",
    "Oakland Athletics": "ATH",
    "Athletics": "ATH",
    "Philadelphia Phillies": "PHI",
    "Pittsburgh Pirates": "PIT",
    "San Diego Padres": "SD",
    "San Francisco Giants": "SF",
    "Seattle Mariners": "SEA",
    "St. Louis Cardinals": "STL",
    "Tampa Bay Rays": "TB",
    "Texas Rangers": "TEX",
    "Toronto Blue Jays": "TOR",
    "Washington Nationals": "WSH",
}


def _get_api_key() -> str | None:
    api_key = os.environ.get('ODDS_API_KEY')
    if api_key:
        return api_key
    env_path = os.path.join(WORKSPACE, '.env')
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                if line.startswith('ODDS_API_KEY='):
                    return line.strip().split('=', 1)[1]
    return None


def _ml_to_fair_prob(home_ml: int, away_ml: int) -> tuple[float, float]:
    """Convert American ML odds to vig-removed fair probabilities."""
    def raw_prob(odds: int) -> float:
        if odds > 0:
            return 100 / (odds + 100)
        return abs(odds) / (abs(odds) + 100)

    home_raw = raw_prob(home_ml)
    away_raw = raw_prob(away_ml)
    total = home_raw + away_raw
    return round(home_raw / total, 4), round(away_raw / total, 4)


def fetch_current_odds(api_key: str) -> list:
    """Fetch all current MLB moneylines from The Odds API."""
    url = (
        f"https://api.the-odds-api.com/v4/sports/baseball_mlb/odds/"
        f"?apiKey={api_key}&regions=us&markets=h2h"
        f"&bookmakers=fanduel,draftkings,hard_rock_bet&oddsFormat=american"
    )
    try:
        with urllib.request.urlopen(url, timeout=15) as resp:
            data = json.loads(resp.read())
            remaining = resp.headers.get('x-requests-remaining', '?')
            print(f"[CLOSING] Odds API quota: {remaining} remaining")
            return data if isinstance(data, list) else []
    except Exception as e:
        print(f"[ERROR] Odds API failed: {e}")
        return []


def _extract_best_ml(game_obj: dict) -> dict | None:
    """Extract best available ML from a game object (prefer FD → DK → HR)."""
    home = game_obj.get('home_team', '')
    away = game_obj.get('away_team', '')
    priority = ('fanduel', 'draftkings', 'hard_rock_bet')

    for book_key in priority:
        book = next(
            (b for b in game_obj.get('bookmakers', []) if b['key'] == book_key),
            None
        )
        if not book:
            continue
        h2h = next((m for m in book.get('markets', []) if m['key'] == 'h2h'), None)
        if not h2h:
            continue
        outcomes = {o['name']: o['price'] for o in h2h.get('outcomes', [])}
        home_ml = outcomes.get(home)
        away_ml = outcomes.get(away)
        if home_ml and away_ml:
            return {
                'home_ml': home_ml,
                'away_ml': away_ml,
                'source': book_key,
            }
    return None


def _build_odds_lookup(odds_data: list) -> dict:
    """Build lookup: (home_abb, away_abb) → closing odds dict."""
    lookup = {}
    for og in odds_data:
        home_name = og.get('home_team', '')
        away_name = og.get('away_team', '')
        home_abb = ODDS_API_TO_ABB.get(home_name, '')
        away_abb = ODDS_API_TO_ABB.get(away_name, '')
        if not home_abb or not away_abb:
            continue
        ml = _extract_best_ml(og)
        if not ml:
            continue
        home_fair, away_fair = _ml_to_fair_prob(ml['home_ml'], ml['away_ml'])
        lookup[(home_abb, away_abb)] = {
            'home_ml': ml['home_ml'],
            'away_ml': ml['away_ml'],
            'home_fair_prob': home_fair,
            'away_fair_prob': away_fair,
            'source': ml['source'],
        }
    return lookup


def _parse_game_time_utc(game: dict) -> datetime.datetime | None:
    dt_str = game.get('gameDate', '')
    if not dt_str:
        return None
    try:
        return datetime.datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
    except Exception:
        return None



def run_closing_capture(game_date: str, dry_run: bool = False):
    """Main: find games in closing window, capture their current odds."""
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    print(f"[CLOSING] {now_utc.strftime('%H:%M UTC')} — Checking {game_date}")

    games = get_schedule(game_date)
    print(f"[CLOSING] {len(games)} total games on slate")

    # Filter to games in the T-5 to T-30 window
    closing_targets = []
    for game in games:
        game_utc = _parse_game_time_utc(game)
        if game_utc is None:
            continue
        if game_utc.tzinfo is None:
            game_utc = game_utc.replace(tzinfo=datetime.timezone.utc)

        status = game.get('status', {}).get('abstractGameState', '')
        if status in ('Live', 'Final'):
            continue

        minutes_away = (game_utc - now_utc).total_seconds() / 60
        if WINDOW_MIN <= minutes_away <= WINDOW_MAX:
            closing_targets.append((game, int(minutes_away)))

    if not closing_targets:
        print("[CLOSING] No games in closing window (T-5 to T-30). Nothing to capture.")
        return 0

    print(f"[CLOSING] {len(closing_targets)} game(s) in closing window")

    # One Odds API call covers all games
    api_key = _get_api_key()
    if not api_key:
        print("[ERROR] No ODDS_API_KEY found. Cannot capture closing odds.")
        return 0

    odds_data = fetch_current_odds(api_key)
    if not odds_data:
        print("[ERROR] Empty response from Odds API. Aborting.")
        return 0

    odds_lookup = _build_odds_lookup(odds_data)
    os.makedirs(CLOSING_DIR, exist_ok=True)

    captured = 0
    for game, minutes_away in closing_targets:
        game_pk = game.get('gamePk', 0)
        home_abb = game['teams']['home']['team'].get('abbreviation', '')
        away_abb = game['teams']['away']['team'].get('abbreviation', '')
        matchup = f"{away_abb} @ {home_abb}"

        # NOTE: We do NOT skip already-captured games.
        # Each cron fire OVERWRITES the previous snapshot so the final file
        # is always the one closest to first pitch — the truest closing line.
        # Bug fix 2026-05-26: old code used _already_captured() to skip,
        # meaning the FIRST snapshot won. Now the LAST wins.
        market_odds = odds_lookup.get((home_abb, away_abb))
        if not market_odds:
            print(f"[CLOSING] {matchup} — no match in Odds API response")
            continue

        # Load previous snapshot count for auditability
        out_path = os.path.join(CLOSING_DIR, f"closing_{game_date}_{game_pk}.json")
        prev_snapshots = 0
        if os.path.exists(out_path):
            try:
                with open(out_path) as existing:
                    prev = json.load(existing)
                prev_snapshots = prev.get('snapshot_count', 1)
            except Exception:
                pass

        closing_record = {
            'game_pk': game_pk,
            'matchup': matchup,
            'date': game_date,
            'captured_at': now_utc.isoformat(),
            'minutes_to_first_pitch': minutes_away,
            'snapshot_count': prev_snapshots + 1,  # how many times we updated this game
            'closing_home_ml': market_odds['home_ml'],
            'closing_away_ml': market_odds['away_ml'],
            'closing_home_fair_prob': market_odds['home_fair_prob'],
            'closing_away_fair_prob': market_odds['away_fair_prob'],
            'odds_source': market_odds['source'],
        }

        if dry_run:
            print(f"[DRY RUN] {matchup} — would save: {closing_record}")
        else:
            with open(out_path, 'w') as f:
                json.dump(closing_record, f, indent=2)
            snap_label = f"snap #{closing_record['snapshot_count']}"
            print(f"[CLOSING] {matchup} — {snap_label} @ T-{minutes_away}min "
                  f"(HML:{market_odds['home_ml']}/AML:{market_odds['away_ml']}) → saved")
        captured += 1

    print(f"[CLOSING] Done. Captured {captured} closing line(s).")
    return captured


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Capture closing moneylines for CLV tracking')
    parser.add_argument('--date', default=str(datetime.date.today()),
                        help='Game date YYYY-MM-DD (default: today)')
    parser.add_argument('--dry-run', action='store_true',
                        help='Print output without saving files')
    args = parser.parse_args()

    run_closing_capture(args.date, dry_run=args.dry_run)
