#!/usr/bin/env python3
"""
scrape_odds_api.py — Pull MLB odds from The-Odds-API
======================================================
Primary odds source. Returns FanDuel, DraftKings, Hard Rock lines.
Moneylines, run lines (spreads), and totals in one call.

Outputs: daily_picks/odds_api_YYYY-MM-DD.json

Usage:
  python3 scrape_odds_api.py
  python3 scrape_odds_api.py --date 2026-03-30
"""

import json, os, sys, datetime, urllib.request, argparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PICKS_DIR = os.path.join(BASE_DIR, 'daily_picks')

# Load API key from .env or environment
WORKSPACE = os.path.dirname(os.path.dirname(BASE_DIR))
API_KEY = os.environ.get('ODDS_API_KEY')
if not API_KEY:
    env_path = os.path.join(WORKSPACE, '.env')
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                if line.startswith('ODDS_API_KEY='):
                    API_KEY = line.strip().split('=', 1)[1]

if not API_KEY:
    print("[ERROR] No ODDS_API_KEY found in env or .env file")
    sys.exit(1)

parser = argparse.ArgumentParser()
parser.add_argument('--date', default=None)
args = parser.parse_args()

TARGET_DATE = args.date or datetime.date.today().isoformat()

print(f"Fetching MLB odds from The-Odds-API for {TARGET_DATE}")

# Fetch all MLB odds
url = (f"https://api.the-odds-api.com/v4/sports/baseball_mlb/odds/"
       f"?apiKey={API_KEY}&regions=us&markets=h2h,spreads,totals"
       f"&bookmakers=fanduel,draftkings,hard_rock_bet&oddsFormat=american")

try:
    with urllib.request.urlopen(url, timeout=15) as resp:
        data = json.loads(resp.read())
        remaining = resp.headers.get('x-requests-remaining', '?')
        used = resp.headers.get('x-requests-used', '?')
        print(f"API quota: {remaining} remaining, {used} used")
except Exception as e:
    print(f"[ERROR] API failed: {e}")
    sys.exit(1)

if isinstance(data, dict) and 'message' in data:
    print(f"[ERROR] API error: {data['message']}")
    sys.exit(1)

def ml_to_prob(odds):
    if odds > 0:
        return round(100 / (odds + 100), 4)
    else:
        return round(abs(odds) / (abs(odds) + 100), 4)

# Parse games
games = []
for g in data:
    home = g.get('home_team', '')
    away = g.get('away_team', '')
    commence = g.get('commence_time', '')
    
    # Filter to target date games
    if TARGET_DATE not in commence[:10] and TARGET_DATE != datetime.date.today().isoformat():
        continue

    game_data = {
        'home_team': home,
        'away_team': away,
        'game_str': f"{away} @ {home}",
        'commence_time': commence,
        'books': {},
    }

    for book in g.get('bookmakers', []):
        bk = book['key']
        book_data = {}

        for mkt in book.get('markets', []):
            if mkt['key'] == 'h2h':
                for o in mkt['outcomes']:
                    if o['name'] == home:
                        book_data['home_ml'] = o['price']
                        book_data['home_prob'] = ml_to_prob(o['price'])
                    elif o['name'] == away:
                        book_data['away_ml'] = o['price']
                        book_data['away_prob'] = ml_to_prob(o['price'])

            elif mkt['key'] == 'spreads':
                for o in mkt['outcomes']:
                    if o['name'] == home:
                        book_data['home_rl_odds'] = o['price']
                        book_data['home_rl_spread'] = o['point']
                    elif o['name'] == away:
                        book_data['away_rl_odds'] = o['price']
                        book_data['away_rl_spread'] = o['point']

            elif mkt['key'] == 'totals':
                for o in mkt['outcomes']:
                    if o['name'] == 'Over':
                        book_data['over_odds'] = o['price']
                        book_data['total'] = o['point']
                    elif o['name'] == 'Under':
                        book_data['under_odds'] = o['price']

        game_data['books'][bk] = book_data

    # Build consensus (prefer FanDuel, fallback DraftKings)
    fd = game_data['books'].get('fanduel', {})
    dk = game_data['books'].get('draftkings', {})
    hr = game_data['books'].get('hard_rock_bet', {})
    primary = fd or dk or hr

    game_data['consensus'] = {
        'home_ml': primary.get('home_ml'),
        'away_ml': primary.get('away_ml'),
        'home_prob': primary.get('home_prob'),
        'away_prob': primary.get('away_prob'),
        'home_rl_spread': primary.get('home_rl_spread'),
        'home_rl_odds': primary.get('home_rl_odds'),
        'away_rl_spread': primary.get('away_rl_spread'),
        'away_rl_odds': primary.get('away_rl_odds'),
        'total': primary.get('total'),
        'over_odds': primary.get('over_odds'),
        'under_odds': primary.get('under_odds'),
        'source': 'fanduel' if fd else ('draftkings' if dk else 'hard_rock_bet'),
    }

    # Normalize probabilities (remove vig)
    hp = primary.get('home_prob', 0) or 0
    ap = primary.get('away_prob', 0) or 0
    if hp + ap > 0:
        total_prob = hp + ap
        game_data['consensus']['home_fair'] = round(hp / total_prob, 4)
        game_data['consensus']['away_fair'] = round(ap / total_prob, 4)

        # Identify fav/dog
        if hp > ap:
            game_data['fav'] = home
            game_data['dog'] = away
            game_data['dog_prob'] = round(ap / total_prob, 4)
        else:
            game_data['fav'] = away
            game_data['dog'] = home
            game_data['dog_prob'] = round(hp / total_prob, 4)

    games.append(game_data)

    # Print summary
    hml = primary.get('home_ml', '?')
    aml = primary.get('away_ml', '?')
    hrl = primary.get('home_rl_spread', '?')
    arl = primary.get('away_rl_spread', '?')
    fav = game_data.get('fav', '?')
    total = primary.get('total', '?')
    print(f"  {away:>25} @ {home:<25} ML: {aml}/{hml}  RL: {arl}/{hrl}  O/U: {total}  Fav: {fav}")

# Save
output = {
    'date': TARGET_DATE,
    'scraped_at': datetime.datetime.now(datetime.UTC).isoformat(),
    'source': 'the-odds-api',
    'primary_book': 'fanduel',
    'games': games,
}

out_path = os.path.join(PICKS_DIR, f'odds_api_{TARGET_DATE}.json')
with open(out_path, 'w') as f:
    json.dump(output, f, indent=2)
print(f"\nSaved: {out_path} ({len(games)} games)")
