#!/usr/bin/env python3
"""
Morning Odds Check — Sportsbooks + Kalshi
==========================================
Pulls run line odds from both sources and finds the best price.
Run before placing bets.

Usage:
    python check_odds.py                 # Check all today's V10 picks
    python check_odds.py --date 2026-03-26
"""

import json
import os
import sys
import argparse
import requests
from datetime import date

sys.path.insert(0, '/root/.openclaw/workspace-elliot-crane/kalshi')
from kalshi_client import KalshiClient

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ODDS_API_KEY = os.environ.get("ODDS_API_KEY")

# Team name mapping: our abbreviation → Kalshi/SBR names
TEAM_NAMES = {
    "ARI": "Arizona", "ATL": "Atlanta", "BAL": "Baltimore", "BOS": "Boston",
    "CHC": "Chicago C", "CWS": "Chicago WS", "CIN": "Cincinnati",
    "CLE": "Cleveland", "COL": "Colorado", "DET": "Detroit",
    "HOU": "Houston", "KC": "Kansas City", "LAA": "Los Angeles A",
    "LAD": "Los Angeles D", "MIA": "Miami", "MIL": "Milwaukee",
    "MIN": "Minnesota", "NYM": "New York M", "NYY": "New York Y",
    "OAK": "A's", "PHI": "Philadelphia", "PIT": "Pittsburgh",
    "SD": "San Diego", "SF": "San Francisco", "SEA": "Seattle",
    "STL": "St. Louis", "TB": "Tampa Bay", "TEX": "Texas",
    "TOR": "Toronto", "WSH": "Washington",
}

ODDS_API_NAMES = {
    "ARI": "Arizona Diamondbacks", "ATL": "Atlanta Braves",
    "BAL": "Baltimore Orioles", "BOS": "Boston Red Sox",
    "CHC": "Chicago Cubs", "CWS": "Chicago White Sox",
    "CIN": "Cincinnati Reds", "CLE": "Cleveland Guardians",
    "COL": "Colorado Rockies", "DET": "Detroit Tigers",
    "HOU": "Houston Astros", "KC": "Kansas City Royals",
    "LAA": "Los Angeles Angels", "LAD": "Los Angeles Dodgers",
    "MIA": "Miami Marlins", "MIL": "Milwaukee Brewers",
    "MIN": "Minnesota Twins", "NYM": "New York Mets",
    "NYY": "New York Yankees", "OAK": "Athletics",
    "PHI": "Philadelphia Phillies", "PIT": "Pittsburgh Pirates",
    "SD": "San Diego Padres", "SF": "San Francisco Giants",
    "SEA": "Seattle Mariners", "STL": "St. Louis Cardinals",
    "TB": "Tampa Bay Rays", "TEX": "Texas Rangers",
    "TOR": "Toronto Blue Jays", "WSH": "Washington Nationals",
}


def get_sportsbook_odds():
    """Pull spread odds from The Odds API."""
    url = "https://api.the-odds-api.com/v4/sports/baseball_mlb/odds/"
    params = {
        "apiKey": ODDS_API_KEY,
        "regions": "us",
        "markets": "spreads",
        "oddsFormat": "american",
    }
    resp = requests.get(url, params=params, timeout=15)
    remaining = resp.headers.get('x-requests-remaining', '?')
    print(f"  Odds API requests remaining: {remaining}")

    if resp.status_code != 200:
        print(f"  ❌ Odds API error: {resp.status_code}")
        return {}

    data = resp.json()
    odds = {}

    for game in data:
        home = game.get('home_team', '')
        away = game.get('away_team', '')

        game_odds = {"home_rl": {}, "away_rl": {}}

        for book in game.get('bookmakers', []):
            book_name = book.get('key', '')
            for market in book.get('markets', []):
                if market.get('key') == 'spreads':
                    for outcome in market.get('outcomes', []):
                        point = outcome.get('point', 0)
                        price = outcome.get('price', 0)
                        name = outcome.get('name', '')

                        if point == -1.5:
                            game_odds["home_rl" if name == home else "away_rl"][book_name] = price
                        elif point == 1.5:
                            game_odds["away_rl" if name != home else "home_rl"][book_name] = price

        odds[f"{away} @ {home}"] = {
            "home": home,
            "away": away,
            "home_rl": game_odds["home_rl"],
            "away_rl": game_odds["away_rl"],
        }

    return odds


