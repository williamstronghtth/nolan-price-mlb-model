#!/usr/bin/env python3
"""
scrape_kalshi.py — Pull live MLB game odds from Kalshi API
============================================================
Hits the public Kalshi API for today's (or specified date's) MLB game markets.
Uses the orderbook endpoint to get real bid/ask prices.

Outputs: daily_picks/kalshi_odds_YYYY-MM-DD.json

Usage:
  python3 scrape_kalshi.py                  # today
  python3 scrape_kalshi.py --date 2026-03-29
  python3 scrape_kalshi.py --tomorrow

Author: Nolan Price
Date: 2026-03-28
"""

import json
import os
import sys
import datetime
import urllib.request
import argparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PICKS_DIR = os.path.join(BASE_DIR, 'daily_picks')
API = "https://api.elections.kalshi.com/trade-api/v2"

parser = argparse.ArgumentParser()
parser.add_argument('--date', default=None)
parser.add_argument('--tomorrow', action='store_true')
args = parser.parse_args()

if args.date:
    TARGET_DATE = args.date
elif args.tomorrow:
    TARGET_DATE = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
else:
    TARGET_DATE = datetime.date.today().isoformat()

# Kalshi uses date format like "26MAR28" for 2026-03-28
dt = datetime.date.fromisoformat(TARGET_DATE)
kalshi_date = dt.strftime("%y%b%d").upper()  # "26MAR28"

print(f"Scraping Kalshi MLB odds for {TARGET_DATE} (pattern: {kalshi_date})")

def fetch_json(url):
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read())
    except Exception as e:
        print(f"[WARN] API error: {e}")
        return None

# Get all KXMLBGAME markets
data = fetch_json(f"{API}/markets?series_ticker=KXMLBGAME&limit=200")
if not data:
    print("Failed to fetch markets")
    sys.exit(1)

markets = data.get('markets', [])
today_markets = [m for m in markets if kalshi_date in m['ticker']]

print(f"Found {len(today_markets)} game markets for {TARGET_DATE}")

# Group by game
games = {}
for m in today_markets:
    parts = m['ticker'].rsplit('-', 1)
    game_key = parts[0]
    team = parts[1] if len(parts) > 1 else '?'
    if game_key not in games:
        games[game_key] = {'teams': {}, 'title': m.get('title', ''), 'status': m.get('status', '')}
    games[game_key]['teams'][team] = {
        'ticker': m['ticker'],
        'title': m.get('title', ''),
        'status': m.get('status', ''),
    }

# Fetch orderbook for each team market
results = []
for game_key in sorted(games.keys()):
    game = games[game_key]
    team_names = list(game['teams'].keys())
    if len(team_names) != 2:
        continue

    for team in team_names:
        ticker = game['teams'][team]['ticker']
        ob_data = fetch_json(f"{API}/markets/{ticker}/orderbook")
        if ob_data:
            ob = ob_data.get('orderbook_fp', {})
            yes_prices = ob.get('yes_dollars', [])
            if yes_prices:
                best_bid = max(float(p) for p, q in yes_prices)
                game['teams'][team]['implied_prob'] = round(best_bid, 2)
            else:
                game['teams'][team]['implied_prob'] = None
        else:
            game['teams'][team]['implied_prob'] = None

    t1, t2 = team_names[0], team_names[1]
    p1 = game['teams'][t1].get('implied_prob')
    p2 = game['teams'][t2].get('implied_prob')

    # Normalize to remove vig
    if p1 and p2 and (p1 + p2) > 0:
        total = p1 + p2
        p1_fair = round(p1 / total, 3)
        p2_fair = round(p2 / total, 3)
    else:
        p1_fair = p1
        p2_fair = p2

    # Determine away/home from title pattern "X vs Y Winner?"
    # Kalshi format: first team is away
    result = {
        'game_key': game_key,
        'away_team': t1,
        'home_team': t2,
        'away_raw': p1,
        'home_raw': p2,
        'away_fair': p1_fair,
        'home_fair': p2_fair,
        'game_str': f"{t1} @ {t2}",
        'status': game['status'],
    }

    # Identify fav/dog
    if p1_fair and p2_fair:
        if p1_fair > p2_fair:
            result['fav'] = t1
            result['dog'] = t2
            result['dog_prob'] = p2_fair
        else:
            result['fav'] = t2
            result['dog'] = t1
            result['dog_prob'] = p1_fair
    
    results.append(result)
    
    fav = result.get('fav', '?')
    dog = result.get('dog', '?')
    dog_prob = result.get('dog_prob', 0)
    if p1_fair and p2_fair:
        print(f"  {t1:>4} @ {t2:<4}  {t1}={p1_fair:.0%} {t2}={p2_fair:.0%}  Fav: {fav}  Dog: {dog} ({dog_prob:.0%})")
    else:
        print(f"  {t1:>4} @ {t2:<4}  no orderbook data (game may be final)")

# Also fetch spread markets
spread_data = fetch_json(f"{API}/markets?series_ticker=KXMLBSPREAD&limit=200")
spread_markets = []
if spread_data:
    all_spreads = spread_data.get('markets', [])
    today_spreads = [m for m in all_spreads if kalshi_date in m['ticker']]
    
    for m in today_spreads:
        ticker = m['ticker']
        ob = fetch_json(f"{API}/markets/{ticker}/orderbook")
        if ob:
            yes_prices = ob.get('orderbook_fp', {}).get('yes_dollars', [])
            if yes_prices:
                best = max(float(p) for p, q in yes_prices)
                spread_markets.append({
                    'ticker': ticker,
                    'title': m.get('title', ''),
                    'best_yes': round(best, 2),
                })

print(f"\nSpread markets: {len(spread_markets)}")

# Save output
output = {
    'date': TARGET_DATE,
    'scraped_at': datetime.datetime.utcnow().isoformat() + 'Z',
    'source': 'kalshi',
    'games': results,
    'spreads': spread_markets,
}

out_path = os.path.join(PICKS_DIR, f'kalshi_odds_{TARGET_DATE}.json')
with open(out_path, 'w') as f:
    json.dump(output, f, indent=2)
print(f"\nSaved: {out_path}")
