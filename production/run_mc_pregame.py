#!/usr/bin/env python3
"""
run_mc_pregame.py — Pre-Game Monte Carlo Runner
=================================================
Fires ~1 hour before first pitch once MLB lineups are confirmed.

MLB teams submit official lineups ~90 min before first pitch. This script
waits for confirmed lineup data from the MLB Stats API before firing the
Monte Carlo simulation — ensuring the sim uses the actual batting order,
not just probable pitcher data.

Flow:
  - Cron fires every 30 min (see crontab)
  - Window: T-50 to T-90 min from first pitch (~1 hour before game)
  - Gate: game must have confirmed lineups in MLB API (homePlayers + awayPlayers)
  - Sentinel file prevents double-firing once lineups are confirmed

Usage:
    python3 run_mc_pregame.py [--date YYYY-MM-DD] [--dry-run]
"""

import sys
import os
import json
import urllib.request
import datetime
import argparse

# Workspace path for module imports
WORKSPACE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, WORKSPACE)

from model.monte_carlo.data_pipeline import get_schedule, build_game_from_api
from model.monte_carlo.monte_carlo import format_prediction, over_under_prob

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SENTINEL_DIR = os.path.join(BASE_DIR, 'daily_picks', 'mc_fired')
CHRIS_TELEGRAM = os.environ.get("TELEGRAM_CHAT_ID")

# Window: fire when first pitch is 50–90 minutes away.
# Lineups drop at ~T-90, so by T-80 we almost always have them confirmed.
# Lower bound T-50 ensures we don't fire too close to first pitch.
# Sentinel prevents double-firing once the sim runs.
WINDOW_MIN = 50
WINDOW_MAX = 90


def _get_bot_token():
    config_path = os.path.expanduser('~/.openclaw/openclaw.json')
    try:
        with open(config_path) as f:
            cfg = json.load(f)
        return cfg['channels']['telegram']['accounts']['nolan-price']['botToken']
    except Exception:
        return None


