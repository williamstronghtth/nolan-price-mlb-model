#!/usr/bin/env python3
"""
track_results.py — Shadow Ledger: Score Every Game, Track Every Outcome
=========================================================================
Runs after games complete to record actual results against model predictions.

Usage:
  python3 track_results.py                   # check yesterday's results
  python3 track_results.py --date 2026-03-27 # check specific date
  python3 track_results.py --report          # full shadow ledger report
  python3 track_results.py --report --days 7 # last 7 days

Author: Nolan Price
Date: 2026-03-27
"""

import json
import os
import sys
import datetime
import argparse
import urllib.request
import subprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PICKS_DIR = os.path.join(BASE_DIR, 'daily_picks')
LEDGER_DIR = os.path.join(BASE_DIR, 'shadow_ledger')
CHRIS_TELEGRAM = os.environ.get("TELEGRAM_CHAT_ID")

os.makedirs(LEDGER_DIR, exist_ok=True)

# ── CLI ──────────────────────────────────────────────────────────────────────
parser = argparse.ArgumentParser(description='Shadow Ledger — Track All Outcomes')
parser.add_argument('--date', default=None, help='Date to check (default: yesterday)')
parser.add_argument('--report', action='store_true', help='Full shadow ledger report')
parser.add_argument('--days', type=int, default=30, help='Days to look back for report')
parser.add_argument('--notify', action='store_true', help='Send results to Chris via Telegram')
args = parser.parse_args()

if args.date:
    CHECK_DATE = args.date
else:
    CHECK_DATE = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()

def load_json(path):
    if not os.path.exists(path):
        return None
    with open(path) as f:
        return json.load(f)

def save_json(path, data):
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)

def _get_bot_token():
    config_path = os.path.expanduser('~/.openclaw/openclaw.json')
    try:
        with open(config_path) as f:
            cfg = json.load(f)
        return cfg['channels']['telegram']['accounts']['nolan-price']['botToken']
    except Exception:
        return None