def get_kalshi_spread_odds():
    """Pull MLB spread markets from Kalshi."""
    try:
        client = KalshiClient()
        balance = client.get_balance()
        print(f"  Kalshi balance: ${balance['balance']/100:.2f}")

        events = client.get_events(series_ticker="KXMLBSPREAD", status="open")
        odds = {}

        for e in events.get('events', []):
            eticker = e.get('event_ticker', '')
            title = e.get('title', '')

            markets = client.get_markets(event_ticker=eticker)
            for m in markets.get('markets', []):
                mticker = m.get('ticker', '')
                mtitle = m.get('title', '')
                
                # Try to get orderbook
                try:
                    ob = client.get_orderbook(mticker)
                    fp = ob.get('orderbook_fp', {})
                    
                    # Best yes ask = cheapest price to buy YES
                    yes_dollars = fp.get('yes_dollars', [])
                    no_dollars = fp.get('no_dollars', [])
                    
                    best_yes = float(yes_dollars[0][0]) * 100 if yes_dollars else None
                    best_no = float(no_dollars[0][0]) * 100 if no_dollars else None
                    
                    yes_liquidity = sum(float(x[1]) for x in yes_dollars) if yes_dollars else 0
                    
                    odds[mticker] = {
                        "title": mtitle,
                        "event": title,
                        "best_yes_cents": best_yes,
                        "best_no_cents": best_no,
                        "yes_liquidity": yes_liquidity,
                    }
                except:
                    pass

        return odds
    except Exception as ex:
        print(f"  ⚠️ Kalshi error: {ex}")
        return {}


def american_to_implied(odds):
    if odds > 0:
        return 100 / (odds + 100)
    else:
        return abs(odds) / (abs(odds) + 100)


