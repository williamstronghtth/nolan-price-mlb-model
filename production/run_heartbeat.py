#!/usr/bin/env python3
"""
run_heartbeat.py — Nolan Price Daily Heartbeat Runner
=======================================================
Called by cron with one argument: morning | fullrun | linecheck

Fetches today's slate from FanDuel (via odds API), scores games with
the sharp dog model, and sends results to Chris via openclaw message.

Usage:
  python3 run_heartbeat.py morning     # 8AM ET pre-screen
  python3 run_heartbeat.py fullrun     # 11AM ET full model run
  python3 run_heartbeat.py linecheck   # 6PM ET line movement tracker
"""

import sys
import os
import json
import subprocess
import datetime
import urllib.request
import urllib.parse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WORKSPACE = os.path.dirname(os.path.dirname(BASE_DIR))
PICKS_DIR = os.path.join(BASE_DIR, 'daily_picks')
CHRIS_TELEGRAM = os.environ.get("TELEGRAM_CHAT_ID")

def _get_bot_token():
    """Read Nolan Price's Telegram bot token from openclaw config."""
    config_path = os.path.expanduser('~/.openclaw/openclaw.json')
    try:
        with open(config_path) as f:
            cfg = json.load(f)
        return cfg['channels']['telegram']['accounts']['nolan-price']['botToken']
    except Exception:
        return None

def send_message(text):
    """Send a Telegram message to Chris directly via Telegram Bot API."""
    token = _get_bot_token()
    if not token:
        print("[WARN] No bot token found, falling back to openclaw CLI")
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
        "parse_mode": "HTML",
    }).encode('utf-8')
    req = urllib.request.Request(url, data=payload,
                                headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = json.loads(resp.read())
            if not result.get('ok'):
                print(f"[WARN] Telegram API error: {result}")
    except Exception as e:
        print(f"[WARN] Telegram send failed: {e}")

def load_json(path):
    if not os.path.exists(path):
        return None
    with open(path) as f:
        return json.load(f)

def save_json(path, data):
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)

def ml_to_prob(o):
    if o is None: return None
    if o > 0: return 100 / (o + 100)
    else: return abs(o) / (abs(o) + 100)

def prob_to_ml(p):
    if p >= 0.5:
        return round(-p / (1 - p) * 100)
    else:
        return round((1 - p) / p * 100)

def fetch_todays_odds():
    """Fetch today's MLB odds from the-odds-api if key available, else use cached data."""
    api_key = os.environ.get('ODDS_API_KEY')
    today = datetime.date.today().isoformat()

    if api_key:
        url = (f"https://api.the-odds-api.com/v4/sports/baseball_mlb/odds/"
               f"?apiKey={api_key}&regions=us&markets=h2h&bookmakers=fanduel&oddsFormat=american")
        try:
            with urllib.request.urlopen(url, timeout=10) as r:
                data = json.loads(r.read())
            return data
        except Exception as e:
            print(f"[WARN] Odds API failed: {e}")

    # Fall back to cached picks file
    picks_file = os.path.join(PICKS_DIR, f'picks_{today}.json')
    if os.path.exists(picks_file):
        return load_json(picks_file)
    return None

def load_todays_picks():
    today = datetime.date.today().isoformat()
    picks_file = os.path.join(PICKS_DIR, f'picks_{today}.json')
    if os.path.exists(picks_file):
        return load_json(picks_file)
    return None

def load_opening_odds():
    today = datetime.date.today().isoformat()
    snap_file = os.path.join(PICKS_DIR, f'opening_odds_{today}.json')
    if os.path.exists(snap_file):
        return load_json(snap_file)
    # Try the generic snapshot
    snap_file = os.path.join(PICKS_DIR, 'odds_snapshot.json')
    if os.path.exists(snap_file):
        return load_json(snap_file)
    return None

def run_morning():
    """Deprecated — redirects to fullrun."""
    print("[HEARTBEAT] Morning pre-screen deprecated. Running full model instead.")
    run_fullrun()

def run_scraper(script_name, args_list, label):
    """Run a scraper subprocess with error handling. Returns (success, result)."""
    cmd = ['python3', os.path.join(BASE_DIR, script_name)] + args_list
    print(f"[HEARTBEAT] Running {label}...")
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=BASE_DIR)
    if result.returncode != 0:
        err_msg = f"[ERROR] {label} failed (exit {result.returncode}): {result.stderr[:300]}"
        print(err_msg)
        return False, result
    print(f"[HEARTBEAT] {label} OK")
    return True, result