def send_telegram(text: str, dry_run: bool = False):
    """Send plain-text message to Chris via Telegram Bot API."""
    if dry_run:
        print(f"[DRY RUN] Would send:\n{text}\n")
        return

    token = _get_bot_token()
    if not token:
        print("[WARN] No bot token found")
        return

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    # Plain text — no parse_mode needed for emoji + text format
    payload = json.dumps({
        "chat_id": CHRIS_TELEGRAM,
        "text": text,
    }).encode('utf-8')
    req = urllib.request.Request(
        url, data=payload, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            result = json.loads(resp.read())
            if not result.get('ok'):
                print(f"[WARN] Telegram error: {result}")
            else:
                print(f"[OK] Telegram sent for game")
    except Exception as e:
        print(f"[WARN] Telegram send failed: {e}")


def sentinel_path(game_pk: int, today: str) -> str:
    os.makedirs(SENTINEL_DIR, exist_ok=True)
    return os.path.join(SENTINEL_DIR, f"mc_{today}_{game_pk}.fired")


def already_fired(game_pk: int, today: str) -> bool:
    return os.path.exists(sentinel_path(game_pk, today))


def mark_fired(game_pk: int, today: str):
    with open(sentinel_path(game_pk, today), 'w') as f:
        f.write(datetime.datetime.now().isoformat())


def is_lineup_confirmed(game: dict) -> bool:
    """Check if official lineups have been published for this game.

    The MLB Stats API returns confirmed lineups under game['lineups'] when
    teams have officially submitted their batting orders (~90 min before
    first pitch). Both home and away lineups must be present.

    Returns True only when BOTH sides have a full 9-man batting order
    confirmed. Partial lineups (< 9 players) are not sufficient — we wait
    until the complete order is published before running the simulation.
    """
    lineups = game.get('lineups', {})
    home_players = lineups.get('homePlayers', [])
    away_players = lineups.get('awayPlayers', [])
    return len(home_players) >= 9 and len(away_players) >= 9


def parse_game_time_utc(game: dict) -> datetime.datetime:
    """Parse game start time from MLB API into UTC-aware datetime."""
    dt_str = game.get('gameDate', '')
    if not dt_str:
        return None
    try:
        # MLB API returns ISO 8601 UTC: "2026-04-30T17:10:00Z"
        dt_str = dt_str.replace('Z', '+00:00')
        return datetime.datetime.fromisoformat(dt_str)
    except Exception:
        return None



def _sp_stats_line(sp_profile) -> str:
    """Format xFIP/SIERA line for a starter. Returns empty string if no data."""
    if sp_profile is None:
        return ""
    parts = []
    if sp_profile.xfip is not None:
        parts.append(f"xFIP {sp_profile.xfip:.2f}")
    if sp_profile.siera is not None:
        parts.append(f"SIERA {sp_profile.siera:.2f}")
    return f"  [{', '.join(parts)}]" if parts else ""


# ── V3 Confidence Tier ────────────────────────────────────────────────────────
# Venue risk parks with <40% ML accuracy in the 312-game backtest (June 1-26).
_VENUE_RISK_PARKS = {
    'PIT': {'acc': 0.200, 'park': 'PNC Park'},
    'CLE': {'acc': 0.286, 'park': 'Progressive Field'},
    'NYY': {'acc': 0.300, 'park': 'Yankee Stadium'},
    'HOU': {'acc': 0.364, 'park': 'Daikin Park'},
    'KC':  {'acc': 0.375, 'park': 'Kauffman Stadium'},
}


def _classify_confidence_v3(win_pct, home_team):
    """Classify win probability into V3 actionability tier.

    Buckets (651-game calibration, May 1 – Jun 26 2026):
      <53%:     NO ACTION (below coin flip)
      53-55%:   SECONDARY — 59.1% acc (63.2% June)
      55-60%:   TRAP ZONE — 49.8% acc — never bet
      60-65%:   PRIMARY — 67.6% accuracy
      65%+:     PRIMARY — 63.3% accuracy
    Venue risk parks apply a 4pp confidence discount.

    Returns (action_label, tier, venue_risk, adjusted_win_pct).
    """
    venue_risk = home_team in _VENUE_RISK_PARKS
    discount   = 0.04 if venue_risk else 0.0
    adjusted   = win_pct - discount

    if win_pct < 0.53:
        return 'NO ACTION', None, venue_risk, win_pct
    elif 0.53 <= win_pct < 0.55:
        if adjusted >= 0.53:
            return 'SECONDARY', 'secondary', venue_risk, adjusted
        else:
            return 'NO ACTION (venue discount)', None, venue_risk, adjusted
    elif 0.55 <= win_pct < 0.60:
        return 'TRAP ZONE — SKIP', None, venue_risk, adjusted
    elif 0.60 <= win_pct < 0.65:
        if adjusted >= 0.60:
            return 'PRIMARY', 'primary', venue_risk, adjusted
        else:
            return 'SECONDARY (venue discount)', 'secondary', venue_risk, adjusted
    else:  # 65%+
        if adjusted >= 0.60:
            return 'PRIMARY', 'primary', venue_risk, adjusted
        else:
            return 'SECONDARY (venue discount)', 'secondary', venue_risk, adjusted


def format_mc_message(pred, game: dict, minutes_to_first_pitch: int) -> str:
    """Format MC results into a clean Telegram message.

    Format matches the standard Nolan Price output spec:
      header → matchup → venue → pitching → win prob → run projections →
      V3 bet signal → footer
    """
    mc = pred.mc
    away = pred.away_team
    home = pred.home_team
    venue = pred.venue

    # Game time in ET (MLB API returns UTC)
    utc_time = parse_game_time_utc(game)
    if utc_time:
        et_time = utc_time - datetime.timedelta(hours=4)
        time_str = et_time.strftime('%-I:%M %p ET')
    else:
        time_str = "?"

    # Starter names from MLB API probable pitcher data
    away_sp_data = game['teams']['away'].get('probablePitcher', {})
    home_sp_data = game['teams']['home'].get('probablePitcher', {})
    away_sp_name = away_sp_data.get('fullName', 'TBD')
    home_sp_name = home_sp_data.get('fullName', 'TBD')

    # xFIP / SIERA lines (empty string if not available)
    away_metrics = _sp_stats_line(getattr(pred, 'away_starter', None))
    home_metrics = _sp_stats_line(getattr(pred, 'home_starter', None))

    # Win probability
    home_pct = mc.home_win_pct * 100
    away_pct = mc.away_win_pct * 100
    fav      = home if home_pct >= away_pct else away
    fav_pct  = max(home_pct, away_pct)
    fav_wp   = fav_pct / 100.0  # fractional for V3 classifier

    # V3 confidence tier classification
    action_str_raw, tier, venue_risk, adj_wp = _classify_confidence_v3(fav_wp, home)
    adj_pct = adj_wp * 100

    # Human-readable action label
    if tier == 'primary':
        action_label = "✅ BET (primary)"
    elif tier == 'secondary':
        action_label = "👀 WATCH (secondary size)"
    elif 'TRAP' in action_str_raw:
        action_label = "⛔ TRAP — SKIP"
    else:
        action_label = "— No action"

    # Discount note appended inline when venue risk applies
    discount_note = f" ⚠️ venue adj: {adj_pct:.1f}%" if venue_risk else ""

    # Build pitcher blocks — include stats line only when data is available
    away_pitcher_block = f"  {away}: {away_sp_name}"
    if away_metrics:
        away_pitcher_block += f"\n{away_metrics}"

    home_pitcher_block = f"  {home}: {home_sp_name}"
    if home_metrics:
        home_pitcher_block += f"\n{home_metrics}"

    lines = [
        f"🎲 MC v3 — T-{minutes_to_first_pitch}min",
        f"{away} @ {home} | {time_str}",
        f"📍 {venue}",
        f"",
        f"⚾ Pitching Matchup",
        away_pitcher_block,
        home_pitcher_block,
        f"",
        f"📊 Win Probability",
        f"  {away}: {away_pct:.1f}%",
        f"  {home}: {home_pct:.1f}%",
        f"  → Favored: {fav} {fav_pct:.1f}%",
        f"",
        f"🏃 Run Projections",
        f"  {away}: {mc.away_runs_mean:.2f} R (projected)",
        f"  {home}: {mc.home_runs_mean:.2f} R (projected)",
        f"",
        f"🎯 Bet Signal",
        f"  {action_label} | {fav} {fav_pct:.1f}%{discount_note}",
    ]

    # Venue risk warning line (only when applicable)
    if venue_risk:
        vi = _VENUE_RISK_PARKS[home]
        lines.append(f"  ⚠️ VENUE RISK: {vi['park']} (ML acc: {vi['acc']:.0%})")

    lines.append(f"")
    lines.append(f"10,000 sims | V3 | T-{minutes_to_first_pitch}min")

    return '\n'.join(lines)


def _save_results(game_pk: int, game_date: str, away: str, home: str,
                   pred, now_utc: datetime.datetime, minutes_int: int):
    """Persist MC results to JSON for auto-scoring later."""
    results_dir = os.path.join(BASE_DIR, 'daily_picks')
    results_file = os.path.join(results_dir, f'mc_pregame_{game_date}_{game_pk}.json')
    mc = pred.mc
    results = {
        'game_pk': game_pk,
        'matchup': f'{away} @ {home}',
        'venue': pred.venue,
        'fired_at': now_utc.isoformat(),
        'minutes_to_first_pitch': minutes_int,
        'home_win_pct': mc.home_win_pct,
        'away_win_pct': mc.away_win_pct,
        'home_runs_mean': mc.home_runs_mean,
        'away_runs_mean': mc.away_runs_mean,
        'total_runs_mean': mc.total_runs_mean,
        'home_cover_1_5': mc.home_cover_1_5,
        'away_cover_1_5': mc.away_cover_1_5,
        'away_cover_minus1_5': mc.away_cover_minus1_5,
        'home_cover_plus1_5': mc.home_cover_plus1_5,
        'f5_home_win_pct': mc.f5_home_win_pct,
        'f5_away_win_pct': mc.f5_away_win_pct,
        'f5_total_mean': mc.f5_total_mean,
    }
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"[MC-PREGAME] Saved results → {results_file}")


