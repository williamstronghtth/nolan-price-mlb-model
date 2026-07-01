#!/usr/bin/env python3
"""
auto_score_results.py — Automated Result Scorer (No Human in the Loop)
========================================================================
Runs every morning at 9 AM ET. Fetches yesterday's final scores from
MLB Stats API, evaluates all MC pregame predictions, updates shadow
ledger, and notifies Chris via Telegram.

Usage:
  python3 auto_score_results.py                    # score yesterday
  python3 auto_score_results.py --date 2026-05-25  # score specific date
  python3 auto_score_results.py --report            # last 30 days report
  python3 auto_score_results.py --days 7 --report   # last 7 days
  python3 auto_score_results.py --notify            # telegram Chris results

Author: Nolan Price
Date: 2026-05-26
"""

import os
import sys
import json
import glob
import argparse
import datetime
import urllib.request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PICKS_DIR = os.path.join(BASE_DIR, 'daily_picks')
LEDGER_DIR = os.path.join(BASE_DIR, 'shadow_ledger')
MC_RESULTS_DIR = os.path.join(LEDGER_DIR, 'mc_results')
CLOSING_DIR = os.path.join(PICKS_DIR, 'closing_odds')
CHRIS_TELEGRAM = os.environ.get("TELEGRAM_CHAT_ID")

os.makedirs(MC_RESULTS_DIR, exist_ok=True)

# ── CLI ──────────────────────────────────────────────────────────────────────
parser = argparse.ArgumentParser(description='Auto Score Results — No Human Needed')
parser.add_argument('--date', default=None, help='Date to score (default: yesterday)')
parser.add_argument('--report', action='store_true', help='Aggregate performance report')
parser.add_argument('--days', type=int, default=30, help='Days for report lookback')
parser.add_argument('--notify', action='store_true', help='Telegram summary to Chris')
args = parser.parse_args()

TARGET_DATE = args.date or (datetime.date.today() - datetime.timedelta(days=1)).isoformat()


# ── Telegram ──────────────────────────────────────────────────────────────────
def _get_bot_token():
    config_path = os.path.expanduser('~/.openclaw/openclaw.json')
    try:
        with open(config_path) as f:
            cfg = json.load(f)
        return cfg['channels']['telegram']['accounts']['nolan-price']['botToken']
    except Exception:
        return None