def kelly_size(model_prob, american_odds, bankroll=1553.00, fraction=0.25):
    """Fractional Kelly Criterion bet sizing.

    f = (p*b - q) / b  where p=win prob, q=1-p, b=net decimal odds
    Returns (stake, kelly_pct) or (0, 0) if no edge.
    """
    if model_prob is None or american_odds is None:
        return 0, 0.0
    # Convert American odds to decimal net payout (b)
    if american_odds > 0:
        b = american_odds / 100.0
    else:
        b = 100.0 / abs(american_odds)
    p = model_prob
    q = 1.0 - p
    full_kelly = (p * b - q) / b if b > 0 else 0
    if full_kelly <= 0:
        return 0, 0.0
    frac_kelly = full_kelly * fraction
    # Cap at 5% of bankroll for safety
    frac_kelly = min(frac_kelly, 0.05)
    stake = round(bankroll * frac_kelly, 2)
    # Minimum $5 bet
    if stake < 5:
        return 0, 0.0
    return stake, round(frac_kelly * 100, 1)


BANKROLL = 1553.00  # Current bankroll — synced from BANKROLL.md (2026-05-23)


def validate_data_freshness(today):
    """Check that critical data files are fresh (updated today). Returns list of stale files."""
    stale = []
    # Check live pitcher stats
    lps_path = os.path.join(BASE_DIR, 'live_pitcher_stats.json')
    if os.path.exists(lps_path):
        with open(lps_path) as f:
            lps = json.load(f)
        last_updated = lps.get('last_updated', '')
        if today not in last_updated[:10]:
            stale.append(f"live_pitcher_stats.json (last: {last_updated[:10]})")
    else:
        stale.append("live_pitcher_stats.json (MISSING)")

    # Check odds file
    odds_path = os.path.join(PICKS_DIR, f'odds_api_{today}.json')
    if not os.path.exists(odds_path):
        stale.append(f"odds_api_{today}.json (MISSING)")

    # Check starters file
    starters_path = os.path.join(PICKS_DIR, f'starters_{today}.json')
    if not os.path.exists(starters_path):
        stale.append(f"starters_{today}.json (MISSING)")

    return stale