def send_message(text):
    token = _get_bot_token()
    if not token:
        subprocess.run([
            "openclaw", "message", "send",
            "--channel", "telegram",
            "--target", CHRIS_TELEGRAM,
            "--message", text
        ], capture_output=True)
        return
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = json.dumps({
        "chat_id": CHRIS_TELEGRAM,
        "text": text,
    }).encode('utf-8')
    req = urllib.request.Request(url, data=payload,
                                headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            pass
    except Exception as e:
        print(f"[WARN] Telegram send failed: {e}")

# ── Fetch game results from MLB API ─────────────────────────────────────────
def fetch_mlb_scores(date_str):
    """Fetch final scores from MLB Stats API."""
    url = f"https://statsapi.mlb.com/api/v1/schedule?date={date_str}&sportId=1&hydrate=linescore,team"
    try:
        with urllib.request.urlopen(url, timeout=15) as r:
            data = json.loads(r.read())
        results = {}
        for date_entry in data.get('dates', []):
            for game in date_entry.get('games', []):
                status = game.get('status', {}).get('abstractGameState', '')
                if status != 'Final':
                    continue
                home = game.get('teams', {}).get('home', {})
                away = game.get('teams', {}).get('away', {})
                home_team = home.get('team', {}).get('abbreviation', '')
                away_team = away.get('team', {}).get('abbreviation', '')
                home_score = home.get('score', 0)
                away_score = away.get('score', 0)
                home_won = home_score > away_score
                margin = home_score - away_score  # positive = home won by X

                # Build key matching our picks format "AWAY @ HOME"
                game_key = f"{away_team} @ {home_team}"
                results[game_key] = {
                    'home_team': home_team,
                    'away_team': away_team,
                    'home_score': home_score,
                    'away_score': away_score,
                    'total_runs': home_score + away_score,
                    'home_won': home_won,
                    'margin': margin,  # positive = home won
                    'winner': home_team if home_won else away_team,
                }
        return results
    except Exception as e:
        print(f"[WARN] MLB API failed: {e}")
        return {}

# ── Team abbreviation normalization ──────────────────────────────────────────
TEAM_NORMALIZE = {
    'AZ': 'ARI', 'AZD': 'ARI', 'D-backs': 'ARI',
    'OAK': 'OAK', 'ATH': 'OAK',
    'KC': 'KC', 'KCR': 'KC',
    'SF': 'SF', 'SFG': 'SF',
    'SD': 'SD', 'SDP': 'SD',
    'TB': 'TB', 'TBR': 'TB',
    'CWS': 'CWS', 'CHW': 'CWS',
    'WSH': 'WSH', 'WAS': 'WSH',
    'LAD': 'LAD', 'LAN': 'LAD',
}

def normalize_team(t):
    return TEAM_NORMALIZE.get(t, t)

def match_game(picks_game_str, results):
    """Try to match a picks game string to a results entry."""
    # Direct match first
    if picks_game_str in results:
        return results[picks_game_str]
    # Try normalized
    parts = picks_game_str.split(' @ ')
    if len(parts) != 2:
        return None
    away, home = normalize_team(parts[0].strip()), normalize_team(parts[1].strip())
    for key, val in results.items():
        kparts = key.split(' @ ')
        if len(kparts) != 2:
            continue
        k_away = normalize_team(kparts[0].strip())
        k_home = normalize_team(kparts[1].strip())
        if (away == k_away and home == k_home) or (away[:2] == k_away[:2] and home[:2] == k_home[:2]):
            return val
    return None

# ── Process a single day ────────────────────────────────────────────────────
def process_day(date_str):
    """Match model scores to actual results for one day."""
    print(f"\n{'='*70}")
    print(f"SHADOW LEDGER — {date_str}")
    print(f"{'='*70}")

    # Load model outputs
    ml_data = load_json(os.path.join(PICKS_DIR, f'ml_v2_picks_{date_str}.json')) or {}
    rl_data = load_json(os.path.join(PICKS_DIR, f'rl_v2_picks_{date_str}.json')) or {}
    sd_data = load_json(os.path.join(PICKS_DIR, f'picks_{date_str}.json')) or {}

    ml_scores = ml_data.get('all_scores', [])
    rl_scores = rl_data.get('all_scores', [])
    sd_scores = sd_data.get('all_scores', [])

    if not ml_scores and not rl_scores and not sd_scores:
        print(f"No model data for {date_str}")
        return None

    # Fetch actual results
    results = fetch_mlb_scores(date_str)
    if not results:
        print(f"No game results available for {date_str}")
        return None

    print(f"\nGames completed: {len(results)}")
    print(f"ML v2 scored: {len(ml_scores)} | RL v2 scored: {len(rl_scores)} | Sharp Dog scored: {len(sd_scores)}")

    ledger_entries = []

    # ── ML v2 tracking ──────────────────────────────────────────────────
    print(f"\n--- MONEYLINE MODEL v2 ---")
    for gs in ml_scores:
        game_str = gs.get('game', '')
        result = match_game(game_str, results)
        if not result:
            continue

        dog = gs.get('dog', '')
        dog_ml = gs.get('dog_ml', '')
        score = gs.get('score', 0)
        signal = gs.get('signal', 'PASS')

        # Did the dog win?
        # Normalize dog team name
        winner = result['winner']
        dog_won = (normalize_team(dog)[:3] == normalize_team(winner)[:3] or
                   dog[:2] == winner[:2])

        icon = "✅" if dog_won else "❌"
        signal_icon = "🎯" if signal == "BET" else "  "
        print(f"  {signal_icon} {icon} {game_str:<16} Score={score:>4.1f} | Dog={dog:<5} {dog_ml:<6} | "
              f"Result: {result['away_team']} {result['away_score']}-{result['home_score']} {result['home_team']} | "
              f"{'DOG WON' if dog_won else 'FAV WON'}")

        ledger_entries.append({
            'date': date_str,
            'game': game_str,
            'model': 'ML_v2',
            'score': score,
            'signal': signal,
            'dog': dog,
            'dog_ml': dog_ml,
            'dog_won': dog_won,
            'home_score': result['home_score'],
            'away_score': result['away_score'],
            'margin': result['margin'],
        })

    # ── RL v2 tracking ──────────────────────────────────────────────────
    print(f"\n--- RUN LINE MODEL v2 ---")
    for gs in rl_scores:
        game_str = gs.get('game', '')
        result = match_game(game_str, results)
        if not result:
            continue

        edge = gs.get('edge', 0)
        exp_margin = gs.get('expected_margin', 0)
        signal = gs.get('signal', 'PASS')
        cal_prob = gs.get('calibrated_prob', 0.5)

        actual_margin = result['margin']  # positive = home won
        # Standard MLB run line: -1.5 for fav. Did the favorite cover?
        # If we predicted home (exp_margin > 0), did home win by 2+?
        home_covered = actual_margin >= 2  # covers -1.5
        away_covered = actual_margin <= -2  # away covers +1.5

        # Our model said home prob = cal_prob. Did home win?
        home_won = result['home_won']
        model_said_home = cal_prob > 0.5
        model_correct = model_said_home == home_won

        icon = "✅" if model_correct else "❌"
        print(f"  {icon} {game_str:<16} Edge={edge:>4.2f}R | ExpMargin={exp_margin:+.2f}R | "
              f"Actual={actual_margin:+d}R | {'Model correct' if model_correct else 'Model wrong'}")

        ledger_entries.append({
            'date': date_str,
            'game': game_str,
            'model': 'RL_v2',
            'edge': edge,
            'expected_margin': exp_margin,
            'calibrated_prob': cal_prob,
            'signal': signal,
            'actual_margin': actual_margin,
            'home_won': home_won,
            'model_correct': model_correct,
            'home_covered_rl': home_covered,
            'away_covered_rl': away_covered,
        })

    # Save day's ledger
    ledger_path = os.path.join(LEDGER_DIR, f'ledger_{date_str}.json')
    save_json(ledger_path, {
        'date': date_str,
        'games_tracked': len(ledger_entries),
        'entries': ledger_entries,
    })
    print(f"\nSaved: {ledger_path}")

    return ledger_entries

# ── Aggregate report ─────────────────────────────────────────────────────────
def run_report(days=30):
    """Aggregate shadow ledger across multiple days."""
    print(f"\n{'='*70}")
    print(f"SHADOW LEDGER — AGGREGATE REPORT (last {days} days)")
    print(f"{'='*70}")

    all_entries = []
    today = datetime.date.today()

    for i in range(days):
        d = (today - datetime.timedelta(days=i+1)).isoformat()
        ledger = load_json(os.path.join(LEDGER_DIR, f'ledger_{d}.json'))
        if ledger:
            all_entries.extend(ledger.get('entries', []))

    if not all_entries:
        print("No ledger data yet. Run `track_results.py --date YYYY-MM-DD` after games complete.")
        return

    # ML v2 analysis
    ml_entries = [e for e in all_entries if e['model'] == 'ML_v2']
    if ml_entries:
        print(f"\n📊 MONEYLINE MODEL v2 — {len(ml_entries)} games tracked")

        # By score bucket
        buckets = [(0, 3, "0-3 (weak)"), (3, 5, "3-5 (mild)"), (5, 7, "5-7 (near-miss)"),
                    (7, 8, "7-8 (close)"), (8, 15, "8+ (BET)")]
        print(f"\n  {'Score Range':<20} {'Games':>6} {'Dog WR':>8} {'If Bet ROI':>10}")
        print(f"  {'-'*48}")

        for low, high, label in buckets:
            bucket = [e for e in ml_entries if low <= e.get('score', 0) < high]
            if not bucket:
                continue
            n = len(bucket)
            wins = sum(1 for e in bucket if e.get('dog_won', False))
            wr = wins / n if n > 0 else 0

            # Estimate ROI (avg dog ML of +130ish)
            # Simplified: if dog wins at +130, profit = 130. If loses, profit = -100.
            roi_sum = 0
            for e in bucket:
                ml_str = str(e.get('dog_ml', '+130')).replace('+', '')
                try:
                    ml_val = int(ml_str)
                except:
                    ml_val = 130
                if e.get('dog_won', False):
                    roi_sum += ml_val if ml_val > 0 else (100 / abs(ml_val) * 100)
                else:
                    roi_sum -= 100

            roi = roi_sum / (n * 100) if n > 0 else 0

            print(f"  {label:<20} {n:>6} {wr:>7.1%} {roi:>+9.1%}")

        # Feature importance (which features correlate with dog wins?)
        print(f"\n  Feature correlation with dog wins:")
        # We'd need feature data per entry for this... note for future

    # RL v2 analysis
    rl_entries = [e for e in all_entries if e['model'] == 'RL_v2']
    if rl_entries:
        print(f"\n📏 RUN LINE MODEL v2 — {len(rl_entries)} games tracked")

        # By edge bucket
        buckets = [(0, 0.5, "0-0.5R"), (0.5, 1.0, "0.5-1.0R"), (1.0, 1.5, "1.0-1.5R"),
                    (1.5, 2.0, "1.5-2.0R (BET)"), (2.0, 10, "2.0R+ (HIGH)")]
        print(f"\n  {'Edge Range':<20} {'Games':>6} {'Model Correct':>14} {'Margin MAE':>11}")
        print(f"  {'-'*55}")

        for low, high, label in buckets:
            bucket = [e for e in rl_entries if low <= e.get('edge', 0) < high]
            if not bucket:
                continue
            n = len(bucket)
            correct = sum(1 for e in bucket if e.get('model_correct', False))
            cr = correct / n if n > 0 else 0
            # Mean absolute error: expected margin vs actual margin
            maes = [abs(e.get('expected_margin', 0) - e.get('actual_margin', 0)) for e in bucket]
            mae = sum(maes) / len(maes) if maes else 0

            print(f"  {label:<20} {n:>6} {cr:>13.1%} {mae:>10.2f}R")

    # Overall summary
    total_days = len(set(e['date'] for e in all_entries))
    print(f"\n{'='*70}")
    print(f"Total: {len(all_entries)} games across {total_days} days")
    print(f"{'='*70}")

# ── Main ─────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    if args.report:
        run_report(args.days)
    else:
        entries = process_day(CHECK_DATE)
        if entries and args.notify:
            ml_entries = [e for e in entries if e['model'] == 'ML_v2']
            if ml_entries:
                wins = sum(1 for e in ml_entries if e.get('dog_won', False))
                total = len(ml_entries)
                best = max(ml_entries, key=lambda e: e.get('score', 0))

                lines = [f"📒 SHADOW LEDGER — {CHECK_DATE}\n"]
                lines.append(f"ML v2: Dog won {wins}/{total} games ({wins/total:.0%})")
                lines.append(f"Best scored game: {best['game']} (score {best['score']:.1f}) → "
                           f"{'DOG WON ✅' if best['dog_won'] else 'FAV WON ❌'}")
                send_message('\n'.join(lines))