def send_telegram(text: str):
    token = _get_bot_token()
    if not token:
        print(f"[WARN] No bot token — would have sent:\n{text}")
        return
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = json.dumps({
        "chat_id": CHRIS_TELEGRAM,
        "text": text,
    }).encode('utf-8')
    req = urllib.request.Request(url, data=payload,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            result = json.loads(resp.read())
            if result.get('ok'):
                print("[OK] Telegram sent")
            else:
                print(f"[WARN] Telegram error: {result}")
    except Exception as e:
        print(f"[WARN] Telegram send failed: {e}")


# ── MLB Stats API ─────────────────────────────────────────────────────────────
TEAM_NORMALIZE = {
    'AZ': 'ARI', 'AZD': 'ARI',
    'ATH': 'OAK', 'OAK': 'ATH',  # Athletics moved — accept both
    'KCR': 'KC',
    'SFG': 'SF',
    'SDP': 'SD',
    'TBR': 'TB',
    'CHW': 'CWS',
    'WAS': 'WSH',
    'LAN': 'LAD',
}


def normalize(abbr: str) -> str:
    return TEAM_NORMALIZE.get(abbr.upper(), abbr.upper())


def fetch_final_scores(date_str: str) -> dict:
    """
    Returns dict keyed by 'AWAY @ HOME' (normalized abbreviations).
    Only includes games with abstractGameState == 'Final'.
    """
    url = (f"https://statsapi.mlb.com/api/v1/schedule"
           f"?date={date_str}&sportId=1&hydrate=linescore,team")
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            data = json.loads(r.read())
    except Exception as e:
        print(f"[ERROR] MLB API failed for {date_str}: {e}")
        return {}

    scores = {}
    for date_entry in data.get('dates', []):
        for game in date_entry.get('games', []):
            state = game.get('status', {}).get('abstractGameState', '')
            if state != 'Final':
                continue

            home = game.get('teams', {}).get('home', {})
            away = game.get('teams', {}).get('away', {})
            home_abbr = normalize(home.get('team', {}).get('abbreviation', ''))
            away_abbr = normalize(away.get('team', {}).get('abbreviation', ''))
            home_score = home.get('score', 0) or 0
            away_score = away.get('score', 0) or 0
            margin = home_score - away_score  # positive = home won

            key = f"{away_abbr} @ {home_abbr}"
            scores[key] = {
                'home': home_abbr,
                'away': away_abbr,
                'home_score': home_score,
                'away_score': away_score,
                'total': home_score + away_score,
                'margin': margin,
                'home_won': margin > 0,
                'home_covered_rl': margin >= 2,   # home covers -1.5 (home wins by 2+)
                'away_covered_rl': margin <= 1 and margin != 0,   # away covers +1.5 (away wins OR home wins by 1)
            }

    return scores


def match_game(matchup: str, scores: dict) -> dict | None:
    """Try direct match, then fuzzy on first 3 chars of each team."""
    if matchup in scores:
        return scores[matchup]

    parts = matchup.split(' @ ')
    if len(parts) != 2:
        return None
    away_norm = normalize(parts[0].strip())
    home_norm = normalize(parts[1].strip())

    for key, val in scores.items():
        if val['away'] == away_norm and val['home'] == home_norm:
            return val
        # Fallback: first-3-char fuzzy
        if val['away'][:3] == away_norm[:3] and val['home'][:3] == home_norm[:3]:
            return val

    return None


# ── Closing Odds / CLV ───────────────────────────────────────────────────────
def load_closing_odds_for_date(date_str: str) -> dict:
    """
    Load all closing odds files for a given date.
    Returns dict keyed by game_pk → closing_record dict.
    """
    pattern = os.path.join(CLOSING_DIR, f"closing_{date_str}_*.json")
    closing = {}
    for fpath in glob.glob(pattern):
        try:
            with open(fpath) as f:
                rec = json.load(f)
            pk = rec.get('game_pk')
            if pk:
                closing[pk] = rec
        except Exception as e:
            print(f"[WARN] Could not read closing odds file {fpath}: {e}")
    return closing


def compute_clv(model_win_pct: float, model_pick_side: str,
                closing: dict) -> dict | None:
    """
    Compute Closing Line Value for a single game.

    CLV = model_prob_for_pick_side - closing_fair_prob_for_same_side
    Positive = we beat the close (model saw more value than closing market).
    Negative = market had more value (warning sign).

    Returns dict with clv fields, or None if no closing odds available.
    """
    if not closing:
        return None

    home_fair = closing.get('closing_home_fair_prob')
    away_fair = closing.get('closing_away_fair_prob')
    if home_fair is None or away_fair is None:
        return None

    # CLV is always computed for the side our model picked
    if model_pick_side == 'home':
        closing_prob = home_fair
    else:
        closing_prob = away_fair

    clv = round(model_win_pct - closing_prob, 4)
    beat_close = clv > 0

    return {
        'closing_home_ml': closing.get('closing_home_ml'),
        'closing_away_ml': closing.get('closing_away_ml'),
        'closing_home_fair_prob': home_fair,
        'closing_away_fair_prob': away_fair,
        'closing_pick_prob': closing_prob,
        'clv': clv,
        'beat_close': beat_close,
        'odds_source': closing.get('odds_source', 'unknown'),
    }


# ── Load MC Pregame Files ─────────────────────────────────────────────────────
def load_mc_picks_for_date(date_str: str) -> list[dict]:
    """
    Load all MC pregame JSON files fired on the given date.
    Deduplicates by game_pk — keeps the latest file per game.
    """
    pattern = os.path.join(PICKS_DIR, f"mc_pregame_{date_str}_*.json")
    files = sorted(glob.glob(pattern))

    if not files:
        print(f"[INFO] No MC pregame files found for {date_str}")
        return []

    # Deduplicate by game_pk — keep latest (highest pk suffix = latest fired)
    by_pk: dict[int, dict] = {}
    for fpath in files:
        try:
            with open(fpath) as f:
                pick = json.load(f)
            pk = pick.get('game_pk', 0)
            by_pk[pk] = pick  # later files overwrite earlier ones
        except Exception as e:
            print(f"[WARN] Could not read {fpath}: {e}")

    picks = list(by_pk.values())
    print(f"[INFO] Loaded {len(picks)} MC picks for {date_str} ({len(files)} files, deduplicated)")
    return picks


# ── Score a Single Day ────────────────────────────────────────────────────────
def score_day(date_str: str, notify: bool = False) -> dict | None:
    """
    Fetch scores + evaluate all MC predictions for one day.
    Saves JSON result file. Returns summary dict.
    """
    print(f"\n{'='*65}")
    print(f"AUTO SCORER — {date_str}")
    print(f"{'='*65}")

    scores = fetch_final_scores(date_str)
    if not scores:
        print(f"[WARN] No final scores found for {date_str}")
        return None

    picks = load_mc_picks_for_date(date_str)
    if not picks:
        return None

    # Load closing odds for CLV tracking
    closing_by_pk = load_closing_odds_for_date(date_str)
    clv_coverage = len(closing_by_pk)
    print(f"\nFinal games in MLB API: {len(scores)}")
    print(f"Closing odds loaded: {clv_coverage} game(s) (for CLV tracking)")

    results = []
    matched = 0
    unmatched_matchups = []

    for pick in picks:
        matchup = pick.get('matchup', '')
        actual = match_game(matchup, scores)

        if not actual:
            unmatched_matchups.append(matchup)
            continue

        matched += 1
        home_win_pct = pick.get('home_win_pct', 0.5)
        away_win_pct = pick.get('away_win_pct', 0.5)
        home_cover_pct = pick.get('home_cover_1_5', 0.0)
        away_cover_pct = pick.get('away_cover_1_5', 0.0)
        home_runs_mean = pick.get('home_runs_mean', 0.0)
        away_runs_mean = pick.get('away_runs_mean', 0.0)
        total_mean = pick.get('total_runs_mean', 0.0)

        # What did the model predict?
        model_favored_home = home_win_pct > 0.5
        model_win_pct = home_win_pct if model_favored_home else away_win_pct
        model_pick_side = 'home' if model_favored_home else 'away'

        # Was the model correct on ML direction?
        ml_correct = (model_favored_home == actual['home_won'])

        # Run line evaluation
        if home_cover_pct > 0.5:
            rl_side = 'home -1.5'
            rl_covered = actual['home_covered_rl']
            rl_model_pct = home_cover_pct
        elif away_cover_pct > 0.5:
            rl_side = 'away +1.5'
            rl_covered = actual['away_covered_rl']
            rl_model_pct = away_cover_pct
        else:
            rl_side = None
            rl_covered = None
            rl_model_pct = None

        # Over/under evaluation
        ou_over_hit = actual['total'] > total_mean

        # CLV: compare model probability vs closing market (vig-removed)
        game_pk = pick.get('game_pk')
        closing_rec = closing_by_pk.get(game_pk)
        clv_data = compute_clv(model_win_pct, model_pick_side, closing_rec)

        result_entry = {
            'date': date_str,
            'game_pk': game_pk,
            'matchup': matchup,
            'venue': pick.get('venue', ''),
            # Model predictions
            'home_win_pct': home_win_pct,
            'away_win_pct': away_win_pct,
            'home_cover_1_5': home_cover_pct,
            'away_cover_1_5': away_cover_pct,
            'home_runs_mean': home_runs_mean,
            'away_runs_mean': away_runs_mean,
            'total_mean': total_mean,
            'model_pick_side': model_pick_side,
            'model_win_pct': model_win_pct,
            # Actual results
            'home_score': actual['home_score'],
            'away_score': actual['away_score'],
            'actual_total': actual['total'],
            'actual_margin': actual['margin'],
            'home_won': actual['home_won'],
            'home_covered_rl': actual['home_covered_rl'],
            'away_covered_rl': actual['away_covered_rl'],
            # Evaluation
            'ml_correct': ml_correct,
            'rl_side': rl_side,
            'rl_covered': rl_covered,
            'rl_model_pct': rl_model_pct,
            'projected_total': total_mean,
            'actual_vs_projected_total': actual['total'] - total_mean,
            # CLV tracking
            'clv': clv_data,
        }
        results.append(result_entry)

        icon = '✅' if ml_correct else '❌'
        rl_icon = ''
        if rl_side:
            rl_icon = f"  RL({rl_side}): {'✅' if rl_covered else '❌'}"
        clv_icon = ''
        if clv_data:
            clv_val = clv_data['clv']
            clv_icon = f"  CLV:{clv_val:+.1%}"
        print(f"  {icon} {matchup:<20} "
              f"Model: {model_pick_side} {model_win_pct:.1%}  "
              f"Actual: {actual['away_score']}-{actual['home_score']}{rl_icon}{clv_icon}")

    if unmatched_matchups:
        print(f"\n[UNMATCHED] {len(unmatched_matchups)} games not found in scores:")
        for m in unmatched_matchups:
            print(f"  - {m}")

    # ── Summary stats ────────────────────────────────────────────────────────
    if not results:
        print("\n[WARN] No results to summarize")
        return None

    ml_correct_count = sum(1 for r in results if r['ml_correct'])
    ml_total = len(results)
    ml_pct = ml_correct_count / ml_total if ml_total else 0

    rl_results = [r for r in results if r['rl_side'] is not None]
    rl_correct = sum(1 for r in rl_results if r['rl_covered'])
    rl_total = len(rl_results)
    rl_pct = rl_correct / rl_total if rl_total else 0

    # ── CLV aggregation ──────────────────────────────────────────────────────
    clv_games = [r for r in results if r.get('clv') is not None]
    clv_total = len(clv_games)
    clv_values = [r['clv']['clv'] for r in clv_games]
    beat_close_count = sum(1 for r in clv_games if r['clv']['beat_close'])
    avg_clv = round(sum(clv_values) / clv_total, 4) if clv_total else None
    beat_close_rate = round(beat_close_count / clv_total, 4) if clv_total else None

    # By confidence bucket
    buckets = {
        '50-53%': [r for r in results if 0.50 <= r['model_win_pct'] < 0.53],
        '53-55%': [r for r in results if 0.53 <= r['model_win_pct'] < 0.55],
        '55-60%': [r for r in results if 0.55 <= r['model_win_pct'] < 0.60],
        '60%+':   [r for r in results if r['model_win_pct'] >= 0.60],
    }

    summary = {
        'date': date_str,
        'games_scored': ml_total,
        'games_unmatched': len(unmatched_matchups),
        'ml_correct': ml_correct_count,
        'ml_total': ml_total,
        'ml_accuracy': ml_pct,
        'rl_correct': rl_correct,
        'rl_total': rl_total,
        'rl_accuracy': rl_pct,
        # CLV tracking
        'clv_games': clv_total,
        'clv_avg': avg_clv,
        'beat_close_count': beat_close_count,
        'beat_close_rate': beat_close_rate,
        'bucket_stats': {
            bkt: {
                'n': len(group),
                'correct': sum(1 for r in group if r['ml_correct']),
                'accuracy': sum(1 for r in group if r['ml_correct']) / len(group) if group else 0,
            }
            for bkt, group in buckets.items()
        },
        'results': results,
    }

    # Save to file
    out_path = os.path.join(MC_RESULTS_DIR, f"mc_results_{date_str}.json")
    with open(out_path, 'w') as f:
        json.dump(summary, f, indent=2)
    print(f"\n[SAVED] {out_path}")

    # Print summary
    print(f"\n{'─'*50}")
    print(f"DATE: {date_str}")
    print(f"ML: {ml_correct_count}/{ml_total} ({ml_pct:.1%})")
    if rl_total:
        print(f"RL: {rl_correct}/{rl_total} ({rl_pct:.1%})")
    for bkt, stat in summary['bucket_stats'].items():
        if stat['n']:
            print(f"  {bkt}: {stat['correct']}/{stat['n']} ({stat['accuracy']:.1%})")
    if clv_total:
        clv_status = '✅ BEATING CLOSE' if avg_clv > 0 else '⚠️ LOSING TO CLOSE'
        print(f"\nCLV: {beat_close_count}/{clv_total} beat close ({beat_close_rate:.1%})"
              f" | Avg CLV: {avg_clv:+.2%}  {clv_status}")
    else:
        print("\nCLV: No closing odds captured today")

    if notify:
        _send_results_telegram(summary)

    return summary


# ── Telegram Summary ──────────────────────────────────────────────────────────
def _performance_descriptor(pct: float) -> str:
    """Return a plain-English day descriptor based on ML accuracy."""
    if pct >= 0.75:
        return "very strong day"
    if pct >= 0.65:
        return "strong day"
    if pct >= 0.58:
        return "solid day"
    if pct >= 0.52:
        return "average day"
    return "rough day"


def _send_results_telegram(summary: dict):
    date_str = summary['date']
    results = summary['results']
    ml_correct = summary['ml_correct']
    ml_total = summary['ml_total']
    ml_pct = summary['ml_accuracy']

    descriptor = _performance_descriptor(ml_pct)
    headline = (f"📊 MC Results — {date_str}\n"
                f"{ml_correct}/{ml_total} ML correct — {ml_pct:.1%} — {descriptor}")

    # All four confidence buckets in descending order
    bucket_defs = [
        ('60%+',   0.60, 1.00),
        ('55-60%', 0.55, 0.60),
        ('53-55%', 0.53, 0.55),
        ('50-53%', 0.50, 0.53),
    ]
    table_lines = ["", "Bucket | Result", "------ | ------"]
    for label, lo, hi in bucket_defs:
        bucket = [r for r in results if lo <= r['model_win_pct'] < hi]
        if bucket:
            cor = sum(1 for r in bucket if r['ml_correct'])
            acc = cor / len(bucket)
            table_lines.append(f"{label} | {cor}/{len(bucket)} ({acc:.0%})")

    send_telegram(headline + '\n'.join(table_lines))


# ── Aggregate Report ──────────────────────────────────────────────────────────
def run_aggregate_report(days: int = 30):
    """Load all mc_results files and print aggregate stats."""
    print(f"\n{'='*65}")
    print(f"MC AGGREGATE REPORT — last {days} days")
    print(f"{'='*65}")

    today = datetime.date.today()
    all_results = []

    for i in range(days):
        d = (today - datetime.timedelta(days=i + 1)).isoformat()
        path = os.path.join(MC_RESULTS_DIR, f"mc_results_{d}.json")
        if not os.path.exists(path):
            continue
        with open(path) as f:
            day_data = json.load(f)
        all_results.extend(day_data.get('results', []))

    if not all_results:
        print("No MC results data found. Run --date YYYY-MM-DD to score past games.")
        return

    days_covered = len(set(r['date'] for r in all_results))
    ml_total = len(all_results)
    ml_correct = sum(1 for r in all_results if r['ml_correct'])
    ml_pct = ml_correct / ml_total if ml_total else 0

    print(f"\nTotal: {ml_total} games across {days_covered} days")
    print(f"ML Accuracy: {ml_correct}/{ml_total} ({ml_pct:.1%})")

    # By confidence bucket
    bucket_defs = [
        ('50–53%', 0.50, 0.53),
        ('53–55%', 0.53, 0.55),
        ('55–60%', 0.55, 0.60),
        ('60%+',   0.60, 1.00),
    ]
    print(f"\n{'Bucket':<12} {'N':>5} {'Correct':>8} {'Accuracy':>10}")
    print(f"{'─'*38}")
    for label, lo, hi in bucket_defs:
        bucket = [r for r in all_results if lo <= r['model_win_pct'] < hi]
        if not bucket:
            continue
        cor = sum(1 for r in bucket if r['ml_correct'])
        acc = cor / len(bucket)
        print(f"{label:<12} {len(bucket):>5} {cor:>8} {acc:>9.1%}")

    # Run line
    rl_results = [r for r in all_results if r.get('rl_side')]
    if rl_results:
        rl_cor = sum(1 for r in rl_results if r['rl_covered'])
        rl_acc = rl_cor / len(rl_results)
        print(f"\nRun Line: {rl_cor}/{len(rl_results)} ({rl_acc:.1%})")

    # Total runs projection accuracy
    margin_errors = [abs(r['actual_vs_projected_total']) for r in all_results]
    if margin_errors:
        mae = sum(margin_errors) / len(margin_errors)
        print(f"Total Runs MAE: {mae:.2f} runs")

    # CLV aggregate — most important signal
    clv_games = [r for r in all_results if r.get('clv') is not None]
    if clv_games:
        clv_vals = [r['clv']['clv'] for r in clv_games]
        avg_clv = sum(clv_vals) / len(clv_vals)
        beat_n = sum(1 for r in clv_games if r['clv']['beat_close'])
        beat_rate = beat_n / len(clv_games)

        print(f"\n{'─'*50}")
        print(f"CLV ANALYSIS ({len(clv_games)} games with closing odds):")
        print(f"  Beat close: {beat_n}/{len(clv_games)} ({beat_rate:.1%})")
        print(f"  Avg CLV:    {avg_clv:+.3%}")

        # CLV by bucket — are high-confidence picks beating the close more?
        print(f"\n{'Bucket':<12} {'N':>5} {'Beat%':>8} {'Avg CLV':>10}")
        print(f"{'─'*38}")
        bucket_defs_clv = [
            ('50–53%', 0.50, 0.53),
            ('53–55%', 0.53, 0.55),
            ('55–60%', 0.55, 0.60),
            ('60%+',   0.60, 1.00),
        ]
        for label, lo, hi in bucket_defs_clv:
            bkt = [r for r in clv_games if lo <= r['model_win_pct'] < hi]
            if not bkt:
                continue
            bkt_vals = [r['clv']['clv'] for r in bkt]
            bkt_beat = sum(1 for r in bkt if r['clv']['beat_close'])
            bkt_avg = sum(bkt_vals) / len(bkt)
            print(f"{label:<12} {len(bkt):>5} {bkt_beat/len(bkt):>7.1%} {bkt_avg:>+9.2%}")

        if avg_clv >= 0.01:
            print(f"\n🟢 STRONG EDGE — Consistently beating the close by {avg_clv:+.2%}")
        elif avg_clv >= 0.005:
            print(f"\n🟡 MARGINAL EDGE — {avg_clv:+.2%} avg CLV. More data needed.")
        elif avg_clv >= 0:
            print(f"\n⚪ NEUTRAL — Barely beating close. No confident edge conclusion.")
        else:
            print(f"\n🔴 WARNING — Losing to close by {avg_clv:+.2%}. "
                  f"Accuracy stats may be misleading. Do NOT bet until resolved.")
    else:
        print(f"\nCLV: No closing odds data available (scraper needs ~30 days to build history)")


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    if args.report:
        run_aggregate_report(args.days)
    else:
        result = score_day(TARGET_DATE, notify=args.notify)
        if result is None:
            sys.exit(1)