def run_fullrun():
    """11AM ET — Full model run across all three models."""
    print("[HEARTBEAT] Full Model Run")
    today = datetime.date.today().isoformat()
    errors = []
    critical_failure = False

    # Step 1: Scrape odds from The-Odds-API
    odds_ok, odds_result = run_scraper('scrape_odds_api.py', ['--date', today], 'Odds API')
    if not odds_ok:
        errors.append("Odds API scrape failed")
        critical_failure = True
        # Odds are critical — alert and bail
        send_message(
            f"⚠️ PIPELINE ERROR — {today}\n\n"
            f"Odds API scrape FAILED. Cannot generate picks without odds.\n"
            f"Error: {odds_result.stderr[:200] if odds_result else 'unknown'}\n\n"
            f"Fix: check ODDS_API_KEY in .env"
        )
        sys.exit(1)

    # Step 2: Scrape probable pitchers
    sp_ok, _ = run_scraper('scrape_starters.py', ['--date', today], 'Starters scrape')
    if not sp_ok:
        errors.append("Starters scrape failed")
        critical_failure = True

    # Step 3: Scrape live pitcher stats
    lp_ok, _ = run_scraper('scrape_live_pitchers.py', [], 'Live pitcher stats')
    if not lp_ok:
        errors.append("Live pitcher stats scrape failed")
        critical_failure = True

    # Step 4: Scrape umpire assignments
    ump_ok, _ = run_scraper('scrape_umpires.py', ['--date', today], 'Umpire scrape')
    if not ump_ok:
        errors.append("Umpire scrape failed")

    # Bail on critical scraper failures (starters or pitcher stats)
    if critical_failure:
        send_message(
            f"🚨 PIPELINE CRITICAL FAILURE — {today}\n\n"
            f"Critical scrapers failed: {', '.join(errors)}\n"
            f"Models will NOT run with stale/missing data.\n"
            f"Fix errors and re-run: python3 run_heartbeat.py fullrun"
        )
        sys.exit(1)

    # Validate data freshness before running models
    stale_files = validate_data_freshness(today)
    if stale_files:
        stale_msg = '\n'.join(f"  • {f}" for f in stale_files)
        errors.append(f"Stale data: {', '.join(stale_files)}")
        send_message(
            f"⚠️ DATA STALENESS WARNING — {today}\n\n"
            f"Stale files detected:\n{stale_msg}\n\n"
            f"Models running with potentially outdated data."
        )

    # Step 5: Run RL v2 (ML v2 removed 2026-06-27 — not used in production)
    rl_ok, rl_result = run_scraper('run_runline_v2.py', ['--date', today], 'RL v2 model')
    rl_picks_file = os.path.join(PICKS_DIR, f'rl_v2_picks_{today}.json')
    rl_data = load_json(rl_picks_file) or {}
    rl_picks = rl_data.get('picks', [])
    rl_scores = rl_data.get('all_scores', [])
    if not rl_ok:
        errors.append(f"RL v2 failed: {rl_result.stderr[:100] if rl_result else '?'}")

    # Sharp dog (existing picks file)
    sd_picks_file = os.path.join(PICKS_DIR, f'picks_{today}.json')
    sd_data = load_json(sd_picks_file) or {}
    sd_picks = sd_data.get('picks', [])
    sd_scores = sd_data.get('all_scores', [])

    total_picks = len(rl_picks) + len(sd_picks)

    # Load odds API data for game times
    odds_api_file = os.path.join(PICKS_DIR, f'odds_api_{today}.json')
    odds_api = load_json(odds_api_file) if os.path.exists(odds_api_file) else {}
    game_times = {}
    if odds_api:
        for og in odds_api.get('games', []):
            ct = og.get('commence_time', '')
            if ct:
                # Convert UTC to ET (UTC-4 during EDT)
                try:
                    from datetime import datetime as dt2, timedelta
                    utc = dt2.fromisoformat(ct.replace('Z', '+00:00'))
                    et = utc - timedelta(hours=4)
                    time_str = et.strftime('%-I:%M %p ET')
                except:
                    time_str = ''
                game_times[og.get('game_str', '')] = time_str

    # Helper to find game time by partial match
    def get_game_time(game_str):
        for k, v in game_times.items():
            away = game_str.split(' @ ')[0].strip() if ' @ ' in game_str else ''
            home = game_str.split(' @ ')[1].strip() if ' @ ' in game_str else ''
            if away[:3].lower() in k.lower() and home[:3].lower() in k.lower():
                return v
        return ''

    if total_picks > 0:
        # Format date nicely
        from datetime import datetime as dt2
        date_obj = dt2.strptime(today, '%Y-%m-%d')
        date_str = date_obj.strftime('%a %-m/%d')

        lines = [f"🚨 {date_str}\n"]
        pick_num = 1

        for p in rl_picks:
            game = p.get('game', '')
            time_str = get_game_time(game)
            bet_team = p.get('bet_team', '?')
            bet_rl = p.get('bet_rl', 0)
            edge = p.get('edge', 0)
            model_prob_rl = p.get('model_prob', 0.55)
            rl_odds = p.get('bet_odds', -110)
            rl_str = f"{bet_rl:+.1f}" if bet_rl else ""
            away = game.split(' @ ')[0].strip() if ' @ ' in game else ''
            side = "Away" if bet_team == away else "Home"

            # Kelly sizing for run line
            stake, kelly_pct = kelly_size(model_prob_rl, rl_odds, BANKROLL)

            lines.append(f"{pick_num}️⃣ {game} ({time_str})")
            lines.append(f"📌 {side} {rl_str} (Run Line)")
            lines.append(f"📊 Edge: {edge:.1%}")
            if stake > 0:
                lines.append(f"💵 Kelly: ${stake:.0f} ({kelly_pct}% bankroll)")
            else:
                lines.append(f"💵 Kelly: ${round(BANKROLL * 0.01):.0f} min (1%)")
            lines.append("")
            pick_num += 1

        lines.append(f"💰 Bankroll: ${BANKROLL:,.0f}")
        if errors:
            lines.append(f"\n⚠️ Warnings: {', '.join(errors)}")
        lines.append("\nReply with what you took or 'pass' ✋")
        send_message('\n'.join(lines))
    else:
        best_rl = max((g.get('edge', 0) for g in rl_scores), default=0)

        from datetime import datetime as dt2
        date_obj = dt2.strptime(today, '%Y-%m-%d')
        date_str = date_obj.strftime('%a %-m/%d')

        msg = (
            f"⚾ {date_str} — No picks today\n\n"
            f"Closest:\n"
            f"  📏 RL v2 best: {best_rl:.1%} edge (need 5.0%)\n\n"
            f"Passing. ✋"
        )
        if errors:
            msg += f"\n\n⚠️ Pipeline warnings: {', '.join(errors)}"
        send_message(msg)

    # Exit non-zero if any errors occurred so cron/monitoring can detect
    if errors:
        print(f"[HEARTBEAT] Completed with {len(errors)} error(s): {', '.join(errors)}")
        sys.exit(1)