def run_pregame_check(game_date: str, dry_run: bool = False):
    """Main loop: check today's games, fire MC ~1 hour before each game."""
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    print(f"[MC-PREGAME] {now_utc.strftime('%H:%M UTC')} — Checking {game_date}")

    games = get_schedule(game_date)
    print(f"[MC-PREGAME] {len(games)} games on slate")

    fired_count = 0

    for game in games:
        game_pk = game.get('gamePk', 0)
        if not game_pk:
            continue

        away = game['teams']['away']['team'].get('abbreviation', '?')
        home = game['teams']['home']['team'].get('abbreviation', '?')

        # Skip if already fired for this game
        if already_fired(game_pk, game_date):
            print(f"[MC-PREGAME] {away}@{home} — already fired, skipping")
            continue

        # Skip games already in progress or finished
        status = game.get('status', {}).get('abstractGameState', '')
        if status in ('Live', 'Final'):
            continue

        # Parse game start time
        game_utc = parse_game_time_utc(game)
        if game_utc is None:
            continue
        if game_utc.tzinfo is None:
            game_utc = game_utc.replace(tzinfo=datetime.timezone.utc)

        minutes_away = (game_utc - now_utc).total_seconds() / 60
        print(f"[MC-PREGAME] {away}@{home} — {minutes_away:.0f} min to first pitch")

        # Only fire inside the ~1-hour window
        if not (WINDOW_MIN <= minutes_away <= WINDOW_MAX):
            continue

        # Gate: require confirmed 9-man lineups from MLB API before running.
        # Lineups typically drop at T-90. If not confirmed, retry next cron tick.
        if not is_lineup_confirmed(game):
            lineups = game.get('lineups', {})
            home_ct = len(lineups.get('homePlayers', []))
            away_ct = len(lineups.get('awayPlayers', []))
            print(f"[MC-PREGAME] {away}@{home} — lineups not confirmed "
                  f"(home={home_ct}/9, away={away_ct}/9), will retry")
            continue

        print(f"[MC-PREGAME] {away}@{home} — lineups confirmed ✓, running MC...")

        try:
            pred = build_game_from_api(game, season=2026, n_sims=10000)
            if pred is None:
                print(f"[MC-PREGAME] {away}@{home} — build_game_from_api returned None")
                continue

            minutes_int = int(minutes_away)
            msg = format_mc_message(pred, game, minutes_int)

            send_telegram(msg, dry_run=dry_run)
            mark_fired(game_pk, game_date)
            fired_count += 1

            _save_results(game_pk, game_date, away, home, pred, now_utc, minutes_int)

        except Exception as e:
            print(f"[MC-PREGAME] ERROR for {away}@{home}: {e}")
            import traceback
            traceback.print_exc()

    print(f"[MC-PREGAME] Done. Fired for {fired_count} game(s).")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Pre-game MC runner')
    parser.add_argument('--date', default=str(datetime.date.today()),
                        help='Game date YYYY-MM-DD (default: today)')
    parser.add_argument('--dry-run', action='store_true',
                        help='Print messages instead of sending to Telegram')
    args = parser.parse_args()

    run_pregame_check(args.date, dry_run=args.dry_run)
