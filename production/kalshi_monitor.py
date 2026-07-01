#!/usr/bin/env python3
"""
Kalshi MLB Spread Market Monitor
Checks for new spread markets and alerts when our picks have contracts available.
"""
import json, os, sys, time
sys.path.insert(0, '/root/.openclaw/workspace-elliot-crane/kalshi')
from kalshi_client import KalshiClient

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

def check_spread_markets(target_picks=None):
    """Check Kalshi for MLB spread markets matching our picks."""
    client = KalshiClient()
    balance = client.get_balance()
    
    print(f"💰 Kalshi Balance: ${balance['balance']/100:.2f}")
    print(f"\n🔍 Scanning MLB spread markets...")
    
    # Check spread markets
    events = client.get_events(series_ticker="KXMLBSPREAD", status="open")
    spread_events = events.get('events', [])
    
    found = []
    for e in spread_events:
        eticker = e.get('event_ticker', '')
        title = e.get('title', '')
        
        markets = client.get_markets(event_ticker=eticker)
        for m in markets.get('markets', []):
            mtitle = m.get('title', '')
            ticker = m.get('ticker', '')
            
            # Check if this matches any of our picks
            match = False
            if target_picks:
                for pick in target_picks:
                    team = pick.get('team', '')
                    if team.lower() in mtitle.lower() and '1.5' in mtitle:
                        match = True
                        break
            
            try:
                ob = client.get_orderbook(ticker)
                fp = ob.get('orderbook_fp', {})
                yes_asks = fp.get('yes_dollars', [])
                
                if yes_asks:
                    best_yes = float(yes_asks[0][0]) * 100
                    liquidity = sum(float(x[1]) for x in yes_asks)
                    
                    info = {
                        'title': mtitle,
                        'ticker': ticker,
                        'event': title,
                        'yes_cents': best_yes,
                        'liquidity': liquidity,
                        'match': match,
                    }
                    found.append(info)
                    
                    flag = "🎯 MATCH!" if match else ""
                    print(f"  {flag} {mtitle}: YES at {best_yes:.0f}¢ | ${liquidity:.0f} liquidity")
            except:
                pass
    
    if not found:
        print(f"  No spread markets with prices yet.")
    
    # Also check game winner markets for our picks
    print(f"\n🔍 Game winner markets for our picks...")
    events = client.get_events(series_ticker="KXMLBGAME", status="open")
    
    pick_teams = [p.get('team','') for p in (target_picks or [])]
    
    for e in events.get('events', []):
        title = e.get('title', '')
        eticker = e.get('event_ticker', '')
        
        # Check if this game involves one of our picks
        is_match = any(t.lower() in title.lower() for t in pick_teams if t)
        if not is_match:
            continue
        
        markets = client.get_markets(event_ticker=eticker)
        for m in markets.get('markets', []):
            ticker = m.get('ticker', '')
            mtitle = m.get('title', '')
            
            # Only show the side we're betting
            for pick in (target_picks or []):
                if pick.get('team','').lower() in ticker.lower():
                    try:
                        ob = client.get_orderbook(ticker)
                        fp = ob.get('orderbook_fp', {})
                        yes_asks = fp.get('yes_dollars', [])
                        if yes_asks:
                            best = float(yes_asks[0][0]) * 100
                            liq = sum(float(x[1]) for x in yes_asks)
                            print(f"  🎯 {pick.get('team','')} wins: YES at {best:.0f}¢ | ${liq:.0f} liquidity")
                    except:
                        pass
    
    return found

if __name__ == "__main__":
    # Our Opening Day picks
    picks = [
        {"team": "Boston", "side": "away", "signal": "BOS +1.5"},
        {"team": "Tampa Bay", "side": "away", "signal": "TB +1.5"},
        {"team": "Pittsburgh", "side": "away", "signal": "PIT +1.5"},
    ]
    
    check_spread_markets(picks)