def check_odds(target_date=None):
    if target_date is None:
        target_date = date.today().strftime("%Y-%m-%d")

    # Load today's picks
    picks_file = os.path.join(SCRIPT_DIR, "daily_picks", f"picks_{target_date}.json")
    if not os.path.exists(picks_file):
        print(f"❌ No picks file for {target_date}. Run run_daily_v10.py first.")
        return

    with open(picks_file) as f:
        picks_data = json.load(f)

    picks = picks_data.get("picks", [])
    if not picks:
        print(f"📭 No picks for {target_date}.")
        return

    print(f"{'='*70}")
    print(f"  ODDS CHECK — {target_date}")
    print(f"  {len(picks)} pick(s) to price")
    print(f"{'='*70}")

    # Pull odds from both sources
    print(f"\n📊 Pulling sportsbook odds...")
    sb_odds = get_sportsbook_odds()

    print(f"\n📊 Pulling Kalshi spreads...")
    kalshi_odds = get_kalshi_spread_odds()

    # Compare for each pick
    for pick in picks:
        signal = pick.get("signal", "")
        game = pick.get("game", "")
        composite = pick.get("composite", 0)
        
        # Parse the signal
        parts = signal.split()
        team_abbr = None
        side = None
        for abbr, full_name in ODDS_API_NAMES.items():
            if abbr in signal:
                team_abbr = abbr
                break
        
        if "-1.5" in signal:
            side = "favorite"
        elif "+1.5" in signal:
            side = "underdog"

        print(f"\n{'─'*60}")
        print(f"  🎯 {signal} (composite: {composite:+.1f})")
        print(f"  Game: {game}")
        print(f"{'─'*60}")

        # Sportsbook odds
        print(f"\n  📚 SPORTSBOOK RUN LINE ODDS:")
        best_sb_odds = None
        best_sb_book = None

        for game_key, game_data in sb_odds.items():
            # Match by team name
            if team_abbr and (ODDS_API_NAMES.get(team_abbr, '') in game_key):
                rl_data = game_data.get("home_rl" if side == "favorite" else "away_rl", {})
                
                if not rl_data:
                    # Try the other side
                    rl_data = game_data.get("away_rl" if side == "favorite" else "home_rl", {})

                for book, odds_val in sorted(rl_data.items(), key=lambda x: x[1], reverse=True):
                    implied = american_to_implied(odds_val)
                    print(f"    {book:15s}: {signal} at {odds_val:+d} (implied: {implied*100:.1f}%)")
                    if best_sb_odds is None or odds_val > best_sb_odds:
                        best_sb_odds = odds_val
                        best_sb_book = book

        if best_sb_odds:
            print(f"\n    ✅ BEST SPORTSBOOK: {best_sb_odds:+d} on {best_sb_book}")
        else:
            print(f"    ⚠️ No sportsbook odds found for this game")

        # Kalshi odds
        print(f"\n  🏛️ KALSHI SPREAD CONTRACTS:")
        best_kalshi = None
        best_kalshi_ticker = None

        if kalshi_odds:
            for ticker, kdata in kalshi_odds.items():
                ktitle = kdata.get("title", "").lower()
                team_name = TEAM_NAMES.get(team_abbr, "").lower()

                if team_name and team_name in ktitle and "1.5" in ktitle:
                    yes_cents = kdata.get("best_yes_cents")
                    liquidity = kdata.get("yes_liquidity", 0)

                    if yes_cents:
                        # Convert Kalshi cents to American odds
                        # YES at 45¢ = 45% implied = +122 American
                        kalshi_implied = yes_cents / 100
                        if kalshi_implied < 0.5:
                            american_equiv = int((100 / kalshi_implied) - 100)
                        else:
                            american_equiv = int(-100 * kalshi_implied / (1 - kalshi_implied))

                        print(f"    {kdata['title']}")
                        print(f"    Ticker: {ticker}")
                        print(f"    YES at {yes_cents:.0f}¢ (implied: {kalshi_implied*100:.1f}%, ~{american_equiv:+d} American)")
                        print(f"    Liquidity: ${liquidity:.0f}")

                        if best_kalshi is None or yes_cents < best_kalshi:
                            best_kalshi = yes_cents
                            best_kalshi_ticker = ticker
        
        if not kalshi_odds or not best_kalshi:
            print(f"    ⚠️ No Kalshi spread market yet (may open closer to game time)")

        # Recommendation
        print(f"\n  💡 RECOMMENDATION:")
        our_prob = 0.657  # V10 model estimate at 4+ composite

        if best_sb_odds and best_kalshi:
            sb_implied = american_to_implied(best_sb_odds)
            kalshi_implied = best_kalshi / 100
            sb_edge = our_prob - sb_implied
            kalshi_edge = our_prob - kalshi_implied

            if sb_edge > kalshi_edge:
                print(f"    → Sportsbook ({best_sb_book}): {best_sb_odds:+d} | Edge: {sb_edge*100:.1f}%")
            else:
                print(f"    → Kalshi ({best_kalshi_ticker}): {best_kalshi:.0f}¢ YES | Edge: {kalshi_edge*100:.1f}%")
        elif best_sb_odds:
            sb_implied = american_to_implied(best_sb_odds)
            sb_edge = our_prob - sb_implied
            print(f"    → Sportsbook ({best_sb_book}): {best_sb_odds:+d} | Edge: {sb_edge*100:.1f}%")
        elif best_kalshi:
            kalshi_implied = best_kalshi / 100
            kalshi_edge = our_prob - kalshi_implied
            print(f"    → Kalshi: {best_kalshi:.0f}¢ YES | Edge: {kalshi_edge*100:.1f}%")
        else:
            print(f"    → No odds available yet. Check again closer to game time.")

    print(f"\n{'='*70}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", type=str, default=None)
    args = parser.parse_args()
    check_odds(args.date)