def run_linecheck():
    """6PM ET — Line movement tracker: flag >= 3% moves toward dog."""
    print("[HEARTBEAT] Line Movement Check")

    today = datetime.date.today().isoformat()
    opening = load_opening_odds()
    current = fetch_todays_odds()

    if not opening or not current:
        send_message(
            "⚾ LINE MOVEMENT TRACKER (6PM ET)\n"
            "⚠️ Could not compare lines — missing opening or current odds data."
        )
        return

    # If current is a picks file (fallback), just report no movement data
    if isinstance(current, dict) and 'all_scores' in current:
        send_message(
            "⚾ LINE MOVEMENT TRACKER (6PM ET)\n"
            "No live odds feed available. Skipping movement check."
        )
        return

    # current is a list of game objects from odds API
    flags = []
    for game in current:
        home = game.get('home_team', '')
        away = game.get('away_team', '')
        bookmakers = game.get('bookmakers', [])

        fd = next((b for b in bookmakers if b['key'] == 'fanduel'), None)
        if not fd:
            continue

        h2h = next((m for m in fd.get('markets', []) if m['key'] == 'h2h'), None)
        if not h2h:
            continue

        curr_odds = {o['name']: o['price'] for o in h2h.get('outcomes', [])}

        # Find opening odds from snapshot
        snap_key = f"{home}|{away}"
        open_home = opening.get(snap_key, {}).get('home_ml')
        open_away = opening.get(snap_key, {}).get('away_ml')

        if not open_home or not open_away:
            continue

        open_home_prob = ml_to_prob(open_home)
        open_away_prob = ml_to_prob(open_away)
        curr_home_prob = ml_to_prob(curr_odds.get(home))
        curr_away_prob = ml_to_prob(curr_odds.get(away))

        if not all([open_home_prob, open_away_prob, curr_home_prob, curr_away_prob]):
            continue

        # Normalize
        open_sum = open_home_prob + open_away_prob
        curr_sum = curr_home_prob + curr_away_prob
        open_home_n = open_home_prob / open_sum
        curr_home_n = curr_home_prob / curr_sum

        move = curr_home_n - open_home_n

        # Who is the dog?
        if open_home_n < 0.5:  # home is dog
            dog_move = move  # positive = moving toward home dog
            dog_team = home
        else:  # away is dog
            dog_move = -move  # positive = moving toward away dog
            dog_team = away

        if abs(dog_move) >= 0.03:
            flags.append({
                'game': f"{away} @ {home}",
                'dog': dog_team,
                'move_pct': round(dog_move * 100, 1),
                'open_home_ml': open_home,
                'curr_home_ml': curr_odds.get(home),
            })

    if flags:
        lines = [f"⚾ LINE MOVEMENT TRACKER (6PM ET)\n🚨 {len(flags)} SHARP MOVEMENT FLAG(S):\n"]
        for f in sorted(flags, key=lambda x: -abs(x['move_pct'])):
            direction = "toward dog ✅" if f['move_pct'] > 0 else "away from dog ❌"
            lines.append(f"📌 {f['game']}")
            lines.append(f"   Dog: {f['dog']} | Move: {f['move_pct']:+.1f}% ({direction})")
            lines.append("")
        lines.append("Sharp money signal — review before games start.")
        send_message('\n'.join(lines))
    else:
        send_message(
            "⚾ LINE MOVEMENT TRACKER (6PM ET)\n"
            "No significant line movement today (< 3% toward any dog).\n"
            "No action needed."
        )

def run_autoscore():
    """9:13 AM ET — Auto-score yesterday's results. No human needed."""
    import subprocess
    script = os.path.join(BASE_DIR, 'auto_score_results.py')
    result = subprocess.run(
        [sys.executable, script, '--notify'],
        capture_output=True, text=True, cwd=WORKSPACE
    )
    print(result.stdout)
    if result.returncode != 0:
        print(f"[ERROR] auto_score_results failed:\n{result.stderr}", file=sys.stderr)
        send_message(
            "⚠️ AUTO-SCORE FAILED\n"
            f"Error running auto_score_results.py:\n{result.stderr[:300]}"
        )


def run_closingodds():
    """Every 30 min — Capture closing moneylines for games starting in 5–30 min.
    CLV tracking: compare model probabilities vs closing market (vig-removed).
    Same cron cadence as run_mc_pregame.py but fires closer to first pitch.
    """
    today = datetime.date.today().isoformat()
    script = os.path.join(BASE_DIR, 'scrape_closing_odds.py')
    result = subprocess.run(
        [sys.executable, script, '--date', today],
        capture_output=True, text=True, cwd=BASE_DIR
    )
    print(result.stdout)
    if result.returncode != 0:
        print(f"[ERROR] scrape_closing_odds failed:\n{result.stderr}", file=sys.stderr)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'fullrun'
    if mode == 'morning':
        run_morning()
    elif mode == 'fullrun':
        run_fullrun()
    elif mode == 'linecheck':
        run_linecheck()
    elif mode == 'autoscore':
        run_autoscore()
    elif mode == 'closingodds':
        run_closingodds()
    else:
        print(f"Unknown mode: {mode}. Use morning | fullrun | linecheck | autoscore | closingodds")
        sys.exit(1)
